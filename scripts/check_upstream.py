#!/usr/bin/env python3
"""Read official active Mac arm64 releases and verify the pin, without changing it."""
import argparse
import json
import math
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
URL = ("https://versionhistory.googleapis.com/v1/chrome/platforms/mac_arm64/channels/stable/"
       "versions/all/releases?filter=endtime=none&order_by=version%20desc&page_size=20")


def read_json(url, gitiles=False):
    with urllib.request.urlopen(url, timeout=15) as response:
        body_bytes = response.read(2 * 1024 * 1024 + 1)
        if len(body_bytes) > 2 * 1024 * 1024:
            raise ValueError("Official metadata exceeds the 2 MiB limit")
        body = body_bytes.decode()
    if gitiles:
        body = body.removeprefix(")]}'\n")
    return json.loads(body)


def read_tag(version):
    # Gitiles intermittently serves 503 for one URL form while another succeeds.
    # Every fallback remains on the same official host and exact immutable tag.
    last_error = None
    for ref in (f"refs/tags/{version}", version):
        try:
            return read_json("https://chromium.googlesource.com/chromium/src/+/" +
                             ref + "?format=JSON", gitiles=True)
        except urllib.error.URLError as error:
            last_error = error
    raise last_error


def version_tuple(version):
    if not isinstance(version, str) or not re.fullmatch(r"[0-9]{1,6}(?:\.[0-9]{1,6}){3}", version):
        raise ValueError("Malformed Chromium version in metadata")
    return tuple(int(part) for part in version.split("."))


def summarize_releases(data, pinned_version):
    pinned = version_tuple(pinned_version)
    if not isinstance(data, dict) or not isinstance(data.get("releases"), list):
        raise ValueError("Expected an official releases array")
    rows = []
    active = set()
    unknown_fraction = False
    for release in data["releases"]:
        if not isinstance(release, dict):
            raise ValueError("Malformed release entry")
        version = release.get("version")
        version_tuple(version)
        fraction = release.get("fraction")
        if fraction is not None and (isinstance(fraction, bool) or
                not isinstance(fraction, (int, float)) or not math.isfinite(fraction) or
                not 0 <= fraction <= 1):
            raise ValueError("Invalid rollout fraction")
        unknown_fraction |= fraction is None
        if fraction is not None and fraction > 0:
            active.add(version)
        rows.append({"version": version, "fraction": fraction,
                     "serving": release.get("serving")})
    newer = sorted((v for v in active if version_tuple(v) > pinned),
                   key=version_tuple, reverse=True)
    needs_review = bool(newer) or pinned_version not in active or unknown_fraction
    return {"active_release_sample": rows,
            "sample_has_more_pages": bool(data.get("nextPageToken")),
            "pinned_version_seen_in_sample": any(r["version"] == pinned_version for r in rows),
            "pinned_version_nonzero_in_sample": pinned_version in active,
            "newer_nonzero_versions": newer,
            "unknown_rollout_fraction": unknown_fraction,
            "security_review_required": needs_review,
            "freshness": "newer_active_version_requires_review" if newer else
                         "rollout_status_requires_review" if needs_review else
                         "no_newer_active_version_in_sample"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--online", action="store_true", help="Make small HTTPS metadata requests, not a source checkout")
    args = parser.parse_args()
    pins = json.loads((ROOT / "config/upstream.lock.json").read_text())
    if not args.online:
        print(json.dumps(pins, indent=2))
        print("Offline lock only. Run with --online to check current release metadata.")
        return 0
    try:
        data = read_json(URL)
        summary = summarize_releases(data, pins["chromium_version"])
        tag = read_tag(pins["chromium_version"])
        matches = tag["commit"] == pins["chromium_commit"]
        print(json.dumps({"source": URL, **summary,
                          "pin_tag_matches": matches,
                          "decision": "Review desktop stable announcements, nonzero serving fractions and security fixes before proposing an updated lock. No files changed."}, indent=2))
        if not matches:
            return 1
        return 2 if summary["security_review_required"] else 0
    except (urllib.error.URLError, OSError, ValueError, KeyError) as error:
        print(f"Verification unavailable: {error}. Keep the lock unchanged; retry official sources.", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
