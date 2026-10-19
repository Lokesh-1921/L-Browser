#!/usr/bin/env python3
"""Guarded Linux baseline workflow. No signing, publishing, or product patching."""
import argparse
import hashlib
import json
import os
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


def sha256_file(path):
    # Ubuntu 22.04's system Python is 3.10 (hashlib.file_digest needs 3.11).
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def run(args, cwd, env=None, capture=False):
    print(f"[{cwd}] {shlex.join(map(str, args))}", flush=True)
    return subprocess.run(args, cwd=cwd, env=env, check=True, text=True,
                          stdout=subprocess.PIPE if capture else None).stdout


def lock():
    data = json.loads((REPO / "config/upstream.lock.json").read_text())
    for key in ("chromium_commit", "depot_tools_commit"):
        value = data[key]
        if len(value) != 40 or any(c not in "0123456789abcdef" for c in value):
            raise ValueError(f"Invalid immutable pin: {key}")
    return data


def environment(work):
    env = os.environ.copy()
    env["PATH"] = env["PATH"] + os.pathsep + str(work / "depot_tools")
    env["DEPOT_TOOLS_UPDATE"] = "0"
    # No API credentials are needed for the baseline. Avoid accidental embedding.
    for key in ("GOOGLE_API_KEY", "GOOGLE_DEFAULT_CLIENT_ID", "GOOGLE_DEFAULT_CLIENT_SECRET"):
        env.pop(key, None)
    return env


def guard(work, mode):
    if work == REPO or REPO in work.parents:
        raise ValueError("Keep the large builder workspace outside this product repository.")
    if any(c.isspace() for c in str(work)):
        raise ValueError("Chromium checkout paths must not contain whitespace.")
    report = inspect(work, mode)
    print(json.dumps(report, indent=2))
    if report["errors"]:
        raise ValueError("Preflight failed; no checkout/build started.")


def validate_checkout(work, pins, env):
    src = work / "chromium/src"
    if not (src / ".git").exists():
        raise ValueError("Missing Chromium checkout; run bootstrap on the Linux builder first.")
    head = run(["git", "rev-parse", "HEAD"], src, capture=True).strip()
    if head != pins["chromium_commit"]:
        raise ValueError("Baseline requires the exact pinned commit; source changes need a later downstream workflow.")
    if run(["git", "status", "--porcelain"], src, capture=True).strip():
        raise ValueError("Baseline requires a clean source tree. Preserve your changes; do not reset blindly.")
    depot_head = run(["git", "rev-parse", "HEAD"], work / "depot_tools", capture=True).strip()
    if depot_head != pins["depot_tools_commit"]:
        raise ValueError("depot_tools revision differs from the lock.")
    for tool in ("gclient", "gn", "autoninja"):
        found = shutil.which(tool, path=env["PATH"])
        if not found or Path(found).resolve().parent != (work / "depot_tools").resolve():
            raise ValueError(f"PATH resolves {tool} outside pinned depot_tools. Remove the conflicting PATH entry.")
    return src


def bootstrap(work, pins, approved):
    guard(work, "bootstrap")
    if not approved:
        raise ValueError("Read docs/BUILD.md first, then explicitly supply --allow-downloads on your inspected Linux builder.")
    if work.exists() and any(work.iterdir()):
        raise ValueError("Fresh bootstrap requires an empty workspace. Existing files were preserved.")
    work.mkdir(parents=True, exist_ok=True)
    env = environment(work)
    run(["git", "clone", "--depth=1", "--no-checkout", DEPOT, "depot_tools"], work)
    depot = work / "depot_tools"
    run(["git", "fetch", "--depth=1", "origin", pins["depot_tools_commit"]], depot)
    run(["git", "checkout", "--detach", pins["depot_tools_commit"]], depot)
    checkout = work / "chromium"
    checkout.mkdir()
    # Official fetch configuration installs the Android-specific .gclient settings.
    run([str(depot / "fetch"), "--nohooks", "--no-history", "android"], checkout, env)
    src = checkout / "src"
    run(["git", "fetch", "--depth=1", "origin", f"refs/tags/{pins['chromium_version']}"], src)
    actual = run(["git", "rev-parse", "FETCH_HEAD^{commit}"], src, capture=True).strip()
    if actual != pins["chromium_commit"]:
        raise ValueError("Remote tag does not match reviewed lock. Stop and investigate.")
    run(["git", "checkout", "--detach", actual], src)
    run([str(depot / "gclient"), "sync", "--nohooks", "--no-history", "--revision", f"src@{actual}"], src, env)
    print("Source/dependencies fetched, not compiled. Next run build/install-build-deps.sh from chromium/src (see BUILD.md).")


