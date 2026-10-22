#!/usr/bin/env python3
"""Apply a reviewed native identity series, build it, and launch its own profile."""
import argparse
import json
import platform
import plistlib
import subprocess
import sys
from pathlib import Path
from urllib.parse import urlsplit

import branding
from branding_assets import apply_icons
from browser import (REPO, OUTPUT as BASELINE_OUTPUT, BASELINE_ARCHIVE, environment, guard, lock, now,
                     run, sha256_file, validate_checkout, validate_tools, workspace_state,
                     write_json)

OUTPUT = BASELINE_OUTPUT
BRANCH = "l-browser/macos-identity"


def product_config():
    product = json.loads((REPO / "config/product.json").read_text())
    branding.identity(product)
    return product


def export_commit(src, filename, product):
    commit = run(["git", "rev-parse", "HEAD"], src, capture=True).strip()
    path = REPO / "patches" / filename
    path.write_text(run(["git", "format-patch", "-1", "--stdout", "--binary", commit], src, capture=True))
    tree = run(["git", "rev-parse", "HEAD^{tree}"], src, capture=True).strip()
    return {"file": filename, "commit": commit, "tree": tree, "sha256": sha256_file(path),
            "identity_inputs_sha256": branding.identity_hash(product)}


def commit_files(src, files, message):
    run(["git", "diff", "--check"], src)
    run(["git", "add", "--", *files], src)
    run(["git", "commit", "-m", message], src)


def prepare(work, pins, product):
    guard(work, "build")
    branding.baseline_gate(pins)
    workspace_state(work, pins)
    env = environment(work)
    src = validate_checkout(work, pins, env)
    if json.loads((REPO / "patches/series.json").read_text()):
        raise ValueError("A series already exists. Preserve it; do not apply identity twice.")
    run(["git", "switch", "-c", BRANCH], src)
    branding.apply_identity(src, product)
    run(["gn", "format", "chrome/BUILD.gn", "components/os_crypt/common/BUILD.gn", "project_l/BUILD.gn"], src, env)
    files = list(branding.native_files(product)) + ["chrome/BUILD.gn",
        "components/os_crypt/common/BUILD.gn", "components/os_crypt/common/keychain_password_mac.mm",
        "chrome/app/chromium_strings.grd", "chrome/app/settings_chromium_strings.grdp",
        "components/components_chromium_strings.grd"]
    commit_files(src, files, "Add native Project L development identity and isolated Keychain namespace")
    series = [export_commit(src, "0001-native-macos-identity.patch", product)]
    write_json(REPO / "patches/series.json", series)
    icons = apply_icons(src, work)
    commit_files(src, icons, "Replace product icons with original Project L artwork")
    series.append(export_commit(src, "0002-original-project-l-icons.patch", product))
    write_json(REPO / "patches/series.json", series)
    print("Native identity and artwork committed/exported. No compilation or runtime pass implied.")


def reviewed_series(product):
    series = json.loads((REPO / "patches/series.json").read_text())
    if not series:
        raise ValueError("Prepare and review native product commits first")
    for entry in series:
        path = REPO / "patches" / entry["file"]
        if path.parent != REPO / "patches" or sha256_file(path) != entry["sha256"]:
            raise ValueError("Patch file path/hash differs from the reviewed series")
        if entry["identity_inputs_sha256"] != branding.identity_hash(product):
            raise ValueError("Branding config changed; regenerate/review native patches before building")
    return series


def validate_patch_history(src, pins, series):
    """Allow git-am committer metadata changes, but require every exact source tree."""
    commits = run(["git", "rev-list", "--reverse", pins["chromium_commit"] + "..HEAD"], src, capture=True).splitlines()
    if len(commits) != len(series):
        raise ValueError("Product history differs from the recorded ordered patch series")
    parent = pins["chromium_commit"]
    for commit, entry in zip(commits, series):
        tree, parents = run(["git", "show", "-s", "--format=%T%n%P", commit], src, capture=True).strip().splitlines()
        if tree != entry["tree"] or parents != parent:
            raise ValueError("Product source tree or linear patch order differs from the reviewed series")
        parent = commit
    run(["git", "merge-base", "--is-ancestor", pins["chromium_commit"], "HEAD"], src)
    return commits


def validate_downstream(work, pins, product, env):
    branding.baseline_gate(pins)
    workspace_state(work, pins)
    validate_tools(work, pins, env)
    src = work / "chromium/src"
    if run(["git", "status", "--porcelain"], src, capture=True).strip():
        raise ValueError("Product source has uncommitted changes; preserve and review before building")
    series = reviewed_series(product)
    validate_patch_history(src, pins, series)
    return src, series


