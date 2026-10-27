#!/usr/bin/env python3
"""Read-only native macOS arm64 readiness checks; never installs or downloads."""
import argparse
import json
import os
import platform
import plistlib
import shutil
import subprocess
import sys
from pathlib import Path

GIB = 1024**3
ROOT = Path(__file__).resolve().parents[1]


def command(args):
    try:
        result = subprocess.run(args, text=True, capture_output=True, timeout=20,
                                stdin=subprocess.DEVNULL)
        return {"exit": result.returncode, "stdout": result.stdout.strip(), "stderr": result.stderr.strip()}
    except (OSError, subprocess.SubprocessError) as error:
        return {"exit": 1, "stdout": "", "stderr": str(error)}


def existing_parent(path):
    path = Path(path).expanduser().resolve()
    while not path.exists():
        path = path.parent
    return path if path.is_dir() else path.parent


def filesystem_type(path):
    result = command(["df", "-P", str(path)])
    lines = result["stdout"].splitlines()
    if result["exit"] or len(lines) < 2:
        return None
    device = lines[-1].split()[0]
    info = command(["diskutil", "info", "-plist", device])
    try:
        data = plistlib.loads(info["stdout"].encode())
        return (data.get("FilesystemType") or data.get("FilesystemName") or "").lower() or None
    except (ValueError, plistlib.InvalidFileException):
        return None


def version_tuple(value):
    parts = tuple(int(x) for x in value.strip().split("."))
    return parts + (0,) * max(0, 3 - len(parts))


def git_lfs_check():
    """A stale required Git filter can interrupt dependency checkout mid-write."""
    configured = any(
        "git-lfs" in command(["git", "config", "--get", key])["stdout"]
        for key in ("filter.lfs.process", "filter.lfs.smudge")
    )
    executable = shutil.which("git-lfs")
    version = command([executable, "version"]) if executable else None
    errors = []
    if configured and (not version or version["exit"]):
        errors.append("Git has a git-lfs checkout filter configured, but git-lfs is missing or cannot run. Install/repair Git LFS before syncing; do not delete the partial checkout or disable the filter globally.")
    return {"checkout_filter_configured": configured, "executable": executable,
            "version": version}, errors


def evaluate(system, machine, ram, free, mode, fs, xcode, sdk, sdk_min, metal_ready=True, first_launch_exit=None):
    errors, warnings = [], []
    if mode != "inspect":
        if (system, machine) != ("Darwin", "arm64"):
            errors.append("This target requires a native macOS arm64 process on an Apple Silicon Mac. Linux/containers and translated Intel processes cannot run this supported workflow.")
        if ram < 8 * GIB:
            errors.append("Project build policy needs at least 8 GiB RAM.")
        elif ram < 32 * GIB:
            warnings.append("16 GiB is workable with memory pressure: start with --jobs 2, keep other large apps closed, and monitor swap. Full builds can take hours.")
        threshold = 200 if mode == "bootstrap" else 40
        if free < threshold * GIB:
            errors.append(f"Project {mode} policy needs {threshold} GiB free on the checkout volume, including working headroom; this is not an upstream minimum.")
        if fs != "apfs":
            errors.append("APFS checkout volume not verified; Chromium's Mac instructions require APFS.")
        if not xcode:
            if first_launch_exit is not None and first_launch_exit != 0:
                errors.append(f"Full Xcode is selected, but required first-launch setup is incomplete (check exit {first_launch_exit}). Open Xcode and finish its required system-component installation; review any license and enter passwords locally, then rerun preflight. Do not reinstall Xcode or bypass this gate.")
            else:
                errors.append("Full Xcode is not ready/selected. Install Xcode, open it once, select Contents/Developer, then rerun this check. Command Line Tools alone are not our verified baseline setup.")
        elif not metal_ready:
            errors.append("Xcode's Metal compiler cannot run. Install its additional component with xcodebuild -downloadComponent MetalToolchain, then rerun preflight. Chromium's ANGLE shader compilation requires it.")
        try:
            if version_tuple(sdk) < version_tuple(sdk_min):
                errors.append(f"Selected SDK {sdk} is older than project policy {sdk_min}; inspect the pinned SDK requirements.")
        except (ValueError, AttributeError):
            errors.append("A usable selected macOS SDK version could not be verified.")
    if sdk and sdk != sdk_min:
        warnings.append(f"Selected SDK is {sdk}; pinned upstream official SDK is {sdk_min}. A newer SDK needs actual build verification, not an assumed compatibility pass.")
    return errors, warnings


