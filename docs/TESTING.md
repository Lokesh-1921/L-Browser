# Native Mac browser verification

The pinned baseline passed the basic native launch/browsing gate on 20 October
2026: see [actual results and limits](../reports/verified/2026-10-20-macos-baseline.json).
BASE-01 passed within the recorded diagnostic scope. NAV/TAB/REST/DATA/PRIVATE/TLS
have partial smoke coverage, not full-case passes. Coverage beyond the explicitly
recorded baseline and identity checks remains NOT RUN.
The native identity slice also passed: [identity/Keychain evidence](../reports/verified/2026-10-20-macos-identity.json).
It adds bounded KEYCHAIN/PROFILE/MAC identity checks: 10 bundle IDs/executable
architectures, native default profile, real Keychain item metadata, encrypted-cookie
storage and clean-restart decryption. Saved-password/lock/deny and signed upgrades
remain unrun. Tool safety tests (50 passing) are separate evidence. For each
case record product/Chromium version/SHA, app/artifact hashes, macOS/hardware/RAM,
SDK/build type, profile, settings, steps, expected/actual, pass/fail/blocked and
sanitized logs/screenshots. Use disposable accounts/files; keep private captures in
ignored reports/local/. No personal profiles or credentials in Git.

| ID | Required real behavior |
|---|---|
| BASE-01 | Launch pinned arm64 Chromium from output tree; render HTTPS; inspect chrome://version, isolated path and actual sandbox diagnostics; existing browsers coexist |
| NAV-01 | Omnibox/search/back/forward/reload/stop/home, redirects, popup policy, disposable login/logout; accurate cross-origin display |
| URL-01 | Malformed/Unicode/punycode/huge URL, invalid ports, file/data/javascript/chrome and custom schemes, unsafe external-app fallback; no arbitrary launch/data disclosure |
| TAB-01 | Multiple tabs/groups/pins/search/recently closed, drag/reorder/detach/merge, close/reopen, keyboard/focus and profile ownership |
| REST-01 | Quit/relaunch, crash recovery, force quit and low-memory/process death; actual data-loss/restoration limits; private state not restored as normal |
| DATA-01 | Bookmarks/folders/history, time-range/site-data clear, settings persistence, downloads with redirects/cancel/interruption/Range resume/content hashes |
| PRIVATE-01 | Normal/private cookies/localStorage/cache separation; close last private window/restart; downloads/bookmarks can persist and privacy limits explained |
| PROFILE-01 | Multiple upstream profiles, switch/close/delete, default profile protection, workspace/dev profile separation; no overwriting Chrome state |
| KEYCHAIN-01 | Disposable credential save/read/restart/change/delete, Keychain consent/lock/deny, independent item namespace and signed upgrade access; no mock backend |
| PERM-01 | Camera/mic/location prompts at site and macOS TCC levels, deny/revoke/restart, correct origin; Terminal versus Finder-signed app attribution recorded |
| FILE-01 | Native file picker/upload/save/download dialogs, cancel/grants/MIME, insufficient disk and duplicate names; safe downloaded-file open/quarantine behavior |
| MAC-01 | Native menus and validation, Command shortcuts, trackpad scroll/back/zoom, text input/IME, window resizing/tabs/spaces, fullscreen, Retina/external displays |
| A11Y-01 | VoiceOver/full keyboard access/focus/contrast/text scaling/reduced motion; all exposed themes and density choices |
| EXT-01 | A documented set of extensions/APIs, install/update/remove/permissions, normal/private access, toolbar and profile behavior; store/provider eligibility separately verified |
| DEFAULT-01 | Native default-browser consent/register/decline; HTTP/HTTPS and file handlers; external links open correct app/profile; no silent reassignment |
| CUST-01 | Every visible appearance/toolbar/NTP setting works, previews/cancels/applies/persists/resets; origin/warnings/private state remain clear |
| PREF-01 | Valid import, wrong/unknown versions/types/keys, duplicates/oversize/truncation/malicious paths; full validation before atomic apply, no sensitive fields |
| TLS-01 | Valid HTTPS and controlled expired/self-signed/hostname-mismatch fixtures produce expected warnings without bypass flags |
| SAFE-01 | Authorized protection provider's harmless test fixtures, real warning/endpoint behavior and clear failure mode |
| NET-01 | Clean start/idle/search/browse/private/permissions/extension/component/list/update traffic inventory; sanitized captures, no speculative 'zero telemetry' claim |
| UPDATE-01 | Signed old→new branded app, profile migration, Keychain continuity, metadata/artifact signature failures, replay/downgrade/expired feed, interrupted update and recovery on safe engine |
| RELEASE-01 | Non-component app works outside build tree; all shipped Mach-O slices arm64, plist/minimum OS, identifiers/entitlements/permissions; DMG mount/install/signature/notary/staple/Gatekeeper on clean machine |

The baseline used the real native app and disposable loopback fixtures in
`tests/fixtures/browser-smoke.html`, served by `scripts/serve_smoke.py`. Native
accessibility state and screenshots in the working conversation supplied runtime
evidence; generated fixtures or process creation alone did not count as passes.
Checks included first-party normal/private cookies/localStorage, a completed
download verified by SHA-256, a certificate warning without proceeding, and manually
restoring the prior normal window after a clean quit/relaunch. Crash recovery,
private-cache forensics, interrupted downloads and full security testing remain open.

On this Mac pin use `chrome://gpu` and `chrome://process-internals/#site-isolation`
for diagnostic observations. `chrome://sandbox` is not implemented for macOS.
The observed Sandboxed=true and SitePerProcess labels do not establish a full
sandbox/site-isolation audit.

## Automation and performance

Discover actual native unit/browser test targets using GN on the selected source,
then extend relevant existing upstream tests for changes. Do not invent a universal
test target. Keep targeted regression cases for preference migrations, off-record
writes, URL/intent handling, profile/workspace restoration and any blocker/updater.
Run relevant presubmit/static-analysis checks rather than disabling them.

Short component-build scene CPU samples are recorded in the dated reports; a full
release-quality performance suite remains unrun. Compare like-for-like non-component configurations,
macOS/RAM/power/thermal/network settings, profile/page/tab set and measured repeats.
Report cold/warm startup separately, at least ten samples with median/p95/failures,
UI-ready versus page-ready, process-tree memory/pressure/swap at idle/5/20 tabs,
scroll/input frame behavior, session restore and interrupted-download hash/throughput.
Capture Activity Monitor or suitable system traces and raw samples. Component dev
builds are not fair performance comparisons with released browsers. Never claim
superiority without repeatable data and conditions.