def apply_patches(work, pins, product):
    """Replay the exported series after a contributor's own clean baseline smoke test."""
    guard(work, "build")
    branding.baseline_gate(pins)
    workspace_state(work, pins)
    env = environment(work)
    src = validate_checkout(work, pins, env)
    series = reviewed_series(product)
    baseline = src / BASELINE_OUTPUT
    record = json.loads((baseline / "project-l-build.json").read_text())
    if (any(record[key] != pins[key] for key in ("chromium_commit", "depot_tools_commit", "chromium_version")) or
            record["executable_sha256"] != sha256_file(baseline / "Chromium.app/Contents/MacOS/Chromium")):
        raise ValueError("Local clean baseline build is missing or differs; preserve it and investigate")
    run(["git", "switch", "-c", BRANCH], src)
    run(["git", "am", *[str(REPO / "patches" / item["file"]) for item in series]], src)
    validate_patch_history(src, pins, series)
    print("Reviewed patches applied. Build with --reuse-baseline, then verify the actual native window.")


def clone_baseline(work, src):
    baseline, archive = src / BASELINE_OUTPUT, src / BASELINE_ARCHIVE
    record = json.loads((baseline / "project-l-build.json").read_text())
    if record["executable_sha256"] != sha256_file(Path(record["app_path"]) / "Contents/MacOS/Chromium"):
        raise ValueError("Baseline output changed; preserve it and investigate before reusing objects")
    if archive.exists():
        raise ValueError("Baseline archive already exists; omit --reuse-baseline on subsequent builds")
    # macOS cp -c clones on APFS (copy-on-write), never hard-links mutable objects.
    # GN/Siso regenerate and decide which copied objects remain valid.
    run(["/bin/cp", "-cRp", str(baseline), str(archive)], src)
    write_json(archive / "project-l-baseline-preservation.json", {
        "created_utc": now(), "chromium_commit": record["chromium_commit"],
        "build_record_sha256": sha256_file(archive / "project-l-build.json"),
        "original_output": str(baseline), "preserved_output": str(archive),
        "method": "Whole-tree APFS copy-on-write; original build record retained unchanged"})
    if sha256_file(archive / "Chromium.app/Contents/MacOS/Chromium") != record["executable_sha256"]:
        raise ValueError("Preserved baseline executable differs; product build stopped")
    # Product reuses the original cwd so Siso can validate unchanged cached actions.
    # The independently preserved baseline is launched from BASELINE_ARCHIVE.
    return baseline


def build(work, pins, product, jobs, reuse):
    from check_project import validate
    errors = validate(REPO)
    if errors:
        raise ValueError("Product configuration validation failed: " + "; ".join(errors))
    report = guard(work, "build")
    env = environment(work)
    src, series = validate_downstream(work, pins, product, env)
    if not reuse and not (src / BASELINE_ARCHIVE / "project-l-baseline-preservation.json").is_file():
        raise ValueError("Preserve the verified baseline first with --reuse-baseline")
    run(["gclient", "recurse", "--scm=git", "--no-progress", "python3", str(REPO / "scripts/check_checkout_clean.py")], src, env)
    output = clone_baseline(work, src) if reuse else src / OUTPUT
    output.mkdir(parents=True, exist_ok=True)
    args = (REPO / "config/gn/macos-product-dev.gn").read_text()
    (output / "args.gn").write_text(args)
    started = now()
    run(["gn", "gen", OUTPUT, "--fail-on-unused-args"], src, env)
    run(["autoninja", "-C", OUTPUT, f"-j{jobs}", "chrome"], src, env)
    validate_downstream(work, pins, product, env)
    app = output / product["mac_app_name"]
    info = plistlib.loads((app / "Contents/Info.plist").read_bytes())
    executable = app / "Contents/MacOS" / product["display_name"]
    arch = run(["xcrun", "lipo", "-archs", str(executable)], src, capture=True).strip()
    expected = {"CFBundleIdentifier": product["mac_development_bundle_id"],
                "CFBundleShortVersionString": product["mac_short_version"],
                "CFBundleVersion": product["mac_bundle_version"],
                "ProjectLChromiumVersion": pins["chromium_version"],
                "CrProductDirName": product["mac_development_profile_directory_name"]}
    if arch != "arm64" or any(info.get(key) != value for key, value in expected.items()):
        raise ValueError("Built native product architecture/plist does not match the central identity")
    write_json(output / "project-l-product-build.json", {"schema_version": 1,
        "kind": "native_project_l_macos_development_build", "started_utc": started, "finished_utc": now(),
        "chromium_commit": pins["chromium_commit"], "chromium_version": pins["chromium_version"],
        "depot_tools_commit": pins["depot_tools_commit"],
        "downstream_commits": run(["git", "rev-list", "--reverse", pins["chromium_commit"] + "..HEAD"], src, capture=True).splitlines(),
        "original_series_commits": [x["commit"] for x in series],
        "identity_inputs_sha256": branding.identity_hash(product), "gn_args": args, "jobs": jobs,
        "target": "mac-arm64", "component_build": True, "public_release": False,
        "branding_applied": True, "product_version": product["product_version"], "app_path": str(app),
        "executable_sha256": sha256_file(executable), "plist_identity": expected, "xcode": report["xcode"],
        "launch_verified": False, "keychain_runtime_verified": False})
    print("Project L Browser built; native runtime and Keychain verification still required.")


