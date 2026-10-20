# Project L Browser — macOS Apple Silicon

Lokesh's first release is exclusively a **native macOS arm64 Chromium-derived
browser**, distributed through his own website. Android/Play, Windows, Linux
desktop, Intel Mac and universal builds are deferred by the 2026-10-19 decision.
The older Android-first roadmap is superseded. The clean native Chromium baseline
has built and passed a basic real-window browsing smoke test on 20 October 2026.

Start with [the beginner guide](docs/START-HERE.md), [current status](docs/STATUS.md)
and [build instructions](docs/BUILD.md). This session runs directly on the M4 Mac;
there is no remote Linux build requirement for this target.

```sh
cd /Users/human/Downloads/HumanBP
python3 scripts/preflight.py --mode bootstrap
python3 scripts/check_project.py
python3 -m unittest discover -s tests -v
```

Xcode 27.1, SDK 27.0, Git LFS and Metal are ready. The two-job native arm64 build
succeeded; Chromium 155.0.8059.85 renders HTTPS and works with the separate
development profile. See [the dated verification report](reports/2026-10-20-macos-baseline.json).
To open the existing baseline again (no rebuild/download):

```sh
cd /Users/human/Downloads/HumanBP
python3 scripts/browser.py launch-baseline
```

Keep the component development app in its build output tree. It still has upstream
Chromium branding and identity. Independent product branding and customization
come next; this is not a signed/notarized public release.

## Working implementation

- Native Mac/APFS/Xcode/SDK/memory/storage preflight, with no downloads.
- Exact stable Chromium/tool pins and a native gclient checkout workflow.
- Guarded baseline build of the upstream `chrome` target, two jobs by default.
- Separate development/release-candidate GN configurations.
- Isolated baseline launch profile and build/launch provenance records.
- Focused workflow tests, hidden unfinished features and empty release catalog.

The control scripts and basic native runtime are verified separately: 38 focused
tests cover tooling; observed browser checks cover navigation, tabs, bookmarks,
history, downloads, private storage separation, certificate warnings and persistence
after a clean restart. Broader release/security tests remain open. No WebView,
Electron, WebKit app or simulated browser substitutes for Chromium.

The large checkout lives outside this repository at `~/project-l-work/chromium/src`.
Its native C++/Objective-C++/Views/Cocoa/GN/DEPS architecture stays intact. The clean
upstream baseline is now accepted. Next create small reviewable native patches for
bundle identity, profile/Keychain namespaces, themes, toolbar and new-tab UI.
Central JSON contains design inputs until a native adapter actually consumes them.

See [architecture](docs/ARCHITECTURE.md), [feature matrix](docs/FEATURES.md),
[design](docs/DESIGN.md), [tests](docs/TESTING.md), [updates](docs/UPDATES.md),
[release signing/DMG/notarization](docs/RELEASE.md), [website](docs/WEBSITE.md), and
[dated official sources](docs/SOURCES.md). No public release, signing credential,
DMG, updater or website exists. Public publishing/submission still needs Lokesh's
explicit instruction. Original-work licensing remains a pre-release decision;
all upstream/third-party copyright and license obligations remain in force.
