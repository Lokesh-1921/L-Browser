# Native Mac setup

Clone the private repository as shown in [README.md](../README.md). Commands here
use `~/L-Browser`; substitute your actual clone directory. The historical host
observations below refer to Lokesh's M4, not a new contributor's setup.

First release: macOS Apple Silicon only. Checked 19 October 2026. No second
computer, Docker, Rosetta or Android phone is needed for this native target.

**Update, 20 October:** the clean baseline and native Project L identity have built
and passed basic browsing checks. Project L Browser has its own default development
profile, icon, bundle ID and Keychain storage. To open it, run only:

```sh
cd "$HOME/L-Browser"
python3 scripts/product.py launch
```

Keep its component app in the build output folder. The setup steps below are for
reference; Xcode, Metal and source download do not need to be repeated on this Mac.

**For this Mac's current build, read [STATUS.md](STATUS.md) first.** Xcode is
already installed and the pinned source/dependency sync has passed. The commands
below are a reusable setup guide; do not repeat bootstrap alongside active work.

## 1. Install the full Xcode application

Open the Mac App Store, search **Xcode**, verify Apple is the developer, and install
it. You can open the listing from Terminal:

```sh
open 'macappstore://itunes.apple.com/app/id497799835'
```

Use a stable Xcode version compatible with your macOS, not a beta by default.
Apple currently lists Xcode 27.1 with SDK 27 for macOS 26.6 or later; your Mac is
27.0.1. The pinned Chromium official SDK is 26.5; the actual SDK 27 baseline build
and basic smoke checks have now passed on this Mac. Other configurations still
need their own verification. [Apple compatibility table](https://developer.apple.com/xcode/system-requirements).
Xcode is free to install; paid Developer Program membership is not needed to build
and run a local development browser. The installed app/additional components can
consume tens of GB. Avoid downloading mobile simulator platforms for this Mac-only
project. Don't remove existing files to make room without reviewing them.

## 2. Open Xcode once

Open `/Applications/Xcode.app`, review and accept Apple's license yourself if you
agree, and let the required Mac components finish. No project needs to be created
in Xcode; Chromium is built through Terminal using GN and autoninja.

## 3. Select it and check readiness

In **Mac Terminal**:

```sh
sudo xcode-select --switch /Applications/Xcode.app/Contents/Developer
sudo xcodebuild -runFirstLaunch
xcodebuild -version
xcrun --sdk macosx --show-sdk-version
xcrun --sdk macosx metal --version
cd "$HOME/L-Browser"
python3 scripts/preflight.py --mode bootstrap
```

If Xcode is installed under another name/path, use that actual `Contents/Developer`
path. The sudo password is entered locally and is not displayed as you type;
never send it here. A preflight exit code 1 means a prerequisite is still blocked.
Warnings about 16 GiB and newer SDKs are not proof of a build failure or success.

Recent Xcode versions provide the Metal graphics compiler as an additional
component. If its probe reports a missing Metal Toolchain, install it:

```sh
xcodebuild -downloadComponent MetalToolchain
xcrun --sdk macosx metal --version
```

The matching component reported an **838.9 MB download** on this Mac. This is
additional to Xcode and the Chromium source/toolchain budget. We found it missing
during the first real graphics-shader compilation; preflight now checks it before
starting work. [Apple's component instructions](https://developer.apple.com/documentation/xcode/downloading-and-installing-additional-xcode-components).
Check current status before repeating installation or starting a build.

## 4. Understand the download and storage cost

Budget roughly 30–60 GB of network downloads, possibly more after dependencies or
retries, and around 150–220 GiB working storage for a shallow checkout and one lean
development output. Xcode is additional. These are planning estimates, not measured
sizes or Chromium guarantees. Keep at least 40 GiB of free headroom for swap/temp
files. The bootstrap policy requires 200 GiB free after Xcode installation.

We measured about 272 GiB free before Xcode; a single lean build may fit, but
remeasure afterward. Keep one output initially, not debug/release/universal copies.
Do not buy an external drive yet. If space is insufficient, review usage first;
a future external checkout would need a suitably fast APFS volume.

## 5. Fetch/build only after preflight passes

Follow [BUILD.md](BUILD.md). It gives exact commands for pinned source sync,
compilation with two jobs, isolated-profile launch and a real browsing/version
smoke test. Allow an overnight window; full builds may take hours and stress this
16 GiB Mac. We will measure rather than promise quick builds.

Local development builds are not signed/notarized public releases. No paid Apple
membership or signing key is needed now. We will handle Developer ID, notarization,
DMG and secure updates after a clean baseline, identity and browser testing work.
