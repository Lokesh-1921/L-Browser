#!/usr/bin/env python3
"""Read official active Mac arm64 releases and verify the pin, without changing it."""
import argparse
import json
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
URL = ("https://versionhistory.googleapis.com/v1/chrome/platforms/mac_arm64/channels/stable/"
       "versions/all/releases?filter=endtime=none&order_by=version%20desc&page_size=20")


def read_json(url, gitiles=False):
    with urllib.request.urlopen(url, timeout=15) as response:
        body = response.read().decode()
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
        rows = [{"version": r["version"], "fraction": r.get("fraction"),
                 "serving": r.get("serving")} for r in data.get("releases", [])]
        tag = read_tag(pins["chromium_version"])
        matches = tag["commit"] == pins["chromium_commit"]
        print(json.dumps({"source": URL, "active_release_sample": rows,
                          "sample_has_more_pages": bool(data.get("nextPageToken")),
                          "pin_tag_matches": matches,
                          "pinned_version_seen_in_sample": any(r["version"] == pins["chromium_version"] for r in rows),
                          "decision": "Review desktop stable announcements, nonzero serving fractions and security fixes before proposing an updated lock. No files changed."}, indent=2))
        return 0 if matches else 1
    except (urllib.error.URLError, OSError, ValueError, KeyError) as error:
        print(f"Verification unavailable: {error}. Keep the lock unchanged; retry official sources.", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
