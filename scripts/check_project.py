#!/usr/bin/env python3
"""Validate the current baseline-only product repository. Not a browser test."""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def validate(root):
    errors = []
    def require(condition, message):
        if not condition:
            errors.append(message)
    try:
        product = json.loads((root / "config/product.json").read_text())
        pins = json.loads((root / "config/upstream.lock.json").read_text())
        features = json.loads((root / "config/features.json").read_text())
        design = json.loads((root / "config/design-tokens.json").read_text())
        releases = json.loads((root / "releases/catalog.json").read_text())
        series = json.loads((root / "patches/series.json").read_text())
        for key in ("chromium_commit", "depot_tools_commit"):
            require(bool(re.fullmatch(r"[0-9a-f]{40}", pins[key])), f"{key}: expected exact SHA")
        require(bool(re.fullmatch(r"\d+\.\d+\.\d+\.\d+", pins["chromium_version"])), "Invalid Chromium version")
        for key in ("android_package", "android_development_package"):
            require(bool(re.fullmatch(r"[a-z][a-z0-9_]*(\.[a-z][a-z0-9_]*){2,}", product[key])), f"Invalid {key}")
            require(not product[key].startswith(("org.chromium.", "com.android.chrome", "com.google.")), "Product must have independent identity")
        require(product["android_package"] != product["android_development_package"], "Separate dev identity required")
        require(type(product["android_version_code"]) is int and 0 < product["android_version_code"] < 2100000000, "Invalid versionCode")
        require(not product["cloud_accounts"] and not product["sync"] and not product["telemetry"], "First release excludes accounts, sync, telemetry")
        fs, ps = features["features"], features["preferences"]
        for group in (fs, ps):
            require(len({x["id"] for x in group}) == len(group), "Duplicate feature/preference id")
        for feature in fs:
            require(not feature["release_visible"] or feature["implemented"], "Unfinished feature visible in release")
        for preference in ps:
            if preference["type"] == "enum":
                require(preference["default"] in preference["values"], "Enum default outside allowed values")
            elif preference["type"] == "boolean":
                require(type(preference["default"]) is bool, "Boolean default has wrong type")
            else:
                require(False, "Unsupported preference type")
        require(design["min_touch_target_dp"] >= 48, "Touch targets must remain at least 48 dp")
        require(design["reduced_motion_ms"] == 0, "Respect reduced motion")
        require(set(design["protected_ui"]) >= {"origin", "certificate_interstitial", "permissions", "private_session_indicator"}, "Protected UI missing")
        require(series == [], "Baseline stage must not introduce patches")
        require(releases["releases"] == [], "No release artifact has been verified at this stage")
        args = (root / "config/gn/android-baseline.gn").read_text()
        actual = {}
        for line in args.splitlines():
            line = line.split("#", 1)[0].strip()
            if line:
                key, value = map(str.strip, line.split("=", 1))
                require(key not in actual, "Duplicate GN arg")
                actual[key] = value
        expected = {"target_os": '"android"', "target_cpu": '"arm64"', "is_debug": "true",
                    "is_component_build": "false", "use_remoteexec": "false", "symbol_level": "1"}
        require(actual == expected, "Baseline GN args changed: review explicitly; security overrides are forbidden")
        require(not (root / "chromium/src").exists(), "Large Chromium checkout should live outside management repo")
    except (OSError, ValueError, KeyError, TypeError) as error:
        errors.append(str(error))
    return errors


def main():
    errors = validate(ROOT)
    for error in errors:
        print(f"FAIL: {error}")
    print("Project configuration: " + ("FAILED" if errors else "PASS (browser build/runtime not tested)"))
    return bool(errors)


if __name__ == "__main__":
    sys.exit(main())
