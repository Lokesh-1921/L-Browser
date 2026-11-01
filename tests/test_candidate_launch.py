# Copyright 2026 Lokesh. Original contributions: all rights reserved.
import json
from pathlib import Path
import plistlib
import stat
import sys
import tempfile
import unittest
from unittest.mock import patch, Mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import engine_update as update


class CandidateLaunchSafetyTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(); self.addCleanup(self.temp.cleanup)
        self.work = Path(self.temp.name).resolve()
        self.data = update.candidate(); self.pins = update.browser.lock()
        self.state = {'schema_version': 1, 'candidate_commit': self.data['chromium_commit'],
                      'candidate_version': self.data['chromium_version'],
                      'branch': 'codex/engine-baseline-' + self.data['chromium_version'],
                      'output': 'out/UpstreamArm64-' + self.data['chromium_version'],
                      'prior_native_head': 'a'*40, 'prior_native_branch': 'codex/product',
                      'prior_lock_commit': self.pins['chromium_commit'],
                      'gclient_sha256': 'b'*64, 'stage': 'built'}
        self.src = self.work / 'chromium/src'
        self.output = self.src / self.state['output']
        self.executable = self.output / 'Chromium.app/Contents/MacOS/Chromium'
        self.executable.parent.mkdir(parents=True)
        self.executable.write_bytes(b'test fixture, not an executable')
        self.info = self.executable.parents[1] / 'Info.plist'
        self.identity = {'CFBundleIdentifier': 'org.chromium.Chromium',
                         'CFBundleExecutable': 'Chromium',
                         'CFBundleShortVersionString': self.data['chromium_version']}
        self.info.write_bytes(plistlib.dumps(self.identity))
        self.args = (update.ROOT / 'config/gn/macos-baseline.gn').read_text()
        (self.output / 'args.gn').write_text(self.args)
        (self.src / 'DEPS').write_text('test DEPS')
        (self.output / 'project-l-dependency-revisions.json').write_text('{}')
        self.record = {'kind': 'candidate_unmodified_upstream_macos_baseline',
                       'chromium_commit': self.data['chromium_commit'],
                       'chromium_version': self.data['chromium_version'],
                       'depot_tools_commit': self.pins['depot_tools_commit'],
                       'architecture': 'arm64', 'component_build': True,
                       'public_release': False, 'patches_applied': False,
                       'app_path': str(self.output / 'Chromium.app'), 'gn_args': self.args}
        for path, field in [(self.executable, 'executable_sha256'), (self.src / 'DEPS', 'deps_sha256'),
                            (self.output / 'project-l-dependency-revisions.json', 'dependency_revisions_sha256')]:
            self.record[field] = update.browser.sha256_file(path)
        self.record_path = self.output / 'project-l-candidate-build.json'
        self.save_record()
        update.write_state(self.work, self.state)
        self.source = patch.object(update, 'selected_source', return_value=self.src).start()
        self.addCleanup(patch.stopall)
        self.run = patch.object(update.browser, 'run', return_value='arm64').start()

    def save_record(self):
        self.record_path.write_text(json.dumps(self.record))

    def test_partial_build_refused_before_profile_or_launch(self):
        update.write_state(self.work, {**self.state, 'stage': 'building'})
        with patch.object(update.subprocess, 'Popen') as process, self.assertRaisesRegex(ValueError, 'not completed'):
            update.launch(self.work, self.data)
        process.assert_not_called(); self.source.assert_not_called()
        self.assertFalse((self.work / 'profiles').exists())

    def test_changed_artifact_inputs_are_rejected_without_launch(self):
        for path in [self.executable, self.src / 'DEPS', self.output / 'project-l-dependency-revisions.json']:
            original = path.read_bytes(); path.write_bytes(original + b'changed')
            with self.subTest(path=path), self.assertRaisesRegex(ValueError, 'hash differs'):
                update.candidate_executable(self.work, self.data, self.state)
            path.write_bytes(original)
        (self.output / 'args.gn').write_text('target_cpu="x64"')
        with self.assertRaisesRegex(ValueError, 'GN arguments'):
            update.candidate_executable(self.work, self.data, self.state)
        self.assertFalse((self.work / 'profiles').exists())

    def test_wrong_or_patched_build_record_refused(self):
        for field, value in [('chromium_commit', 'c'*40), ('app_path', '/other/Chromium.app'),
                             ('patches_applied', True), ('component_build', 1),
                             ('depot_tools_commit', 'd'*40), ('architecture', 'x86_64')]:
            original = self.record[field]; self.record[field] = value; self.save_record()
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, 'record differs'):
                update.candidate_executable(self.work, self.data, self.state)
            self.record[field] = original
        self.save_record()

    def test_app_identity_and_actual_architecture_are_checked(self):
        for field, value in [('CFBundleIdentifier', 'dev.lokesh.projectl.browser.dev'),
                             ('CFBundleShortVersionString', '155.0.8059.85'),
                             ('CFBundleExecutable', 'Other')]:
            self.info.write_bytes(plistlib.dumps({**self.identity, field: value}))
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, 'identity/version/architecture'):
                update.candidate_executable(self.work, self.data, self.state)
        self.info.write_bytes(plistlib.dumps(self.identity)); self.run.return_value = 'x86_64 arm64'
        with self.assertRaisesRegex(ValueError, 'identity/version/architecture'):
            update.candidate_executable(self.work, self.data, self.state)

    def test_profiles_are_owned_versioned_and_private(self):
        profile = update.candidate_profile(self.work, self.data)
        self.assertEqual(stat.S_IMODE(profile.stat().st_mode), 0o700)
        marker = profile / '.project-l-profile.json'
        self.assertEqual(stat.S_IMODE(marker.stat().st_mode), 0o600)
        sentinel = profile / 'preserve'; sentinel.write_text('local fixture')
        self.assertEqual(update.candidate_profile(self.work, self.data), profile)
        marker.write_text('{}')
        with self.assertRaisesRegex(ValueError, 'unowned or different'):
            update.candidate_profile(self.work, self.data)
        self.assertEqual(sentinel.read_text(), 'local fixture')

    def test_unowned_profile_and_symlink_escape_preserved(self):
        parent = self.work / 'profiles'; parent.mkdir()
        profile = parent / ('engine-baseline-' + self.data['chromium_version']); profile.mkdir()
        sentinel = profile / 'preserve'; sentinel.write_text('existing data')
        with self.assertRaisesRegex(ValueError, 'unowned'):
            update.candidate_profile(self.work, self.data)
        self.assertEqual(sentinel.read_text(), 'existing data')
        # Use a different workspace so the unowned profile above stays intact.
        other = self.work / 'other'; other.mkdir(); (other / 'profiles').symlink_to(parent)
        with self.assertRaisesRegex(ValueError, 'symlink'):
            update.candidate_profile(other, self.data)
        self.assertFalse((profile / '.project-l-profile.json').exists())

    def test_existing_browser_refused_before_profile_creation(self):
        with patch.object(update.subprocess, 'check_output', return_value=str(self.executable) + ' --user-data-dir=owned\n'), patch.object(update.subprocess, 'Popen') as process, self.assertRaisesRegex(ValueError, 'already running'):
            update.launch(self.work, self.data)
        process.assert_not_called(); self.assertFalse((self.work / 'profiles').exists())

    def test_launch_request_is_not_runtime_acceptance(self):
        with patch.object(update.subprocess, 'check_output', return_value=''), patch.object(update.subprocess, 'Popen', return_value=Mock(pid=1234)) as process:
            update.launch(self.work, self.data)
        command = process.call_args.args[0]
        self.assertEqual(command[0], str(self.executable))
        self.assertIn('--user-data-dir=' + str(self.work / 'profiles' / ('engine-baseline-' + self.data['chromium_version'])), command)
        self.assertEqual(command[-2:], ['--no-default-browser-check', 'https://example.com'])
        request = self.output / 'project-l-candidate-launch-request.json'
        record = json.loads(request.read_text())
        self.assertFalse(record['window_verified']); self.assertFalse(record['browsing_verified'])
        self.assertEqual(record['pid'], 1234)
        self.assertEqual(stat.S_IMODE(request.stat().st_mode), 0o600)
        self.assertEqual(update.read_state(self.work, self.data), self.state)
        self.assertFalse((self.work / update.STATE).exists())
        self.assertEqual(json.loads(self.record_path.read_text()), self.record)
        self.assertEqual(self.run.call_args.args[0][:3], ['xcrun', 'lipo', '-archs'])


if __name__ == '__main__':
    unittest.main()
