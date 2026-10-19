# Current progress — macOS Apple Silicon

Updated **2026-10-19**. First release is native macOS arm64 only; Android/Play,
Windows, Linux desktop, Intel and universal builds are deferred. Previous
Android/Xcode-missing reports are historical snapshots, not current blockers.

## What works now

**Pinned source/dependency sync has passed. Metal is installed and its previously
failed shader command passes. The full native baseline build has resumed.**
The Chromium baseline milestone is not complete: a successful build and real
window/rendering/smoke evidence are still required before product patches.

This session runs directly on Lokesh's M4 Mac, macOS 27.0.1, arm64/APFS, 16 GiB RAM.
Xcode 27.1 (27A9275) is selected at `/Applications/Xcode.app/Contents/Developer`,
first-launch check exits 0, SDK 27.0 is available. Bootstrap/build preflights pass.
About 264 GiB was initially free after Xcode; about 224 GiB remained after checkout,
packages, recovery copies, partial compilation and Metal installation. The Mac
is on AC power. Two build jobs are selected.

The source is clean at stable 155.0.8059.85,
`0e66b94549a8bd85f03fbdf189b752d6e7b63c32`, with pinned depot_tools. Final guarded
`resume-sync` exited 0 at 15:38 UTC and recorded `source_synced_no_hooks`.
The pipeline immediately started `build-baseline --jobs 2`; the first attempt
completed hooks, then stopped before compilation on a missing
depot_tools Python runtime. After that repair, GN generation succeeded and native
compilation completed 1081 steps before stopping on the missing Metal Toolchain.
The current retry has passed the Metal shader/library actions and is compiling
further native code. It requests a separate-profile launch only after a successful
full build.
A failed step stops the sequence. No product patch or GN/security bypass was added.

## Changes and actual recovery

- Verified Xcode/SDK, native host, APFS, power, memory and storage. Preserved
  Lokesh's existing source download; no concurrent/duplicate sync was started.
- Initial bootstrap exited before its success marker. Its original Terminal error
  was not captured at that time; Lokesh's subsequent screenshots confirm the
  LiteRT checkout failed because `git-lfs` was missing. They also show an earlier
  build attempt without `.gclient_entries`, before dependency sync had completed.
  Both conditions are now resolved. The waiting controller stopped safely.
- The first captured resume completed gclient sync but final tool cleanliness
  refused Finder `.DS_Store` files. Inspected all 151 Git checkouts. Added only
  `.DS_Store` to affected local `.git/info/exclude` files (tools and six dependencies),
  preserving every file and leaving tracked-source checks intact.
- LiteRT had the correct commit object but an unborn HEAD/empty index and partial
  working files. Preserved those files under `~/project-l-work/recovery/`; no reset
  or deletion. The exact-commit checkout exposed a missing `git-lfs` executable
  despite globally configured LFS filters. Installed free native Git LFS 3.8.0
  through the existing Homebrew setup (15 MB installed package).
- The mirror LFS endpoint returned HTTP 405. Configured only LiteRT's local
  `lfs.url` to the same project's official GitHub endpoint. Its required commit
  `e0dbf4d47f2e50652496479bd3bca678231b2062` then checked out successfully, with
  empty Git status. Source and DEPS pins are unchanged; global Git config unchanged.
- Added a preflight check for configured-but-missing/broken Git LFS and four
  focused regression tests. Dependency refusal messages now identify their path.
  Updated setup/status/source docs. No browser customization has been implemented.
- The first build stopped at GN with `python3_bin_reldir.txt not found`. Added
  explicit native `ensure_bootstrap` plus an executable Python probe before sync/
  build, retaining tool pin/cleanliness checks. Verified Python 3.11.8 and GN
  `2562 (cfcd774b98f3)` with the proper tool PATH. A preliminary direct invocation
  printed a background helper PATH error; its output was preserved, then corrected.
  Two additional tooling regression tests pass. Code saved in commit `4d44051`.
- The next attempt generated 35953 GN targets, compiled native arm64 objects and
  linked initial libraries. It stopped on missing Metal Toolchain at ANGLE shader
  compilation, with 1081 steps completed. Added a real Metal compiler preflight
  probe and regression coverage (38 tooling tests total). Started Apple's matching
  838.9 MB component download, which exited 0. Build 27A266a is installed; Metal
  version 32023.921 runs. The exact previously failed shader command then exited 0
  and produced a 150672-byte AIR file. Enhanced build preflight passes. The full
  build resumed with its existing output. Metal check code is commit `5d4821f`.

