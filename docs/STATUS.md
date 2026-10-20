# Current progress — L Browser

Updated **2026-10-20**. Native macOS Apple Silicon only. Android/Play, other desktop
OS, Intel and universal builds remain deferred. **The full redesign is unfinished.**
The native rail, real vertical tabs, commands, local start page and appearance studio
have compiled and received the bounded runtime checks below. No public release.

## What works now

The actual development app visibly uses the new native rail/sidebar composition,
with Chromium's real tabs and omnibox. The internal start page and studio use the
same restrained light/dark system. The baseline and branded identity were accepted
first; [baseline](../reports/verified/2026-10-20-macos-baseline.json) and
[identity](../reports/verified/2026-10-20-macos-identity.json) evidence remain separate.
[Redesign evidence](../reports/verified/2026-10-20-macos-native-redesign.json) records
exact source/build/component hashes, results, repaired failures and limits.

| Identity | Development build |
|---|---|
| App / provisional version | Project L Browser.app / 0.1.0-dev.1 |
| Bundle ID | dev.lokesh.projectl.browser.dev |
| Chromium engine / target | 155.0.8059.85 / native arm64 |
| Default profile | ~/Library/Application Support/Project L Browser Dev/Default |
| Keychain service / account | Project L Browser Dev Safe Storage / Project L Browser Dev |
| Output | ~/project-l-work/chromium/src/out/ProjectLArm64Dev |

Identity, profile and Keychain storage were preserved. Product launch uses the
native profile hook, with no user-data-dir override. Regular Chrome/Chromium data
and credentials were not imported or renamed. The app remains a component
**development** build and must stay in its complete output tree.

## Implemented native changes

- Central native design tokens in `project_l/design_tokens.h`: rail/control/tab
  geometry and neutral normal-profile frame/toolbar/tab colors. Native private,
  forced/high-contrast and custom-theme palettes keep upstream handling. Wider
  config/design-tokens.json fields remain specifications, not an installed adapter.
- A Views tool rail with actual Commands, Bookmarks, History, Downloads and Studio
  actions. No decorative/dead controls. Real upstream vertical tabs use
  TabStripModel/collection controllers, not a second list. Collapse, resizing,
  native menus, tab search and existing groups remain available.
- Native filtered browser actions on Shift+Cmd+P, including keyboard execution,
  no-results and Escape. Cmd+L/T/W/Shift+T keep upstream meanings. History/bookmark/
  search/open-tab navigation suggestions remain in the native omnibox; the action
  bubble does not replace those providers.
- Local normal-profile start page using Chromium's existing internal WebUI and
  custom-link backend. Native search classification accepts HTTP/HTTPS navigation;
  ordinary websites receive no privileged appearance API. Private/guest pages
  exclude the normal studio; extension NTP overrides stay upstream.
- Unified studio opened directly by the native rail: system/light/dark, accent,
  neutral reset, width 224–400 points, clock/destinations, local PNG/JPEG/WebP
  wallpaper, appearance reset and six-field versioned appearance import/export.
  Validation runs before applying any imported fields, then again across Mojo.
  Wallpaper/browsing data/credentials/shortcut URLs are excluded from exports.
- Changes save immediately. Cancel restores the opening snapshot while the page
  stays open; navigation/crash rollback is not transactional. Wallpaper is local
  internal-origin storage, limited to 2 MiB and 4096 pixels per axis. No remote
  wallpaper/widget/feed integration was added.

The old quick appearance bubble was removed after integration; the rail now opens
one full studio. Native origin/certificate/permission UI, sandboxing, site isolation,
Keychain and encryption backends remain Chromium's, with no bypass flags.
See [design](NATIVE-REDESIGN.md), [architecture](ARCHITECTURE.md) and
[feature matrix](FEATURES.md) for the exact scope.

## Source, checkpoints and builds

Both repositories are on `codex/l-browser-native-redesign`; checkpoint branches
`checkpoint/before-native-redesign-20261020` preserve the previous commits. The
complete prior branded output is retained through APFS copy-on-write in
`out/ProjectLIdentityCheckpoint-20261020`; a private pre-redesign profile backup is
under `~/project-l-work/recovery`. Original upstream output remains separately
preserved in `out/ProjectLUpstreamBaseline`. No files/profile/history were discarded.
The checkpoint app copy alone was unregistered from Launch Services to remove
bundle-selector ambiguity; its bytes remain intact and primary app registration
was retained.

