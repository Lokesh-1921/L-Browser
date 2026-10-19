# Project L Browser contributor rules

Read README.md and docs/STATUS.md before work. First release is macOS Apple
Silicon only; Android, Play, Windows, Linux desktop, Intel and universal builds
are deferred. This overrides the previous Android-first project rules.
Preserve the Chromium baseline: no product patches until a pinned, clean native
macOS arm64 Chromium.app has built and launched with a separate development profile.
This repository manages a downstream Chromium product; do not replace it with
WebView, Custom Tabs, Electron, or a mock browser.

Native Mac builds run on macOS Apple Silicon with Xcode and a compatible SDK on
APFS. Do not request an x86 machine for this target. Do not initiate a large
source/toolchain download without inspected prerequisites and Lokesh's understanding
of storage/network costs. Use two compilation jobs initially on the 16 GiB Mac.
Never buy infrastructure, publish a website, submit to Play, or create signing
keys without the relevant explicit user decision. Local reversible work is authorized.

Use Chromium's native architecture and conventions. Keep patches small, separated
by purpose, and based on config/upstream.lock.json. No insecure runtime flags,
certificate bypass, disabled sandbox/site isolation, or suppressed static analysis.
Never put secrets, credentials, browser profiles, .app/.dmg binaries, or Chromium checkouts in Git.
Config files here are design inputs until a tested native adapter consumes them;
do not represent them as implemented browser features. Keep unfinished UI hidden.

Record actual commands/results and blockers in docs/STATUS.md. Failed or skipped
runtime checks are not passes. Run python3 scripts/check_project.py and focused
script tests after build-tool changes. Preserve copyright and third-party notices.
Local development needs no public signing account. Public release needs verified
Developer ID signing, notarization/stapling and secure updates. Never instruct
users to disable Gatekeeper, SIP, the sandbox, or certificate validation.