Baseline needs BASE-01 plus navigation/tab/private/data smoke. Public release needs
all applicable gates, actual service/license eligibility and a safe update drill.
Mac signing, minimum supported macOS and Keychain/TCC must be tested on the real
release candidate; local unsigned/ad-hoc behavior does not establish public behavior.


## Native redesign regression slice

The dated redesign report records partial TAB/MAC/CUST/PREF coverage separately
from identity evidence. On the existing checkout:

```sh
python3 scripts/check_project.py
python3 -m unittest discover -s tests -q
"$HOME/project-l-work/chromium/src/third_party/node/mac_arm64/node-darwin-arm64/bin/node" tests/appearance_schema_test.mts
python3 scripts/product.py build --jobs 2
python3 scripts/product.py launch
```

Quit the actual app through its native menu and confirm it exited before updating
component binaries. Reuse the existing output; no fresh source download is needed.

- Exercise Cmd+T/L/W/Shift+T and ⇧⌘P in expanded and collapsed sidebar states.
  Confirm real tab titles, pin/unpin/context menu, drag order and detach/merge.
- Open the studio from the native rail twice. Keyboard focus belongs in the studio;
  Escape cancels and restores focus. Test theme changes with omnibox suggestions
  open: no crash, popup-state check remains enabled, origin/security still visible.
- Preview light/dark/system/accent/width/clock/destinations; Apply and cleanly restart.
  Verify values, then preview and Cancel. Preview different native theme/action order,
  then close the tab or navigate away: restore the opening native snapshot. Crash
  recovery during preview is not journaled and must not be claimed.
- Check all three presets, density, sidebar collapse, bookmarks toggle, native
  action selection/order/labels and content corners. Enter Edit layout; verify the
  highlighted native zone, palette, Earlier/Later/Remove and keyboard operation.
  Preserve unrelated pinned actions and order on Cancel. Try two Customize tabs:
  only one preview may own a profile. Check wide/narrow/multiple/private windows.
- Import valid v1 and v2; v1 must retain newer layout choices. Refuse unknown,
  duplicate, version, type, action, range and oversize inputs before applying fields.
  Inspect v2 export for the exact 15 allowlisted fields. Wallpaper, shortcut URLs,
  browsing data and credentials must not be present.
- Test local wallpaper choose/remove/Cancel/Keep/restart and malformed/oversize/
  excessive-dimension files. Verify new-tab search/navigation and real shortcut
  edit/reorder. Test narrow windows, native full screen and multiple windows.
- Private windows must stay unmistakably private and exclude the normal studio.
  Recheck real permission bubbles, downloads/bookmarks, extension popups, VoiceOver,
  increased contrast, reduced motion/transparency and mixed-display Retina behavior.

A successful compiler or parser test is not a substitute for any unrun GUI case.

The local [popup fixture](../tests/fixtures/extension-popup/README.md) is available
for a bounded no-permission extension popup/focus check. On23October the preserved
155 product passed keyboard popup checks in collapsed/focus/narrow/fullscreen and
both split/stacked panes; Escape restored the corresponding split input. Private
access remained off, and the own fixture was removed with Developer mode restored.
[Evidence](../reports/verified/2026-10-23-extension-layout.json) records scope and
failed attempts. This does not qualify other extensions, VoiceOver, update routes,
privileged extension APIs or156. Source presence alone is never a pass.

## Native spaces regression checks

Use the existing development profile and `python3 scripts/product.py launch`.
This now preserves startup/session behavior. For an explicit web smoke tab use
`python3 scripts/product.py launch --url https://example.com`. Do not repeat setup.

1. Open Spaces (ellipsis in the utility rail); create a named space with an icon
   and accent. Cmd+T must add a real tab to its native group.
2. Switch to All tabs, select a current unpinned tab, choose a target in Spaces
   and Move current tab here. The moved page must stay active in the target group.
   Moving across windows uses upstream tab/window actions; the manager does not
   steal a tab from another window.
3. Rename/reorder; quit cleanly and relaunch without `--url`. The selected space
   must reopen. A new window must retain its own tabs; choosing an already-open
   space must activate that group's existing window.
4. Remove space: its tabs/group must remain reachable in All tabs. Use current
   group can register it again. Moving the last tab out must preserve that tab;
   reactivating the empty space should open one start tab. Do not accept permanent
   group-deletion prompts on user data as part of an automated smoke check.
5. Begin Customize, preview a theme, switch spaces/windows, and use the native
   Customize rail action. It must return to the original preview; Cancel must
   restore the applied appearance. Private windows must not expose persistent spaces.
6. Collapse/expand with Shift+Cmd+L, check narrow/fullscreen layouts and native
   site identity. Test long names, >6 spaces, pinned/audio tabs, native drag and
   VoiceOver separately; source/schema checks are not those runtime passes.

## Command search, shortcuts and focus checks

Use the existing development profile only. Cmd+Shift+P is the default command
search binding; the rail button remains reachable after a custom binding. Search
supports up to eight results per provider, with All/Tabs/Bookmarks/History/Actions native category buttons. History queries run only after nonempty typed input.
Use Tab to focus a category and Space to select it. Verify actual title/URL matches and category isolation; a result cap is not an
exhaustive history browser. Saved-page links open a new foreground tab. Existing
tabs activate their real current window/group rather than making a copy.

- Search an open HTTPS page, an existing bookmark and a visited page. Use Up/Down,
  Return, Tab and Escape; check the chosen target and dismissal focus.
- Close or move a target while a query is open, then execute: stale tab results
  must not reopen a cached URL. Rapid query edits must not mix history responses.
- Open a private window: search includes only its private-profile tabs/actions,
  with no normal saved-page history/bookmark suggestions. No service queries
  or preference writes for those providers should run in private/guest mode.
- Open Keyboard shortcuts from the rail or command search. Filter the reference
  list. Change command search/focus using Cmd + Shift and/or Option + a letter.
  Reject duplicates, malformed strings and established menu/browser bindings.
  Apply saves both; Cancel/close does not save un-applied edits. Reset defaults
  is an explicit immediate restoration. Check restart and another normal/private
  window. Private editing is disabled; original-profile bindings remain usable.
- OS-level custom shortcuts and non-US keyboard layouts require separate checks.
  The validator checks the current native app menu and Chromium's established
  mappings; it does not claim to inspect every macOS symbolic hotkey/service.
- Toggle focus mode using the rail or default Cmd+Option+Shift+X. Tabs should hide,
  while the rail, actual site identity/security and navigation remain available.
  Exit restores the sidebar's saved width/collapse state. Verify Cmd+T/L/W,
  spaces, multiple/private windows, fullscreen, narrow windows and Customize.
  Focus layout is temporary per window and starts off after a fresh launch.

