#!/usr/bin/env python3
"""Invoked by gclient recurse in each Git checkout; refuses local modifications."""
import subprocess
import sys
from pathlib import Path


def main():
    try:
        status = subprocess.check_output(["git", "status", "--porcelain"], text=True)
        if status.strip():
            print(f"STOP: Modified/untracked source files in {Path.cwd()}. Preserve and review them; no automatic reset.", file=sys.stderr)
            return 1
        return 0
    except (OSError, subprocess.SubprocessError) as error:
        print(f"Cannot inspect dependency cleanliness: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