def prepare_profile(product, home=Path.home()):
    parent = (home / "Library/Application Support").resolve()
    profile = (parent / product["mac_development_profile_directory_name"]).resolve()
    if profile.parent != parent:
        raise ValueError("Profile path escapes Application Support")
    marker = profile / ".project-l-product-profile.json"
    expected = {"purpose": "native-project-l-development", "bundle_id": product["mac_development_bundle_id"]}
    if profile.exists() and any(profile.iterdir()) and not marker.is_file():
        raise ValueError("Refusing existing unowned product profile; preserve it for inspection")
    if marker.exists() and json.loads(marker.read_text()) != expected:
        raise ValueError("Product profile marker differs; preserve it")
    profile.mkdir(parents=True, exist_ok=True, mode=0o700)
    profile.chmod(0o700)
    if not marker.exists():
        write_json(marker, expected)
    return profile


def development_launch_command(executable, url=None):
    # Default launches preserve normal startup/session behavior. A smoke-test
    # page is an explicit option rather than an extra tab on every restart.
    command = [str(executable), "--no-default-browser-check"]
    if url is not None:
        parsed = urlsplit(url)
        if (len(url) > 4096 or any(ord(c) < 32 for c in url) or
                parsed.scheme not in ("http", "https") or not parsed.hostname or
                parsed.username is not None or parsed.password is not None):
            raise ValueError("Launch URL must be an HTTP(S) address without credentials")
        command.append(url)
    return command


def launch(work, pins, product, url=None):
    if (platform.system(), platform.machine()) != ("Darwin", "arm64"):
        raise ValueError("Product launch requires native Apple Silicon macOS")
    output = work / "chromium/src" / OUTPUT
    record = json.loads((output / "project-l-product-build.json").read_text())
    app = output / product["mac_app_name"]
    executable = app / "Contents/MacOS" / product["display_name"]
    if (record["identity_inputs_sha256"] != branding.identity_hash(product) or
            record["chromium_commit"] != pins["chromium_commit"] or
            record["app_path"] != str(app) or
            record["executable_sha256"] != sha256_file(executable)):
        raise ValueError("Product build provenance differs; investigate/rebuild instead of launching stale output")
    profile = prepare_profile(product)
    logs = work / "logs"
    logs.mkdir(exist_ok=True, mode=0o700)
    # No user-data-dir override: exercise the actual native CrProductDirName hook.
    command = development_launch_command(executable, url)
    with (logs / "product-launch.log").open("ab") as stream:
        process = subprocess.Popen(command, stdout=stream, stderr=subprocess.STDOUT, start_new_session=True)
    write_json(output / "project-l-product-launch-request.json", {"requested_utc": now(), "pid": process.pid,
        "expected_native_profile": str(profile), "command": command, "window_verified": False})
    print(f"Launch requested for PID {process.pid}. Verify the real window, version/profile and native Keychain; process creation is not acceptance.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("prepare", "apply-patches", "build", "launch"))
    parser.add_argument("--work", type=Path, default=Path.home() / "project-l-work")
    parser.add_argument("--jobs", type=int, default=2)
    parser.add_argument("--reuse-baseline", action="store_true")
    parser.add_argument("--url", help="Optional HTTP(S) page for a development smoke check")
    args = parser.parse_args()
    try:
        if not 1 <= args.jobs <= 16:
            raise ValueError("Use 1–16 jobs; 2 is the initial budget for this Mac")
        work, pins, product = args.work.expanduser().resolve(), lock(), product_config()
        if args.action == "prepare":
            prepare(work, pins, product)
        elif args.action == "apply-patches":
            apply_patches(work, pins, product)
        elif args.action == "build":
            build(work, pins, product, args.jobs, args.reuse_baseline)
        else:
            launch(work, pins, product, args.url)
        return 0
    except (ValueError, OSError, KeyError, subprocess.SubprocessError, plistlib.InvalidFileException) as error:
        print(f"STOP: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
