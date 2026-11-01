# Copyright 2026 Lokesh. Original contributions: all rights reserved.
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import engine_port as port
import engine_update as update


class EngineTransitionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.work = Path(self.temp.name).resolve()
        self.src = self.work / 'chromium/src'
        self.src.mkdir(parents=True)
        (self.work / 'chromium/.gclient').write_text('synthetic fixture')
        self.prior = update.candidate()
        self.target = update.candidate('156.0.8078.80')
        self.output = self.src / ('out/UpstreamArm64-' + self.prior['chromium_version'])
        self.output.mkdir(parents=True)
        self.manifest = self.work / 'series.json'
        self.manifest.write_text('synthetic series')
        (self.output / port.RECORD).write_text('synthetic compiled record')
        self.series = [{'commit': 'a'*40, 'tree': 'b'*40}]
        self.record = {'executable_sha256': 'c'*64}
        self.report = {'xcode': {'sdk_version': {'exit': 0, 'stdout': '27.2'}}}
        self.patches = [patch.object(port.browser, 'guard', return_value=self.report),
                        patch.object(port.engine_update, 'require_idle'),
                        patch.object(port.shutil, 'disk_usage', return_value=shutil._ntuple_diskusage(10**12, 0, 10**12)),
                        patch.object(port, 'compiled_context', return_value=(self.src, self.output, self.manifest, self.series, self.record)),
                        patch.object(port, 'require_output_idle'),
                        patch.object(port.subprocess, 'run', return_value=subprocess.CompletedProcess([], 1))]
        for item in self.patches:
            item.start()
            self.addCleanup(item.stop)

    def test_prepare_records_recovery_without_source_switch_and_is_idempotent(self):
        before = (self.output / port.RECORD).read_bytes()
        port.prepare_update(self.work, self.target, self.prior)
        path = update.recovery.state_path(self.work, self.target)
        original = path.read_bytes()
        state = update.read_state(self.work, self.target)
        self.assertEqual(state['stage'], 'prepared')
        self.assertEqual(state['prior_native_head'], self.series[-1]['commit'])
        self.assertEqual(state['prior_candidate']['version'], self.prior['chromium_version'])
        port.prepare_update(self.work, self.target, self.prior)
        self.assertEqual(path.read_bytes(), original)
        self.assertEqual((self.output / port.RECORD).read_bytes(), before)
        self.assertFalse((self.work / update.STATE).exists())
        self.assertEqual(port.subprocess.run.call_count, 1)
        self.assertEqual(port.subprocess.run.call_args.args[0][:3], ['git', 'show-ref', '--verify'])

    def test_running_predecessor_refuses_before_state_creation(self):
        with patch.object(port, 'require_output_idle', side_effect=ValueError('quit it normally')):
            with self.assertRaisesRegex(ValueError, 'quit it normally'):
                port.prepare_update(self.work, self.target, self.prior)
        self.assertIsNone(update.read_state(self.work, self.target, required=False))

    def test_failed_predecessor_provenance_refuses_before_state_creation(self):
        with patch.object(port, 'compiled_context', side_effect=ValueError('compiled record differs')):
            with self.assertRaisesRegex(ValueError, 'compiled record differs'):
                port.prepare_update(self.work, self.target, self.prior)
        self.assertIsNone(update.read_state(self.work, self.target, required=False))

    def test_unowned_target_branch_or_output_preserved(self):
        with patch.object(port.subprocess, 'run', return_value=subprocess.CompletedProcess([], 0)):
            with self.assertRaisesRegex(ValueError, 'branch exists'):
                port.prepare_update(self.work, self.target, self.prior)
        target = self.src / ('out/UpstreamArm64-' + self.target['chromium_version'])
        target.mkdir()
        (target / 'preserved').write_text('keep')
        with self.assertRaisesRegex(ValueError, 'output exists'):
            port.prepare_update(self.work, self.target, self.prior)
        self.assertEqual((target / 'preserved').read_text(), 'keep')
        self.assertIsNone(update.read_state(self.work, self.target, required=False))

    def test_changed_predecessor_identity_cannot_reprepare(self):
        port.prepare_update(self.work, self.target, self.prior)
        path = update.recovery.state_path(self.work, self.target)
        original = path.read_bytes()
        self.record['executable_sha256'] = 'd'*64
        with self.assertRaisesRegex(ValueError, 'transition differs'):
            port.prepare_update(self.work, self.target, self.prior)
        self.assertEqual(path.read_bytes(), original)

    def test_sync_refuses_changed_branch_artifact_or_tag_before_checkout(self):
        port.prepare_update(self.work, self.target, self.prior)
        path = update.recovery.state_path(self.work, self.target)
        original = path.read_bytes()
        branch = 'codex/l-browser-port-' + self.prior['chromium_version']
        for values, artifact_error, message in [
                (['a'*40, 'codex/unrelated'], None, 'branch changed'),
                (['a'*40, branch], ValueError('artifact changed'), 'artifact changed'),
                (['a'*40, branch, 'f'*40], None, 'Fetched tag differs')]:
            with self.subTest(message=message), \
                 patch.object(update.browser, 'validate_tools'), \
                 patch.object(update.browser, 'workspace_state'), \
                 patch.object(update.browser, 'environment', return_value={}), \
                 patch.object(update, 'clean_dependencies'), \
                 patch.object(update.browser, 'run', side_effect=values) as run, \
                 patch.object(update, 'verify_predecessor', side_effect=artifact_error), \
                 self.assertRaisesRegex(ValueError, message):
                update.sync(self.work, self.target, True)
            self.assertEqual(path.read_bytes(), original)
            self.assertFalse(any('switch' in call.args[0] or call.args[0][0] == 'gclient'
                                 for call in run.call_args_list))

    def test_fetch_verifies_exact_tag_without_switching_or_state_change(self):
        port.prepare_update(self.work, self.target, self.prior)
        state = update.read_state(self.work, self.target)
        path = update.recovery.state_path(self.work, self.target)
        original = path.read_bytes()
        branch = state['prior_native_branch']
        commands = []
        def run(command, *args, **kwargs):
            commands.append(command)
            if command[1:3] == ['rev-parse', 'HEAD']:
                return state['prior_native_head']
            if command[1:3] == ['branch', '--show-current']:
                return branch
            if command[1:3] == ['rev-parse', '--verify']:
                return self.target['chromium_commit']
            return ''
        with patch.object(update, 'verify_predecessor'), \
             patch.object(update.browser, 'run', side_effect=run), \
             patch.object(update.subprocess, 'run', return_value=subprocess.CompletedProcess([], 1, '')):
            update.fetch(self.work, self.target, True)
        fetches = [command for command in commands if command[1] == 'fetch']
        self.assertEqual(fetches, [['git', 'fetch', '--no-tags', '--depth=1',
            'https://chromium.googlesource.com/chromium/src.git',
            'refs/tags/156.0.8078.80:refs/tags/156.0.8078.80']])
        self.assertFalse(any('switch' in command or command[0] == 'gclient' for command in commands))
        self.assertEqual(path.read_bytes(), original)

    def test_existing_wrong_tag_refused_without_download_or_record_change(self):
        port.prepare_update(self.work, self.target, self.prior)
        state = update.read_state(self.work, self.target)
        path = update.recovery.state_path(self.work, self.target)
        original = path.read_bytes()
        with patch.object(update, 'verify_predecessor'), \
             patch.object(update.browser, 'run', side_effect=[state['prior_native_head'],
                 state['prior_native_branch'], '']) as run, \
             patch.object(update.subprocess, 'run', return_value=subprocess.CompletedProcess([], 0, 'f'*40)):
            with self.assertRaisesRegex(ValueError, 'Existing tag differs'):
                update.fetch(self.work, self.target, True)
            self.assertFalse(any('fetch' in call.args[0] for call in run.call_args_list))
        self.assertEqual(path.read_bytes(), original)

    def test_failed_or_mismatched_fetch_preserves_recovery_without_checkout(self):
        port.prepare_update(self.work, self.target, self.prior)
        state = update.read_state(self.work, self.target)
        path = update.recovery.state_path(self.work, self.target)
        original = path.read_bytes()
        for mode in ['failed', 'mismatched']:
            commands = []
            def run(command, *args, **kwargs):
                commands.append(command)
                if command[1:3] == ['rev-parse', 'HEAD']:
                    return state['prior_native_head']
                if command[1:3] == ['branch', '--show-current']:
                    return state['prior_native_branch']
                if command[1] == 'fetch' and mode == 'failed':
                    raise subprocess.CalledProcessError(1, command)
                if command[1:3] == ['rev-parse', '--verify']:
                    return 'f'*40
                return ''
            with self.subTest(mode=mode), patch.object(update, 'verify_predecessor'), \
                 patch.object(update.browser, 'run', side_effect=run), \
                 patch.object(update.subprocess, 'run', return_value=subprocess.CompletedProcess([], 1, '')):
                with self.assertRaises((ValueError, subprocess.CalledProcessError)):
                    update.fetch(self.work, self.target, True)
            self.assertEqual(path.read_bytes(), original)
            self.assertFalse(any('switch' in command or command[0] == 'gclient' for command in commands))

    def test_predecessor_metadata_is_validated_and_immutable(self):
        port.prepare_update(self.work, self.target, self.prior)
        state = update.read_state(self.work, self.target)
        bad = {**state, 'prior_candidate': {**state['prior_candidate'], 'executable_sha256': 'bad'}}
        with self.assertRaisesRegex(ValueError, 'predecessor'):
            update.write_state(self.work, bad)
        bad['prior_candidate']['executable_sha256'] = 'd'*64
        with self.assertRaisesRegex(ValueError, 'identity changed'):
            update.write_state(self.work, bad)


