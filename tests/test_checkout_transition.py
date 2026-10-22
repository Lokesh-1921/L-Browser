# Copyright 2026 Lokesh. Original contributions: all rights reserved.
import contextlib
import io
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import check_checkout_clean as check


class CheckoutTransitionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(); self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name); self.dep = self.root / 'dep'; self.dep.mkdir()
        for folder in [self.root, self.dep]:
            self.git(folder, 'init', '-q')
            self.git(folder, 'config', 'user.name', 'Fixture')
            self.git(folder, 'config', 'user.email', 'fixture@example.invalid')
        (self.dep/'source').write_text('old\n')
        self.git(self.dep, 'add', 'source'); self.git(self.dep, 'commit', '-qm', 'Fixture old')
        (self.root/'.gitmodules').write_text('[submodule "dep"]\npath = dep\nurl = ./dep\n')
        (self.root/'source').write_text('root source\n')
        self.git(self.root, 'add', '.gitmodules', 'source', 'dep'); self.git(self.root, 'commit', '-qm', 'Fixture parent')
        (self.dep/'source').write_text('new\n')
        self.git(self.dep, 'commit', '-qam', 'Fixture new dependency')

    def git(self, folder, *args):
        return subprocess.check_output(['git', *args], cwd=folder, stderr=subprocess.DEVNULL)

    def run_check(self, folder, transition):
        cwd = Path.cwd()
        try:
            os.chdir(folder)
            with contextlib.redirect_stderr(io.StringIO()):
                return check.main(['--allow-dependency-revision-changes'] if transition else [])
        finally:
            os.chdir(cwd)

    def test_inventory_reads_literal_data_without_running_code(self):
        workspace = self.root / 'workspace'; source = workspace / 'src'; source.mkdir(parents=True)
        (source / '.git').mkdir()
        record = workspace / '.gclient_entries'
        record.write_text("entries = {'src': 'https://example.invalid/source.git'}\n")
        self.assertEqual(check.workspace_git_paths(workspace), [source.resolve()])
        marker = workspace / 'must-not-exist'
        record.write_text("entries = __import__('pathlib').Path("+repr(str(marker))+").touch()")
        with self.assertRaises(ValueError):
            check.workspace_git_paths(workspace)
        self.assertFalse(marker.exists())

    def test_inventory_rejects_escape_and_missing_root(self):
        workspace = self.root / 'workspace'; source = workspace / 'src'; source.mkdir(parents=True)
        (source / '.git').mkdir()
        record = workspace / '.gclient_entries'
        for value in ["{'../escape': 'x', 'src': 'x'}", "{'/absolute': 'x', 'src': 'x'}", "{}"]:
            record.write_text('entries = '+value)
            with self.subTest(value=value), self.assertRaises(ValueError):
                check.workspace_git_paths(workspace)
        (source / 'outside').symlink_to(self.dep, target_is_directory=True)
        record.write_text("entries = {'src':'x', 'src/outside':'x'}")
        with self.assertRaisesRegex(ValueError, 'symlink escape'):
            check.workspace_git_paths(workspace)

    def test_unstaged_gitlink_difference_allowed_only_during_transition(self):
        self.assertEqual(self.run_check(self.root, False), 1)
        self.assertEqual(self.run_check(self.root, True), 0)

    def test_staged_gitlink_update_never_ignored(self):
        self.git(self.root, 'add', 'dep')
        self.assertEqual(self.run_check(self.root, True), 1)

    def test_real_source_and_untracked_files_are_not_ignored(self):
        (self.root/'source').write_text('local changes\n')
        self.assertEqual(self.run_check(self.root, True), 1)
        (self.root/'untracked').write_text('local data\n')
        self.assertEqual(self.run_check(self.root, True), 1)

    def test_recursive_checker_still_rejects_child_file_changes(self):
        (self.dep/'source').write_text('local dependency edit\n')
        self.assertEqual(self.run_check(self.dep, True), 1)


if __name__ == '__main__':
    unittest.main()