def inspect(path, mode):
    path = existing_parent(path)
    system, machine = platform.system(), platform.machine()
    native = system == "Darwin" and machine == "arm64"
    ram = 0
    if system == "Darwin":
        measured = command(["sysctl", "-n", "hw.memsize"])["stdout"]
        ram = int(measured) if measured.isdigit() else 0
    free = shutil.disk_usage(path).free
    sdk_min = json.loads((ROOT / "config/upstream.lock.json").read_text())["local_sdk_policy_min"]
    details = {}
    fs, sdk, xcode_ready = None, None, False
    if system == "Darwin":
        details = {"selected_developer_directory": command(["xcode-select", "-p"]),
                   "xcode_version": command(["xcodebuild", "-version"]),
                   "first_launch": command(["xcodebuild", "-checkFirstLaunchStatus"]),
                   "sdk_path": command(["xcrun", "--sdk", "macosx", "--show-sdk-path"]),
                   "sdk_version": command(["xcrun", "--sdk", "macosx", "--show-sdk-version"]),
                   "metal_version": command(["xcrun", "--sdk", "macosx", "metal", "--version"])}
        effective = os.environ.get("DEVELOPER_DIR") or details["selected_developer_directory"]["stdout"]
        details["effective_developer_directory"] = effective
        sdk = details["sdk_version"]["stdout"] or None
        xcode_ready = (".app/Contents/Developer" in effective and
                       all(details[key]["exit"] == 0 for key in ("xcode_version", "first_launch", "sdk_path", "sdk_version")))
        fs = filesystem_type(path)
    errors, warnings = evaluate(system, machine, ram, free, mode, fs, xcode_ready, sdk, sdk_min,
                                metal_ready=details.get("metal_version", {}).get("exit") == 0,
                                first_launch_exit=(details["first_launch"]["exit"]
                                    if ".app/Contents/Developer" in details.get("effective_developer_directory", "")
                                    and all(details.get(key, {}).get("exit") == 0
                                            for key in ("xcode_version", "sdk_path", "sdk_version"))
                                    else None))
    for tool in ("git", "python3"):
        if not shutil.which(tool):
            errors.append(f"Missing prerequisite: {tool}")
    lfs, lfs_errors = git_lfs_check()
    if mode != "inspect":
        errors.extend(lfs_errors)
    if mode != "inspect" and hasattr(os, "geteuid") and os.geteuid() == 0:
        errors.append("Run Chromium checkout/build as your normal user, not root.")
    return {"system": system, "machine": machine, "macos_version": platform.mac_ver()[0],
            "execution_environment": "native_macos_arm64" if native else "incompatible_for_native_macos_arm64",
            "native_host_supported": native, "ram_gib": round(ram / GIB, 1),
            "free_gib": round(free / GIB, 1), "filesystem_checked": str(path), "filesystem_type": fs,
            "mode": mode, "xcode_ready": xcode_ready, "xcode": details,
            "sdk_policy_min": sdk_min, "recommended_jobs": 2,
            "git_lfs": lfs,
            "tools": {t: shutil.which(t) for t in ("git", "git-lfs", "python3", "gn", "autoninja", "gclient", "clang", "codesign", "hdiutil")},
            "errors": errors, "warnings": warnings}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--path", default=str(Path.home() / "project-l-work"))
    parser.add_argument("--mode", choices=["inspect", "bootstrap", "build"], default="bootstrap")
    args = parser.parse_args()
    try:
        report = inspect(args.path, args.mode)
        print(json.dumps(report, indent=2))
        return 1 if report["errors"] else 0
    except (OSError, ValueError, KeyError) as error:
        print(f"Preflight could not verify this host: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