The exact native shortcut grammar header can be checked without linking Chromium:

```sh
xcrun clang++ -std=c++20 -Wall -Wextra -Werror \
  -I "$HOME/project-l-work/chromium/src" tests/native_shortcut_parser_test.cc \
  -o /tmp/l-browser-shortcut-parser-test
/tmp/l-browser-shortcut-parser-test
```

That executable checks input validation only; runtime evidence belongs in the
separate verified report and STATUS. Do not substitute it for native GUI checks.


## Native split integration regression

Use `tests/fixtures/split-view/README.md` and an owned disposable profile; do not
change startup policy or crash the real development profile. Cmd+Shift+P exposes
New split view, Switch split layout, Focus other split pane and Separate split into
tabs. Native tab/link/Arrange menus remain the full upstream controls. Confirm a
command's matching result is visible before executing it; popup deactivation can
invalidate automation targets. Observe actual completion before the next action.

Test two independent inputs/URLs, focus and Cmd+L/back/find, both layouts/divider,
separate with both documents retained, existing-tab choice and explicit link menu,
normal/private, correct requesting-origin permission denial, local download bytes,
page fullscreen/exit and explicitly configured full-session restart. Saved groups
and full-session restoration have different guarantees. Inactive-page AX activation,
VoiceOver, extensions, media/capture, cross-window moves and broad recovery remain
open; see the dated evidence instead of inferring passes from this checklist.


## Widget editor / appearance v4

From this repository root, with Node 26.0.0 (the tested local runtime):

```sh
node --experimental-strip-types tests/widget_layout_test.mts
node --experimental-strip-types --import ./tests/register_ts.mjs tests/widget_editor_test.mts
node --experimental-strip-types --import ./tests/register_ts.mjs tests/appearance_schema_test.mts
node --experimental-strip-types tests/flow_scene_test.mts
node --experimental-strip-types tests/local_video_test.mts
node --experimental-strip-types tests/flow_timer_test.mts
python3 -m unittest discover -s tests
python3 scripts/check_project.py
```

The scoped test-only import hook resolves production TypeScript modules without
emitting browser assets. GN still compiles the actual browser resources normally.
Geometry/history checks do not establish native input, rendering or accessibility.

In an owned normal test profile, use Arrange widgets. Drag both titles/corners;
check keyboard arrows on titles/corners, click alternatives, selected widget,
Undo/Redo and Cmd+Z/Shift+Cmd+Z. Lock must disable spatial edits and persist through
Apply/restart; unlocking remains reachable. Restore layout must be undoable. Cancel
restores opening geometry; closing an unsaved editor tab must roll back in another
existing start page. Verify narrow stacking without saved-coordinate changes,
light/dark, native HTTPS navigation and absence of normal widgets in private pages.
Export v4: exactly 28 fields, no timer contents/media/private data. Invalid widget
values must reject before preview; v3 import must retain newer sizes/lock.

Capture real screenshots. Full VoiceOver, multiple displays, OS contrast/motion,
crash rollback and extended pointer-device qualification remain separate gates.


## Local notebook

Run `node --experimental-strip-types tests/notebook_model_test.mts` and
`node --experimental-strip-types tests/appearance_color_test.mts` from this root.
These do not establish IndexedDB or native accessibility behavior.

Use only an owned disposable profile for notebook contents. Save note/task fixtures,
complete/reorder/remove tasks, clear and save, then restore a previous version and
save again. An unsaved Escape/Close must retain the editor; native tab closure must
warn. With two tabs, keep one dirty and save the other: review the conflict without
losing either draft/version. Check Use latest / recover draft and explicit replacement.
Restart and inspect actual contents/order. A second profile must remain empty;
private windows/direct internal URL must not expose this normal-profile notebook.
Test an aborted real transaction and malformed/future record only with reversible
disposable fixtures; retain raw content, disable writing and restore test data afterward.
Capture light/dark/narrow and inspect focus. Full quota/eviction/power-loss/VoiceOver
qualification remains separate. No personal notes belong in evidence or source control.

## Optional notebook widget / appearance v5

Run `node --experimental-strip-types tests/notebook_refresh_test.mts`, the notebook
model checks and existing widget/appearance checks above. Five production refresh
regressions exercise late responses, retired reads/errors and visible resumption.
The geometry suite now covers three widgets (615 checks), controller suite 18 and
appearance suite 90, including v1–v5 migration and rejected private-content fields.

In an owned profile: Customize → Widgets → Local notebook → Apply. Save a note/task
fixture in the existing editor. Verify compact preview, another tab's save after
switching, hide/preview-Cancel/re-enable without data loss, pointer and keyboard
resize, lock/history, Cancel and normal restart. Arrange widgets must focus its
selector. Export v5 has exactly 33 allowed fields; native v4 GUI import must retain
notebook visibility and all four geometry fields. Recheck private windows, narrow
layouts and light/dark, and keep OS VoiceOver qualification separate from AX labels.
No notebook contents or raw screenshots are source inputs.

## Protection engine seam and filter-data contract

Run `python3 -m unittest discover -s tests -p test_protection_fixture.py` (8 tests)
and `python3 -m unittest discover -s tests -p test_filter_pack.py` (11). Follow
[the fixture instructions](../tests/fixtures/protection/README.md) only in an owned
profile. Baseline must first allow all controlled requests. Then inspect actual
received labels with the original DNR fixture: normal network run 9→3 labels,
worker fetch 1→0, generated/cache responses still200. Client errors/load events alone
are insufficient proof. The compiled six-rule fixture must preserve these outcomes.
Match a resource path as a main frame and verify navigation is not blocked; verify
the test extension is absent from private mode. Cleanup worker/cache, remove fixture
and restore Developer mode before closing. Never call this a shipped blocker,
network/privacy completion, cosmetic filtering, maintained lists or a performance test.

## Engine freshness checker

`python3 -m unittest discover -s tests -p test_upstream_freshness.py` covers
numeric ordering, duplicate/zero rollout rows, missing/unknown status, invalid
metadata, response bounds and exit-code behavior. On 22 October the online command
returned **2** for newer active releases despite the unchanged pin still matching
its official tag. This is expected attention, not an infrastructure failure.
No native rebuild is appropriate for this standalone metadata check. Candidate
156 clean baseline, patch port, build and runtime regression checks remain unrun.

## Browser-owned protection identity

