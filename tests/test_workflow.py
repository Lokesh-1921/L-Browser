import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import browser
import check_checkout_clean
import device_probe
from preflight import GIB, evaluate
from check_project import ROOT, validate


class HostPolicyTests(unittest.TestCase):
    def test_mac_and_arm_linux_are_rejected(self):
        for system, machine in [("Darwin", "arm64"), ("Linux", "aarch64")]:
            self.assertTrue(evaluate(system, machine, 64 * GIB, 500 * GIB, "bootstrap")[0])

    def test_supported_builder(self):
        self.assertEqual(evaluate("Linux", "x86_64", 32 * GIB, 400 * GIB, "bootstrap"), ([], []))

    def test_small_disk_is_blocked_before_fetch(self):
        self.assertTrue(evaluate("Linux", "x86_64", 64 * GIB, 264 * GIB, "bootstrap")[0])

    def test_low_memory_and_inspect(self):
        self.assertTrue(evaluate("Linux", "x86_64", 4 * GIB, 400 * GIB, "build")[0])
        self.assertTrue(evaluate("Linux", "x86_64", 16 * GIB, 400 * GIB, "build")[1])
        self.assertEqual(evaluate("Darwin", "arm64", 16 * GIB, 264 * GIB, "inspect")[0], [])


class CheckoutSafetyTests(unittest.TestCase):
    def test_product_tree_is_never_checkout_destination(self):
        with self.assertRaises(ValueError):
            browser.guard(ROOT / "work", "bootstrap")

    def test_whitespace_path_is_rejected(self):
        with self.assertRaises(ValueError):
            browser.guard(Path("/tmp/project l work"), "bootstrap")

    def test_no_download_without_flag(self):
        with tempfile.TemporaryDirectory() as temp, patch.object(browser, "guard"), patch.object(browser, "run") as run:
            with self.assertRaises(ValueError):
                browser.bootstrap(Path(temp), browser.lock(), False)
            run.assert_not_called()

    def test_existing_files_are_preserved(self):
        with tempfile.TemporaryDirectory() as temp, patch.object(browser, "guard"), patch.object(browser, "run") as run:
            existing = Path(temp) / "my-work.txt"
            existing.write_text("preserve")
            with self.assertRaises(ValueError):
                browser.bootstrap(Path(temp), browser.lock(), True)
            self.assertEqual(existing.read_text(), "preserve")
            run.assert_not_called()

    def test_wrong_revision_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            work = Path(temp)
            (work / "chromium/src/.git").mkdir(parents=True)
            with patch.object(browser, "run", return_value="0" * 40):
                with self.assertRaisesRegex(ValueError, "exact pinned"):
                    browser.validate_checkout(work, browser.lock(), browser.environment(work))

    def test_dirty_source_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            work = Path(temp)
            (work / "chromium/src/.git").mkdir(parents=True)
            with patch.object(browser, "run", side_effect=[browser.lock()["chromium_commit"], "M chrome/VERSION"]):
                with self.assertRaisesRegex(ValueError, "clean source"):
                    browser.validate_checkout(work, browser.lock(), browser.environment(work))

    def test_credentials_are_not_passed_to_build(self):
        with patch.dict("os.environ", {"GOOGLE_API_KEY": "test-only", "GOOGLE_DEFAULT_CLIENT_SECRET": "test-only"}):
            env = browser.environment(Path("/tmp/builder"))
            self.assertNotIn("GOOGLE_API_KEY", env)
            self.assertNotIn("GOOGLE_DEFAULT_CLIENT_SECRET", env)
            self.assertEqual(env["DEPOT_TOOLS_UPDATE"], "0")


class ProductTests(unittest.TestCase):
    def test_streamed_artifact_hash(self):
        with tempfile.TemporaryDirectory() as temp:
            artifact = Path(temp) / "test.bin"
            artifact.write_bytes(b"abc")
            self.assertEqual(browser.sha256_file(artifact), "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad")

    def test_current_configuration(self):
        self.assertEqual(validate(ROOT), [])

    def test_unfinished_ui_cannot_ship(self):
        import shutil
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            for directory in ("config", "patches", "releases"):
                shutil.copytree(ROOT / directory, root / directory)
            path = root / "config/features.json"
            data = json.loads(path.read_text())
            data["features"][0]["release_visible"] = True
            path.write_text(json.dumps(data))
            self.assertIn("Unfinished feature visible in release", validate(root))


class DependencyAndDeviceTests(unittest.TestCase):
    def test_clean_dependency(self):
        with patch.object(check_checkout_clean.subprocess, "check_output", return_value=""):
            self.assertEqual(check_checkout_clean.main(), 0)

    def test_modified_dependency(self):
        with patch.object(check_checkout_clean.subprocess, "check_output", return_value=" M source.cc"), patch("sys.stderr"):
            self.assertEqual(check_checkout_clean.main(), 1)

    def test_no_device_and_unauthorized_and_multiple_are_blocked(self):
        for response in ["List of devices attached\n", "List of devices attached\ntest unauthorized\n",
                         "List of devices attached\na device\nb device\n", "List of devices attached\nmalformed\n"]:
            with patch.object(device_probe.shutil, "which", return_value="/test/adb"), patch.object(device_probe, "adb", return_value=response), patch("builtins.print"):
                self.assertEqual(device_probe.main(), 1)

    def test_compatible_device_is_only_a_probe(self):
        responses = ["List of devices attached\ntest device\n", "Test Phone", "16", "36", "arm64-v8a", "4096"]
        with patch.object(device_probe.shutil, "which", return_value="/test/adb"), patch.object(device_probe, "adb", side_effect=responses), patch("builtins.print") as output:
            self.assertEqual(device_probe.main(), 0)
            self.assertIn('"browser_installed_or_launched": false', output.call_args.args[0])


if __name__ == "__main__":
    unittest.main()
