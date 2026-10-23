# Copyright 2026 Lokesh. Original contributions: all rights reserved.
import json
from pathlib import Path
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import engine_port
import engine_update
import branding
import browser


class EnginePortSafetyTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        self.data = engine_update.candidate()
        (self.root / 'config').mkdir()
        shutil.copyfile(engine_port.ROOT / 'config/product.json', self.root / 'config/product.json')
        self.folder = self.root / 'patches' / ('engine-' + self.data['chromium_version'])
        self.folder.mkdir(parents=True)
        self.patch = self.folder / '0001.patch'
        self.patch.write_text('artificial fixture patch bytes\n')
        identity = branding.identity_hash(json.loads((self.root / 'config/product.json').read_text()))
        self.entry = {'file': self.patch.name, 'commit': 'a' * 40, 'tree': 'b' * 40,
                      'sha256': browser.sha256_file(self.patch), 'identity_inputs_sha256': identity}
        self.save([self.entry])

    def save(self, entries):
        (self.folder / 'series.json').write_text(json.dumps(entries))

    def test_exact_port_series_is_read_without_mutation(self):
        before = self.patch.read_bytes()
        manifest, entries = engine_port.reviewed_series(self.data, self.root)
        self.assertEqual(manifest, self.folder / 'series.json')
        self.assertEqual(entries, [self.entry])
        self.assertEqual(before, self.patch.read_bytes())

    def test_owned_profile_is_separate_and_owner_only(self):
        owned = engine_port.profile(self.root, self.data)
        self.assertEqual(owned.parent, self.root / 'profiles')
        self.assertEqual(owned.name, 'engine-product-' + self.data['chromium_version'])
        self.assertEqual(stat.S_IMODE(owned.stat().st_mode), 0o700)
        self.assertEqual(stat.S_IMODE((owned / '.project-l-profile.json').stat().st_mode), 0o600)
        (owned / 'preserved').write_text('fixture data')
        self.assertEqual(engine_port.profile(self.root, self.data), owned)
        self.assertEqual((owned / 'preserved').read_text(), 'fixture data')

    def test_unowned_and_symlink_profiles_preserved_and_refused(self):
        path = self.root / 'profiles' / ('engine-product-' + self.data['chromium_version'])
        path.mkdir(parents=True)
        (path / 'preserved').write_text('fixture data')
        with self.assertRaisesRegex(ValueError, 'Unowned'):
            engine_port.profile(self.root, self.data)
        self.assertEqual((path / 'preserved').read_text(), 'fixture data')
        linkroot = self.root / 'linked'
        linkroot.symlink_to(self.root, target_is_directory=True)
        with self.assertRaisesRegex(ValueError, 'symlink refused'):
            engine_port.profile(linkroot, self.data)

    def test_interrupted_record_write_preserves_previous_record(self):
        destination = self.root / engine_port.RECORD
        destination.write_text('previous complete record\n')
        with patch.object(engine_port.json, 'dump', side_effect=OSError('fixture disk failure')):
            with self.assertRaises(OSError):
                engine_port.write_record(self.root, {'runtime_verified': False})
        self.assertEqual(destination.read_text(), 'previous complete record\n')
        self.assertEqual(list(self.root.glob(engine_port.RECORD + '.*')), [])

    def test_record_symlink_refused_without_touching_target(self):
        target = self.root / 'preserved'
        target.write_text('preserved fixture data')
        (self.root / engine_port.RECORD).symlink_to(target)
        with self.assertRaisesRegex(ValueError, 'symlink refused'):
            engine_port.write_record(self.root, {'runtime_verified': False})
        self.assertEqual(target.read_text(), 'preserved fixture data')

    def test_hash_identity_and_tree_metadata_changes_refused(self):
        for key in ['sha256', 'identity_inputs_sha256', 'commit', 'tree']:
            with self.subTest(key=key):
                self.save([{**self.entry, key: 'wrong'}])
                with self.assertRaisesRegex(ValueError, 'hash, identity or history'):
                    engine_port.reviewed_series(self.data, self.root)

    def test_unsafe_duplicate_and_empty_series_refused(self):
        for value in [[{**self.entry, 'file': '../0001.patch'}],
                      [self.entry, self.entry], []]:
            self.save(value)
            with self.assertRaises(ValueError):
                engine_port.reviewed_series(self.data, self.root)

    def test_symlink_patch_refused(self):
        real = self.folder / 'actual.patch'
        self.patch.rename(real)
        self.patch.symlink_to(real)
        with self.assertRaisesRegex(ValueError, 'hash, identity or history'):
            engine_port.reviewed_series(self.data, self.root)

    def test_running_build_refused_before_preflight_or_output_changes(self):
        with patch.object(engine_port.engine_update, 'require_idle', side_effect=ValueError('already active')), \
             patch.object(engine_port.browser, 'guard') as guard, \
             patch.object(engine_port, 'context') as context:
            with self.assertRaisesRegex(ValueError, 'already active'):
                engine_port.build(self.root, self.data)
            guard.assert_not_called()
            context.assert_not_called()

    def test_main_or_helper_using_output_blocks_rebuild(self):
        output = self.root / 'candidate-output'
        for command in [str(output / 'Project L Browser.app/Contents/MacOS/Project L Browser'),
                        str(output / 'Helpers/Project L Browser Helper') + ' --type=renderer']:
            with self.subTest(command=command), \
                 patch.object(engine_port.subprocess, 'check_output', return_value=command + '\n'):
                with self.assertRaisesRegex(ValueError, 'quit it normally'):
                    engine_port.require_output_idle(output)
        with patch.object(engine_port.subprocess, 'check_output', return_value=str(output) + '-CleanCheckpoint/Chromium.app/Contents/MacOS/Chromium\n'):
            engine_port.require_output_idle(output)

    def test_low_storage_refused_before_context_or_output_changes(self):
        with patch.object(engine_port.engine_update, 'require_idle'), \
             patch.object(engine_port.browser, 'guard'), \
             patch.object(engine_port.shutil, 'disk_usage', return_value=shutil._ntuple_diskusage(1, 1, 0)), \
             patch.object(engine_port, 'context') as context:
            with self.assertRaisesRegex(ValueError, '100GiB'):
                engine_port.build(self.root, self.data)
            context.assert_not_called()

    def test_failed_compile_preserves_previous_build_record(self):
        output = self.root / 'output'
        output.mkdir()
        record = output / engine_port.RECORD
        record.write_text('previous record is preserved\n')
        def run(command, *args, **kwargs):
            if command[0] == 'autoninja':
                raise subprocess.CalledProcessError(1, command)
        with patch.object(engine_port.engine_update, 'require_idle'), \
             patch.object(engine_port.browser, 'guard'), \
             patch.object(engine_port.shutil, 'disk_usage', return_value=shutil._ntuple_diskusage(10**12, 0, 10**12)), \
             patch.object(engine_port, 'context', return_value=(self.root, output, self.folder / 'series.json', [self.entry])), \
             patch.object(engine_port.engine_update, 'clean_dependencies'), \
             patch.object(engine_port.browser, 'run', side_effect=run):
            with self.assertRaises(subprocess.CalledProcessError):
                engine_port.build(self.root, self.data)
        self.assertEqual(record.read_text(), 'previous record is preserved\n')

    def test_changed_args_after_successful_command_cannot_write_record(self):
        output = self.root / 'output'
        output.mkdir()
        def run(command, *args, **kwargs):
            if command[0] == 'autoninja':
                (output / 'args.gn').write_text('unreviewed change\n')
        with patch.object(engine_port.engine_update, 'require_idle'), \
             patch.object(engine_port.browser, 'guard'), \
             patch.object(engine_port.shutil, 'disk_usage', return_value=shutil._ntuple_diskusage(10**12, 0, 10**12)), \
             patch.object(engine_port, 'context', return_value=(self.root, output, self.folder / 'series.json', [self.entry])), \
             patch.object(engine_port.engine_update, 'clean_dependencies'), \
             patch.object(engine_port.browser, 'run', side_effect=run):
            with self.assertRaisesRegex(ValueError, 'inputs changed'):
                engine_port.build(self.root, self.data)
        self.assertFalse((output / engine_port.RECORD).exists())


if __name__ == '__main__':
    unittest.main()
