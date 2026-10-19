#!/usr/bin/env python3
"""Read-only host checks. Download/build policy is stricter than upstream minimums."""
import argparse
import json
import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path

GIB = 1024**3


def memory_bytes():
    if platform.system() == "Darwin":
        return int(subprocess.check_output(["sysctl", "-n", "hw.memsize"], text=True))
    if Path("/proc/meminfo").exists():
        for line in Path("/proc/meminfo").read_text().splitlines():
            if line.startswith("MemTotal:"):
                return int(line.split()[1]) * 1024
    return 0


def evaluate(system, machine, ram, free, mode):
    errors, warnings = [], []
    if mode != "inspect":
        if (system, machine) != ("Linux", "x86_64"):
            errors.append("Android Chromium requires x86-64 Linux; this host is unsupported.")
        if ram < 8 * GIB:
            errors.append("Below upstream's 8 GiB RAM minimum.")
        elif ram < 32 * GIB:
            warnings.append("Recommend 32–64 GiB RAM; reduce jobs and arrange swap on smaller hosts.")
        threshold = 350 if mode == "bootstrap" else 80
        if free < threshold * GIB:
            errors.append(f"Project {mode} policy requires {threshold} GiB free on the checkout filesystem.")
    return errors, warnings


def inspect(path, mode):
    path = Path(path).expanduser().resolve()
    while not path.exists():
        path = path.parent
    ram, free = memory_bytes(), shutil.disk_usage(path).free
    errors, warnings = evaluate(platform.system(), platform.machine(), ram, free, mode)
    for tool in ("git", "python3", "ssh"):
        if not shutil.which(tool):
            errors.append(f"Missing prerequisite: {tool}")
    if mode != "inspect" and hasattr(os, "geteuid") and os.geteuid() == 0:
        errors.append("Run source checkout/build as a normal user, not root.")
    return {
        "system": platform.system(), "machine": platform.machine(),
        "ram_gib": round(ram / GIB, 1), "free_gib": round(free / GIB, 1),
        "filesystem_checked": str(path), "mode": mode,
        "tools": {t: shutil.which(t) for t in ("git", "python3", "ssh", "adb", "gn", "autoninja", "gclient")},
        "errors": errors, "warnings": warnings,
        "android_host_supported": (platform.system(), platform.machine()) == ("Linux", "x86_64"),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--path", default=".")
    parser.add_argument("--mode", choices=["inspect", "bootstrap", "build"], default="inspect")
    args = parser.parse_args()
    report = inspect(args.path, args.mode)
    print(json.dumps(report, indent=2))
    return 1 if report["errors"] else 0


if __name__ == "__main__":
    sys.exit(main())
