import hashlib
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import browser
import check_checkout_clean
import preflight
import package_dmg
import check_upstream
from check_project import ROOT, validate, gn_values


class HostTests(unittest.TestCase):
    def evaluate(self, system="Darwin", machine="arm64", ram=16, free=250, fs="apfs", xcode=True, sdk="26.5", mode="bootstrap", metal=True, first_launch_exit=None):
        return preflight.evaluate(system, machine, ram * preflight.GIB, free * preflight.GIB,
                                  mode, fs, xcode, sdk, "26.5", metal_ready=metal, first_launch_exit=first_launch_exit)

    def test_native_16_gib_mac_is_supported(self):
        errors, warnings = self.evaluate()
        self.assertEqual(errors, [])
        self.assertTrue(any("--jobs 2" in w for w in warnings))

    def test_remote_linux_is_rejected(self):
        self.assertTrue(self.evaluate(system="Linux", machine="x86_64")[0])

    def test_intel_or_translated_process_is_rejected(self):
        self.assertTrue(self.evaluate(machine="x86_64")[0])

    def test_command_line_tools_only_is_blocked(self):
        self.assertTrue(any("Full Xcode" in e for e in self.evaluate(xcode=False)[0]))

    def test_incomplete_selected_xcode_setup_remains_blocked_with_precise_action(self):
        errors, _ = self.evaluate(xcode=False, first_launch_exit=69)
        self.assertEqual(len(errors), 1)
        self.assertIn("first-launch setup is incomplete (check exit 69)", errors[0])
        self.assertIn("system-component installation", errors[0])
        self.assertIn("review any license", errors[0])
        self.assertNotIn("-runFirstLaunch", errors[0])
        self.assertEqual(self.evaluate(first_launch_exit=0)[0], [])

    def test_missing_metal_component_is_blocked_with_actionable_command(self):
        self.assertTrue(any("xcodebuild -downloadComponent MetalToolchain" in e
                            for e in self.evaluate(metal=False)[0]))
        self.assertFalse(any("Metal compiler" in e for e in self.evaluate(xcode=False, metal=False)[0]))

    def test_insufficient_disk_is_blocked(self):
        self.assertTrue(self.evaluate(free=199)[0])
        self.assertEqual(self.evaluate(free=60, mode="build")[0], [])

    def test_non_apfs_and_unknown_fs_are_blocked(self):
        for fs in ["exfat", None]:
            self.assertTrue(self.evaluate(fs=fs)[0])

    def test_sdk_policy(self):
        self.assertTrue(self.evaluate(sdk="15.0")[0])
        self.assertEqual(self.evaluate(sdk="27.0")[0], [])
        self.assertTrue(any("actual build" in w for w in self.evaluate(sdk="27.0")[1]))
        self.assertTrue(self.evaluate(sdk=None)[0])
        self.assertEqual(self.evaluate(sdk="26.5.0")[0], [])

    def test_inspect_mode_does_not_claim_readiness(self):
        self.assertEqual(self.evaluate(system="Linux", machine="aarch64", xcode=False, fs=None, mode="inspect")[0], [])


class GitLfsTests(unittest.TestCase):
    def check(self, configured=True, executable=None, version_exit=0):
        def command(args):
            if args[0] == "git":
                return {"exit": 0 if configured else 1,
                        "stdout": "git-lfs filter-process" if configured else "", "stderr": ""}
            return {"exit": version_exit, "stdout": "git-lfs/test" if not version_exit else "", "stderr": ""}
        with patch.object(preflight, "command", side_effect=command), patch.object(preflight.shutil, "which", return_value=executable):
            return preflight.git_lfs_check()

    def test_stale_filter_blocks_before_checkout(self):
        details, errors = self.check()
        self.assertTrue(details["checkout_filter_configured"])
        self.assertTrue(any("partial checkout" in error for error in errors))

    def test_unconfigured_lfs_is_not_required(self):
        self.assertEqual(self.check(configured=False)[1], [])

    def test_installed_filter_is_usable(self):
        details, errors = self.check(executable="/tools/git-lfs")
        self.assertEqual(errors, [])
        self.assertEqual(details["version"]["exit"], 0)

    def test_broken_lfs_binary_is_refused(self):
        self.assertTrue(self.check(executable="/tools/git-lfs", version_exit=1)[1])