Pinned base: `0e66b94549a8bd85f03fbdf189b752d6e7b63c32`.
Pinned depot_tools: `adc980f99321774eacdec2efe93308d7b23a6c12`.
Final native source: `cdc16c15be97949e1b15243c1dde9eca60f4beb6`.
All **18 ordered patches** (four identity/artwork, then native UI/internal-page
integration and repairs) are exported with hashes and exact full trees in
patches/series.json. Index-only replay from the pin matched every intermediate
recorded tree. The working native checkout is clean. Authoring copies under
assets/start exactly match compiled native resources.

Builds reused the existing output on the M4/16 GiB Mac, macOS 27.0.1, Xcode 27.1,
SDK 27.0, with two local jobs and no remote execution. No new checkout or toolchain
download was started. The SDK is newer than the pinned official-build SDK; actual
build success is evidence only for this tested configuration.

| Build point | Actual incremental result |
|---|---|
| Initial native rail/type/delegate/container integration | PASS after repairs: 2m19.97s / 50 steps |
| Local start/studio + native singleton API integration | PASS: 37.92s / 14 steps |
| Theme popup lifecycle repair | PASS: 31.04s / 4 steps |
| Studio route/file-selection repair | PASS: 24.59s / 17 steps |
| Private studio boundary | PASS: 21.52s / 3 steps |
| Final native studio focus repair | PASS: **22.38s / 3 steps** |

Durations are incremental Siso observations, not full-build promises or performance
benchmarks. Private logs remain in `~/project-l-work/logs/redesign-*.log`.

Failures were retained and repaired in separate commits: complete C++ type headers,
current bubble ownership APIs, bounded native containers, strict TypeScript record
access, WebUI type imports and the actual pinned singleton API. No warnings, lint,
static-analysis or security checks were suppressed. GN formatting and source
whitespace checks ran; the downloaded compiler package had no clang-format binary.

A real theme-change crash occurred while omnibox suggestions were open. The fix
closes the popup via its existing native OmniboxPopupCloser owner before regenerating
the themed frame; upstream popup-state validation remains enabled. Further runtime
checks found and fixed studio reopening and keyboard-focus takeover. One launch
reported an unclean prior exit during development; its cause is unestablished.
Subsequent explicit native-menu quit, normal exit metadata and restart passed.
Repeated crash/session testing is still required.

## Observed verification

Checks span intermediate integration builds and the final focus-fixed artifact;
the dated report identifies reused unchanged-code observations. They are bounded
smoke checks, **not** complete TAB/MAC/A11Y/PRIVATE/EXT security qualification.

| Check | Actual result |
|---|---|
| Project validator | PASS: `python3 scripts/check_project.py` |
| Tooling tests | PASS: 50 Python tests; not native Chromium browser_tests |
| Appearance parser | PASS: 25 cases, including bounds/types/versions/unknown/duplicate/escaped-duplicate/oversize |
| Reproduction/source hygiene | PASS: all 18 patch trees replayed; authoring bytes match native files; native history whitespace checks and clean worktree |
| Version/profile/flags | PASS final version UI: 155.0.8059.85 arm64, own executable/profile, no insecure flags or user-data-dir override |
| Browsing/site information | PASS final HTTPS rendering and start-page navigation; native example.com Connection is secure / site-data / site-settings bubble accessible |
| Internal URL boundary | PASS final: start-page `javascript:void(0)` refused, visible explanation, internal page retained |
| Tabs | PARTIAL: creation/closure/reopen, real pin/unpin/context menu, collapse/expand, native Move Tab → New Window retained page state. Coordinate drag attempts did not establish reordering; drag/detach/merge and large lists unverified |
| Commands | PASS bounded: filter/Enter executes native action, no-results, Escape focus restoration and shortcut while sidebar collapsed |
| Studio focus | PASS final: native rail opens and reopens studio; selected radio receives focus; Escape returns page button; keyboard traversal reaches all controls |
| Appearance | PASS bounded: light/dark, width, clock, Cancel snapshot restore, Keep; persisted values across clean restart. System choice exposed through native ThemeService; OS-setting change matrix unrun |
| Local wallpaper | PASS final: original PNG file-picker/decode/preview/Keep/clean restart visually persisted; remove worked. Full malformed/oversize/excess-dimension GUI matrix unrun |
| Import/export | PARTIAL: valid six-field import applied; extra history field refused without changes; downloaded export contents exactly verified. Parser matrix passes; full native/UI fault matrix unrun |
| Window layout | PARTIAL: final wide 3496×2260 and narrow 1750×2260 Retina captures fit, including studio. Native Fill/Move & Resize, earlier fullscreen enter/exit observed. Traffic lights present in AX; dragging/short heights/mixed-display behavior unqualified |
| Private window | PARTIAL: native Incognito title/indicator/page and no normal studio action observed. Full isolation on final artifact not rerun; earlier identity evidence remains separate |
| Bookmarks/download access | PASS final: native rail opens real manager; named identity bookmark persisted in Other Bookmarks. Commands opens real Download History with prior fixture/export. Interruption/resume not retested |
| Clean restart/session | PASS bounded final: menu quit exited, profile exit_type Normal, fresh launch without restore warning, Shift+Cmd+T restored prior two-tab window |
| Keychain | Namespace retained; metadata-only own service/account lookup passed without requesting/printing secret. Password/passkey/lock/deny/signed upgrades unrun |
| Contrast | Default token luminance ratios: text/surface 14.68:1 light, 12.68:1 dark; accent/surface 5.43:1 light, 8.47:1 dark. Not a full rendered/custom palette/a11y audit |