def build(work, pins, jobs):
    guard(work, "build")
    env = environment(work)
    src = validate_checkout(work, pins, env)
    clean_script = str(REPO / "scripts/check_checkout_clean.py")
    run(["gclient", "recurse", "--scm=git", "--no-progress", "python3", clean_script], src, env)
    run(["gclient", "runhooks"], src, env)
    validate_checkout(work, pins, env)
    run(["gclient", "recurse", "--scm=git", "--no-progress", "python3", clean_script], src, env)
    output = src / "out/ProjectLBaseline"
    args = (REPO / "config/gn/android-baseline.gn").read_text()
    if (output / "args.gn").exists() and (output / "args.gn").read_text() != args:
        raise ValueError("Existing output uses different GN args. Preserve it; use a separately reviewed output directory.")
    output.mkdir(parents=True, exist_ok=True)
    (output / "args.gn").write_text(args)
    revisions_file = output / "project-l-dependency-revisions.json"
    run(["gclient", "revinfo", "--actual", "--output-json", str(revisions_file)], src, env)
    started = datetime.now(timezone.utc).isoformat()
    run(["gn", "gen", "out/ProjectLBaseline", "--fail-on-unused-args"], src, env)
    run(["autoninja", "-C", "out/ProjectLBaseline", f"-j{jobs}", "chrome_public_apk"], src, env)
    apk = output / "apks/ChromePublic.apk"
    if not apk.is_file():
        raise ValueError("Build command finished but documented APK was not found; inspect upstream outputs.")
    apk_sha256 = sha256_file(apk)
    evidence = {
        "schema_version": 1, "kind": "unmodified_upstream_development_build",
        "started_utc": started, "finished_utc": datetime.now(timezone.utc).isoformat(),
        "chromium_version": pins["chromium_version"], "chromium_commit": pins["chromium_commit"],
        "depot_tools_commit": pins["depot_tools_commit"], "gn_args": args,
        "deps_sha256": hashlib.sha256((src / "DEPS").read_bytes()).hexdigest(),
        "dependency_revisions_path": str(revisions_file),
        "dependency_revisions_sha256": hashlib.sha256(revisions_file.read_bytes()).hexdigest(),
        "apk_path": str(apk), "apk_sha256": apk_sha256,
        "device_launch_verified": False, "public_release": False
    }
    (output / "project-l-build.json").write_text(json.dumps(evidence, indent=2) + "\n")
    print("Built a development APK. Device launch is still UNVERIFIED. See docs/BUILD.md.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["bootstrap", "build-baseline"])
    parser.add_argument("--work", type=Path, default=Path.home() / "project-l-work")
    parser.add_argument("--allow-downloads", action="store_true")
    parser.add_argument("--jobs", type=int, default=8)
    args = parser.parse_args()
    try:
        if not 1 <= args.jobs <= 64:
            raise ValueError("Choose --jobs between 1 and 64; start with 8 on a 32 GiB machine.")
        work, pins = args.work.expanduser().resolve(), lock()
        if args.action == "bootstrap":
            bootstrap(work, pins, args.allow_downloads)
        else:
            build(work, pins, args.jobs)
        return 0
    except (ValueError, OSError, subprocess.CalledProcessError, KeyError) as error:
        print(f"STOP: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