class CheckoutTests(unittest.TestCase):
    def test_pinned_tool_runtime_initialization(self):
        work = Path("/tmp/project-l-work")
        pins, env = browser.lock(), browser.environment(work)
        with patch.object(browser, "validate_tools") as validate_tools, patch.object(browser, "run") as run:
            browser.bootstrap_tools(work, pins, env)
            self.assertEqual(run.call_args_list[0].args,
                             ([str(work / "depot_tools/ensure_bootstrap")], work / "depot_tools", env))
            self.assertEqual(run.call_args_list[1].args,
                             ([str(work / "depot_tools/python-bin/python3"), "--version"], work / "depot_tools", env))
            self.assertEqual(validate_tools.call_count, 2)

    def test_failed_tool_runtime_initialization_stops(self):
        import subprocess
        with patch.object(browser, "validate_tools") as validate_tools, patch.object(browser, "run", side_effect=subprocess.CalledProcessError(1, "ensure_bootstrap")):
            with self.assertRaises(subprocess.CalledProcessError):
                browser.bootstrap_tools(Path("/tmp/work"), browser.lock(), {})
            self.assertEqual(validate_tools.call_count, 1)

    def test_product_repo_and_whitespace_paths_refused(self):
        for work in [ROOT / "work", Path("/tmp/project l")]:
            with self.assertRaises(ValueError):
                browser.guard(work, "bootstrap")

    def test_download_requires_explicit_flag(self):
        with tempfile.TemporaryDirectory() as temp, patch.object(browser, "guard"), patch.object(browser, "run") as run:
            with self.assertRaises(ValueError):
                browser.bootstrap(Path(temp), browser.lock(), False)
            run.assert_not_called()

    def test_preflight_failure_prevents_all_downloads(self):
        with tempfile.TemporaryDirectory() as temp, patch.object(browser, "inspect", return_value={"errors": ["Xcode missing"]}), patch.object(browser, "run") as run, patch("builtins.print"):
            with self.assertRaises(ValueError):
                browser.bootstrap(Path(temp), browser.lock(), True)
            run.assert_not_called()
            self.assertEqual(list(Path(temp).iterdir()), [])

    def test_existing_files_are_preserved(self):
        with tempfile.TemporaryDirectory() as temp, patch.object(browser, "guard"), patch.object(browser, "run") as run:
            existing = Path(temp) / "keep.txt"
            existing.write_text("keep")
            with self.assertRaises(ValueError):
                browser.bootstrap(Path(temp), browser.lock(), True)
            self.assertEqual(existing.read_text(), "keep")
            run.assert_not_called()

    def test_gclient_config_is_mac_without_android_deps(self):
        self.assertIn("src.git", browser.gclient_spec())
        self.assertNotIn("android", browser.gclient_spec())

    def test_stale_workspace_pin_is_refused(self):
        with tempfile.TemporaryDirectory() as temp:
            work = Path(temp)
            browser.write_json(work / ".project-l-workspace.json", {"target": "mac-arm64", "chromium_commit": "0" * 40})
            with self.assertRaises(ValueError):
                browser.workspace_state(work, browser.lock())

    def test_wrong_source_revision_is_refused(self):
        with tempfile.TemporaryDirectory() as temp:
            work = Path(temp)
            (work / "chromium/src/.git").mkdir(parents=True)
            with patch.object(browser, "run", return_value="0" * 40):
                with self.assertRaisesRegex(ValueError, "exact pinned"):
                    browser.validate_checkout(work, browser.lock(), browser.environment(work))

    def test_dirty_source_is_refused(self):
        with tempfile.TemporaryDirectory() as temp:
            work = Path(temp)
            (work / "chromium/src/.git").mkdir(parents=True)
            with patch.object(browser, "run", side_effect=[browser.lock()["chromium_commit"], "M chrome/VERSION"]):
                with self.assertRaisesRegex(ValueError, "clean source"):
                    browser.validate_checkout(work, browser.lock(), browser.environment(work))

    def test_credentials_not_embedded(self):
        with patch.dict("os.environ", {"GOOGLE_API_KEY": "test-only", "GOOGLE_DEFAULT_CLIENT_SECRET": "test-only"}):
            env = browser.environment(Path("/tmp/work"))
            self.assertNotIn("GOOGLE_API_KEY", env)
            self.assertNotIn("GOOGLE_DEFAULT_CLIENT_SECRET", env)
            self.assertEqual(env["DEPOT_TOOLS_UPDATE"], "0")


