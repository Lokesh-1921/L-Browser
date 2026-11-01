# Copyright 2026 Lokesh. Original contributions: all rights reserved.
import json
import os
from pathlib import Path
import stat
import sys
import tempfile
import threading
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import engine_update as update


class EngineUpdateSafetyTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(); self.addCleanup(self.temp.cleanup)
        self.work = Path(self.temp.name)
        self.data = update.candidate()
        self.state = {'schema_version': 1, 'candidate_commit': self.data['chromium_commit'],
                      'candidate_version': self.data['chromium_version'],
                      'branch': 'codex/engine-baseline-' + self.data['chromium_version'],
                      'output': 'out/UpstreamArm64-' + self.data['chromium_version'],
                      'prior_native_head': 'a'*40, 'prior_native_branch': 'codex/product',
                      'prior_lock_commit': 'b'*40, 'gclient_sha256': 'c'*64, 'stage': 'prepared'}

    def test_another_candidate_cannot_reuse_existing_state(self):
        for field in ['candidate_commit', 'candidate_version', 'branch', 'output', 'prior_native_head', 'prior_lock_commit', 'gclient_sha256', 'stage']:
            bad = {**self.state, field: 'wrong'}
            with self.subTest(field=field), self.assertRaises(ValueError):
                update.validate_state(bad, self.data)
        self.assertEqual(update.validate_state(self.state, self.data), self.state)

    def test_download_decision_required_before_inspection_or_mutation(self):
        with patch.object(update.browser, 'guard') as guard:
            for action in [update.fetch, update.sync, update.build]:
                with self.subTest(action=action.__name__), self.assertRaisesRegex(ValueError, 'allow-downloads'):
                    action(self.work, self.data, False)
            guard.assert_not_called()
        self.assertEqual(list(self.work.iterdir()), [])

    def test_insufficient_disk_refuses_sync_and_build_without_mutation(self):
        class Usage:
            free = 0
        with patch.object(update.browser, 'guard'), patch.object(update.shutil, 'disk_usage', return_value=Usage()), patch.object(update.browser, 'run') as run:
            for action in [update.fetch, update.sync, update.build]:
                with self.subTest(action=action.__name__), self.assertRaisesRegex(ValueError, 'GiB free'):
                    action(self.work, self.data, True)
            run.assert_not_called()
        self.assertEqual(list(self.work.iterdir()), [])

    def test_candidate_sdk_policy_is_checked_separately_from_active_pin(self):
        for version, allowed in [('26.4', False), ('26.5', True), ('27.0', True)]:
            report = {'xcode': {'sdk_version': {'exit': 0, 'stdout': version}}}
            if allowed:
                update.check_candidate_sdk(report, self.data)
            else:
                with self.assertRaises(ValueError):
                    update.check_candidate_sdk(report, self.data)

    def test_concurrent_operation_refused(self):
        with update.operation_lock(self.work):
            with self.assertRaisesRegex(ValueError, 'already running'):
                with update.operation_lock(self.work):
                    self.fail('Concurrent update acquired the lock')
        with update.operation_lock(self.work):
            pass

    def test_waiting_build_cannot_acquire_sync_lock_early(self):
        entered, acquired = threading.Event(), threading.Event()
        def wait_for_lock():
            entered.set()
            with update.operation_lock(self.work, wait=True):
                acquired.set()
        with update.operation_lock(self.work):
            thread = threading.Thread(target=wait_for_lock, daemon=True)
            thread.start()
            self.assertTrue(entered.wait(1))
            thread.join(.02)
            self.assertFalse(acquired.is_set())
        thread.join(2)
        self.assertFalse(thread.is_alive())
        self.assertTrue(acquired.is_set())

    def test_state_replacement_is_complete_owner_only_and_leaves_active_marker(self):
        active = self.work / '.project-l-workspace.json'; active.write_text('preserved')
        update.write_state(self.work, self.state)
        update.write_state(self.work, {**self.state, 'stage': 'source_selected'})
        saved = update.recovery.state_path(self.work, self.data)
        self.assertEqual(json.loads(saved.read_text())['stage'], 'source_selected')
        self.assertEqual(stat.S_IMODE(saved.stat().st_mode), 0o600)
        self.assertEqual(active.read_text(), 'preserved')
        self.assertFalse((self.work / update.STATE).exists())
        self.assertEqual(len(list(self.work.glob(saved.name + '.*'))), 0)

    def next_state(self):
        version = '156.0.8078.80'
        return {**self.state, 'candidate_version': version,
                'candidate_commit': 'd'*40,
                'branch': 'codex/engine-baseline-' + version,
                'output': 'out/UpstreamArm64-' + version}

    def test_legacy_read_is_non_mutating_and_first_write_preserves_bytes(self):
        legacy = self.work / update.STATE
        original = json.dumps(self.state, separators=(',', ':')).encode()
        legacy.write_bytes(original)
        self.assertEqual(update.read_state(self.work, self.data), self.state)
        path = update.recovery.state_path(self.work, self.data)
        self.assertFalse(path.exists())
        changed = {**self.state, 'stage': 'source_selected'}
        update.write_state(self.work, changed)
        self.assertEqual(legacy.read_bytes(), original)
        self.assertEqual(update.read_state(self.work, self.data), changed)
        self.assertEqual(stat.S_IMODE(path.stat().st_mode), 0o600)

    def test_two_candidates_coexist_without_overwriting_legacy_or_prior_record(self):
        legacy = self.work / update.STATE
        legacy.write_text(json.dumps(self.state))
        original = legacy.read_bytes()
        update.write_state(self.work, self.state)
        prior = update.recovery.state_path(self.work, self.data)
        saved = prior.read_bytes()
        next_state = self.next_state()
        next_data = update.recovery.identity(next_state)
        self.assertIsNone(update.read_state(self.work, next_data, required=False))
        with self.assertRaisesRegex(ValueError, 'No recovery state'):
            update.read_state(self.work, next_data)
        update.write_state(self.work, next_state)
        update.write_state(self.work, {**next_state, 'stage': 'building'})
        self.assertEqual(update.read_state(self.work, next_data)['stage'], 'building')
        self.assertEqual(update.read_state(self.work, self.data), self.state)
        self.assertEqual(legacy.read_bytes(), original)
        self.assertEqual(prior.read_bytes(), saved)

    def test_same_version_different_commit_cannot_reuse_checkpoint(self):
        update.write_state(self.work, self.state)
        path = update.recovery.state_path(self.work, self.data)
        original = path.read_bytes()
        with self.assertRaisesRegex(ValueError, 'another candidate'):
            update.write_state(self.work, {**self.state, 'candidate_commit': 'd'*40})
        self.assertEqual(path.read_bytes(), original)

    def test_changed_recovery_identity_cannot_replace_record(self):
        update.write_state(self.work, self.state)
        path = update.recovery.state_path(self.work, self.data)
        original = path.read_bytes()
        for key, value in [('prior_native_head', 'd'*40),
                           ('prior_native_branch', 'codex/unrelated'),
                           ('prior_lock_commit', 'd'*40), ('gclient_sha256', 'd'*64)]:
            with self.subTest(key=key), self.assertRaisesRegex(ValueError, 'identity changed'):
                update.write_state(self.work, {**self.state, key: value})
        self.assertEqual(path.read_bytes(), original)

    def test_corrupt_or_unknown_legacy_is_not_silently_ignored(self):
        legacy = self.work / update.STATE
        next_state = self.next_state()
        for text in ['null', '[]', '{', json.dumps({**self.state, 'schema_version': 2})]:
            legacy.write_text(text)
            with self.subTest(text=text), self.assertRaises(ValueError):
                update.write_state(self.work, next_state)
            self.assertEqual(legacy.read_text(), text)
        self.assertEqual(list(self.work.iterdir()), [legacy])

    def test_conflicting_legacy_and_namespaced_recovery_refused(self):
        update.write_state(self.work, self.state)
        legacy = self.work / update.STATE
        legacy.write_text(json.dumps({**self.state, 'prior_native_head': 'd'*40}))
        with self.assertRaisesRegex(ValueError, 'Conflicting'):
            update.read_state(self.work, self.data)

    def test_interrupted_atomic_replace_preserves_old_and_cleans_temporary(self):
        update.write_state(self.work, self.state)
        path = update.recovery.state_path(self.work, self.data)
        original = path.read_bytes()
        with patch.object(Path, 'replace', side_effect=OSError('fixture write failure')):
            with self.assertRaises(OSError):
                update.write_state(self.work, {**self.state, 'stage': 'building'})
        self.assertEqual(path.read_bytes(), original)
        self.assertEqual(list(self.work.glob(path.name + '.*')), [])

    def test_symlink_records_and_unsafe_version_refused(self):
        target = self.work / 'preserved'
        target.write_text(json.dumps(self.state))
        path = update.recovery.state_path(self.work, self.data)
        for link in [path, self.work / update.STATE]:
            link.symlink_to(target)
            with self.subTest(link=link), self.assertRaisesRegex(ValueError, 'symlink'):
                update.write_state(self.work, self.state)
            link.unlink()
        self.assertEqual(json.loads(target.read_text()), self.state)
        for version in ['../escape', '156/evil', None, True]:
            with self.subTest(version=version), self.assertRaises(ValueError):
                update.write_state(self.work, {**self.state, 'candidate_version': version})
        self.assertEqual(list(self.work.iterdir()), [target])

    def test_special_file_cannot_block_recovery_reader(self):
        fifo = update.recovery.state_path(self.work, self.data)
        os.mkfifo(fifo)
        with self.assertRaisesRegex(ValueError, 'regular file'):
            update.read_state(self.work, self.data)
        self.assertTrue(stat.S_ISFIFO(fifo.stat().st_mode))

    def test_oversized_record_refused_before_replacement(self):
        update.write_state(self.work, self.state)
        path = update.recovery.state_path(self.work, self.data)
        original = path.read_bytes()
        with self.assertRaisesRegex(ValueError, 'size limit'):
            update.write_state(self.work, {**self.state, 'extra': 'x' * (65*1024)})
        self.assertEqual(path.read_bytes(), original)
        path.write_bytes(b' ' * (65*1024))
        with self.assertRaisesRegex(ValueError, 'size limit'):
            update.read_state(self.work, self.data)

    def test_wrong_branch_or_dirty_source_is_refused_without_writes(self):
        cases = [[self.data['chromium_commit'], 'wrong', ''],
                 [self.data['chromium_commit'], self.state['branch'], ' M changed'],
                 ['d'*40, self.state['branch'], '']]
        for values in cases:
            with self.subTest(values=values), patch.object(update.browser, 'run', side_effect=values), self.assertRaises(ValueError):
                update.selected_source(self.work, self.state)
        self.assertEqual(list(self.work.iterdir()), [])

    def test_git_lock_or_other_build_refused(self):
        (self.work / 'chromium/src').mkdir(parents=True)
        git_lock = self.work / 'git.lock'; git_lock.touch()
        with patch.object(update.browser, 'run', return_value=str(git_lock)), self.assertRaisesRegex(ValueError, 'Git operation'):
            update.require_idle(self.work)
        with patch.object(update.browser, 'run', return_value=str(self.work/'absent')), patch.object(update.subprocess, 'check_output', return_value='/native/third_party/siso ninja --offline -j2 chrome\n'), self.assertRaisesRegex(ValueError, 'already active'):
            update.require_idle(self.work)


if __name__ == '__main__':
    unittest.main()
