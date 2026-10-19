# Native Mac browser verification

All browser cases are NOT RUN. Tool safety tests are separate evidence. For each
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

## Automation and performance

Discover actual native unit/browser test targets using GN on the selected source,
then extend relevant existing upstream tests for changes. Do not invent a universal
test target. Keep targeted regression cases for preference migrations, off-record
writes, URL/intent handling, profile/workspace restoration and any blocker/updater.
Run relevant presubmit/static-analysis checks rather than disabling them.

No performance results exist. Compare like-for-like non-component configurations,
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
