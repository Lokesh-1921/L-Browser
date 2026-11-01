# Copyright 2026 Lokesh. Original contributions: all rights reserved.
import contextlib
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import engine_update as update
import engine_port


class ReviewedCandidateTests(unittest.TestCase):
    def setUp(self):
        self.default = update.candidate()
        self.next = update.candidate('156.0.8078.80')
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        (self.root / 'config/engine-candidates').mkdir(parents=True)
        self.default_path = self.root / 'config/engine-update-candidate.json'
        self.default_path.write_text(json.dumps(self.default))
        self.next_path = self.root / 'config/engine-candidates/156.0.8078.80.json'
        self.next_path.write_text(json.dumps(self.next))

    def test_explicit_selection_does_not_change_default_or_inputs(self):
        before = {p: p.read_bytes() for p in [self.default_path, self.next_path]}
        with patch.object(update, 'ROOT', self.root):
            self.assertEqual(update.candidate(), self.default)
            self.assertEqual(update.candidate(self.default['chromium_version']), self.default)
            self.assertEqual(update.candidate('156.0.8078.80'), self.next)
        self.assertEqual(before, {p: p.read_bytes() for p in before})

    def test_unsafe_or_unreviewed_version_refused(self):
        with patch.object(update, 'ROOT', self.root):
            for value in ['../escape', '156/evil', '', '156.0.1', True, 123]:
                with self.subTest(value=value), self.assertRaises(ValueError):
                    update.candidate(value)
            with self.assertRaises(ValueError):
                update.candidate('157.0.8103.26')

    def test_file_version_and_metadata_must_match_reviewed_identity(self):
        for key, value in [('chromium_version', self.default['chromium_version']),
                           ('target_cpu', 'x64'), ('schema_version', True),
                           ('chromium_commit', None), ('official_sdk', []),
                           ('status', 'active')]:
            self.next_path.write_text(json.dumps({**self.next, key: value}))
            with self.subTest(key=key), patch.object(update, 'ROOT', self.root), self.assertRaises(ValueError):
                update.candidate('156.0.8078.80')

    def test_symlink_or_oversized_review_refused(self):
        self.next_path.unlink()
        self.next_path.symlink_to(self.default_path)
        with patch.object(update, 'ROOT', self.root), self.assertRaisesRegex(ValueError, 'symlink'):
            update.candidate('156.0.8078.80')
        self.next_path.unlink()
        self.next_path.write_bytes(b' ' * (65*1024))
        with patch.object(update, 'ROOT', self.root), self.assertRaisesRegex(ValueError, 'size limit'):
            update.candidate('156.0.8078.80')

    def test_inspect_new_candidate_has_no_state_and_makes_no_files(self):
        work = self.root / 'work'
        work.mkdir()
        args = ['engine_update.py', 'inspect', '--work', str(work),
                '--candidate-version', '156.0.8078.80']
        stdout = io.StringIO()
        with patch.object(update, 'ROOT', self.root), patch.object(sys, 'argv', args), \
             patch.object(update.platform, 'system', return_value='Darwin'), \
             patch.object(update.platform, 'machine', return_value='arm64'), \
             contextlib.redirect_stdout(stdout):
            self.assertEqual(update.main(), 0)
        result = json.loads(stdout.getvalue())
        self.assertEqual(result['candidate'], self.next)
        self.assertIsNone(result['state'])
        self.assertEqual(list(work.iterdir()), [])

    def test_selected_candidate_does_not_grant_download_permission(self):
        with patch.object(update.browser, 'guard') as guard:
            with self.assertRaisesRegex(ValueError, 'allow-downloads'):
                update.sync(self.root, self.next, False)
            guard.assert_not_called()

    def test_transition_cli_requires_explicit_target_and_predecessor(self):
        for args in [['prepare-update'],
                     ['prepare-update', '--from-candidate-version', '156.0.8078.48'],
                     ['build', '--from-candidate-version', '156.0.8078.48']]:
            with self.subTest(args=args), \
                 patch.object(sys, 'argv', ['engine_port.py', *args]), \
                 patch.object(engine_port, 'prepare_update') as prepare, \
                 patch('sys.stderr'):
                self.assertEqual(engine_port.main(), 1)
                prepare.assert_not_called()

    def test_port_inspect_requires_candidate_specific_baseline_state(self):
        work = self.root / 'work'
        work.mkdir()
        args = ['engine_port.py', 'inspect', '--work', str(work),
                '--candidate-version', '156.0.8078.80']
        with patch.object(update, 'ROOT', self.root), patch.object(sys, 'argv', args), \
             patch.object(engine_port.platform, 'system', return_value='Darwin'), \
             patch.object(engine_port.platform, 'machine', return_value='arm64'), \
             patch('sys.stderr') as error:
            self.assertEqual(engine_port.main(), 1)
            self.assertIn('No recovery state', error.write.call_args_list[0].args[0])
        self.assertEqual(list(work.iterdir()), [])


if __name__ == '__main__':
    unittest.main()
