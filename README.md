# Project L Browser — macOS Apple Silicon

Lokesh's first release is exclusively a **native macOS arm64 Chromium-derived
browser**, distributed through his own website. Android/Play, Windows, Linux
desktop, Intel Mac and universal builds are deferred by the 2026-10-19 decision.
The older Android-first roadmap is superseded. No completed browser build or launch has been verified yet.

Start with [the beginner guide](docs/START-HERE.md), [current status](docs/STATUS.md)
and [build instructions](docs/BUILD.md). This session runs directly on the M4 Mac;
there is no remote Linux build requirement for this target.

```sh
cd /Users/human/Downloads/HumanBP
python3 scripts/preflight.py --mode bootstrap
python3 scripts/check_project.py
python3 -m unittest discover -s tests -v
```

Xcode 27.1 is now installed/selected and first-launch setup is complete. Native
preflight passes with SDK 27.0 and APFS. The pinned source/dependency sync has
passed. Git LFS and the additional Metal compiler are installed; enhanced native
preflight passes. The two-job baseline build has resumed after a successful shader
probe. No completed build/launch is verified. Check current status before any command.
See current status before running a command. Tools do not accept licenses for you.

## Working implementation

- Native Mac/APFS/Xcode/SDK/memory/storage preflight, with no downloads.
- Exact stable Chromium/tool pins and a native gclient checkout workflow.
- Guarded baseline build of the upstream `chrome` target, two jobs by default.
- Separate development/release-candidate GN configurations.
- Isolated baseline launch profile and build/launch provenance records.
- Focused workflow tests, hidden unfinished features and empty release catalog.

These control scripts are implemented; source sync has passed and native arm64
objects have compiled. The repaired graphics shader command passes and the full
build has resumed. A completed browser build and launch remain unverified. Tests exercise tooling, not browser functionality. No WebView, Electron,
WebKit app or simulated browser substitutes for Chromium.

The large checkout lives outside this repository at `~/project-l-work/chromium/src`.
Its native C++/Objective-C++/Views/Cocoa/GN/DEPS architecture stays intact. First
compile and launch clean upstream. Then create small reviewable native patches for
bundle identity, profile/Keychain namespaces, themes, toolbar and new-tab UI.
Central JSON contains design inputs until a native adapter actually consumes them.

See [architecture](docs/ARCHITECTURE.md), [feature matrix](docs/FEATURES.md),
[design](docs/DESIGN.md), [tests](docs/TESTING.md), [updates](docs/UPDATES.md),
[release signing/DMG/notarization](docs/RELEASE.md), [website](docs/WEBSITE.md), and
[dated official sources](docs/SOURCES.md). No public release, signing credential,
DMG, updater or website exists. Public publishing/submission still needs Lokesh's
explicit instruction. Original-work licensing remains a pre-release decision;
all upstream/third-party copyright and license obligations remain in force.