class PredecessorArtifactTests(unittest.TestCase):
    def test_change_and_running_app_refused_without_altering_artifacts(self):
        with tempfile.TemporaryDirectory() as directory:
            work = Path(directory).resolve()
            version = '156.0.8078.48'
            output = work / 'chromium/src/out' / ('UpstreamArm64-' + version)
            executable = output / 'App.app/Contents/MacOS/App'
            executable.parent.mkdir(parents=True)
            executable.write_bytes(b'synthetic executable')
            record = output / 'project-l-candidate-product-build.json'
            record.write_bytes(b'synthetic record')
            manifest = work / 'patches' / ('engine-' + version) / 'series.json'
            manifest.parent.mkdir(parents=True)
            manifest.write_bytes(b'synthetic series')
            prior = {'version': version}
            for path, key in [(record, 'product_record_sha256'), (manifest, 'series_sha256'),
                              (executable, 'executable_sha256')]:
                prior[key] = hashlib.sha256(path.read_bytes()).hexdigest()
            with patch.object(update, 'ROOT', work), \
                 patch.object(update.product, 'product_config', return_value={'mac_app_name': 'App.app', 'display_name': 'App'}), \
                 patch.object(update.subprocess, 'check_output', return_value='') as processes:
                update.verify_predecessor(work, {'prior_candidate': prior})
                processes.return_value = str(executable) + ' --test'
                with self.assertRaisesRegex(ValueError, 'quit it normally'):
                    update.verify_predecessor(work, {'prior_candidate': prior})
                processes.return_value = ''
                executable.write_bytes(b'changed synthetic executable')
                with self.assertRaisesRegex(ValueError, 'artifact changed'):
                    update.verify_predecessor(work, {'prior_candidate': prior})
                self.assertEqual(executable.read_bytes(), b'changed synthetic executable')
