#!/usr/bin/env python3
"""Prepare a local DEVELOPMENT disk image of a future branded non-component app.

This never signs, notarizes, uploads or declares an image ready for public release.
"""
import argparse
import json
import platform
import plistlib
import subprocess
import sys
import tempfile
from pathlib import Path

from browser import REPO, sha256_file


def validate_input(app, record, product):
    if record.get("component_build") is not False:
        raise ValueError("Component builds must stay in their build tree; build a non-component candidate first.")
    if record.get("branding_applied") is not True:
        raise ValueError("Independent bundle identity/branding must be implemented and verified before product packaging.")
    info = plistlib.loads((app / "Contents/Info.plist").read_bytes())
    if info.get("CFBundleIdentifier") not in (product["mac_bundle_id"], product["mac_development_bundle_id"]):
        raise ValueError("App bundle identifier does not match the product's independent identity.")
    if (info.get("CFBundleShortVersionString") != product["mac_short_version"] or
            info.get("CFBundleVersion") != product["mac_bundle_version"] or
            record.get("product_version") != product["product_version"]):
        raise ValueError("App/build/product versions differ; do not label stale binaries as a new download.")
    name = info.get("CFBundleExecutable", "")
    if not name or "/" in name or name in (".", ".."):
        raise ValueError("Invalid bundle executable name.")
    executable = app / "Contents/MacOS" / name
    if record.get("target") != "mac-arm64" or sha256_file(executable) != record.get("executable_sha256"):
        raise ValueError("Candidate architecture/provenance hash is missing or differs.")
    return executable


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--app", required=True, type=Path)
    parser.add_argument("--build-record", required=True, type=Path)
    parser.add_argument("--development-image", action="store_true")
    args = parser.parse_args()
    try:
        if not args.development_image:
            raise ValueError("Only explicit --development-image packaging is implemented; public release remains gated.")
        if (platform.system(), platform.machine()) != ("Darwin", "arm64"):
            raise ValueError("Package on the native Apple Silicon Mac.")
        product = json.loads((REPO / "config/product.json").read_text())
        record = json.loads(args.build_record.read_text())
        app = args.app.expanduser().resolve()
        executable = validate_input(app, record, product)
        arch = subprocess.check_output(["xcrun", "lipo", "-archs", str(executable)], text=True).strip()
        if arch != "arm64":
            raise ValueError("Candidate executable is not arm64-only.")
        output = REPO / "artifacts"
        output.mkdir(exist_ok=True)
        name = f"Project-L-{product['product_version']}-arm64-DEVELOPMENT.dmg"
        image = output / name
        if image.exists():
            raise ValueError("Image already exists; preserve it and deliberately choose a new build version.")
        with tempfile.TemporaryDirectory(prefix="project-l-dmg-") as temporary:
            stage = Path(temporary)
            subprocess.run(["ditto", str(app), str(stage / product["mac_app_name"])], check=True)
            (stage / "Applications").symlink_to("/Applications", target_is_directory=True)
            # macOS 27 deprecates hdiutil create; this syntax was checked locally.
            subprocess.run(["diskutil", "image", "create", "from", "--format", "UDZO",
                            "--volumeName", "Project L Development", str(stage), str(image)], check=True)
        checksum = sha256_file(image)
        image.with_suffix(".dmg.sha256").write_text(f"{checksum}  {name}\n")
        print(f"Created local development image: {image}\nSHA-256: {checksum}\nNOT a signed/notarized public release. Do not upload it.")
        return 0
    except (ValueError, OSError, KeyError, subprocess.SubprocessError, plistlib.InvalidFileException) as error:
        print(f"STOP: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
