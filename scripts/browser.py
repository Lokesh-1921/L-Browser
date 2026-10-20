#!/usr/bin/env python3
"""Pinned native macOS arm64 baseline: checkout, build, isolated local launch."""
import argparse
import hashlib
import json
import os
import platform
import plistlib
import shlex
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

from preflight import inspect

REPO = Path(__file__).resolve().parents[1]
UPSTREAM = "https://chromium.googlesource.com/chromium/src.git"
DEPOT = "https://chromium.googlesource.com/chromium/tools/depot_tools.git"
OUTPUT = "out/ProjectLArm64Dev"
BASELINE_ARCHIVE = "out/ProjectLUpstreamBaseline"


def now():
    return datetime.now(timezone.utc).isoformat()


def sha256_file(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def run(args, cwd, env=None, capture=False):
    print(f"[{cwd}] {shlex.join(map(str, args))}", flush=True)
    return subprocess.run(args, cwd=cwd, env=env, check=True, text=True,
                          stdout=subprocess.PIPE if capture else None).stdout


def write_json(path, data):
    path.write_text(json.dumps(data, indent=2) + "\n")


def lock():
    data = json.loads((REPO / "config/upstream.lock.json").read_text())
    for key in ("chromium_commit", "depot_tools_commit"):
        value = data[key]
        if len(value) != 40 or any(c not in "0123456789abcdef" for c in value):
            raise ValueError(f"Invalid immutable pin: {key}")
    if (data["target_os"], data["target_cpu"]) != ("mac", "arm64"):
        raise ValueError("Only native macOS arm64 is in current scope.")
    return data


def environment(work):
    env = os.environ.copy()
    env["PATH"] = env["PATH"] + os.pathsep + str(work / "depot_tools")
    env["DEPOT_TOOLS_UPDATE"] = "0"
    for key in ("GOOGLE_API_KEY", "GOOGLE_DEFAULT_CLIENT_ID", "GOOGLE_DEFAULT_CLIENT_SECRET"):
        env.pop(key, None)
    return env


def guard(work, mode):
    if work == REPO or REPO in work.parents:
        raise ValueError("Keep the Chromium workspace outside this product repository.")
    if any(c.isspace() for c in str(work)):
        raise ValueError("Chromium checkout paths must not contain whitespace.")
    report = inspect(work, mode)
    print(json.dumps(report, indent=2))
    if report["errors"]:
        raise ValueError("Preflight failed; no checkout/build started.")
    return report


def gclient_spec():
    # Matches the public Chromium fetch_config solution, no Android target_os.
    solutions = [{"name": "src", "url": UPSTREAM, "custom_deps": {}, "custom_vars": {}}]
    return "solutions = " + repr(solutions) + "\n"


def workspace_state(work, pins):
    marker = work / ".project-l-workspace.json"
    state = json.loads(marker.read_text())
    for key in ("chromium_commit", "depot_tools_commit"):
        if state[key] != pins[key]:
            raise ValueError("Workspace pin differs from current lock. Preserve it and follow the update procedure.")
    if state.get("target") != "mac-arm64":
        raise ValueError("Workspace was not created for the current Mac target.")
    return state


def validate_tools(work, pins, env):
    depot = work / "depot_tools"
    if run(["git", "rev-parse", "HEAD"], depot, capture=True).strip() != pins["depot_tools_commit"]:
        raise ValueError("depot_tools differs from the immutable lock.")
    if run(["git", "status", "--porcelain"], depot, capture=True).strip():
        raise ValueError("Pinned depot_tools has local changes; preserve and review them.")
    for tool in ("gclient", "gn", "autoninja"):
        found = shutil.which(tool, path=env["PATH"])
        if not found or Path(found).absolute().parent != depot:
            raise ValueError(f"PATH resolves {tool} outside pinned depot_tools; remove the conflicting PATH entry.")


def validate_checkout(work, pins, env):
    src = work / "chromium/src"
    if not (src / ".git").exists():
        raise ValueError("Missing source checkout; bootstrap/resume it on this Mac first.")
    if run(["git", "rev-parse", "HEAD"], src, capture=True).strip() != pins["chromium_commit"]:
        raise ValueError("Baseline requires the exact pinned source commit, without product patches.")
    if run(["git", "status", "--porcelain"], src, capture=True).strip():
        raise ValueError("Baseline requires a clean source tree. Preserve local changes; never reset blindly.")
    validate_tools(work, pins, env)
    return src


def bootstrap_tools(work, pins, env):
    # Auto-update is intentionally disabled; initialize the pinned revision's
    # Python/CIPD runtimes explicitly before using gn/autoninja wrappers.
    validate_tools(work, pins, env)
    run([str(work / "depot_tools/ensure_bootstrap")], work / "depot_tools", env)
    run([str(work / "depot_tools/python-bin/python3"), "--version"], work / "depot_tools", env)
    validate_tools(work, pins, env)


def sync_source(work, pins, env):
    checkout = work / "chromium"
    state = workspace_state(work, pins)
    bootstrap_tools(work, pins, env)
    config = checkout / ".gclient"
    if not config.is_file():
        run([str(work / "depot_tools/gclient"), "config", "--spec", gclient_spec()], checkout, env)
        state["gclient_sha256"] = sha256_file(config)
        write_json(work / ".project-l-workspace.json", state)
    elif state.get("gclient_sha256") != sha256_file(config):
        raise ValueError("Workspace .gclient configuration changed or was not recorded. Preserve it and review before sync.")
    # Run a clean check before a repeat sync. A partial fresh clone may not yet exist.
    if (checkout / "src/.git").exists():
        if run(["git", "status", "--porcelain"], checkout / "src", capture=True).strip():
            raise ValueError("Partial checkout contains local work. Preserve it before resuming.")
        if (checkout / ".gclient_entries").exists():
            run(["gclient", "recurse", "--scm=git", "--no-progress", "python3",
                 str(REPO / "scripts/check_checkout_clean.py")], checkout, env)
    run(["gclient", "sync", "--nohooks", "--no-history", "--revision", f"src@{pins['chromium_commit']}"], checkout, env)
    validate_checkout(work, pins, env)
    state.update({"stage": "source_synced_no_hooks", "updated_utc": now()})
    write_json(work / ".project-l-workspace.json", state)
    print("Pinned Mac source synced. No browser compiled; run build-baseline next.")


def bootstrap(work, pins, approved):
    guard(work, "bootstrap")
    if not approved:
        raise ValueError("Read the storage/download assessment in docs/BUILD.md, then explicitly use --allow-downloads.")
    if work.exists() and any(work.iterdir()):
        raise ValueError("Bootstrap needs an empty workspace. Existing work is preserved; inspect it and use resume-sync where appropriate.")
    work.mkdir(parents=True, exist_ok=True)
    write_json(work / ".project-l-workspace.json", {
        "schema_version": 1, "target": "mac-arm64", "stage": "tools_pending",
        "chromium_commit": pins["chromium_commit"], "depot_tools_commit": pins["depot_tools_commit"],
        "created_utc": now()})
    env = environment(work)
    run(["git", "clone", "--depth=1", "--no-checkout", DEPOT, "depot_tools"], work)
    run(["git", "fetch", "--depth=1", "origin", pins["depot_tools_commit"]], work / "depot_tools")
    run(["git", "checkout", "--detach", pins["depot_tools_commit"]], work / "depot_tools")
    (work / "chromium").mkdir()
    sync_source(work, pins, env)


def build(work, pins, jobs):
    report = guard(work, "build")
    env = environment(work)
    workspace_state(work, pins)
    src = validate_checkout(work, pins, env)
    bootstrap_tools(work, pins, env)
    clean = ["gclient", "recurse", "--scm=git", "--no-progress", "python3", str(REPO / "scripts/check_checkout_clean.py")]
    run(clean, src, env)
    run(["gclient", "runhooks"], src, env)
    validate_checkout(work, pins, env)
    run(clean, src, env)
    output = src / OUTPUT
    args = (REPO / "config/gn/macos-baseline.gn").read_text()
    if (output / "args.gn").exists() and (output / "args.gn").read_text() != args:
        raise ValueError("Output GN args differ; preserve it and choose a separately reviewed output directory.")
    output.mkdir(parents=True, exist_ok=True)
    (output / "args.gn").write_text(args)
    revisions = output / "project-l-dependency-revisions.json"
    run(["gclient", "revinfo", "--actual", "--output-json", str(revisions)], src, env)
    started = now()
    run(["gn", "gen", OUTPUT, "--fail-on-unused-args"], src, env)
    run(["autoninja", "-C", OUTPUT, f"-j{jobs}", "chrome"], src, env)
    app = output / "Chromium.app"
    executable = app / "Contents/MacOS/Chromium"
    if not executable.is_file():
        raise ValueError("Build returned but expected Chromium.app executable is missing.")
    arch = run(["xcrun", "lipo", "-archs", str(executable)], src, capture=True).strip()
    if arch != "arm64":
        raise ValueError(f"Expected arm64 executable, observed {arch!r}.")
    info = plistlib.loads((app / "Contents/Info.plist").read_bytes())
    if info.get("CFBundleShortVersionString") != pins["chromium_version"]:
        raise ValueError("Built app's version differs from source lock; inspect actual build outputs.")
    evidence = {"schema_version": 1, "kind": "unmodified_upstream_macos_development_build",
                "started_utc": started, "finished_utc": now(), "target": "mac-arm64",
                "chromium_version": pins["chromium_version"], "chromium_commit": pins["chromium_commit"],
                "depot_tools_commit": pins["depot_tools_commit"], "gn_args": args, "jobs": jobs,
                "component_build": True, "public_release": False, "branding_applied": False,
                "app_path": str(app), "executable_sha256": sha256_file(executable),
                "bundle_identifier": info.get("CFBundleIdentifier"),
                "minimum_macos_from_app": info.get("LSMinimumSystemVersion"),
                "executable_architecture": arch, "xcode": report["xcode"],
                "deps_sha256": sha256_file(src / "DEPS"),
                "dependency_revisions_sha256": sha256_file(revisions),
                "launch_verified": False, "browsing_smoke_verified": False}
    write_json(output / "project-l-build.json", evidence)
    print("Development Chromium.app built. Launch/rendering remain UNVERIFIED. Keep component builds inside their build tree.")


def prepare_profile(work):
    profile = (work / "profiles/macos-baseline").resolve()
    if work not in profile.parents:
        raise ValueError("Development profile must remain inside the project workspace; symlink escape refused.")
    marker = profile / ".project-l-profile.json"
    if profile.exists() and any(profile.iterdir()) and not marker.is_file():
        raise ValueError("Refusing an existing unowned profile. Normal Chrome/Chromium profiles must remain separate.")
    if marker.exists() and json.loads(marker.read_text()).get("purpose") != "isolated-macos-baseline":
        raise ValueError("Profile marker does not identify the baseline profile.")
    profile.mkdir(parents=True, exist_ok=True, mode=0o700)
    profile.chmod(0o700)
    if not marker.exists():
        write_json(marker, {"schema_version": 1, "purpose": "isolated-macos-baseline"})
    return profile


def launch(work, pins):
    if (platform.system(), platform.machine()) != ("Darwin", "arm64"):
        raise ValueError("Launch requires this native Apple Silicon Mac, not Linux or a container.")
    output = work / "chromium/src" / OUTPUT
    archive = work / "chromium/src" / BASELINE_ARCHIVE
    if archive.exists():
        preserved = json.loads((archive / "project-l-baseline-preservation.json").read_text())
        if (preserved.get("chromium_commit") != pins["chromium_commit"] or
                preserved.get("build_record_sha256") != sha256_file(archive / "project-l-build.json")):
            raise ValueError("Preserved baseline record differs; investigate instead of launching stale output")
        output = archive
    app = output / "Chromium.app"
    executable = app / "Contents/MacOS/Chromium"
    evidence = json.loads((output / "project-l-build.json").read_text())
    if (evidence.get("chromium_commit") != pins["chromium_commit"] or
            evidence.get("target") != "mac-arm64" or
            evidence.get("executable_sha256") != sha256_file(executable)):
        raise ValueError("Build provenance/hash differs; rebuild and investigate rather than launching stale output.")
    profile = prepare_profile(work)
    logs = work / "logs"
    logs.mkdir(exist_ok=True, mode=0o700)
    logs.chmod(0o700)
    command = [str(executable), f"--user-data-dir={profile}", "--no-default-browser-check", "https://example.com"]
    print(shlex.join(command))
    with (logs / "baseline-launch.log").open("ab") as stream:
        process = subprocess.Popen(command, stdout=stream, stderr=subprocess.STDOUT, start_new_session=True)
    write_json(output / "project-l-launch-request.json", {
        "requested_utc": now(), "pid": process.pid, "isolated_profile": str(profile),
        "command": command, "window_verified": False, "browsing_smoke_verified": False})
    print("Launch requested. Inspect the real window, rendered page, chrome://version, chrome://gpu and chrome://process-internals; process creation alone is not acceptance.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["bootstrap", "resume-sync", "build-baseline", "launch-baseline"])
    parser.add_argument("--work", type=Path, default=Path.home() / "project-l-work")
    parser.add_argument("--allow-downloads", action="store_true")
    parser.add_argument("--jobs", type=int, default=2)
    args = parser.parse_args()
    try:
        if not 1 <= args.jobs <= 16:
            raise ValueError("Choose --jobs 1–16; start with 2 on this 16 GiB Mac.")
        work, pins = args.work.expanduser().resolve(), lock()
        if args.action == "bootstrap":
            bootstrap(work, pins, args.allow_downloads)
        elif args.action == "resume-sync":
            guard(work, "build")
            if not args.allow_downloads:
                raise ValueError("Resuming dependency downloads requires --allow-downloads after reviewing disk space.")
            sync_source(work, pins, environment(work))
        elif args.action == "build-baseline":
            build(work, pins, args.jobs)
        else:
            launch(work, pins)
        return 0
    except (ValueError, OSError, subprocess.SubprocessError, KeyError, plistlib.InvalidFileException) as error:
        print(f"STOP: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
