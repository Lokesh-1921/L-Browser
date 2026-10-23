#!/usr/bin/env python3
"""Validate the current Mac baseline foundation; this is not a browser test."""
import json
import re
import sys
from pathlib import Path

from branding import baseline_gate, identity_hash
from browser import sha256_file
from protection_identity import validate as validate_protection_identity

ROOT = Path(__file__).resolve().parents[1]


def gn_values(text):
    values = {}
    for line in text.splitlines():
        line = line.split("#", 1)[0].strip()
        if line:
            key, value = map(str.strip, line.split("=", 1))
            if key in values:
                raise ValueError("Duplicate GN argument")
            values[key] = value
    return values


def validate(root):
    errors = []
    def require(condition, message):
        if not condition:
            errors.append(message)
    try:
        validate_protection_identity(json.loads((root / "config/protection-component.json").read_text()))
        product = json.loads((root / "config/product.json").read_text())
        pins = json.loads((root / "config/upstream.lock.json").read_text())
        features = json.loads((root / "config/features.json").read_text())
        design = json.loads((root / "config/design-tokens.json").read_text())
        releases = json.loads((root / "releases/catalog.json").read_text())
        series = json.loads((root / "patches/series.json").read_text())
        require((product["platform"], product["architecture"]) == ("macos", "arm64"), "Only macOS arm64 is active")
        require((pins["target_os"], pins["target_cpu"]) == ("mac", "arm64"), "Lock target mismatch")
        for key in ("chromium_commit", "depot_tools_commit"):
            require(bool(re.fullmatch(r"[0-9a-f]{40}", pins[key])), f"Invalid exact SHA: {key}")
        require(bool(re.fullmatch(r"\d+\.\d+\.\d+\.\d+", pins["chromium_version"])), "Invalid Chromium version")
        for key in ("mac_bundle_id", "mac_development_bundle_id"):
            require(bool(re.fullmatch(r"[a-z][a-z0-9-]*(\.[a-z][a-z0-9-]*){2,}", product[key])), f"Invalid {key}")
            require(not product[key].startswith(("org.chromium.", "com.google.", "com.apple.")), "Independent bundle identity required")
        require(product["mac_bundle_id"] != product["mac_development_bundle_id"], "Separate dev bundle identity required")
        require(bool(re.fullmatch(r"[1-9]\d*", product["mac_bundle_version"])), "Bundle version must increase monotonically")
        require(bool(re.fullmatch(r"\d+\.\d+\.\d+", product["mac_short_version"])), "Mac short version must have three numeric components")
        require(bool(re.fullmatch(r"[0-9A-Za-z.-]+", product["product_version"])), "Unsafe product version in artifact name")
        require(Path(product["mac_app_name"]).name == product["mac_app_name"] and product["mac_app_name"].endswith(".app"), "App name must be a safe bundle basename")
        require(not product["cloud_accounts"] and not product["sync"] and not product["telemetry"], "First release excludes product accounts/sync/telemetry")
        for group in (features["features"], features["preferences"]):
            require(len({x["id"] for x in group}) == len(group), "Duplicate feature/preference ID")
        for feature in features["features"]:
            require(not feature["release_visible"] or feature["implemented"], "Unfinished feature visible in release")
        for preference in features["preferences"]:
            if preference["type"] == "enum":
                require(preference["default"] in preference["values"], "Enum default is outside allowed values")
            elif preference["type"] == "boolean":
                require(type(preference["default"]) is bool, "Boolean preference default has wrong type")
            else:
                require(False, "Unsupported preference type")
        require(design["platform"] == "macos" and design["min_control_height_pt"] >= 28, "Native Mac design metrics required")
        require(design["reduced_motion_ms"] == 0, "Respect reduced motion")
        require(set(design["protected_ui"]) >= {"origin", "certificate_interstitial", "permissions", "private_session_indicator"}, "Protected security UI missing")
        if series:
            baseline_gate(pins, root)
            for entry in series:
                path = root / "patches" / entry["file"]
                require(path.parent == root / "patches", "Patch path escapes the series directory")
                require(bool(re.fullmatch(r"[0-9a-f]{40}", entry["commit"])), "Invalid downstream commit")
                require(bool(re.fullmatch(r"[0-9a-f]{40}", entry["tree"])), "Invalid reviewed downstream tree")
                require(sha256_file(path) == entry["sha256"], "Patch hash differs from recorded series")
                require(entry["identity_inputs_sha256"] == identity_hash(product), "Native branding inputs changed without reviewed patches")
        require(releases["releases"] == [], "No verified release exists at this stage")
        base = {"target_os": '"mac"', "target_cpu": '"arm64"', "is_debug": "false",
                "is_component_build": "true", "use_remoteexec": "false", "symbol_level": "1"}
        require(gn_values((root / "config/gn/macos-baseline.gn").read_text()) == base,
                "Baseline GN args changed; review explicitly, no security overrides")
        native = dict(base, branding_file_path='"//project_l/BRANDING"')
        require(gn_values((root / "config/gn/macos-product-dev.gn").read_text()) == native,
                "Product GN args changed; review explicitly, no security overrides")
        release = dict(base, is_component_build="false")
        require(gn_values((root / "config/gn/macos-release-candidate.gn").read_text()) == release,
                "Release candidate GN args changed; review explicitly")
        require(not (root / "chromium/src").exists(), "Chromium checkout belongs outside management repo")
    except (OSError, ValueError, KeyError, TypeError) as error:
        errors.append(str(error))
    return errors


def main():
    errors = validate(ROOT)
    for error in errors:
        print("FAIL: " + error)
    print("Mac project configuration: " + ("FAILED" if errors else "PASS (no browser build/runtime claim)"))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
