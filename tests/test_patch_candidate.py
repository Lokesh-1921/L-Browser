# Copyright 2026 Lokesh. Original contributions: all rights reserved.
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from check_patch_candidate import assess, upstream_surface


class CandidatePatchTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        self.src = self.root / 'src'; self.src.mkdir()
        self.g('init', '-q')
        self.g('config', 'user.name', 'Fixture'); self.g('config', 'user.email', 'fixture@example.invalid')
        (self.src / 'file').write_text('baseline\n')
        self.g('add', 'file'); self.g('commit', '-qm', 'Fixture baseline')
        self.base = self.g('rev-parse', 'HEAD').decode().strip()
        (self.src / 'file').write_text('product\n')
        self.g('commit', '-qam', 'Fixture product')
        self.product = self.g('rev-parse', 'HEAD').decode().strip()
        self.raw = self.g('format-patch', '-1', '--stdout', '--binary')
        (self.root / 'patches').mkdir()
        (self.root / 'patches/0001.patch').write_bytes(self.raw)
        (self.root / 'patches/series.json').write_text(json.dumps([{'file': '0001.patch', 'sha256': hashlib.sha256(self.raw).hexdigest()}]))

    def g(self, *args):
        return subprocess.check_output(['git', *args], cwd=self.src, stderr=subprocess.DEVNULL)

    def snapshot(self):
        return (self.g('rev-parse', 'HEAD'), self.g('symbolic-ref', 'HEAD'),
                (self.src / '.git/index').read_bytes(),
                (self.src / 'file').read_bytes() if (self.src / 'file').exists() else None)

    def test_surface_maps_modified_paths_without_mutation(self):
        before = self.snapshot()
        result = assess(self.src, self.product, self.root, upstream_base=self.base)
        self.assertEqual(result['upstream_surface']['downstream_path_count'], 1)
        self.assertEqual(result['upstream_surface']['upstream_changed_paths'], [{'status':'M','path':'file'}])
        self.assertIn('not patch', result['upstream_surface']['meaning'])
        self.assertEqual(self.snapshot(), before)

    def test_surface_omits_unrelated_upstream_paths(self):
        self.g('checkout', '-q', '-b', 'fixture-candidate', self.base)
        (self.src/'unrelated').write_text('unrelated upstream work\n')
        self.g('add', 'unrelated'); self.g('commit', '-qm', 'Fixture unrelated change')
        candidate = self.g('rev-parse', 'HEAD').decode().strip()
        before = self.snapshot()
        result = assess(self.src, candidate, self.root, upstream_base=self.base)
        self.assertEqual(result['result'], 'applies_cleanly')
        self.assertEqual(result['upstream_surface']['upstream_changed_paths'], [])
        self.assertEqual(self.snapshot(), before)

    def test_surface_reports_upstream_deletion(self):
        self.g('checkout', '-q', '-b', 'fixture-candidate', self.base)
        self.g('rm', '-q', 'file'); self.g('commit', '-qm', 'Fixture upstream deletion')
        candidate = self.g('rev-parse', 'HEAD').decode().strip()
        before = self.snapshot()
        result = assess(self.src, candidate, self.root, upstream_base=self.base)
        self.assertEqual(result['result'], 'port_required')
        self.assertEqual(result['upstream_surface']['upstream_changed_paths'], [{'status':'D','path':'file'}])
        self.assertEqual(self.snapshot(), before)

    def test_surface_bad_base_refused_without_mutation(self):
        before = self.snapshot()
        with self.assertRaisesRegex(ValueError, 'exact reviewed SHA'):
            assess(self.src, self.base, self.root, upstream_base='HEAD')
        self.assertEqual(self.snapshot(), before)

    def test_surface_empty_paths_never_runs_unrestricted_diff(self):
        before = self.snapshot()
        with self.assertRaisesRegex(ValueError, 'No patch file paths'):
            upstream_surface(self.src, self.base, self.base, [])
        self.assertEqual(self.snapshot(), before)

    def test_surface_rename_is_refused_without_incomplete_map(self):
        self.g('mv', 'file', 'renamed file')
        self.g('commit', '-qm', 'Fixture rename')
        raw = self.g('format-patch', '-1', '--stdout', '--binary')
        before = self.snapshot()
        with self.assertRaisesRegex(ValueError, 'Rename/copy surface'):
            upstream_surface(self.src, self.base, self.product, [('fixture.patch',raw)])
        self.assertEqual(self.snapshot(), before)

    def test_clean_application_preserves_real_index_head_and_files(self):
        before = self.snapshot()
        result = assess(self.src, self.base, self.root)
        self.assertEqual(result['result'], 'applies_cleanly')
        self.assertEqual(result['applied_patch_count'], 1)
        self.assertEqual(result['candidate_product_tree'], self.g('rev-parse', self.product+'^{tree}').decode().strip())
        self.assertEqual(self.snapshot(), before)

    def test_separate_port_series_replays_without_changing_active_series(self):
        port = self.root / 'patches/engine-fixture'
        port.mkdir()
        (port / '0001.patch').write_bytes(self.raw)
        active = (self.root / 'patches/series.json').read_bytes()
        (port / 'series.json').write_bytes(active)
        before = self.snapshot()
        result = assess(self.src, self.base, self.root, series_path=port / 'series.json')
        self.assertEqual(result['result'], 'applies_cleanly')
        self.assertEqual(result['series_file'], 'patches/engine-fixture/series.json')
        self.assertEqual(self.snapshot(), before)
        self.assertEqual((self.root / 'patches/series.json').read_bytes(), active)

    def test_external_or_symlink_series_refused(self):
        external = self.root / 'external.json'
        external.write_text('[]')
        link = self.root / 'patches/linked.json'
        link.symlink_to(external)
        before = self.snapshot()
        for path in [external, link]:
            with self.subTest(path=path), self.assertRaisesRegex(ValueError, 'regular file inside'):
                assess(self.src, self.base, self.root, series_path=path)
        self.assertEqual(self.snapshot(), before)

    def test_conflict_is_attention_without_source_mutation(self):
        before = self.snapshot()
        result = assess(self.src, self.product, self.root)
        self.assertEqual(result['result'], 'port_required')
        self.assertEqual(result['first_failing_patch'], '0001.patch')
        self.assertEqual(self.snapshot(), before)

    def test_dirty_source_is_preserved_and_refused(self):
        (self.src / 'file').write_text('local work\n')
        before = self.snapshot()
        with self.assertRaisesRegex(ValueError, 'local changes'):
            assess(self.src, self.base, self.root)
        self.assertEqual(self.snapshot(), before)

    def test_bad_hash_is_refused_before_applying(self):
        (self.root / 'patches/0001.patch').write_bytes(self.raw+b'changed')
        before = self.snapshot()
        with self.assertRaisesRegex(ValueError, 'hash differs'):
            assess(self.src, self.base, self.root)
        self.assertEqual(self.snapshot(), before)

    def test_ref_names_and_missing_candidate_are_refused(self):
        for candidate in ['HEAD', 'main', '../bad', '0'*40]:
            with self.subTest(candidate=candidate), self.assertRaises((ValueError, subprocess.SubprocessError)):
                assess(self.src, candidate, self.root)


if __name__ == '__main__':
    unittest.main()