The command-bubble capture has a window-union sizing artifact; its visual
qualification remains open despite the observed action/focus behavior.
Actual captures remain ignored under `reports/local/redesign/`: final light/dark,
studio, collapsed sidebar, commands, narrow layout and wallpaper restart. They were
visually inspected. An earlier clipping capture is retained as a failed observation;
final narrow captures fit. CUA window/menu timing complicated some observations;
no unchanged/failed UI action was relabeled as a pass.

## Remaining work and release blockers

**Named spaces, density/typography choices, toolbar action selection, right-hand
sidebar, configurable command shortcut and dedicated focus mode are unimplemented.**
No placeholder controls were exposed for them. Upstream groups remain ordinary
groups within a profile, with no account/cookie isolation claim. Spaces must follow
core tab drag/detach/restoration acceptance and use the actual tab model; persistent
assignment/selected-space migration needs tests before controls appear.

Full shortcut editing/reorder QA, VoiceOver, high contrast/reduced transparency,
IME/trackpad/mixed display, extension popups/API compatibility, permission/TCC
prompts, malformed wallpaper UI cases, crash/low-memory/session recovery, password/
passkey/Keychain lifecycle, network inventory and performance measurement remain
NOT RUN. No superiority or complete security/privacy/accessibility claim is made.

The component build still emits duplicate Objective-C class warnings for
ANGLESwapCGLLayer and CrashpadHTTPBodyStreamTransport. Investigate on the future
standalone candidate. Upstream Google sign-in/sync/search/AI/protection-service
entry points remain; accounts/keys/eligibility, DRM and proprietary codecs are not
configured or promised. Remove or integrate truthfully before public release.
Only macOS 27.0.1 is run-tested; plist minimum macOS 13.0 is not a qualification.
Non-official revision display and Intel-style UA follow upstream conventions.

No Developer ID/signing keys, non-component release, notarization/stapling, DMG,
verified updater, public app/download site or release was produced. Chromium and
third-party licenses/notices remain intact. Lokesh's original code/artwork retains
the scoped all-rights-reserved notice. No repository push or publication was made
for this redesign task.

## Repository history

The private repository was prepared and pushed normally before redesign:
`https://github.com/Lokesh-1921/L-Browser.git`, main prepared commit
`92e367f0d6eb212a87a4188d523e956afb569239`; status follow-up `5c37351`.
Existing history and private visibility were preserved. Earlier preparation audited
13 commits/235 reachable objects, found no credential-pattern matches or oversized
blobs, and captured all then-existing native changes. No automatic history rewrite
or new reuse license grant occurred. The redesign is committed locally on its
separate branch, with binaries/profiles/toolchains/private reports excluded.

## Exact continuation

The running app can be explored now. Open **Shift+Cmd+P** for browser actions or
use the rail's **Appearance studio**. To reopen on Lokesh's existing Mac:

```sh
cd /Users/human/Downloads/HumanBP
python3 scripts/product.py launch
```

No setup/download command is needed. For later native edits, quit the app first,
commit/export the next ordered patch, then run
`python3 scripts/product.py build --jobs 2` and launch. See [testing](TESTING.md) and [patch reproduction](IDENTITY.md#reproduce-from-a-fresh-clone).
Next acceptance work: real tab drag/reorder/detach, narrow/short native windows,
permission/extension popups and accessibility; then persistent named spaces. The
full requested redesign remains active work, not a finished release milestone.
