# Project L Browser contributor rules

Read README.md and docs/STATUS.md before work. Preserve the Chromium baseline:
no product patches until a pinned, clean upstream APK has built and launched.
This repository manages a downstream Chromium product; do not replace it with
WebView, Custom Tabs, Electron, or a mock browser.

Android builds run on x86-64 Linux. Do not initiate a source/toolchain download
without an inspected builder and Lokesh's understanding of storage/network costs.
Never buy infrastructure, publish a website, submit to Play, or create signing
keys without the relevant explicit user decision. Local reversible work is authorized.

Use Chromium's native architecture and conventions. Keep patches small, separated
by purpose, and based on config/upstream.lock.json. No insecure runtime flags,
certificate bypass, disabled sandbox/site isolation, or suppressed static analysis.
Never put secrets, credentials, browser profiles, APKs, or Chromium checkouts in Git.
Config files here are design inputs until a tested native adapter consumes them;
do not represent them as implemented browser features. Keep unfinished UI hidden.

Record actual commands/results and blockers in docs/STATUS.md. Failed or skipped
runtime checks are not passes. Run python3 scripts/check_project.py and focused
script tests after build-tool changes. Preserve copyright and third-party notices.