`python3 -m unittest discover -s tests -p test_protection_identity.py` validates
public encoding/hash/ID/policy and rejects changed keys, extra secret-path fields
and wrong purpose/schema. OpenSSL checks the public SPKI. No private key is read
by tests or builds. `python3 scripts/protection_identity.py` prints only the native
public header; compare it to the patched `project_l/protection_component_identity.h`.
The project validator checks the public record. No public-signing key is generated.

Native0078 built with two jobs (19.05s/4 steps). In owned-profile
`chrome://extensions-internals/`, inspect only our component's own ID/status and
permissions, not user extension data. It remained enabled at the same ID after
normal quit/restart. With zero rules, the loopback request fixture reached all9
labels in normal/private windows. No private filtering, counter, real-site blocker
or performance pass is inferred. No protection controls are shown yet.

The filter CLI additionally has a growth-race regression: it reads at most4MiB+1,
then rejects oversize rather than trusting a previous stat. Invalid UTF-8 and IO
failures return1 with no rule output; unsupported-format reports still return2.
All13 focused filter tests pass. This is input handling, not new filtering coverage.

`python3 -m unittest discover -s tests -p test_patch_candidate.py` runs five
isolated-Git safety cases for candidate assessment. It creates only temporary test
repositories, preserves the real index/worktree, and never downloads sources.
Actual active155-base assessment reproduced the reviewed78-patch product tree;
candidate156 assessment stopped at the first branding-patch context conflict.
A virtual apply is not a build.

## Engine update staging guards — 23 October

Nine `test_engine_update.py` cases cover candidate/state ownership, separate SDK
policy, download acknowledgment, space refusal, concurrent lock, atomic owner-only
state, wrong/dirty source and running-operation refusal. Six
`test_checkout_transition.py` cases distinguish expected unstaged dependency commit
transitions from staged/source changes; check children independently; reject
inventory code, traversal and symlink escape. Default cleanliness remains strict.
The actual direct inventory checked151 existing Git roots and reached explicit
sync. The build-lock ordering case confirms a waiting build cannot acquire the active
sync lock early. Candidate sync subsequently completed; clean compilation is active,
with launch/port pending. These are separate from the Python checks. The first
transition refusal and stopped GCS-downloading precheck are
retained as failed/interrupted attempts, not relabeled as passes.


## Profile/private storage boundary — 23 October

Follow [the owned loopback fixture](../tests/fixtures/profile-isolation/README.md).
Seven automated cases test Host/Origin boundaries, bounded mutation, fixed assets,
CSP and exclusion of arbitrary cookie values; they do not prove browser isolation.
Actual native155 checks used two new local profiles, mock session labels and an
explicit popup. Cookie/local/IndexedDB/cache/worker markers stayed separate, private
markers disappeared after all private windows closed, and both normal contexts
persisted through normal quit/restart. Scoped cleanup was checked in both profiles
without purging directories. Regular browser data was never read or changed.
[Evidence](../reports/verified/2026-10-23-profile-isolation.json) lists limits,
including unqualified passwords/extensions/permissions/network state and startup
navigation timing. The concurrently compiling156 baseline is not covered.

The same fixture now has an explicit HTTP Basic challenge. Ten server safety tests
pass, including exact public dummy credentials, Host rejection, no credential echo,
no cookie mutation and fixed challenge scope; all124 Python checks, JS syntax and
project validator pass. Actual155 native sign-in dialogs and page results verified
alpha/beta separation, explicit popup inheritance, private isolation/disposal, and
fresh challenge after normal full-process restart. Cancel gives an unauthenticated
result. No real account, password save, regular profile access or security bypass.
[HTTP-auth evidence](../reports/verified/2026-10-23-profile-http-auth.json) records
these observations separately from automated checks. Auth cache is not cleared by
the fixture's storage cleanup button. OAuth/client certificates/proxy auth and
broader network or credential-store qualification remain open.


## Candidate launch gate — 23 October

`python3 -m unittest discover -s tests -p test_candidate_launch.py -v` runs eight
filesystem-backed guard tests: partial/wrong/changed builds, actual architecture
probe result, owned profiles and symlink refusal, duplicate process refusal, and
request records that explicitly leave runtime acceptance false. Process creation
is mocked; no native build or browser is claimed by these tests. All121 Python
checks plus project validator pass. An actual `engine_update.py launch` attempt
while the existing156 build holds its lock returned1 (already running), preserving
update state and creating no profile/browser. Successful156 launch remains pending.


## Download recovery boundary — 23 October

The [fixed loopback fixture](../tests/fixtures/downloads/README.md) adds paced
attachments, a deterministic truncated response and Range/validator support.
Seven server safety/semantics checks and all131 Python checks pass; these are
separate from actual native observations. On preserved155, automatic recovery,
Pause/Resume, Cancel, history search, Reveal in Finder, normal-history restart
persistence and private-entry disposal were observed. Both completed8MiB files
matched the fixed SHA-256; cancel left no completed/partial file. Native quarantine
attribute names were present; files were not opened/executed. Private downloaded
files remain on disk, and private Downloads can show normal download history.

The browser retried the truncated response with a full request from byte zero;
this does **not** qualify browser byte-range continuation, even though fixture
Range reconstruction tests pass. Broader transport/validator/restart/disk/security
cases and156 remain open. See [actual evidence](../reports/verified/2026-10-23-download-recovery.json).


## Filter compiler syntax guards — 23 October

Actual before/after probes against the preceding compiler revision reproduced
conditional-branch merging (2 emitted rules), control-separator splitting (2),
and DNR-forbidden wildcard-domain acceptance (1). All now reject the whole input.
Four new regression cases cover directives, control separators, forbidden anchors
and CLI refusal without partial rules;17 focused/135 total Python tests and project
validator pass. Original six checked fixture rules still reproduce byte-for-byte
as JSON data. This developer compiler change needs no native rebuild or repeat of
unchanged browser rules. Production list installation/UI and native156 qualification
remain incomplete. See [sanitized evidence](../reports/verified/2026-10-23-filter-syntax-guards.json).


## Sanitized network inventory tooling — 23 October

