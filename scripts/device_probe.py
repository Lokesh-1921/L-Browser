#!/usr/bin/env python3
"""Read device compatibility without installing anything or recording serials."""
import json
import shutil
import subprocess
import sys


def adb(*args):
    return subprocess.check_output(["adb", *args], text=True, timeout=15).strip()


def main():
    if not shutil.which("adb"):
        print("ADB missing. Install Android platform-tools on the Mac.")
        return 1
    try:
        rows = [r.split() for r in adb("devices").splitlines()[1:] if r.strip()]
        if len(rows) != 1 or len(rows[0]) < 2 or rows[0][1] != "device":
            print("Connect exactly one USB device, unlock it, enable USB debugging, and approve this Mac's RSA prompt.")
            print(json.dumps({"devices_seen": len(rows), "ready": False}))
            return 1
        props = {"model": "ro.product.model", "android_release": "ro.build.version.release",
                 "sdk": "ro.build.version.sdk", "abi": "ro.product.cpu.abi"}
        result = {k: adb("shell", "getprop", v) for k, v in props.items()}
        result["page_size"] = adb("shell", "getconf", "PAGE_SIZE")
        result["arm64_baseline_compatible"] = result["abi"] == "arm64-v8a" and int(result["sdk"]) >= 29
        result["browser_installed_or_launched"] = False
        print(json.dumps(result, indent=2))
        return 0 if result["arm64_baseline_compatible"] else 1
    except (subprocess.SubprocessError, OSError, ValueError) as error:
        print(f"Device probe failed: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