See [readiness/progress evidence](../reports/2026-10-19-xcode-ready.json) and
[checkout recovery notes](BUILD.md#checkout-recovery-observed-on-this-mac).
Local detailed logs/recovery copies remain outside Git.

Screenshot follow-up checked at **15:56 UTC / 21:26 IST**: Git LFS 3.8.0 runs,
`.gclient_entries` exists, and the native Siso build is active with two local jobs.
The current attempt has completed more than 2600 steps with no failure reported
at this observation. This remains partial compilation, not a completed app.
No new sync, build, reset or download was started for this follow-up.

## Verification

| Command/check | Actual result |
|---|---|
| Xcode selection/version/first-launch/SDK queries | PASS: Xcode 27.1, SDK 27.0, first launch exit 0 |
| `python3 scripts/preflight.py --mode bootstrap` and `--mode build` | PASS; memory/newer-SDK warnings retained; current build preflight includes usable Git LFS |
| `python3 scripts/check_project.py` | PASS |
| `python3 -m unittest discover -s tests -v` | PASS: 38 tooling tests after fixes; not browser tests |
| Captured initial resume | FAILED final depot_tools cleanliness on Finder metadata; preserved files |
| Exact LiteRT checkout before Git LFS repair | FAILED: missing executable, then mirror HTTP 405; preserved partial files |
| Exact LiteRT checkout with official LFS endpoint | PASS: required HEAD, empty Git status |
| Final guarded `resume-sync --allow-downloads` | PASS exit 0; clean-dependency check and pinned sync |
| First `build-baseline --jobs 2` | FAILED before compilation: missing depot Python runtime at GN; hooks/clean checks had passed |
| Native depot runtime bootstrap/probes | PASS with correct tool PATH; pinned tool tree remains clean |
| Guarded `build-baseline --jobs 2` retry | FAILED at ANGLE shader compilation: missing Metal Toolchain; 1081 steps completed, no app |
| Partial native compile/parallelism | PASS for observed object: `xcrun lipo -archs` returned arm64; actual Siso driver was offline with `-local_jobs=2`; two compiler processes observed |
| Enhanced Metal preflight | Correctly blocked missing component; PASS after actual installation |
| `xcodebuild -downloadComponent MetalToolchain` | PASS exit 0; 838.9 MB; build 27A266a installed, real compiler version probe succeeds |
| Previously failed Metal shader command after installation | PASS exit 0; output AIR file 150672 bytes |
| Full native baseline build after Metal repair | RUNNING: actual compilation, existing objects reused, Metal shader/library actions finished; completed app not verified |
| Real Chromium window/rendering/version/profile/browsing tests | NOT RUN |
| Branding/Keychain/extensions/TCC/default handler/product tests | NOT RUN |
| Signing/notarization/DMG/secure updater/website/publication | NOT IMPLEMENTED/NOT RUN as applicable |

Official Mac/arm64 build guides and SDK config were read in the exact checkout.
SDK 27 is newer than upstream's official 26.5/build 25F70. A successful full build
must establish compatibility; preflight cannot prove it. Earlier source checking
is recorded in [the dated source audit](../reports/2026-10-19-macos-source-audit.json).
No browser performance/security superiority claim or public-release claim is made.

## Current process, logs and continuation

Active pipeline: tool session **60187**, guarded build then separate-profile launch
request on success. Metal installation and shader probe completed successfully.
Earlier build/controller attempts stopped on failures; their output remains in
the append-only build log. Source and dependency sync already passed. Do not run
another bootstrap/sync/build alongside this one.

Mac Terminal, read-only progress:

```sh
tail -n 30 "$HOME/project-l-work/logs/baseline-controller.log"
tail -n 40 "$HOME/project-l-work/logs/baseline-build.log"
```

Detailed recovery/sync logs: `baseline-sync-resume.log`,
`baseline-sync-resume-2.log`, `baseline-sync-final.log`,
`finder-metadata-recovery.json`, `litert-checkout-recovery.json` in the same folder.
Expected output: `~/project-l-work/chromium/src/out/ProjectLArm64Dev/Chromium.app`.
`project-l-build.json` is written only after actual build/version/arm64 checks pass.
The component development app must stay in its output tree and is not public-ready.

The known setup blockers have been resolved. The enhanced overall preflight passes
with actual Metal/Git LFS probes. Full compilation and runtime acceptance are
pending; the milestone remains incomplete while the build runs. Keep power/network
connected and lid open; caffeinate prevents idle
sleep, not every form of suspension. Full builds may take hours on 16 GiB RAM.
After a successful build, inspect the real isolated browser, HTTPS rendering and
`chrome://version` profile/version, then complete the baseline checks from
[BUILD.md](BUILD.md) and [TESTING.md](TESTING.md). Only then introduce separate
native identity/customization patches. No purchase or public account is needed now.
