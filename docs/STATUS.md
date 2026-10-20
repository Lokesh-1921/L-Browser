# Current progress — macOS Apple Silicon

Updated **2026-10-20**. First release is native macOS arm64 only. Android/Play,
Windows, Linux desktop, Intel and universal builds are deferred. Older readiness
reports are historical snapshots; Xcode, Git LFS and Metal are no longer blockers.

## What works now

**The clean pinned native baseline built successfully and passed the basic
real-window browsing gate. Chromium is open with the separate development profile.**
Milestone 2 is accepted within the documented smoke-test scope. No product patches
have been applied. This is upstream Chromium, not yet a branded Project L release.

This session runs directly on Lokesh's M4 Mac, macOS 27.0.1 (26A434), arm64/APFS,
16 GiB RAM. Xcode 27.1 (27A9275), SDK 27.0 and Metal Toolchain 27A266a were used.
About 203 GiB free remained at verification. There is no active build or download.

The source remains clean at Chromium **155.0.8059.85**,
`0e66b94549a8bd85f03fbdf189b752d6e7b63c32`; depot_tools remains pinned at
`adc980f99321774eacdec2efe93308d7b23a6c12`. The build used two local jobs,
`target_cpu="arm64"`, `is_debug=false`, `is_component_build=true`, symbol level 1
and no remote execution. Siso reported **8h33m58.84s, Build Succeeded: 55669 steps**.
The build record finished at **06:05:36 IST on 20 October**. This duration is the
successful Siso attempt, not a promise for future builds or the total setup time.

## Actual evidence

See [the dated baseline report](../reports/2026-10-20-macos-baseline.json) for
checks, hashes, conditions and unrun cases. Tests used the actual native Chromium
window, disposable loopback fixtures and file/process inspection. Native
accessibility state and screenshots were inspected in the working conversation;
no personal browser data or screenshot files were committed.

| Command/check | Actual result |
|---|---|
| Native bootstrap/build preflights; Xcode/SDK/Metal/Git LFS probes | PASS; 16 GiB/newer-SDK warnings retained |
| `python3 scripts/check_project.py` | PASS |
| `python3 -m unittest discover -s tests -v` | PASS: 38 focused tooling tests; not native Chromium tests |
| `browser.validate_checkout(...)` and `gclient recurse --scm=git --no-progress python3 .../scripts/check_checkout_clean.py` | PASS: exact source/tools pins and clean root/tool/dependency worktrees after build |
| Guarded `python3 scripts/browser.py build-baseline --jobs 2` after prerequisite repairs | PASS: full native `chrome` build; arm64 executable, plist version and artifact record |
| Build/executable/DEPS/dependency-revision records | PASS: SHA-256 values match; main executable `eeb0198e12ad8a760a32b7501df6d8c1fc1004397e063aafa3f708ebeda3b50f` |
| Guarded `python3 scripts/browser.py launch-baseline` | PASS: fresh launch after native-menu quit, followed by observed window and browsing checks |
| HTTPS and identity | PASS: Example Domain rendered, site info said Connection is secure; version UI showed 155.0.8059.85 (arm64) and isolated `Default` path before/after restart |
| Navigation/input/tabs | PASS smoke: Back/Forward/Reload, local 302 redirect, live form echo, multiple tabs, close/reopen tab |
| Bookmarks/history/download | PASS smoke: named bookmark and normal fixture history observed; native 61-byte download completed and SHA-256 matched |
| Normal/private storage | PASS smoke: cookies/localStorage separated; normal values unchanged; a new private window had empty markers after closing the previous last private window |
| HTTPS error handling | PASS smoke: expired.badssl.com produced the native certificate warning; no bypass/proceed action taken |
| Mac security diagnostics | Observed `chrome://gpu`: Sandboxed=true; `chrome://process-internals/#site-isolation`: SitePerProcess. Command line had no security-bypass flags. This is not a full security audit |
| Clean quit/relaunch and persistence | PASS smoke: prior normal five-tab window manually restored with Command-Shift-T after fresh launch; normal markers and bookmark persisted |
| Disposable fixture server | PASS: root/302/download/hash and unknown-path 404 checks; loopback-only server stopped after use |
| Branding/Keychain/extensions/TCC/default handler/full browser regression suite | NOT RUN/NOT IMPLEMENTED as applicable |
| Performance/crash recovery/low-memory/interrupted downloads/full privacy/network/security qualification | NOT RUN |
| Non-component release/signing/notarization/DMG/updater/website/publication | NOT IMPLEMENTED/NOT RUN as applicable |

