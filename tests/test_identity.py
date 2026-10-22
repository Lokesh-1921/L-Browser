import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import branding
import browser
import product


class IdentitySafetyTests(unittest.TestCase):
    def setUp(self):
        self.product = product.product_config()

    def test_product_launch_preserves_startup_without_forced_tab(self):
        command = product.development_launch_command(Path('/Applications/L Browser.app/Contents/MacOS/L Browser'))
        self.assertEqual(len(command), 2)
        self.assertFalse(any(arg.startswith('--user-data-dir') for arg in command))

    def test_product_smoke_url_is_one_argument_without_shell_expansion(self):
        url = 'https://example.com/?one=1&two=2'
        self.assertEqual(product.development_launch_command(Path('/tmp/browser'), url)[-1], url)

    def test_product_launch_rejects_switches_schemes_credentials_and_controls(self):
        for url in ('--no-sandbox', 'file:///etc/passwd', 'chrome://settings',
                    'https://user:password@example.com', 'https:///missing-host',
                    'https://example.com/\nargument', 'https://example.com/' + 'x' * 4096):
            with self.subTest(url=url[:24]), self.assertRaises(ValueError):
                product.development_launch_command(Path('/tmp/browser'), url)

    def test_unobserved_baseline_blocks_patches(self):
        pins = dict(browser.lock(), baseline_launch_verified=False)
        with self.assertRaisesRegex(ValueError, "Observed clean baseline"):
            branding.baseline_gate(pins)

    def test_baseline_report_must_match_pin(self):
        pins = dict(browser.lock(), chromium_commit="0" * 40)
        with self.assertRaisesRegex(ValueError, "does not match"):
            branding.baseline_gate(pins)

    def test_names_cannot_inject_native_code_or_escape_profile(self):
        for key, value in (("display_name", 'bad";'),
                           ("mac_development_profile_directory_name", "../Chrome"),
                           ("mac_development_bundle_id", "com.google.Chrome"),
                           ("mac_development_keychain_account", "Chromium")):
            data = dict(self.product, **{key: value})
            with self.assertRaises(ValueError):
                branding.identity(data)

    def test_copy_retains_attribution_and_format_placeholders(self):
        text = '''<message name="IDS_ABOUT_VERSION_COPYRIGHT">The Chromium Authors</message>
<message name ="IDS_TITLE">Chromium: <ph name="PAGE">$1</ph></message>
<message name="IDS_CROS">ChromiumOS</message>'''
        changed = branding.rebrand_messages(text, self.product)
        self.assertIn("The Chromium Authors", changed)
        self.assertIn('Project L Browser: <ph name="PAGE">$1</ph>', changed)
        self.assertIn("ChromiumOS", changed)

    def test_config_changes_invalidate_native_identity_hash(self):
        self.assertNotEqual(branding.identity_hash(self.product),
                            branding.identity_hash(dict(self.product, mac_bundle_version="2")))
        self.assertEqual(branding.identity_hash(self.product),
                         branding.identity_hash(dict(self.product, branding_status="verified")))

    def test_existing_unowned_product_profile_is_preserved(self):
        with tempfile.TemporaryDirectory() as temporary:
            home = Path(temporary).resolve()
            folder = home / "Library/Application Support" / self.product["mac_development_profile_directory_name"]
            folder.mkdir(parents=True)
            keep = folder / "Preferences"
            keep.write_text("keep")
            with self.assertRaisesRegex(ValueError, "unowned"):
                product.prepare_profile(self.product, home)
            self.assertEqual(keep.read_text(), "keep")

    def test_product_profile_symlink_escape_is_refused(self):
        with tempfile.TemporaryDirectory() as temporary, tempfile.TemporaryDirectory() as external:
            home = Path(temporary).resolve()
            parent = home / "Library/Application Support"
            parent.mkdir(parents=True)
            (parent / self.product["mac_development_profile_directory_name"]).symlink_to(external)
            with self.assertRaisesRegex(ValueError, "escapes"):
                product.prepare_profile(self.product, home)

    def test_owned_product_profile_reuse_and_marker(self):
        with tempfile.TemporaryDirectory() as temporary:
            home = Path(temporary).resolve()
            folder = product.prepare_profile(self.product, home)
            self.assertEqual(folder, product.prepare_profile(self.product, home))
            self.assertEqual(folder.stat().st_mode & 0o077, 0)
            marker = folder / ".project-l-product-profile.json"
            marker.write_text(json.dumps({"purpose": "wrong"}))
            with self.assertRaisesRegex(ValueError, "marker"):
                product.prepare_profile(self.product, home)

    def test_native_adapter_fails_closed_on_changed_context(self):
        with self.assertRaisesRegex(ValueError, "context changed"):
            branding.require_replace("new upstream text", "old context", "replacement")

    def test_baseline_archive_must_match_the_verified_build_record(self):
        with tempfile.TemporaryDirectory() as temporary:
            work = Path(temporary).resolve()
            archive = work / "chromium/src" / browser.BASELINE_ARCHIVE
            archive.mkdir(parents=True)
            (archive / "project-l-build.json").write_text("{}")
            (archive / "project-l-baseline-preservation.json").write_text(json.dumps({
                "chromium_commit": browser.lock()["chromium_commit"], "build_record_sha256": "wrong"}))
            with patch.object(browser.subprocess, "Popen") as launch:
                with self.assertRaisesRegex(ValueError, "Preserved baseline"):
                    browser.launch(work, browser.lock())
                launch.assert_not_called()

    def test_unrecorded_downstream_commit_blocks_build(self):
        with patch.object(product.branding, "baseline_gate"), patch.object(product, "workspace_state"), \
                patch.object(product, "validate_tools"), patch.object(product, "run", side_effect=["", "wrong-commit"]):
            with self.assertRaisesRegex(ValueError, "history differs"):
                product.validate_downstream(Path('/tmp/work'), browser.lock(), self.product, {})


