# Project L Browser — macOS Apple Silicon

Lokesh's first release is exclusively a **native macOS arm64 Chromium-derived
browser**, distributed through his own website. Android/Play, Windows, Linux
desktop, Intel Mac and universal builds are deferred by the 2026-10-19 decision.
The older Android-first roadmap is superseded. No browser has compiled or launched yet.

Start with [the beginner guide](docs/START-HERE.md), [current status](docs/STATUS.md)
and [build instructions](docs/BUILD.md). This session runs directly on the M4 Mac;
there is no remote Linux build requirement for this target.

```sh
cd /Users/human/Downloads/HumanBP
python3 scripts/preflight.py --mode bootstrap
python3 scripts/check_project.py
python3 -m unittest discover -s tests -v
```

Preflight currently stops because full Xcode is missing/unselected. Command Line
Tools and SDK 27.0 exist, but they are not the verified baseline tool setup.
Install/select compatible stable Xcode as described in the beginner guide before
any Chromium source download. Tools do not install Xcode or accept licenses for you.

## Working implementation

- Native Mac/APFS/Xcode/SDK/memory/storage preflight, with no downloads.
- Exact stable Chromium/tool pins and a native gclient checkout workflow.
- Guarded baseline build of the upstream `chrome` target, two jobs by default.
- Separate development/release-candidate GN configurations.
- Isolated baseline launch profile and build/launch provenance records.
- Focused workflow tests, hidden unfinished features and empty release catalog.

These control scripts are implemented; the real source-sync/build/launch path has
not run. Tests exercise tooling, not browser functionality. No WebView, Electron,
WebKit app or simulated browser substitutes for Chromium.

The large checkout will live outside this repository at `~/project-l-work/chromium/src`.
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