The main executable hash is not a complete bundle/toolchain audit or proof of a
byte-identical rebuild. The plist declares macOS 13.0 minimum, but only macOS 27.0.1
has been run-tested. SDK 27/Xcode 27.1 passed this baseline; they differ from the
pin's official SDK 26.5/build 25F70. Other configurations still need validation.

## Changes made this session

- Verified the completed build rather than starting another expensive build.
- Launched through the existing guarded script into the owned isolated profile;
  observed real browsing, native menus and clean-restart persistence.
- Added `scripts/serve_smoke.py` and `tests/fixtures/browser-smoke.html` for
  repeatable local browser checks. These are test fixtures, not browser UI.
- Corrected the Mac diagnostic instructions: `chrome://sandbox` is not registered
  on macOS at this pin. Use GPU and process-internals diagnostics with stated limits.
- Saved dated runtime evidence and linked it from the baseline verification flags.
  Updated README, build/testing/roadmap and beginner continuation instructions.
- Kept source/toolchains, logs, app, profiles and test download outside Git. No
  downstream browser patch, security bypass, key creation or publication occurred.

## Known observations and remaining limits

The component app still uses `org.chromium.Chromium`, upstream branding and
Chromium's Safe Storage namespace. The separate profile isolates browser files,
not the Keychain service identity. No credential/Keychain test was performed.
Independent app/helper/framework identity, profile and Keychain namespaces are next.

`chrome://version` uses upstream's dummy revision for non-official builds:
`build/util/lastchange.gni` selects `LASTCHANGE.dummy`. The exact Git pin, real
LASTCHANGE and artifact hashes identify this build. The upstream macOS user-agent
also contains an Intel Mac string; `lipo` and the version page confirm arm64.
Neither behavior was changed to make the smoke pass.

Runtime logs contain duplicate Objective-C class warnings for ANGLESwapCGLLayer
and CrashpadHTTPBodyStreamTransport. No crash was observed in these checks; review
them on the future non-component release candidate. Logs also show upstream Google
GCM registration attempts failing without configured service keys/accounts.
Full service eligibility and background network inventory remain public-release
gates. Do not describe this baseline as making zero background connections.

The private-window check covered first-party cookies/localStorage and closing the
last private window, not all caches or disk forensics. Restoration covered manual
previous-window recovery after a clean quit, not forced crashes or memory pressure.
Broader cases remain open in [TESTING.md](TESTING.md). No performance superiority
or public-release claim is made.

## Files, logs and exact continuation

App (keep in its output tree):
`~/project-l-work/chromium/src/out/ProjectLArm64Dev/Chromium.app`.
Owned user-data directory: `~/project-l-work/profiles/macos-baseline`;
the version page confirms its `Default` subdirectory. Chromium is left open on
Example Domain with a version tab available; test/private windows and the fixture
server are closed. A named smoke bookmark and harmless text download are retained.

Output records: `project-l-build.json`, `project-l-dependency-revisions.json`,
`project-l-launch-request.json` and `project-l-runtime-verification.json`.
Build/request records retain false runtime flags from their creation time; the
separate runtime record supplies subsequent observed passes and hashes the build
record. They are different evidence, not contradictory outcomes.

Logs: `~/project-l-work/logs/baseline-build.log`, `baseline-controller.log`,
`baseline-launch-driver.log`, `baseline-launch.log`. Historical failed sync/runtime/
Metal attempts are retained in the logs, [19 October readiness report](../reports/2026-10-19-xcode-ready.json),
Git history and [checkout recovery notes](BUILD.md#checkout-recovery-observed-on-this-mac).
No prior failure has been relabeled as a pass.

**Next local action:** use the open Chromium window for inspection. An old Terminal
`tail -f` can be stopped with Control-C; it only watches a finished log. To reopen
this baseline later, in **Mac Terminal**:

```sh
cd /Users/human/Downloads/HumanBP
python3 scripts/browser.py launch-baseline
```

No setup command or rebuild is needed now. Next implementation milestone is native
independent identity before customization. The component app is not a distributable
release; signing/notarization, standalone packaging, secure updates and full release
qualification remain ahead. No account, purchase or user decision blocks this
baseline milestone.