class PatchReplayTests(unittest.TestCase):
    def test_new_committer_matches_trees_but_changed_tree_and_extra_commit_fail(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            original, replay = root / "original", root / "replay"
            original.mkdir()
            def git(folder, *args):
                return subprocess.check_output(["git", *args], cwd=folder,
                                               stderr=subprocess.PIPE, text=True).strip()
            git(original, "init", "-q")
            git(original, "config", "user.name", "Patch test")
            git(original, "config", "user.email", "test@example.invalid")
            (original / "source.txt").write_text("baseline\n")
            git(original, "add", ".")
            git(original, "-c", "commit.gpgsign=false", "commit", "-qm", "Baseline fixture")
            pins = {"chromium_commit": git(original, "rev-parse", "HEAD")}
            series, patches = [], []
            for number in (1, 2):
                (original / "source.txt").write_text(f"native change {number}\n")
                git(original, "add", ".")
                git(original, "-c", "commit.gpgsign=false", "commit", "-qm", f"Patch {number}")
                series.append({"tree": git(original, "rev-parse", "HEAD^{tree}")})
                path = root / f"{number}.patch"
                path.write_text(git(original, "format-patch", "-1", "--stdout") + "\n")
                patches.append(str(path))
            git(root, "clone", "-q", "--no-checkout", str(original), str(replay))
            git(replay, "config", "user.name", "Different contributor")
            git(replay, "config", "user.email", "contributor@example.invalid")
            git(replay, "checkout", "-qb", "replay", pins["chromium_commit"])
            git(replay, "-c", "commit.gpgsign=false", "am", *patches)
            actual = product.validate_patch_history(replay, pins, series)
            self.assertEqual(len(actual), 2)
            self.assertNotEqual(actual[-1], git(original, "rev-parse", "HEAD"))
            with self.assertRaisesRegex(ValueError, "source tree"):
                product.validate_patch_history(replay, pins, [series[0], {"tree": "0" * 40}])
            git(replay, "-c", "commit.gpgsign=false", "commit", "--allow-empty", "-qm", "Unreviewed extra commit")
            with self.assertRaisesRegex(ValueError, "history differs"):
                product.validate_patch_history(replay, pins, series)


if __name__ == "__main__":
    unittest.main()
