# Current progress — macOS Apple Silicon

Updated **2026-10-19** after Lokesh explicitly changed the first release to native
macOS arm64 only. This supersedes all previous Android-first continuation steps.
Android/Play, Windows, Linux desktop, Intel and universal builds are deferred.
The earlier foundation/history remains in Git at ec78e09 and dated old reports;
it is not evidence of a native Mac build.

## What works now

Executed local Mac environment/preflight checks, project validation and focused
workflow tests. Implemented pinned native checkout/sync/build, independent baseline
profile launch and provenance capture; prepared separate non-component candidate
config and guarded local development-DMG packaging. Real download/build/launch and
DMG creation paths remain UNRUN because Xcode is not ready and no app exists.

The first executable tooling milestone is locally verified. **The Chromium baseline
milestone is BLOCKED, not complete.** No product patches, native customization,
signed app, working updater, DMG, website or public release exists.

## Actual host and blocker

- Execution is directly on the Mac: Darwin arm64, macOS 27.0.1, 10 logical CPUs,
  16 GiB unified memory; not a remote Linux/container environment.
- About 272 GiB free on the APFS Data volume at inspection; remeasure after Xcode.
- Git 2.54.0 and Python 3.14.3, Command Line Tools/SDK 27.0 are present.
- Full Xcode is not found at standard Applications locations. Active developer
  directory is /Library/Developer/CommandLineTools; xcodebuild version/first-launch
  checks fail for that reason. GN/autoninja/gclient are absent until bootstrap.
- Selected stable Mac Chromium 155.0.8059.85 SHA
  0e66b94549a8bd85f03fbdf189b752d6e7b63c32; depot_tools separately pinned.
  Source official SDK 26.5/build 25F70, declared SDK minimum 15. Current newer SDK
  has not been tested in Chromium. No x86 machine is needed/requested for this target.

## Changes this session

Replaced Android-only rules/scripts/config and active docs with Mac native scope.
Added APFS/Xcode/SDK/native-host guards, two-job defaults, pinned gclient sync and
resume markers/config hashing, clean dependency checks, native .app version/arch
provenance, isolated profile protection, release candidate config and guarded dev
DMG packager. Central proposed bundle/profile/Keychain identity stays unapplied
until baseline. Rewrote feature/design/testing/update/release/privacy/website docs.
Retired Android device tooling. Kept the patch series and release catalog empty.

## Verification

See [Mac tooling evidence](../reports/2026-10-19-macos-tooling.json),
[Mac environment](../reports/2026-10-19-macos-environment.json) and
[source audit](../reports/2026-10-19-macos-source-audit.json).

| Check | Result |
|---|---|
| Native host/APFS/resources | Measured locally; host/volume are suitable in architecture/filesystem |
| Real prerequisite CLI | BLOCKED exit 1 on full Xcode; SDK/memory warnings explicit |
| Project validator/focused tests | PASS; 31 focused tests, actual output in tooling report |
| Pinned Mac serving/tag verification | PASS against official API/tag; transient Gitiles 503 handled using an alternate exact-tag URL |
| Unsupported host/disk/download/source/profile/packaging safety guards | Focused tests pass; not browser tests |
| Documentation links/whitespace/Python parsing | Checked in final local tooling pass |
| Real bootstrap/build CLI on this host | Refuses at Xcode preflight, before creating workspace or downloading |
| Native source download/compile/window/rendering | NOT RUN |
| Product identity/Keychain/extensions/TCC/default handler/runtime tests | NOT RUN |
| DMG signing/notarization/stapling/updater/website | NOT IMPLEMENTED/NOT RUN as applicable |

No Xcode/SDK installation, license acceptance, source/toolchain checkout, Apple
credential/key creation, paid service, upload or publication was performed.
No runtime failure/skipped check has been turned into a pass.

## Exact next local action

1. Install Apple's free full Xcode from the Mac App Store; open once and review
   license/components yourself. [Beginner guide](START-HERE.md).
2. After it exists at /Applications/Xcode.app, run in Mac Terminal:

```sh
sudo xcode-select --switch /Applications/Xcode.app/Contents/Developer
sudo xcodebuild -runFirstLaunch
cd /Users/human/Downloads/HumanBP
python3 scripts/preflight.py --mode bootstrap
```

3. Share the preflight output; it rechecks space after Xcode. Do not start a large
   download on failed prerequisites. Once ready and transfer/storage are understood,
   follow [BUILD.md](BUILD.md) for bootstrap, build with two jobs and isolated launch.
4. Record real baseline window/rendering/version/smoke evidence. Then implement
   separate native identity/customization patch commits; do not brand generated
   output or call a preflight/test result a browser build.

Planning budget: 30–60 GB network (possibly more), roughly 150–220 GiB working space
for one lean output, plus Xcode and 40 GiB free headroom. Estimates are not measured
requirements/guarantees. No external drive/rental purchase is recommended now.