Five `test_netlog_summary.py` checks verify bounded reads, strict event mapping,
private-value suppression, exact reviewed-host opt-in and failure output without
raw parsing diagnostics. All140 Python checks and validator pass. The tool is a
local summarizer, not a capture engine or proof of transmissions. An actual native
export on155 recorded12 HTTPS request starts in74.397seconds with only the local
start page visible. Startup flag capture failed empty; native Start/Stop succeeded.
No first-start, complete network or provider qualification claim. See the existing
[network inventory](release-materials/NETWORK-INVENTORY.md#returning-profile-idle-capture--23-october-2026)
and [sanitized evidence](../reports/verified/2026-10-23-idle-network.json).


## Reader/list/print audit — 23 October

The existing owned profile fixture now serves an original fictional article at
`/fixture/article`, under its fixed-resource/Host/CSP boundaries. Ten fixture tests,
all140 Python tests and all nine authoring TypeScript test modules pass. The latter
include29 production scene lifecycle and90 appearance/migration cases: preserved
regressions, not new native runtime qualification.

Actual155: Cmd+F returned1 exact phrase match; native context-menu Reading Mode
extracted headings/paragraphs. Serif, font size, Very loose line height and light/
dark appearance changed visibly. Dark/Serif/line height persisted across normal
quit/restart, and Option+Cmd+R reopened the reader. Native Reading list add/unread,
mark read, restart/reopen and fixture-only removal were observed. Private reader
kept its Incognito badge. A previous artificial find phrase reappeared in reader,
including private context; complete find-state isolation/OS ownership is unqualified.
No read-aloud was played; button availability is not speech-service acceptance.

Print preview finished loading its actual three-page PDF document; first-page
capture inspected. Native Save stayed disabled in two writable test folders and
on a retry after preview finished. Both dialogs canceled safely, no PDF file was
created. PDF export is **not passed**; compare the preserved upstream build and
retest156 before diagnosing a downstream regression. Raw captures stay ignored
under `reports/local/reading-print/`; [sanitized evidence](../reports/verified/2026-10-23-reading-print.json)
records scope/failures separately. No new native build or regular-profile access.


### Print comparison and port surface follow-up

The preserved unmodified155 baseline executable matched its recorded hash. A new
owned profile rendered the same three-page preview, then exposed the same disabled
native Save state. Keyboard filename entry did not apply reliably either. No PDF
was produced, dialogs canceled safely and the owned baseline exited normally.
This does not establish a downstream regression or prove a general manual-save
failure. Native-dialog/automation/OS effects remain unresolved; retest156 first.

`check_patch_candidate.py --candidate d0c02bfad08ec92a6ffcf989e53cd995e6381a4c --surface`
now optionally maps changed upstream files against paths decoded from the reviewed
patches. Eleven focused cases cover overlaps, unrelated changes/deletions, invalid
base, empty-map refusal and rename/copy refusal without an incomplete map, plus
existing clean/dirty/hash/conflict guards. Actual map:112 downstream paths,25 changed
upstream files, first patch still conflicts in branding strings. Source branch,
tracked files and index stay intact; no actual patches or build are applied by
this assessment. File overlap is not an API, build or runtime compatibility result.

## Explicit link-copy candidate checks

The Chromium156 candidate contains the production parser tests in
`project_l/clean_link_unittest.cc`. After its guarded product build succeeds, quit
all applications using that candidate output and ensure no other build/test is
running. On the development Mac:

```sh
cd "$HOME/project-l-work/chromium/src"
DEPOT_TOOLS_UPDATE=0 PATH="$PATH:$HOME/project-l-work/depot_tools" autoninja -C out/UpstreamArm64-156.0.8078.48 -j2 clean_link_tests
out/UpstreamArm64-156.0.8078.48/clean_link_tests
```

Six native test cases exercise the actual C++ proposal: exact key allowlist,
order/encoding/fragment preservation, duplicate/all-campaign fields, empty fields,
opaque signed/auth/encoded-key links, unsafe/oversized input and idempotence. These
are parser checks, not OS clipboard or browser interaction evidence.

In an owned test window, Commands → Copy clean link must show the origin and
original/proposed URLs. Copy reviewed link should remove only the listed fields;
paste into the omnibox **without Return** to verify the clipboard, then Escape.
The actual page must retain the original URL. Copy original and Copy current URL
retain the full address. A fixture with `sig=fixture` stays unchanged. Keyboard:
Cancel starts focused, Shift+Tab reaches Copy reviewed link, Space activates it,
and Escape dismisses with focus restored. Use synthetic URLs only. No browser data
is included in the native tests or appearance exports. Normal-start Keychain and
full VoiceOver/OS/policy coverage remain open; see the dated clean-links evidence.

### Candidate156 duplicate discovery

In an owned disposable profile, Shift+Cmd+P → type **Find duplicate tabs** → Return.
Matching is the complete committed Chromium-canonical HTTP(S) URL, including query
and fragment; internal/credential URLs and addresses over8KiB are omitted. Up
to1000 real tabs are scanned and8 rows shown; type to narrow results. Category
buttons return to ordinary search. The feature only activates a live existing tab.

Use the existing127.0.0.1:53444 fixture: two copies of
`/fixture/?duplicate=exact#same` in different windows must match;
`?duplicate=exact#other` and`?duplicate=other#same` must remain distinct. One private
copy must not combine with normal copies; two private copies match only each other.
Close only these owned fixture tabs; don't clear unrelated data. Check final
filtered-empty text, keyboard/category exit, navigation/closure while results are
open and1000-tab boundaries separately. Native helper tests target
`//project_l:tab_duplicates_tests`; see dated evidence for actually run scope.
No automatic closing, archive, session snapshot or full stress/accessibility claim.


##156 named saved-look slice

Run `node --import ./tests/register_ts.mjs tests/preset_library_test.mts` with
Chromium's pinned arm64 Node (see authoring commands above).47 pure-model checks
cover bounds, allowlists, migration, revision conflicts and recovery. This does
not test actual IDB failures or native preview.

In the owned156 candidate: Customize → Theme → Saved looks. Save current, Apply,
reopen/select and preview after changing light/dark/accent. Cancel must restore
the opening appearance and discard library edits. Duplicate/rename/update, Undo,
duplicate-name error and Apply; delete a test look, Apply, reopen and Restore
previous library, Apply. Quit normally and verify choices and live native preview
after restart. Search saved looks must open/focus its control. Use Tab/Return,
scroll and narrow layouts; Apply/Cancel remain reachable. Private windows have no
Customize and direct internal page is denied. No real media/notes/credentials
should be inspected, exported or included in test fixtures. Further quota, future/
corrupt stored records, concurrent native failure and crash recovery require
owned-data fault fixtures; do not claim them from model checks.


##156 native session snapshot checks

Build/run `//project_l:session_snapshots_tests` with two compilation jobs.25
native cases cover the strict model, scope selection and dormant restored-entry gates.
Build/run `//project_l:session_snapshot_store_tests` for11 separate PrefService
admission/write checks, including malformed raw types and stale revisions.
These automated checks do not imply crash/power-loss or full GUI qualification.
In an owned regular candidate profile, Shift+Cmd+P → **Session snapshots** → Return.
Review exact URLs and exclusions, enter an artificial name and Save. Native
selection buttons expose saved/recovery collections without a nested menu.
Check duplicate-name rejection, Rename, Delete to recovery, Recover, and Restore
in new window. Source tabs must stay intact; queries/fragments, duplicate URLs,
order and pins must match. No real user session should be used as a fixture.

Quit normally/relaunch and check saved choices. Private/guest contexts must have
no command or persistence. Check two editors: a stale revision must refresh and
refuse the attempted mutation. Review then change a source tab: saving must
require a new review. Exercise Tab/Space/Escape/focus restoration, narrow/short
windows and accessible URL selection. Future/corrupt store, policy failure,
interrupted writes,128-tab/16-collection/8-recovery limits need separate owned-data
fixtures. Never infer those passes from the pure model or successful compilation.
At eight deleted items, oldest-item expiry permanently removes the named recovery
entry. Use synthetic data and explicit consent for this destructive-path test.


##156 horizontal layout checks

Use Shift+Cmd+P → Switch tab layout (or upstream tab context menu). Keep a real
HTTPS page open; check command query/Return, Manage spaces, Session snapshots,
Keyboard shortcuts and Copy clean link/Cancel. Private search must omit saved
spaces/snapshots and normal history/bookmarks. Focus mode is vertical-only; verify
that action is absent horizontally, then switch vertical and test enter/exit.
Quit/relaunch to verify native mode persistence; leave the original choice intact.

Test close/reopen with a **navigated** synthetic page in a separate owned window.
Chromium intentionally omits a single untouched, unpinned new-tab navigation from
recently closed entries (`TabRestoreServiceHelper::IsTabInteresting`). Reopen may
then restore an earlier tab/window; verify actual selected URL before the next
close. Don't use a blank new-tab close as proof of restoration failure or success.
No full drag/VoiceOver/extension/permission/split matrix is implied by these checks.

### Isolated stored-data faults on candidate156

`python3 scripts/engine_port.py launch --test-profile snapshot-fault` uses a separate
marked profile beneath the existing workspace, with the same exact build/patch/
identity checks and refusal to duplicate a running app. Labels are bounded lowercase
letters/digits/hyphens, starting with a letter; no arbitrary path or profile copy.
The regular candidate profile is not changed. Quit the owned instance normally
before another launch/build. Do not seed faults into an existing user profile.

For a newly created synthetic fixture only, seed a wrong-type snapshot value or
future dictionary before launch. Navigate to a public/local web page, open Session
snapshots, and verify the unavailable-data explanation, disabled Save/restore/edit
controls and unchanged source page. Quit normally and compare only the artificial
snapshot subtree against its seed. Preserve that fixture for inspection. Also test
the normal candidate's stored library and new save/recovery after the guard change.
Never commit Preferences, snapshots, URLs from user sessions or raw local logs.

##156 native site-search and memory settings

In a marked synthetic regular profile, Shift+Cmd+P → Search engines and site search
aliases → Return opens the existing editor. Add an explicitly local loopback query
template and harmless keyword; confirm keyword recognition, Tab, query and Return
navigate to the exact fixture URL. Do not submit sensitive queries or change the
user's default provider. Native omnibox keyword execution is distinct from command
search: this milestone does not implement an alias-result provider there.

Query Memory saver → Return. In the test profile only, choose enabled/mode and a
keep-active test site. Normal Quit/relaunch must retain these values and the alias.
Private/guest command providers must omit both editors. This does not qualify
automatic deactivation, unsaved-form/media/capture exclusions, memory gains or
battery use; those require independent protected-activity fixtures/measurements.
Transient command overlays can close when automation changes native focus: batch
query/Return before returning to another app, and verify actual navigation afterward.

##156 unconfigured built-in service shortcut

Build/run `//project_l:service_shortcuts_tests` with two jobs. The focused executable
uses actual KeywordProvider/TemplateURLService test fixtures, the standard serial
unit launcher and a declared generated local string pack. No test assertion is
disabled. Cases separate built-in eligibility from custom engines/local scopes.

In the marked synthetic profile, verify no built-in @gemini row or service keyword
mode. Add only a local fixture engine with the same display name and a distinct
synthetic keyword; verify exact destination, Edit/Cancel mapping and normal restart.
Private @gemini must not enter the unavailable service. Keep ordinary URL/search
behavior: do not block website navigation or delete user-created engines by name.
The categorized settings experiment needs separate runtime acceptance.

## Shortcut JSON transfer (156 candidate, bounded two-action scope)

Open **Keyboard shortcuts → Import or export shortcuts** in an owned disposable
regular profile. The ordinary editor starts collapsed. **Copy saved JSON** copies
only saved command-search/focus bindings plus the kind/version fields, even when a
new draft is visible. Copy uses the macOS clipboard and its system settings;
L Browser does not upload this export. There is no automatic clipboard read.

Example import (synthetic, no browsing data):

```json
{"kind":"l-browser-shortcuts","version":1,"commands":"Cmd+Option+Shift+J","focus":"Cmd+Option+Shift+X"}
```

Paste into **Shortcut JSON to preview**, then click **Preview JSON**. It changes
only the draft. Verify Cancel/reopen keeps saved keys, and Preview/Apply changes the
existing native shortcut and rail label. Reset remains a draft operation. Refresh
explicitly reloads saved settings. A concurrent editor must still refuse a stale
Apply after import; transfer is not an alternate persistence path.

Check version 2, unknown fields (including history/media/script fields), duplicate
bindings, malformed/oversized/deep JSON and native reserved combinations. Inputs
are limited to 4 KiB and the known version 1 object. Refusal must not partially
change either binding or save data. Private, unsupported and controlled/read-only
editors must not offer an enabled transfer route. Notes, URLs, sessions, account
state, media paths and credentials are never export fields.

Test clipboard round trips only after copying synthetic text in the test field;
do not accidentally paste an unrelated personal clipboard into test evidence.
Native model checks do not establish a clipboard/UI/VoiceOver pass. File-picker
transfer and rebinding all browser commands remain separate work.

## Candidate custom-rule count snapshot (150, bounded runtime checked)

Use only the marked disposable156 test profile and existing protection fixture
on127.0.0.1:53443. Do not start another server or browser if one is running.
The existing custom-network editor shows a read-only snapshot for its reviewed
web document. Refresh count must not reset draft fields or persist counters.
With Third-party mode and localhost blocked, explicit ordinary cases should
produce3 received labels rather than baseline9 and a corresponding6 count.
Repeated reads must stay6; a second run in the same document should add6. Reload
must start a new document/count, and an old open editor must refuse to attribute
that new document to its original review. Reopen it to review the current page.
Pause/exception and explicit reload should restore9 received and0 counted; Off
must show unavailable rather than0. Check another tab/window and private controls.
Inspect narrow-layout text/footer and keyboard Refresh. Restore the owned test
policy to Off afterward. Dated actual bounded results are in reports/verified/2026-10-26-custom-rule-counts.json; broader cases remain acceptance instructions.
The added ActionTrackerTest.ReadOnlyActionCountLifecycle covers no-feedback
counting, allow exclusion, repeated reads, tab separation and cleanup; it is in
upstream's unit_tests target and has not been executed in this checkpoint.

## Native privacy review commands (151–152)

In the owned regular fixture profile, query clear and execute Review and clear
browsing data. Inspect actual time/categories, then Cancel; do not delete user
information to test discovery. Query permissions on a web page: the result must
show the real origin, then open exact siteDetails with native controls. TestHTTP
with explicit port and HTTPS; original page must survive. Internal and private
contexts must omit the site-targeted action. Do not change permissions/grant
location merely to inspect this route. Stale-document, moved/closed-tab and full
revocation tests are separate acceptance cases, not inferred from code guards.
Before UI binding after launch, wait for launcher exit0 and verify exact owned
--user-data-dir process arguments; selecting a not-yet-running app can open its
regular profile. After screenshot capture, reread current focus before keyboard
execution. Never reinterpret an input-dismissed popup as a completed action.

## Permission reset/private denial and reviewed-tab races

Use the owned53445 fixture only; record initial Location value and restore it.
Do not grant location. Block→Ask→reload→explicit request→NeverAllow should prompt
with correct origin, deny and restoreBlock. Private may inherit restrictive normal
settings. For private-only override testing, use normalAsk, deny privately, close
that private session, verify normalAsk unaffected and a fresh private session asks
again; finally restore original normalBlock and reopen settings to confirm it.
This tests reset/re-prompt/denial isolation, not revocation of previously granted
sensor access. Avoid ResetAll and preserve other origins.

For closed-tab review, create a new disposable tab; open custom network rules,
then nativeFileCloseTab and RefreshCount. It must refuse the now-dead reviewed
document without referring to the newly selected tab. For movement, move only a
new fixture tab to a new window, verify actual one-tab ownership/page, then review
its exact origin. Native menus/popup AX indices can expire between calls; use a
fresh snapshot, verify resulting state, and do not count input attempts as passes.
The timed `/review-race` fixture is a control for actual document replacement;
internal guard execution requires separate native lifecycle evidence.

## Focused reviewed-site native tests

In the pinned Chromium source tree with its documented pinned depot_tools
build environment, the executed target commands are:

```sh
gn gen out/UpstreamArm64-156.0.8078.48 --fail-on-unused-args
gn check out/UpstreamArm64-156.0.8078.48 //project_l:reviewed_site_target_tests
autoninja -C out/UpstreamArm64-156.0.8078.48 -j2 reviewed_site_target_tests
out/UpstreamArm64-156.0.8078.48/reviewed_site_target_tests --test-launcher-jobs=1
```

First build includes substantial content-test support; it is not another engine
checkout. Preserve these incremental outputs. The first attempt caught required
out-of-line lifecycle declarations; fixing them retained compiler analysis. Seven
cases cover origin/context, new documents (including same-address reload), fragment
navigation, destruction/replacement, unsupported URLs and OTR admission. These
harness checks are separate from the dated live permission/window observations.


The27October follow-up extends this target to nine cases: an in-flight redirected
navigation still reviews the currently committed document/origin until commit;
commit invalidates both old snapshots and a fresh capture identifies the final
origin. Renderer cancellation before commit retains the original live review.
These use NavigationSimulator, not real HTTP redirects or arbitrary timing sleeps.
The follow-up changes test source only; product output must not be described as
rebuilt if preflight refuses it. Xcode27.1 first-launch status returned69 during
this follow-up; complete its local setup before the next guarded build.


## Quick Peek → source split acceptance (candidate157)

Use only the marked test profile and existing bounded Quick Peek fixture53445.
Before changing code/builds inspect current processes; never launch a duplicate.

1. Open a fresh fixture parent, type a synthetic parent draft, explicitly Quick
   Peek its destination, and type a different preview draft. Record `/counts`
   before promotion. The split button must become available after the ordinary
   page commits, without reload/reopening Customize.
2. Choose Open beside source tab. Verify the popup disappears, actual original
   and preview WebContents appear in a native two-pane split, both drafts remain,
   each pane has its true origin/navigation focus, and destination request count
   did not increase merely from promotion. Navigate/back retains preview history.
3. Separate the split normally; both documents and drafts must remain. Check the
   existing new-window promotion and Escape remain available in a separate peek.
4. Repeat privately, checking private native labels and same private profile.
   Never grant location/camera/microphone or access sensitive accounts.
5. Pin source or put it in an existing split before preview: source-split action
   must be unavailable and standalone promotion preserved. Close source while
   preview remains: action must refuse it without reopening its URL or targeting
   another tab. Move source to another owned normal window: promotion must resolve
   the current owner, preserve state and create split there, or safely refuse.
6. Permission/modal/fullscreen transitions must retain normal upstream handling.
   Do not bypass a prompt to force a pass. Record all untested cases separately.

This matrix tests a real browser-managed transfer; source files, a button, or a
successful link do not establish runtime acceptance. Avoid permanent fixture-group
removal; retain/cancel if the native UI warns of irreversible deletion.


## Reader command acceptance (candidate158)

Use the existing owned synthetic profile; inspect running process/build first.
Search Commands for `reader mode`; Return must open Chromium's actual Reading
Mode panel, not a duplicate document store. Verify a real fixture's extracted
content, original URL/site identity, close and original page focus. Repeat in a
private window with the native private indicator retained. Existing typography
controls are upstream, with separate earlier evidence; do not infer speech/voice
availability, universal extraction, offline saving or broad privacy qualification.
A build or panel containing only a pending old page is not a loaded-fixture pass.


## Notebook source link acceptance (candidate160)

Use only an owned disposable regular profile. Preserve existing note/tasks and
versions. Enable the existing Local notebook widget only if hidden. Reject a
JavaScript/credential-bearing source without saving; enter an ordinary local
fixture HTTP URL with query/fragment and synthetic note, Save, then explicitly
Open saved source. Verify actual exact URL/content in a normal tab, no iframe.
Change source without saving; Close must warn and Close without saving must restore
the saved link/note. Reload and normal restart must retain them. Inspect the dialog
and keyboard labels. Private new tabs must not offer this regular notebook.
Model tests cover v1→v2 current/history preservation, future rejection and malformed
sources; do not equate those with actual quota/corrupt database/private leakage tests.
Never commit test notebook contents, browser profiles, URLs or raw storage dumps.


## Built-in preset acceptance (candidate161)

Preview Midnight Glass, Cancel and verify the opening native style returns.
Apply Porcelain and Midnight separately; reload and reopen Customize to verify
the matching pressed state, native light/dark and accent. Inspect actual frame
with a real page and site-information entry. Restore opening Crimson and check
existing notebook/media remain; never imply hidden widgets were deleted. Shared
model tests check unknown IDs, matching, clone isolation and resolved accent
contrast; these are not VoiceOver/OS contrast or general wallpaper tests.


## Bounded command chain acceptance (candidate162/163)

Use only the guarded disposable regular profile and existing local fixture.
Open Manage command chains through Commands. Initial starter text is an unsaved
draft. Save invalid actions, duplicate keys and credential/non-web URLs: refuse
without replacing stored chains. Save a valid named chain of new_tab, two local
open_url actions and focus_address: verify saving does not change tabs or fetch
the targets. Search its name: review must show full actions/URLs, with no execution
until a separate explicit Run. Verify original window/pages retained, new tabs
render actual expected URLs, final native address focus and truthful dispatched
count. No shell, script, clear, close or website-ready waiting is supported.

Reopen editor and close an unsaved draft; saved chain remains. Save a later version,
load previous as draft and confirm nothing runs before Save/Run. Open an editor in
another owned window; saving the newer version must make the older editor/review
refuse. Restart normally and inspect saved names/actions; no automatic execution.
Private search must expose neither names nor Manage entry. Do not inspect user
accounts, grant permissions or delete earlier fixtures. Record exact runtime and
UI limits separately from model/storage test passes. Chain URLs, previous versions
and all runtime logs/profiles stay outside Git and appearance exports.


## Focus chain and multi-chain selection (candidate166)

Keep a first saved chain and add second focus-only and third newtab+enter_focus
fixtures. Review second/third: all numbered actions must remain after selection.
The prior iterator failure omitted later actions; never Run an incomplete review.
Native independent-copy regression must pass before GUI checks.

On a real page, run focus-only explicitly, confirm source/draft/origin and railExit
label, run again to establish idempotence, then Exit to restore same tabs. Switch
horizontal through upstream action; third chain must refuse before its first tab
creation, retaining tab count and draft. Restore original vertical mode. Check
private exclusion and existing protection-panel opener without changing rules.
Keep these bounded checks separate from full VoiceOver/split/crash/race coverage.

### Native page-region capture (candidate156.80/190)

Use an owned disposable regular-profile fixture tab. Open command search (⇧⌘P),
choose **Capture page region (copies image)**, and physically drag a rectangle.
Successful native capture copies the image to the system clipboard; review its
preview before choosing Download. Inspect the saved PNG locally and retain it
outside Git. Do not use sensitive accounts/pages for fixture evidence. The upstream
screen-reader fallback captures the visible page instead of rectangle selection.

Bounded evidence: Lokesh confirmed the preview; the completed native download and
actual selected fixture PNG were inspected. The command is excluded from private
windows. Automation can lose transient capture/panel state and selected page text
in earlier attempts; do not convert that into a drag pass. Still qualify Escape
before capture, clipboard behavior, split-pane bounds, page navigation, tab/window
movement/closure and VoiceOver separately. No scrolling full-page capture claim.

Candidate191 also exposes **Capture visible page (copies image)**. Use it for
keyboard-only capture of the current viewport, not a scrolling full-page export.
The ordinary fixture and active stacked-bottom output were inspected after local
Keychain authorization; private entry is excluded. A native split close-view overlay
can appear in its image. Keep captures outsideGit and distinguish earlier blank
loading-page output from real rendered-page acceptance.

Candidate194 explicitly opens region selection even when accessibility detection is
active; use **Capture visible page** for the keyboard-accessible viewport path.
Two separate fixture selections, Escape and private command exclusion have bounded
runtime checks. Test screen-reader use, navigation races and unavailable surfaces
separately; do not infer their acceptance from a successful PNG.

Capture completion regression (patch195): compile
`tests/native_capture_target_test.cc` against the existing Chromium source root
with `xcrun clang++ -std=c++20 -Wall -Wextra -Werror -I <chromium-src>`. Run the
resulting temporary executable. It holds a callback, changes pane/window identity,
then releases delivery against the production predicate. Seven cases cover accepted
unchanged context and refused changed/missing/closing contexts. This does not
replace browser renderer timing, clipboard, or assistive-technology checks.

Privacy reset fixture: run `python3 tests/fixtures/privacy_reset.py` in the project
root; use its loopback URL only in a fresh owned test profile. Seed explicitly;
inspect cookies, localStorage, IndexedDB and Cache Storage. Add the test bookmark
and download the fixed marker. Verify Cancel in both reset routes preserves data.
After required deletion approval, clear current-site data and inspect all markers;
then reseed and clear selected profile categories/time scope. Inspect bookmark,
download record, actual downloaded file and password fixtures independently. Do
not infer password retention from an empty store. Never run this on a real profile.

Counter scope: the pinned upstream HistoryCounter counts registrable domains,
excluding loopback IPs and localhost-style names. The clearing dialog can show
None while local fixture visits exist. Compare actual History before/after and
inspect fixture markers; do not use that counter alone as a deletion assertion.
Registered-domain and time-boundary checks remain separate requirements.

Command aliases: compile `tests/native_search_alias_test.cc` against existing
Chromium source with `xcrun clang++ -std=c++20 -Wall -Wextra -Werror -I <src>`.
In the owned test profile, add an active Site search shortcut `fixture` through
native Settings, using the local fixture URL with `?q=%s`. Observe `/query-state`: no
query until explicit result selection. Check reserved and Unicode input (paste
exact Unicode if key simulation cannot enter it), inactive/unknown/internal alias
rejection, private destination and absence from normal history search. Restart and
make alias search the first action; do not open Settings to initialize the service.
Do not include test profile databases or request logs in Git.

Scoped exit cleanup: use the explicit one-hour cookie checkbox on both synthetic
loopback origin and distinct localhost control; verify all markers before quitting.
With required approval, add only the exact target to native Always-delete-on-exit
exceptions, preserving default Allow. Quit normally, relaunch the same owned test
profile, inspect both origins without reseeding, and remove the synthetic exception
through native settings after the test. Record whether cleanup is observed only
after startup; do not claim crash cleanup or secure erasure.