class ProfileTests(unittest.TestCase):
    def test_separate_profile_marker_and_reuse(self):
        with tempfile.TemporaryDirectory() as temp:
            work = Path(temp).resolve()
            profile = browser.prepare_profile(work)
            self.assertEqual(profile, work / "profiles/macos-baseline")
            self.assertEqual(browser.prepare_profile(work), profile)
            self.assertEqual(profile.stat().st_mode & 0o077, 0)

    def test_unowned_existing_profile_is_preserved(self):
        with tempfile.TemporaryDirectory() as temp:
            work = Path(temp).resolve()
            profile = work / "profiles/macos-baseline"
            profile.mkdir(parents=True)
            data = profile / "Preferences"
            data.write_text("keep")
            with self.assertRaises(ValueError):
                browser.prepare_profile(work)
            self.assertEqual(data.read_text(), "keep")

    def test_profile_symlink_escape_is_refused(self):
        with tempfile.TemporaryDirectory() as temp, tempfile.TemporaryDirectory() as external:
            work = Path(temp).resolve()
            (work / "profiles").symlink_to(external, target_is_directory=True)
            with self.assertRaises(ValueError):
                browser.prepare_profile(work)

    def test_remote_launch_is_refused(self):
        with patch.object(browser.platform, "system", return_value="Linux"):
            with self.assertRaisesRegex(ValueError, "native Apple Silicon"):
                browser.launch(Path("/tmp/work"), browser.lock())


class ConfigAndDependencyTests(unittest.TestCase):
    def test_current_configuration(self):
        self.assertEqual(validate(ROOT), [])

    def test_streamed_hash(self):
        with tempfile.TemporaryDirectory() as temp:
            p = Path(temp) / "artifact"
            p.write_bytes(b"abc")
            self.assertEqual(browser.sha256_file(p), hashlib.sha256(b"abc").hexdigest())

    def test_dirty_dependency_refused(self):
        with patch.object(check_checkout_clean.subprocess, "check_output", return_value=" M source.cc"), patch("sys.stderr"):
            self.assertEqual(check_checkout_clean.main(), 1)

    def test_clean_dependency(self):
        with patch.object(check_checkout_clean.subprocess, "check_output", return_value=""):
            self.assertEqual(check_checkout_clean.main(), 0)

    def test_duplicate_gn_args_rejected(self):
        with self.assertRaises(ValueError):
            gn_values('target_cpu = "arm64"\ntarget_cpu = "x64"')

    def test_unfinished_ui_and_insecure_gn_args_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            for folder in ("config", "patches", "releases"):
                shutil.copytree(ROOT / folder, root / folder)
            report = browser.lock()["baseline_verification_report"]
            (root / report).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / report, root / report)
            p = root / "config/features.json"
            data = json.loads(p.read_text())
            data["features"][0]["release_visible"] = True
            p.write_text(json.dumps(data))
            p = root / "config/gn/macos-baseline.gn"
            p.write_text(p.read_text() + "enable_print_preview = false\n")
            errors = validate(root)
            self.assertIn("Unfinished feature visible in release", errors)
            self.assertTrue(any("Baseline GN args" in e for e in errors))


class PackagingTests(unittest.TestCase):
    def test_component_app_cannot_be_packaged(self):
        with self.assertRaisesRegex(ValueError, "Component builds"):
            package_dmg.validate_input(Path("/does-not-exist.app"), {"component_build": True}, {})

    def test_unbranded_baseline_cannot_be_product_package(self):
        with self.assertRaisesRegex(ValueError, "Independent bundle"):
            package_dmg.validate_input(Path("/does-not-exist.app"), {"component_build": False, "branding_applied": False}, {})


class UpstreamMetadataTests(unittest.TestCase):
    def test_tag_fallback_stays_on_exact_official_ref(self):
        from urllib.error import URLError
        with patch.object(check_upstream, "read_json", side_effect=[URLError("503"), {"commit": "test"}]) as read:
            self.assertEqual(check_upstream.read_tag("155.0.8059.85"), {"commit": "test"})
            for call in read.call_args_list:
                self.assertTrue(call.args[0].startswith("https://chromium.googlesource.com/chromium/src/+/"))
                self.assertIn("155.0.8059.85?format=JSON", call.args[0])

    def test_metadata_failure_does_not_invent_commit(self):
        from urllib.error import URLError
        with patch.object(check_upstream, "read_json", side_effect=URLError("unavailable")):
            with self.assertRaises(URLError):
                check_upstream.read_tag("155.0.8059.85")


if __name__ == "__main__":
    unittest.main()
