# Native feature audit — updated27 October 2026

This audit separates source presence, bounded runtime observations and release
qualification. It follows the existing native redesign rather than replacing it.
Evidence reports in `reports/verified/` describe the build and conditions checked.
“Verified” below means the listed checks only, not complete compatibility coverage.

## Engine transition overlay —31 October 2026

This overlay preserves the detailed feature evidence below rather than treating an
engine port as fresh verification of every feature. The clean156.0.8078.80 baseline
compiled and passed owned-profile basic browsing/security-diagnostic checks. All177
native patches are now captured against that exact revision; digest verification
and isolated-index replay pass. The branded156.80 build and bounded owned-profile browsing/Customize/restart/private/
GPC smoke now pass; see the dated product-smoke report. This does not qualify all
features below, promote the active pin, or establish release readiness.
See STATUS and the dated baseline/source-port reports for commands and boundaries.

The older §10 snapshot below predates patches167–174: native two-URL split,
first-step create/select-space actions and draft composer now have bounded156.48
runtime evidence in NATIVE-REDESIGN and STATUS. Those actions are implemented;
general command-registry consolidation, broad rebinding and gestures remain open.
Patches175–177 add opt-in GPC with bounded normal/private signal tests; broader
DevTools override/reset and worker/redirect matrices remain unqualified. These
facts do not imply that whole master sections10 or5 are complete.

## Recovery and capture overlay —1 November2026

The latest runtime-verified source checkpoint is194 on156.0.8078.80. Patches181–188 add
validated group/split/active-page snapshot metadata and ordinary saved-space split
recovery. Normal restart, intentional unsplit, recoverable group close/window move,
one explicit crash Restore and one dismissed Restore, active-pane keyboard routing,
restore-only active duplicate handling and snapshot delete/recovery have bounded
evidence below. They do not establish full crash/corruption/VoiceOver qualification.
190region capture has Lokesh's physical preview confirmation, inspected completed
local fixture PNG and private command exclusion.191visible-page variant now has bounded keyboard preview/download, rendered ordinary
viewport and active-bottom-pane PNG inspection plus private-entry exclusion after
local Keychain authorization. 192–194 renderer-surface capture excludes the native split close-view control;
explicit region selection no longer takes the accessibility-triggered viewport
fallback. Two distinct selected-area PNGs were inspected. Full lifecycle/assistive
qualification stays open. Captures remain outsideGit.
The dated26-section snapshot below remains historical; later feature-ID overlays
supply newer bounded results without claiming full section completion.

## All26 master sections — acceptance snapshot,27 October

This table answers whether each **whole section** is finished. A partial row can
contain valuable verified features; it does not mean every item in that section
passed. Maintained rules are ongoing obligations, not features that can be checked
off forever. Preserved155 and candidate156 have separate dated runtime evidence. Candidate156
baseline and ported product compile; bounded product checks through157 passed;158 reader-command normal/private runtime passed in bounded scope.
Scoped Keychain restart evidence does not qualify every relink or unchanged restart;
recurring authorization and broader runtime/security gates stay open.
The detailed feature IDs and dated evidence below remain authoritative.

| § | Section | Current state | Completed evidence and remaining work |
|---|---|---|---|
| 1 | Preserve project | Maintained; engine upgrade in progress | Existing checkout, outputs, profiles/Keychain and clean baseline preserved.156 baseline build/launch and157-patch product have bounded evidence;154 adds executed test-only coverage. Active155 pin is not promoted. First-run and broader runtime/security gates remain. |
| 2 | Product principles | Maintained, continuing | Native engine/model, protected identity controls and progressive disclosure retained. Full product coherence requires remaining feature/accessibility work. |
| 3 | Research/capability inventory | Partial | Existing registry/source maps/dated primary references maintained. Full compatibility, provider attribution and each remaining feature's evidence are incomplete. |
| 4 | Protection center | Not shipped; foundation in progress | Original compiler/component and native versioned domain-policy adapter now bounded tested on156, including normal/private exclusion, top-site exceptions and restart. Production center, maintained lists, cosmetics and authenticated update/rollback remain missing. Candidate150 custom-rule aggregate snapshots have bounded normal/private/request-fixture evidence; no ad/tracker classification. |
| 5 | Other privacy controls | Partial / unverified | Upstream cookie/storage/permissions/DNS paths retained; bounded isolation/network evidence. Candidate115 opt-in suggestion/preload defaults and preserved explicit choices verified separately. GPC177 has bounded normal/private signal evidence; clear-on-exit and dedicated fingerprinting defenses remain planned. Explicit clean-link review added to156 candidate; normal/startup qualification remains open. |
| 6 | Spaces/profiles/containers | Partial | Spaces and profile/private storage + Basic-auth boundaries bounded verified. Containers ADR chooses supported profiles; true same-window containers deferred. Broader leakage/profile workflows remain. |
| 7 | Advanced tabs | Partial | Real vertical tabs, native lifecycle/pins/search/groups; physical reorder confirmed. 27October Shift multiselection, plural-context new/existing-window movement and selected pin/unpin retained actual page inputs. Native single-tab menu movement/scoped review also passed. Pointer drag/detach/merge, capture/large collections and full assistive matrix remain unverified; AX child traversal order differed after unpin and was repaired/checked in156; broader VoiceOver and live-drag AX coverage remain open. Read-only duplicate discovery now bounded verified on156. Optional upstream horizontal mode now has bounded156 command/panel/restart checks; full mode interaction matrix and archive/nested folders/opener grouping remain. |
| 8 | Sessions/recovery | Partial | Native normal restore and one crash/space race regression observed. Window snapshot review/save/rename/recovery/new-window restore and pinning now have bounded156 runtime checks; model strict parsing tested. Selected-tab and focused-group capture, dormant restored URLs, stale-editor refusal and normal restart now have bounded checks. Wrong-type/future preference GUI refusal and11 storage-admission cases now pass bounded checks. Organization/split restoration, broad crash/corruption/interrupted writes and archive remain unfinished. |
| 9 | Split/Quick Peek | Partial | Real two-pane and stacked integration, focus/separation and bounded permission/popup checks. Swap/divider/session/media/crash/cross-window matrix incomplete. Explicit real Quick Peek has bounded normal/private, promotion, origin, focus, download and restart-omission evidence (26October); source-split promotion now has bounded normal/private/current-owner/refusal evidence157; modifier-click, broader accessibility and grid remain absent. |
| 10 | Commands/shortcuts/chains | Partial | Tabs/bookmarks/history/actions, Customize search, two editable shortcuts and focus mode verified bounded. Candidate156 real-space query/category/Return switching and private exclusion now bounded verified. Native search-engine/site-alias editor and local alias execution/restart now checked on156. Two-action JSON transfer is now verified bounded; general registry, alias command-result provider, broader rebinding/gestures remain missing. Bounded three-action named chains now have explicit Save/review/Run, recovery, stale refusal, normal/private and restart evidence164; focus entry now has bounded166 idempotence/rail recovery/horizontal refusal checks; space/split actions remain unsupported. Copy URL/explicit clean-link review now in156 candidate. |
| 11 | Customization/Crimson | Partial | Tokens, native layout/density/actions, light/dark/system, preview/reset and v5/33-field transfer bounded verified. Native tonal/focus profile-accent consistency across spaces now bounded verified on156. Named library now bounded verified on156; placement/tab options and full contrast/OS/crash rollback remain. |
| 12 | Scenes/widgets | Partial | Motion repair,32MiB VP8/VP9 WebM/poster/controls and clock/timer/notebook arrangement verified bounded. Quota/crash/media cleanup matrix, reading/download widgets and utility panel unfinished. |
| 13 | Performance/resources | Partial | Bounded scene measurements, pacing and hidden lifecycle tested. Native memory-saver mode/keep-active editor persistence checked via commands on156.155 adds regular-only command discovery of the real browser-wide Task Manager; live CPU/memory columns observed, not a benchmark or profile-isolated meter. Effective deactivation/protected activity, battery adaptation and repeatable startup/resource qualification remain. No enforced RAM/CPU sliders. |
| 14 | Reading/research/capture | Partial | Local notebook/timer, native reader extraction/font/theme/restart and reading-list persistence checked. Earlier155 Save-panel failure is preserved in historical evidence. Candidate130 rendered/exported a PDF and reopened one page with bounded evidence; broader save-panel/OS qualification remains. One manual notebook source link now verified bounded160; tags, per-page notes/capture/offline/site block/speech incomplete. |
| 15 | Media/downloads/panels | Partial | Download retry/pause/cancel/search/Finder/private lifetime bounded verified; recovery restarted from zero. Range/reconnect/disk/security/media matrix open. Web panels absent; RSS deferred. |
| 16 | Compatibility/extensions | Partial | Native Chromium retained.27October156 no-permission popup checks cover normal/collapsed/focus/narrow overflow/fullscreen, both split panes/stacked focus and private exclusion; fixture removed. Store/update/host APIs/private opt-in, PWA/uploads/WebRTC/TCC/passwords/passkeys broad matrix unverified. |
| 17 | Privacy reset | Scoped review implemented; clearing qualification pending | Upstream clearing retained;151 command-search discovery/review/Cancel and private exclusion verified bounded. Scoped explain/review/clear/retain workflow and preservation/exception fixtures still needed. |
| 18 | macOS polish | Partial | Menus/frame/fullscreen/Retina and development identity/Keychain bounded verified. Candidate130 PDF export/reopen bounded verified; broader save-panel, signed TCC/upgrade/default/external/multi-display/VoiceOver gates remain. |
| 19 | Optional services | External dependencies / deferred | No accounts/provider/cost/data collection selected. Each service needs architecture, terms, data/auth/cost/operations/failure decision before integration. |
| 20 | Optional AI | Deferred / unconfigured | Unconfigured AI entry/eligibility gated;156 Lens entry now gated separately; built-in Gemini shortcut settings/keyword eligibility also gated with custom engines preserved in bounded checks. No AI subsystem or provider selected; no claim of working AI. |
| 21 | Maintenance/release | Incomplete | Pins/replay/build/update tooling and security review active.156 port/security triage, license/network inventory, Developer ID/notarization/DMG and authenticated updater remain release gates. |
| 22 | Architecture/security rules | Maintained, continuing | One Chromium engine/native models, typed prefs, modular scene/media/notebook code, import validation and preserved security defenses. Every new module/patch still requires review. |
| 23 | Execution order | In progress | A bounded motion/media milestones complete; B partial; C foundation; D/E/F/G partial; H incomplete. Engine-security baseline gates new native changes; independent qualification continues. |
| 24 | Verification standard | Partial, continuing | Dated runtime evidence and focused tooling separated. Many full-case/private/accessibility/crash/performance cases remain; failed/skipped checks never pass. |
| 25 | Git/continuity | Maintained | Private feature branch, ordinary reviewed commits/pushes; no force/default merge/relicense/release/private data. Check STATUS for current commit/process/log and exact continuation. |
| 26 | Execute/report | Ongoing | Working app inspected and qualified incrementally; source/evidence/checkpoints continue. The full26-section product brief is **not complete**. |

## Capability inventory and dependencies

The custom-feature table below uses bounded dated evidence, not source presence
as proof. Earlier baseline/identity reports provide upstream smoke checks; a
current full regression remains required. Preferences are profile-wide unless a
row explicitly names space organization. Spaces share cookies/logins. Timer data
is private local NTP storage; appearance transfer contains only its layout.

| Capability | Classification | Dependency and next acceptance |
|---|---|---|
| HTTPS navigation, ordinary tabs, bookmarks, history and small downloads | Available upstream and working in bounded checks | Retain native model/UI; repeat redirects, large collections, interruption and crash cases before release. |
| Find, print/PDF, bookmark folders/import/export, reading list, site zoom, PiP/media controls, search-engine settings | Available upstream; full product interaction unverified | Inspect each native entry point; exercise a real fixture/action and accessible route before adding any duplicate UI or claiming acceptance. |
| Cookie/site-data/permission controls and secure DNS settings | Available upstream; complete security/privacy qualification unverified | Verify effective behavior/network connections and normal/private boundaries, not just settings labels. |
| Password/autofill/passkeys and extension installation/popups | Implemented upstream; product integration partly unverified | Keychain identity evidence is bounded; test credential lifecycle, supported authenticator and popup/permission anchoring. No broad compatibility claim. |
| Crimson new-tab automatic scene lifecycle | Custom repair implemented and verified in bounded scope | Visible Cmd+T/sidebar/background selection, normal session restart, cross-tab theme/motion and minimize/resize checked; 27 deterministic lifecycle regressions. Larger/OS/GPU-loss qualification remains. |
| Local video wallpapers | Verified in bounded scope | Profile-origin IndexedDB slot, WebM validation/decoder probe/poster, Apply/Cancel, restart and hidden-page lifecycle. Broader codec/OS/resource qualification remains. |
| Richer widget layout/data and named presets | Partly verified, named library bounded verified on156 | Clock/timer/notebook geometry, pointer/key editing and Undo/Redo have bounded checks. Notes/checklist panel, version recovery, conflicts and optional shared widget received dated checks; named preset library has bounded156 create/preview/cancel/recovery/restart checks; quota/crash/accessibility remain open. |
| Snapshots and recoverable archive | Native window snapshots bounded verified on156; archive not implemented | Real-tab URL/pin review and new-window restore, private exclusion, recoverable deletion. No forms/logins/groups/splits/space restore. Corruption/crash limits and protected-activity archive still need work. |
| Onboarding/default-browser and public release/update delivery | Incomplete | Permission-based bookmark import, actual protocol registration, truthful About/support; Developer ID, notarization and signed update checks separately. |

## Service integration decisions

No new service or cost is authorized by availability in Chromium. Independent
local work proceeds without these. Preserve upstream notices and verify current
official terms/entitlements before choosing a provider or implementing access.

| Integration | Classification and current decision | Acceptance dependency |
|---|---|---|
| Accounts / cross-device sync / cloud backup | Requires infrastructure and explicit decision; deferred | Provider/data model, privacy, secure maintained protocols, cost and recovery. Chrome Sync eligibility is not assumed. |
| Translation | Service-dependent backend not selected | Verify actual local/remote engine, languages, licenses and network behavior; no fabricated working control. |
| Phishing/malware reputation | Requires explicit legal/technical integration decision | Verify permitted API/product use, updates, quotas and privacy; certificate validation remains native. |
| AI assistance | No product integration selected | The unconfigured omnibox AI entry point and eligibility requests are now gated; full upstream network/service audit remains open. No history/content transmission or paid provider added. |
| VPN / proxy service | External service not selected | Native manual proxy settings are distinct from a VPN; no custom VPN, credentials or infrastructure. |
| DRM / proprietary media | Requires licensing/entitlements; unconfigured | Probe actual build codecs and legal redistribution/access. Local video support must report unsupported formats rather than changing licensing silently. |
| Public app signing / notarization / update hosting | Requires credentials/infrastructure decision | Developer ID and notarization access, signed update metadata/client verification, owned HTTPS distribution; local development is independent. |

## Custom implementation and observed scope

| Requirement | Classification | Evidence and remaining work |
|---|---|---|
| Independent native app, profile and Keychain | Implemented and verified | Dated identity report; namespaces unchanged by redesign. Public signing and upgrades remain open. |
| Native rail/frame/real vertical tabs | Implemented and verified within dated scopes | HTTPS, normal/private windows, collapse, resize and fullscreen bounded checks. Physical reorder confirmed by Lokesh.156 native-menu move of a new tab to a new window passed27October; pointer detach/merge remains unverified. |
| Native tab lifecycle and indicators | Implemented but partly unverified | Create, close, reopen, pin and local audio were observed; large collections and broader drag/lifecycle regression remain open. |
| Density, optional toolbar actions/order/labels and layout editing | Implemented and verified | Refinement evidence covers constrained action zone, keyboard movement and persisted preferences. Essential navigation/security controls are retained. |
| Presets, palette, local wallpaper and start modules | Implemented and verified | Bounded refinement observations; malformed wallpaper, complete reset and OS-appearance matrix remain unverified. |
| Apply/Cancel/page-close rollback and v1–v3→v4 import | Implemented and verified | Runtime preview/cancel and schema cases are separate evidence. Preview rollback after a process crash is incomplete. |
| Persistent named spaces | Implemented and verified within a bounded scope | Real saved groups, membership, ordering, safe unregister and clean restart were observed. The crash-startup race is repaired and a disposable two-tab Restore/dismiss regression passed; broader recovery remains unqualified. No cookie/account isolation. |
| Searchable settings | Implemented and verified within Customize | Local index jumps to existing control groups including new scene options; native browser-settings search remains upstream. Query, keyboard jump, no results, Escape and Apply/Cancel/restart received bounded checks. |
| Commands across tabs/bookmarks/history/actions | Implemented and verified | Final category controls, private-provider exclusion, keyboard execution and focus restoration have bounded command evidence. |
| Editable shortcuts and conflict detection | Implemented and verified for two actions | Search/focus only; native conflicts, guarded Apply/Cancel/draft Reset/Refresh, persistence and bounded JSON transfer checked. General rebinding, international layouts and OS symbolic shortcuts remain unverified/unimplemented. |
| Focus mode | Implemented and verified | Per-window, temporary; preserves sidebar preferences, rail and site identity. Normal/private/fullscreen/narrow checks recorded. |
| Extensions | Implemented but incompletely verified |27October156 no-permission fixture passed normal/collapsed/focus/narrow overflow/fullscreen, split/stacked input/dismissal and private exclusion. Fixture removed/Developer mode restored. Marketplace/update, broader APIs, private opt-in and general permission anchoring remain unverified. |
| Accessibility | Implemented but unverified as a complete experience | Native labels/roles/focus and selected keyboard flows observed. Full VoiceOver, contrast, reduced transparency and assistive-technology regression remain open. |
| Crimson Flow first scene | Implemented; bounded runtime checks | Unified native frame and NTP tokens, top-band removal, single capped canvas, local clock/timer, pointer/keyboard arrangement, Apply/Cancel, light preview and private-window distinction observed. Full OS accessibility/performance qualification remains open. |
| Local WebM wallpaper | Verified in bounded scope | Generated VP8/VP9 playback, corrupt/oversized rejection, Cancel/Apply/removal, Cmd+T, restart, actual hidden/visible and Still traces. 47 validation/lifecycle checks are separate. No proprietary codecs or arbitrary file-reading API. |
| Full widget canvas | Partly implemented and bounded verified | Clock/timer/notebook arrangement, resize, lock, undo/redo and private local data have bounded evidence. Reading-list/download widgets, native utility panel, battery adaptation and full accessibility/crash qualification remain open. |
| Native split view | Native integration implemented; product qualification incomplete | Commands reuse real tab/split model and MultiContentsView. Two pages, focus action, layouts, separation/input retention, picker, deny-origin prompt, download, page fullscreen, private window and full-session restart received bounded checks. Earlier inactive-page activation showed stale UI; the 2026-10-22 retest did not reproduce it in either layout. A permission-free popup fixture passed stacked input/dismissal. Full VoiceOver, broader extensions, cross-window/media and recovery remain unqualified. |
| Quick Peek | Implemented and bounded verified on156 | Actual browser-managed popup/WebContents, explicit context action, native origin, Escape/focus, promotion retaining document, private owner, downloads and session omission checked26October. See native-quick-peek and quick-peek-keyboard reports. Source-split promotion has bounded normal/private and ownership/refusal checks157; modifier-click and broader accessibility remain open. |
| Named session snapshots | Custom window/selected/focused-group capture verified in bounded156 checks | Sensitive local URLs/pins restore non-destructively to a new window; organization metadata, corruption/crash and broad accessibility remain open. |
| Duplicate discovery, archive and multi-select workflow | Read-only duplicate discovery and selected-tab native movement/pinning bounded verified on156; cleanup/archive unfinished | Exact committed web URLs within profile, keyboard activation/cross-window/private checks in dated report. No automatic closing. Archive remains off/unimplemented. |
| Search aliases and gesture editor | Native alias editor/execution verified bounded; gestures planned | Existing upstream settings and loopback alias navigation/restart checked on156; no duplicate search engine. Configurable gestures remain unimplemented. Native zoom and explicit reviewed clean-link copying retained. |
| Release, secure updates and security-update drill | Incomplete | Source pin/update procedure exists; no signed/notarized public release or updater is claimed. |

Priority order: preserve the completed scene lifecycle/performance regressions, finish
existing customization/media/widgets, then protections, tabs/spaces/sessions, split/
Quick Peek and productivity/privacy/onboarding. Preserve inactive-pane accessibility
and extension acceptance gates. Do not start every deferred feature simultaneously.


## Active capability registry — consolidated brief, 2026-10-22

Statuses below qualify observed scope; they do not promote broad requirements on
compilation alone. Earlier inventory retains the upstream/service distinctions.
Reference sources/platform limits for local media are in ARCHITECTURE (checked
2026-10-22). No other browser's source or service is incorporated by this milestone.

| ID | Benefit / reference behavior | Upstream basis; current status | Dependencies / compatibility | Acceptance, evidence and next action |
|---|---|---|---|---|
| FLOW-01 | Consistent living new tabs | Custom **Verified**, bounded | Visibility lifecycle and native appearance observers; no focus/throttling bypass | Prior lifecycle/performance reports + 29 regressions preserved. Longer OS/GPU qualification next. |
| MEDIA-01 | Explicit local video scene | HTML media/IndexedDB; custom **Verified**, bounded | Normal profile/internal origin; 32 MiB WebM, 180 s/1080p-equivalent; no new codec/license | VP8/VP9 actual playback, poster/Cancel/restart/hidden trace, rejection/removal in dated media report. Cross-profile, quota/eviction and OS matrix remain qualification work. |
| CUSTOM-01 | One usable customization system | Custom **In progress** | Existing native preferences and v5 export allowlist; media/private contents separate | Current theme/density/actions/preview evidence retained; clock/timer/notebook resize/undo verified in bounded scope; notebook widget verified in bounded scope; preset library and OS matrix next. |
| PRIVACY-01 | Understandable network/cosmetic protections | **In progress**; no built-in blocker shipped | Inspect network hooks, engine/list formats and proprietary-license compatibility before incorporation; signed/validated list-update design | Deterministic allow/block/exception/redirect/frame fixtures, measured counters and overhead required. No misleading protection controls. |
| PRIVACY-CUSTOM-01 | User-selected domain rules and temporary site recovery | Chromium DNR/component + original model/native UI; **Verified, bounded** on156129 | Default off; regular profile only; canonical domain rules,128exceptions/32memory-only pauses. No maintained provider/cosmetics/update/counter claim | Actual3→9→3, site exceptions, stale drafts, private exclusion, rule-change/restart pause expiry;24native cases. [Editor](../reports/verified/2026-10-26-native-network-rule-editor.json), [site entry](../reports/verified/2026-10-26-site-information-rules.json), [pause](../reports/verified/2026-10-26-site-pause.json). License/provider/update, performance/accessibility next. |
| SESSION-01 | Named recoverable tab collections | Custom window/selected/focused-group snapshots **Verified, bounded** on156 | Real tab model; private exclusion; sensitive local schema, interruption-safe writes | Restore to new window/space without overwriting forms; corruption/deletion/recovery fixtures. |
| SPLIT-01 | Two real pages in one window | Native integration **Implemented, partly unverified** | Existing MultiContentsView/tab model; earlier inactive-pane observation monitored | Prior evidence retained; current link/focus retest and permission-free popup pass in bounded scope. Full VoiceOver/extensions/recovery remain gates before expansion. |
| PEEK-01 | Explicit link preview | **Verified, bounded** on156131–136 | Actual same-profile popup Browser/WebContents, native origin/permissions; normal session omission | Context action/request boundary, redirect, Escape/parent, draft promotion, denial/beforeunload/fullscreen/download/popup/private/normal-restore evidence. Modifier-click, split promotion, stress and VoiceOver remain open. |
| TAB-DUP-01 | Find repeated open pages without losing work | Existing profile TabStripModel; custom **Verified, bounded** on156 |1000-tab scan/8KiB URLs, full committed address; no persistence or automatic closing |6 native tests + actual normal variants/cross-window activation/private scope/final empty-state checks; broad stress/race/VoiceOver next. [Evidence](../reports/verified/2026-10-24-duplicate-tabs.json). |
| LOOKS-01 | Save and recover personal appearance/layout presets | Existing v5 appearance/native preview; custom **Verified, bounded** on156 |16 looks/four previous libraries; local internal IDB; media/private data excluded; no cross-store crash atomicity |47 model checks plus actual create/preview/Cancel/Undo/validation/delete/recovery/restart/private-denial/search/keyboard; quota/crash/VoiceOver next. [Evidence](../reports/verified/2026-10-24-saved-looks.json). |
| RESEARCH-01 | Keep reading links, inspect page size and export paper/PDF | Upstream ReadingListModel/print/zoom; command integration **Verified, bounded** on156130 | Regular-only list commands; native PDF/save dialog and zoom; no new service/data store | Actual empty→save/read/open/restart list; private command exclusion;110/125/110/100zoom; one-page native PDF export/reopen. [Evidence](../reports/verified/2026-10-26-reading-print-commands.json). Reader extraction/offline/speech/large-list/accessibility next. |
| SERVICES-01 | Optional account/provider tools | **External dependency / Deferred** | Provider, data flow, license, credentials, cost and user decision | Existing service table remains authoritative; no paid infrastructure, AI/VPN/sync or unavailable working-looking button added. |


| ID | User benefit / reference | Upstream basis / status | Boundaries | Acceptance/evidence / next action |
|---|---|---|---|---|
| WIDGET-01 | Arrange local tools without drag-only interaction; W3C guidance in ARCHITECTURE | Existing native preview/prefs + original WebUI modules; **Verified**, bounded | Three widgets; normalized positions, bounded size, profile-wide layout, private timer contents separate | Actual pointer resize/move, keyboard resize/undo, click controls, lock/reset/Cancel, page-close and restart, narrow/light/dark/private checks; dated widget evidence. Full VoiceOver/OS/device matrix open. |
| WIDGET-02 | Private local notes/checklist | Panel + optional widget **Verified**, bounded | Versioned profile-origin transactional storage, eight saved versions; no content in appearance exports/Git | Actual save/order/check/recovery/conflict/close warning/restart/abort/future-format refusal, empty second profile and private URL rejection. Full crash/OS/quota/VoiceOver open. |

## Master-spec coverage audit — 22 October

This is the consolidated brief's acceptance crosswalk, not a claim that source
presence passes runtime tests. The dated reports above remain the authority for
bounded passes. No setup is repeated and no provider feature is inferred from
another browser's marketing. Paths below refer to the pinned native checkout
unless prefixed by this repository's `assets/`, `scripts/` or `docs/`.

| Requirement IDs / scope | Actual implementation status | Source/evidence and remaining acceptance |
|---|---|---|
| CORE-01 (§1–3,22–26): native engine, maintainable patches, pins, architecture, build/Git/security boundaries | Verified tooling + bounded native runtime; maintained constraints | `config/upstream.lock.json`, `scripts/product.py`, `patches/series.json`, baseline/identity reports. No extra checkout/engine, no public release. Every new change still needs replay/build/runtime audit. |
| PROTECT-01 (§4): network + cosmetic blocker, modes, exceptions, temporary disable, categories/counters, safe list updates | In progress foundation; no shipped blocker or invented controls | `chrome/browser/subresource_filter/`, `extensions/browser/api/declarative_net_request/`, `components/subresource_filter/` are upstream candidates, not an integration. Original bounded compiler and deterministic native DNR fixture now verified in bounded scope; architecture/license assessment recorded. Own native component identity/loading is verified with no rules or scripts. Regular-profile guarded policy/editor, PageInfo entry and in-memory site pause now have bounded request-level evidence (120–129); private traffic is excluded. Actual counters, maintained licensed lists, authenticated updates/rollback, cosmetic filtering and overhead remain required before adoption. |
| PRIVACY-02 (§5): HTTPS-first, third-party cookies, partitioning, permissions/review, site data, secure DNS | Upstream capability, complete product qualification unverified | Existing native settings/page-info/content-settings paths retained.27October local LocationBlock reset/re-prompt/denial and private override/lifetime checked; regularBlock restored. PriorAllow revocation/TCC/other types and effective cookie/DNS/provider behavior remain unqualified. |
| PRIVACY-03 (§5): GPC, per-site clear-on-exit, annoyance filters, fingerprint defenses | GPC bounded normal/private signal verification; other items planned | Candidate 175–176 exposes an explicit off-by-default choice through upstream signal paths without the eligibility service. 177 built/replayed and passed bounded signal/live/private/saved-on restart checks (PRIVACY-GPC-03); broader runtime matrix remains open. Fingerprinting threat model and acceptance boundary are recorded in SECURITY.md; dedicated defenses remain planned. Other controls still need crash/quit limits and maintained licensed data. No consent auto-click, arbitrary spoofing, anonymity or Tor equivalence. |
| IDENTITY-01 (§6): profile switching/separation and spaces names/icons/colors/order/membership/deletion | Spaces and profile storage verified in bounded scope | Saved-group adapter and upstream profiles; identity/spaces/recovery reports. The 23October owned-profile fixture verified cookie/local/IndexedDB/cache/worker separation, private disposal, popup inheritance and two-profile restart persistence on155. Separate same-origin Basic-auth challenges, private disposal and full-process restart disposal also passed on155. Broader real authentication, permission, extension and network-state leakage tests remain required. Spaces do not isolate accounts. |
| IDENTITY-02 (§6): same-window containers | ADR completed; containers deferred, profiles retained | ADR-CONTEXT-01 in ARCHITECTURE maps partition/profile services across all requested boundaries. Use supported local profiles/windows, not cookie-only or non-primary OTR substitutes. Bounded profile fixture passed on155; repeat156 and expand authentication/permission/extension/network tests. No container UI or isolation claim. |
| TABS-01 (§7): vertical/horizontal, title/favicon/loading/audio/capture, pin/groups/multiselect/reorder/window movement/search/recently closed | Vertical/native model + bounded lifecycle observed; wider interactions unverified | `TabStripModel`, native collection controllers and sidebar; physical reorder confirmed by Lokesh. Optional horizontal native mode now has bounded156 command/panel/restart checks; utility rail/focus remain vertical-only. Nested folders/opener grouping unimplemented. Multi-select/move/capture and large-list matrix open. |
| TABS-02 (§7–8): duplicates/archive/retention/restore; named snapshots selected/space/window, dedupe/layout/corruption/backups | Duplicate discovery and scoped snapshots verified bounded; archive planned | Native tab model remains source of truth. 25 native model/review/navigation tests plus actual scope capture/save/rename/delete/recover/new-window restore/pins/private exclusion/restart and stale-editor checks; crash/corruption and organization restore gates remain.  No automatic archival or silent rearrangement. Need protected-activity eligibility, private exclusion, non-destructive new-window/space restore and corruption/interrupted-write fixtures. Snapshot data is private. |
| SPLIT-02 (§9): real pair/layout/divider/focus/navigation/open existing/new/swap/separate/session | Implemented, partly verified | Real `MultiContentsView`/split model. Prior split report + current retest; no fake iframe/screenshot. Permission-free extension popup/focus now checked in both panes and stacked layout on155; requesting-origin location denial checked. Swap, cross-window, media/capture, renderer-crash and broader session/ratio/extension qualification remain. Bounded grid deferred. |
| PEEK-02 (§9): explicit context action/modifier, origin, Escape/focus, promote tab/split, managed lifecycle | Verified bounded explicit context preview and source-split promotion157; modifier planned | Native popup Browser, actual origin and guarded close; same-WebContents promotion into new same-profile normal window. [Evidence](../reports/verified/2026-10-26-native-quick-peek.json). Permission denial, beforeunload Cancel, fullscreen, child popup, download, private marker exclusion and normal-restore omission observed. No pointer-hover fetch path; pure-hover/VoiceOver/extension/stress/crash checks still open. |
| COMMAND-01 (§10): unified registry, search actions/settings/tabs/spaces/bookmarks/history/aliases, shortcuts/gestures/chains | Partly implemented and bounded verified | `l_browser_commands_view.cc`, shortcut editor and native actions. Tabs/bookmarks/history/actions, settings search and two shortcut edits work. Native search-alias settings/editor and loopback keyword navigation/restart checked on156; alias result provider, unified general registry, broader rebinding/gestures and bounded declarative chains remain. Two-action versioned clipboard transfer now has bounded native/UI/keyboard/privacy/stale-editor evidence. No arbitrary scripts/shell execution. |
| APPEAR-01 (§11): native tokens, light/dark/system/contrast, accent, density/sidebar/actions/tab mode/focus, modules/media/motion/presets/preview/transfer | Partly verified; full foundation in progress | Native token headers, native appearance/Mojo prefs, `assets/start/`. Version 5/33-field validation and legacy migration; clock/timer layout bounded verified. Named library bounded verified on156; supported placement choices and full contrast/OS matrix open. Origin/private/security surfaces preserved. |
| MEDIA-02 (§12): local imports, formats/poster/playback/crop/focal/brightness/storage/recovery/removal | Verified bounded, extended failure matrix unverified | `local_video.ts` and media report: explicit 32 MiB WebM slot, VP8/VP9 decoder probes, poster, controls, Apply/Cancel/restart/hidden lifecycle. Quota/eviction, corrupt stored data, crash-atomic media/prefs, sustained energy and full OS matrix remain. No unsolicited remote feed. |
| WIDGET-03 (§12): move/resize/snap/keys/lock/undo/responsive/persistent; clock/timer/notes/tasks/shortcuts/reading/downloads | Clock/timer layout verified bounded; notebook panel verified bounded; spatial integration verified bounded | `widget_layout.ts`, `widget_editor.ts`, notebook panel modules verified bounded; shared widget layout verified in bounded scope. Extra widgets not assumed. Existing destination component is upstream; reading-list/download widgets not implemented; saved looks include existing canvas geometry but not private contents. Optional work must stop when hidden. |
| RESOURCE-01 (§13): memory saving/keep-active/manual sleep/discard, real resource views and battery reduction | Native settings/keep-active persistence bounded verified on156; lifecycle qualification incomplete | `performance_controls/` and performance-manager policies retained. Real exception/unsaved-form/audio/capture tests required. Short scene CPU samples exist; no startup/p95/battery suite, enforced RAM/CPU/network sliders or browser-wide limit claims. |
| RESEARCH-01 (§14): reader typography/theme/width, reading list/offline, bookmark folders/tags/search, linked notes, timer/site block, captures/PDF/speech | Upstream reader/list/bookmarks/print retained, product acceptance incomplete | 23October native155 fixture checks cover reader extraction, Serif/light/dark/spacing, restart persistence, native shortcut, private indicator, find and reading-list save/read/reopen. Historical155 preview rendered3 pages with disabled Save in both product and unmodified155. Candidate156130 now has actual native one-page PDF export/reopen and ReadingList/zoom command evidence (26October); no historical155 fix or broad printing claim. Wider reader/offline/print compatibility remains open. Timer works; local notebook panel verified bounded. One explicit source link per local notebook now verified bounded160; automatic source capture/per-page notes/tags, safe offline/capture workflow, optional site blocking and macOS read-aloud not implemented. |
| MEDIA-03 (§15): media/PiP/mute/download history/progress/cancel/resume/reveal/safe open | Upstream, smoke-tested subset only | Native155 download retry, pause/resume/cancel, history search, Finder reveal, exact file hashes, normal-history restart and private-entry disposal checked23October. Injected truncation retried from zero; Range continuation, transport/restart/disk/dangerous-file and broad media qualification remain open. Quarantine attribute presence alone is not a security pass. No universal downloader/DRM/paywall bypass. |
| PANEL-01 (§15): explicit web panels/profile/origin/permissions/promote/pause; RSS/Atom | Planned / RSS deferred | Managed-page lifecycle required; no bypass of embedding boundaries. RSS requires safe bounded parsing/polling/conditional fetch and no tracking. No email/calendar service added. |
| COMPAT-01 (§16): DevTools/extensions/PWA/upload/TCC/WebRTC/autofill/passkeys/print/media | Upstream preserved, partial smoke coverage only | Baseline/identity and23October155 popup matrix retained;27October156 matrix repeated normal/collapsed/focus/narrow overflow/fullscreen, both split panes/stacked input restoration and private exclusion. Private opt-in remains off. Marketplace/update/site-access/private commands, authn/password lifecycle, PWA, uploads/TCC/screen share/WebRTC/printing codecs need explicit runtime evidence. Restricted APIs/credentials not supplied. |
| RESET-01 (§17): understandable current-site/time/profile category clearing, exceptions/retention/files | Native clearing retained; product reset workflow planned | Before adding a second flow inspect native settings and semantics. Bookmarks/passwords/actual downloads excluded by default; no forensic-erasure claim. |
| MAC-01 (§18): menus/traffic lights/drag/resize/fullscreen/Retina/appearance/Keychain/files/share/default/external/multidisplay | Preserved and partly verified | Native frame/identity reports; wider accessibility, default registration, share, multiple displays, signed-app TCC/external-link matrix unverified. Local development signing is not release signing. |
| SERVICES-02 (§19–20): sync/mobile/collaboration/translation/aliases/breach/reputation/VPN/AI/DRM | External dependency / Deferred | Existing service table; no provider/accounts/cost or data transfer chosen. Each needs provider/data/auth/cost/license/operations/failure record before UI. Upstream AI/sign-in affordances need cleanup; no product AI capability claimed. |
| NET-01 (§3,19–21): actual background/service network inventory and truthful privacy material | Partial155 capture verified; complete attribution unverified | Returning-profile native export recorded12 HTTPS request-start events over74.397s on local start page. `netlog_summary.py` defaults to aggregate-only and includes only explicitly reviewed exact hosts. No request-success/payload/telemetry-free claim. First-start/private/search/conditional flows, precise callers and provider terms remain gates; repeat156. |
| RELEASE-01 (§21): pin/security monitoring/replay/licenses/build/rebase, release blockers/signing/signed updates/failure rollback/privacy/changelog | Maintained tooling/docs, release incomplete | `docs/UPDATES.md`, `RELEASE.md`, license notices and patch replay. 156 clean baseline built/launched;81-patch native port compiled and bounded smoke/service checks passed (23October). Broader runtime/security qualification and pin promotion remain open. Complete dependency/network inventory, Developer ID/notarization/stapling and authenticated update/rollback remain gates. No public app/site/release submitted. |

The execution order remains A→B→C→D→E→F→G→H, with independent investigation
allowed while a native build is running. A bounded milestone pass never completes
the full master specification. External decisions remain separate from local work.

##156 runtime continuation,23 October

The81-patch candidate now has bounded normal/private fixture disposal, real scene
visibility, native picker navigation and VP8 wallpaper Apply/decoding/pause/resume/
Cancel evidence. Deliberate normal restart exposed pending normal page loads with
an OSCrypt Keychain wait; private HTTPS still renders. Pin promotion remains
blocked. This preserves earlier155 passes without treating them as156 qualification.
See the dated engine-156-runtime report and active STATUS for exact state.

## Candidate convenience additions

| ID | Benefit / scope | State | Implementation | Evidence / remaining checks |
|---|---|---|---|---|
| COPY-01 | Explicit URL and campaign-link copying (§5,10) |156 candidate implementation; bounded private clipboard checks | Chromium CopyURL and modular native review/parser; no implicit navigation change | Six native test cases and actual private before/after/original/signed-style/Escape checks. Final native origin/foreground and Cancel→Shift+Tab→Space clipboard checks passed in private fixture; normal/VoiceOver/policy/OS matrix remains open. |

### Candidate156 command-space and Keychain follow-up —24 October

[Space provider evidence](../reports/verified/2026-10-24-space-commands.json): existing
registry queried, All/Spaces filtering and Return switching to real saved group,
normal restart and private exclusion observed. Stable-ID deletion/rename races,
full multiwindow and VoiceOver remain unverified. Existing scoped Keychain evidence
now includes the explicitly authorized candidate identity addition and actual
normal encrypted-cookie restart/private-empty checks. No active pin promotion.

[Native Crimson control evidence](../reports/verified/2026-10-24-native-crimson-controls.json)
records actual light/dark/alternate-accent/Cancel/keyboard/private checks separately
from compilation/replay and approximate screenshot contrast samples. Full assisted
accessibility and high-contrast/OS/extension-theme matrix remain open.


##156 native layout continuation —24 October

Native horizontal tabs reuse Chromium's existing controller/preference. Commands
now anchor to a drawn native control or actual active tab, not an empty hidden
toolbar. Shift+Cmd+P exposes Switch tab layout and Manage spaces through the same
services. Snapshots/shortcut/link review and private-provider exclusions received
bounded checks. The native rail and temporary focus mode are vertical-only; no
nonfunctional horizontal focus action is shown. This upstream mode preference is
not yet part of v5 appearance transfer or saved looks. Native model/pins/groups
remain authoritative; full horizontal accessibility/drag/extension/split coverage
is open. [Evidence](../reports/verified/2026-10-24-horizontal-native-access.json).

[Scoped snapshot evidence](../reports/verified/2026-10-25-scoped-session-snapshots.json):
real native selection/focused-group capture, dormant restored entries, changed-review
and concurrent-editor refusal, private exclusion and normal restart checked on109.
Only URLs/pins are saved; no claim of group, space or split-layout restoration.

[Snapshot storage guards](../reports/verified/2026-10-25-snapshot-storage-guards.json):
wrong-type/future-version fixtures refused in the real browser without replacing
their raw data. Existing normal library, new save/recovery/private exclusion and
normal restart checked on111.11 separate PrefService cases and166 tooling tests pass;
whole-profile corruption, power loss and crash-atomic recovery remain unqualified.

[Native productivity settings evidence](../reports/verified/2026-10-25-native-productivity-settings.json):
command access reuses upstream site-search and performance preferences; actual
loopback alias navigation and normal-restart persistence checked. Memory settings
are verified as settings, not proof of deactivation or measured resource savings.

[Unconfigured service-shortcut evidence](../reports/verified/2026-10-25-service-shortcut-eligibility.json):
Gemini built-in settings/exact/partial keyword routes gated; four real provider
regressions and bounded normal/private/custom-engine/restart checks pass on114.
No AI integration or complete network-service audit is claimed.

[Opt-in network defaults evidence](../reports/verified/2026-10-25-opt-in-network-defaults.json):
115 changes only registered defaults for automatic suggestions and speculative page
preloading. Fresh native settings/restart and retained explicit opt-in choices
checked; bounded exporter samples distinguish completion endpoint starts with an
explicit positive control. No general network-absence or payload claim. Manual
Google search hit a provider challenge; HTTPS Example Domain rendered. Native
size-limited NetLog export failed twice; ordinary manually stopped export worked.
Broader policy/private/provider/preloading and outbound attribution remain open.

[Native policy adapter evidence](../reports/verified/2026-10-25-native-network-policy.json):
original local-domain policy installed by the browser-owned DNR component, with
actual controlled request/worker differences, top-site exception, normal restart,
private exclusion and future-document preservation. Ten native model cases pass;
no production list, privacy center, cosmetic filter, blocked-ad counter or safe
remote updater is claimed. Native119 uses the upstream Views omnibox onMac after
two cold WebUI-popup validation aborts; bounded rapid/new-window/private/HTTPS
checks pass, underlying optional WebUI race remains unqualified.174 tooling tests
are distinct from those observed browser checks. Original8-tab space and6 snapshot
entries retained; all26 whole-section completion states remain partial/maintained.


[Native rule-editor evidence](../reports/verified/2026-10-26-native-network-rule-editor.json):
candidate120–126 adds guarded regular-profile custom hostname rules through native
command search. Add/remove/filter, draft Cancel, reset, stale-window refusal, matcher
acknowledgment, actual local allow/block/exception requests and private exclusion
have bounded runtime checks.20 native model/store tests and174 root tests are
separate evidence. Full26 completion states above remain partial/maintained.
No maintained third-party list/cosmetics/decision statistics/update pipeline or
PageInfo protection center is claimed; full accessibility and policy/guest UI matrix remain open.

[Site-information entry evidence](../reports/verified/2026-10-26-site-information-rules.json):
127 reuses the same editor from regular HTTP/HTTPS PageInfo. Native security,
cookie and site-settings controls remain above it. HTTP/HTTPS origin review,
three repeated transitions/focus restoration and private-entry exclusion received
actual checks. Full protection-center and broad accessibility gates remain open.


[Shortcut preference safety evidence](../reports/verified/2026-10-26-shortcut-transactions.json):
139–141 keeps the existing two-action/version1 system, adds draft Reset/Cancel,
full-document stale write refusal and explicit Refresh, preserves future/managed/
read-only data, and fixes implicit AppKit Shift comparison.7store+3menu native
cases and actual default/custom/conflict/Cancel/two-window/private/future-data
checks passed in bounded scope. Full command rebinding/export remains unfinished.
An early Quit during startup restoration hung the disposable test process after
Keychain waiting; exact future preference was retained through diagnostic SIGTERM
and restored. Recovery reopened synthetic tabs. This is an OPEN reliability gate,
not a graceful-quit or comprehensive crash-recovery pass.


[Recovery Quit evidence](../reports/verified/2026-10-26-restoration-quit.json):
142–144 adds a native cancellable wait/retry for explicit Quit during synchronous
recovery with a parent window.6 lifecycle tests and actual pending-sheet display,
queued exit, restart/tab/shortcut preservation and ordinary post-recovery Quit
passed in bounded scope. Actual Cancel button, no-window/power-off and wider
failure/accessibility paths remain unqualified. Earlier hang stays in the evidence
history; this is not a full crash/session/release pass. No session/crypto changes.


[Shortcut transfer evidence](../reports/verified/2026-10-26-shortcut-transfer.json):
145–149 adds bounded version1 clipboard JSON for the existing two bindings, with
explicit preview/Apply/Cancel, saved-only export and stale-editor protection.
4native format tests and actual roundtrip/refusal/Cancel/Apply/persistence/private/
keyboard/two-window import checks passed in bounded scope. Actual screenshot
inspection caught compressed actions and keyboard traversal caught skipped buttons;
both repaired and checked in149. File picker, broad rebinding and VoiceOver remain
open. Updated stale alias/PDF inventory wording to reflect existing dated evidence;
those completed features were not rebuilt or reimplemented.

[Custom-rule count evidence](../reports/verified/2026-10-26-custom-rule-counts.json):
Candidate150 exposes only the existing own-component per-tab aggregate through an
exact regular-profile bridge and reviewed-document snapshot. Real9→3 requests
matched6 blocks; two batches12; reload0; pause/allowed9→0; private no rule entry.
Explicit Refresh retained draft text, keyboard activation checked, stale document
refused through native-menu reload. Off is unavailable rather than fabricated0.
No feedback permission, request-history collection, counter persistence or polling.
Added upstream lifecycle regression is not executed; broader worker/crash/profile/
VoiceOver/extension races remain open. This does not deliver maintained filter lists.

[Browsing-data review discovery](../reports/verified/2026-10-27-browsing-data-review.json):
Candidate151 adds a regular-only command using the existing upstream deletion dialog.
Actual query/Return/category inspection/Cancel/private omission checked. No deletion
was performed. Full original site/time/category reset and retention tests remain.

[Exact-site settings review](../reports/verified/2026-10-27-site-settings-review.json):
Candidate152 command search shows the reviewed regular HTTP/S origin and opens its
existing native data/permission settings after weak-document/profile/origin checks.
Actual HTTPS and HTTP+port destinations, internal/private omission and retained
page checked. No permission or data change performed. Stale/moved-tab races and
permission revocation remain unverified; later automated input dismissed the
bubble on the denial fixture, so no additional pass or failure diagnosis inferred.

[Candidate tab-audio regression](../reports/verified/2026-10-27-tab-audio-regression.json):
Unchanged152 local-file fixture showed real Audio playing, context-menu Mute Site
→Audio muted, Unmute/Stop→stopped and closed-tab restore without autoplay. Only
new fixture tab was closed; existing pages retained. Disabled indicator glyph is
not claimed clickable. Private/stream/capture/PiP/device-output/resource qualification
remains; this is a bounded156 regression, not complete media support.

[Permission/tab lifecycle observations](../reports/verified/2026-10-27-permission-tab-lifecycle.json):
Owned fixture Block→Ask→native prompt→NeverAllow/Block, private override isolation
and fresh private re-prompt checked; original normalBlock restored. Restrictive
normal permissions can apply privately. No sensor grant or priorAllow-revocation
qualification. New reviewed-tab destruction refused stale count refresh; one-tab
native-menu movement retained page and fresh exact-origin settings review.

[Native reviewed-site guard](../reports/verified/2026-10-27-reviewed-site-target.json):
153 helper and seven actual content-harness tests exercise document/context races;
product build and exact replay passed. Integrated153 HTTP/HTTPS origin navigation
and private command exclusion passed bounded live checks. Saved HTTPS settings
capture inspected without observed overlap. Do not infer full permission, renderer,
VoiceOver or drag qualification from native harness tests.


[Chromium156 extension layout follow-up](../reports/verified/2026-10-27-extension-layout-156.json):
Native required Xcode components finished, first-launch/preflight passed, guarded154
product provenance updated with0 compile actions. Actual no-permission popup matrix
passed within the dated scope; no marketplace/private opt-in/host API/VoiceOver claim.


[Selected-tab lifecycle follow-up](../reports/verified/2026-10-27-tab-multiselect-window-move.json):
Actual Shift-selection, plural context movement to new and existing owned windows,
pin/unpin and input retention passed within scope. Pointer detach/merge and
VoiceOver remain unverified; AX enumeration order is not proof of visual tab order.


[Native resource-inspection command](../reports/verified/2026-10-27-native-task-manager-command.json):
Candidate155 built/replayed and normal CPU query opened actual native Task Manager
with changing real resource columns. Private full action-list omission observed;
filtered private-query attempt inconclusive. Browser-wide scope is labelled; no
new sampler, resource limits, process termination or benchmark claim introduced.


[Tab accessibility child-order repair](../reports/verified/2026-10-27-tab-accessibility-order.json):
Candidate156 patch156 fixes reproduced selected-unpin AX/visual ordering and middle
insertion using model-relative physical child order.17 native tests/product build/
exact replay and bounded normal GUI checks passed. Direct drag, full VoiceOver,
split/private stress remain open. User reprioritized unfinished product features;
non-blocking polish is deferred, data/security-blocking failures are not bypassed.


### Reader command checkpoint158 —27 October

Command search now delegates Open reader mode to Chromium’s existing reader.
Actual normal/private fixture extraction, native origin/private state, original
draft retention and focus restoration passed bounded checks. See
[the evidence](../reports/verified/2026-10-27-reader-command.json). This does not
qualify arbitrary extraction, voices/read-aloud, offline saving or full accessibility.


### Source-linked notebook checkpoint160 —27 October

The existing private local notebook can save one optional user-entered source link.
Actual validation refusal, explicit exact-URL opening, unsaved rollback, reload and
normal restart retention passed bounded checks. Recordv1 migration/history and
unsafe URL rejection have production-model tests. See
[the evidence](../reports/verified/2026-10-27-notebook-source-link.json). This is
not automatic page capture or a per-page research library; notes remain outside
appearance exports and source control.


### Built-in appearance presets161 —27 October

Midnight Glass and Porcelain join existing Crimson/Focus/layout presets in one
shared appearance-definition module. Native frame/start-page preview, Cancel,
Apply/reload, selected-state matching and notebook preservation have bounded checks.
Real local webpage/site information under Porcelain was inspected. Both added
presets use still scenes and solid supported surfaces; no native glass/material
claim. See [evidence](../reports/verified/2026-10-27-built-in-presets.json).


### COMMAND-CHAIN-01 — bounded native chains164,27 October

**Benefit:** reopen a chosen set of pages without replacing existing tabs.
**Status:** verified in bounded scope. Reuses native commands/navigation and exact
regular-profile window; one local versioned preference and prior-version recovery.
Three actions: new_tab/open_url/focus_address. Eight chains/eight actions/32KiB,
strict URL/schema validation, no execution on Save/import. Full-origin/URL review
and explicit Run; private/guest entries refused. Actual Save/no-request, real URL
Run/address focus, unsaved/recovery, stale editor/run refusal, owner teardown and
restart/private admission evidence: [report](../reports/verified/2026-10-27-bounded-command-chains.json).
Native schema/store13 tests and final164build/replay passed. URL configuration is
private data, excluded from theme exports/source control. **Next:** supported native
space/split/focus actions and broader keyboard/VoiceOver/crash qualification; no
arbitrary shell, privileged scripts, imported auto-run or webpage automation.


### COMMAND-CHAIN-02 — native focus entry and selection166

**Status:** verified bounded. `enter_focus` shares existing native rail state and
recovery; repeated entry stays focused. Horizontal preflight refuses the whole
chain before earlier New tab steps. Actual source/draft/origin retention, recovery,
second/third-chain reviews, private exclusion and protection-opener smoke passed.
166 repairs a non-first-chain iterator invalidation found after164 first-chain
checks, with15 native tests including independent-copy regression.
[Evidence](../reports/verified/2026-10-27-command-chain-focus-selection.json).
**Next:** scoped native split action using only pages created by that chain; broad
VoiceOver/crash/race and whole-product requirements remain unfinished.

### COMMAND-CHAIN-03 — split pages opened by the current run169

**Status:** verified in bounded scope. Benefits: open a chosen pair of URLs
in native side-by-side split without replacing existing pages. Depends on native
navigation outputs, exact regular-profile owner and Chromium split/tab model.
Schema requires two earlier URL actions and at most one split; pinned, moved,
destroyed, cross-profile and already-split pages are refused. No page scripting.
Acceptance: review/save performs no navigation; explicit Run pairs only its own
two pages, retains original tabs, supports native separation and correct focus.
Evidence:16 focused tests,169 exact replay, validator and product build pass.
Actual fourth-chain Run paired its own two pages, retained original tab, updated
focused address and retained draft through separation; Incognito query excluded it.
[Evidence](../reports/verified/2026-10-27-command-chain-split.json).
**Next:** bounded space actions and broader lifecycle/permission qualification.

### COMMAND-CHAIN-04 — bounded space creation171

**Status:** verified in bounded scope. First-step-only `create_space`
uses a validated name and the existing saved-tab-group/space controller. No
container isolation, new registry, or automatic chain execution. Depends on
completed session recovery, regular profile, unmanaged preferences, free capacity
and a distinct name. Whole-chain preflight precedes all mutations.
Acceptance: Save/review makes no space; explicit Run creates/selects one space,
subsequent pages use that space, duplicate Run refuses before adding tabs, and
restart/private behavior preserves boundaries.17 focused tests, product build and
171 exact replay passed. Actual3-step Run created selected2-tab native space with
real fixture; repeat refused Nothing ran; Incognito chain search excluded it.
After user completed local Keychain authorization, normal restart and explicit
space selection retained both group tabs and rendered the fixture URL; duplicate
run still refused before dispatch. Broader crash/race/accessibility tests remain. Existing native space rename/order/delete are reused.

### COMMAND-CHAIN-05 — stable existing-space selection172

**Status:** verified bounded. First-step select_space requires exact reviewed name
and stable lowercase UUID. Existing adapter and saved groups remain source of truth.
Readonly editor references supply IDs; preflight and execution both recheck target.
Actual owner selection adds URL to existing group; another-window, missing ID and
mismatched name refuse before URL step. Private query excludes chain. Normalrestart
retains exact definition and3-tab target group.18tests/product/replay passed.
[Evidence](../reports/verified/2026-10-28-command-chain-select-space.json).
Composed space/URL/split/focus dispatched5/5 with both realpages and focus recovery.
Recoverable Close group then explicit chain selection reopened saved3members and
appended requestedURL (4tabs), preserving other space.
**Next:** actual concurrent rename/teardown/VoiceOver/shared/policy matrix remains
unqualified; broader master features remain in registry.

### COMMAND-CHAIN-06 — native draft composer173

**Status:** verified bounded. Native name/space picker/URL/split/focus/address
controls reuse one schema and preference store. Draft only, explicit replacement,
Cancel and separate Save/Run.20tests/build/replay passed; actual Cancel/invalidURL/
implicit-replace refusal, draft-discard, explicitSave/realRun/private gate checked.
[Evidence](../reports/verified/2026-10-28-native-chain-composer.json).
**Next:** prefill compatible existing chains; advanced ordering stays in JSON.
Full VoiceOver/race/policy and broader product requirements remain unfinished.

### COMMAND-CHAIN-07 — compatible native prefill174

**Status:** verified bounded. Native picker only loads faithfully representable
orderings, retains exact space reference/URLs/options, resets explicit replacement.
Advanced ordering remains in JSON.21tests/build/replay; actual field loading/reset,
replacement refusal, URLedit/Save and restarted realRun5/5 passed.
[Evidence](../reports/verified/2026-10-30-native-chain-prefill.json).
**Next:** dedicated missing-target form check and broader keyboard/VoiceOver.

### PRIVACY-GPC-01 — explicit preference signal176

**Status:** compiled; native default-off settings control observed; request/API runtime unverified. Existing registered preference,
renderer watcher and Chromium GPC transport/API paths, no forced signal. Mac-only
native settings exposes explicit default-off choice; no geographic eligibility
service/history. Official site/spec links verified30October2026. Loopback fixture
covers navigation/page/frame/dedicatedworker/SW; server echo/path and JS syntax
checks pass. Added renderer preference unitcase not run. Metal prerequisite installed; resumed176 build succeeded in6h24m/45,361steps.
Native175/176 exact replays pass. On31October, new ownedprofile showed the GPC
switch OFF and truthful disclosure. Fixture navigation waits on local Keychain
authorization; request signals have not been observed yet.
**Next:** actual off/on/off headers+API and profile/private/worker/restart
verification before source checkpoint push. Not anonymity/blocking.

### PRIVACY-FP-01 — fingerprinting architecture boundary, 30 October

Threat model, explicit exclusions, rejected spoofing shortcuts and acceptance
requirements are recorded in [SECURITY.md](../SECURITY.md#fingerprinting-threat-model-and-implementation-boundary).
Primary W3C/Chromium references were retrieved and reviewed. This completes the
focused architecture decision only; dedicated defenses, fixtures, compatibility
and population-level efficacy are **not implemented/verified**. No third-party
source, telemetry, remote test service or new control is introduced. Next action:
evaluate a maintained implementation and licenses against that boundary before
any adapter or efficacy claim. GPC remains separate and pending runtime evidence.

### PRIVACY-GPC-02 — renderer preference repair177,31 October

176 compiled and default-off signal checks passed in a new owned profile. Enabled
acceptance FAILED: page/frame/dedicated-worker remained false/no header even after
reload, while serviceworker sent true/1. Native setting alone was not a pass.
Root cause: platform renderer getter overwrote the embedder profile choice with
content's DevTools-only defaultfalse.177 preserves that choice, with explicit
DevTools true/false precedence also used by worker preference resolution.
17-step incremental build37.74s and exact replay passed; native browser regression
case added but not run. Repaired-app runtime waits for a new local Keychain prompt.
No enabled GPC product claim or adapter push until fixture qualification.

### PRIVACY-GPC-03 — repaired signal177,31 October

**Verified within bounded scope:** actual normal/private fixture headers and APIs,
live off/on/off changes across page/frame/dedicatedworker/serviceworker, and
saved-on persistence across normal quit/repaired-app launch. Native default-off
and truthful disclosure observed. Private windows closed; testprofile returnedoff.
176's enabled failure remains recorded above;177 repair built17steps/37.74s and
exact replay matched. Native C++ regression cases added but not run separately.
[Evidence](../reports/verified/2026-10-31-native-gpc.json). Cross-site/redirect/shared
workers/DevTools/crash and broader restarts remain unqualified; not anonymity,
request blocking or guaranteed site honoring. No public release or engine promotion.

### Continued qualification — cross-site GPC and missing-target composer31October

GPC177 now has bounded normal disabled/live-enable/reloaded-enabled/live-disable
and private-enabled coverage in a localhost child of127.0.0.1. Explicit origins,
server route whitelist and fresh MessageChannel replies retained; HTTP and3Node
protocol checks pass. [Evidence](../reports/verified/2026-10-31-native-gpc-cross-site.json).
No native rebuild; process-assignment/full-isolation, redirects/sharedworkers and
private-disabled cross-site remain unqualified.

Compatible-chain composer loaded an unsaved missing-reference draft, disabled
Update draft, preserved it on Cancel, and discarded it without saving. Existing
tabs retained; nothing ran. [Evidence](../reports/verified/2026-10-31-native-chain-missing-target.json).
Keyboard focus and explicit retarget/save remain open; this is not a general
keyboard pass or a replay of the earlier actual deleted-space runner test.

### MAINT-STATE-01 — candidate recovery/staging tooling31October

Candidate-scoped records preserve the read-only legacy checkpoint. Explicit reviewed
selection, compiled predecessor validation, owner-only preparation and exact official
tag acquisition guards are implemented. Full211 tooling tests and actual no-switch
preparation/idempotent/old-port inspection passed.
[Evidence](../reports/verified/2026-10-31-engine-transition-tooling.json).
No new Chromium source sync/build or application updater is implied; clean baseline,
port and runtime acceptance remain required. Active pin/defaultcandidate unchanged.


### SESSION-RESTORE-02 — explicit repeated-URL selection,31 October

Verified in bounded156.80 scope (patches178–179). Session snapshots offer an
unchecked-by-default restore-only option to skip repeated exact canonical URLs.
The first saved occurrence and pin state win; queries/fragments remain distinct.
Native planned-URL rows and counts show what will open. Saved collections and other
windows are untouched. No schema migration or theme-export data is introduced.
28 focused native tests, product build, exact replay and real checked/unchecked/
restart/private-admission tests passed in the recorded scope. See
[the evidence](../reports/verified/2026-10-31-snapshot-restore-selection.json).
Runtime pin/fragment and broad VoiceOver/keyboard coverage remain open. This does
not finish split/group session recovery or optional archiving.


Snapshot keyboard followup180: actual179 traversal skipped the checkbox. Explicit
native focus behavior now admits it to Tab order; real Tab/Space selection,
preview and restore dispatch passed. After the user completed local Keychain authorization, both final180 restored
pages rendered in the existing process; saved3-entry collection and Escape focus
restoration also passed in bounded scope. Repeated authorization remains unresolved. See
[scoped evidence](../reports/verified/2026-10-31-snapshot-restore-keyboard.json).
Full VoiceOver remains unqualified.


### SESSION-SPLIT-03 —native split snapshot recovery,1 November2026

Verified bounded on156.80/181: complete two-page side-by-side/stacked pairs now
retain layout/ratio metadata in version2 snapshots. Native review shows layout;
Chromium RestoreSplit creates fresh pair IDs in new regular windows. Scope/dedup
filtering dissolves orphan metadata. v1 collections remain readable; explicit
writes upgrade to v2. Future/malformed layouts refuse without data replacement.
44 focused tests, product build/replay, real save/restore/dedup/restart/private
admission checks passed; nondefault ratio runtime remains unverified. Native group/
space organization, full crash/media/permission/assistive matrix remain unfinished.
[Evidence](../reports/verified/2026-11-01-session-split-recovery.json).


### SESSION-GROUP-04 —copied group organization,1 November2026

Bounded verified on156.80/182–183: focused group capture, names/native colors,
fresh group restoration composed with native splits, original-owner preservation,
legacy collection retention across v3 saves/restart, localized review and private
entry exclusion.48 focused tests/build/replay and actual runtime checks recorded.
Groups reopen expanded; original space IDs/icons/order are not copied. Existing
Spaces controller can register copied groups manually. **Open defect:** normal
selected-space saved-group reopen lost a split; explicit snapshot recovery kept it.
That path and full crash/assistive/media/policy matrices remain unfinished.
[Evidence](../reports/verified/2026-11-01-session-group-recovery.json).


### SPACE-SPLIT-05 —ordinary selected-space split recovery,1 November2026

Bounded verified on156.80/186. The saved-group reopen gap recorded under183 now
has a GUID-only local layout adapter. Actual stacked pair persisted through normal
Quit/reopen with correct pages and a third tab retained. Intentional unsplit stayed
ordinary after the next restart; private splits did not persist layout records.
5new storage tests/build/exact replay passed. No URL copies, original-space UUID
reassignment or cloud integration. Recoverable group Close/reopen and whole-group move to another window, close
and rail reopen now retain the pair and all3 members in bounded runtime checks.
One controlled disposable-process crash now yields to native Restore and restores
the real3member group/stacked pair after explicit confirmation, with one recovered
fixture window. Broader crash/policy/assistive and arbitrary ratio remain open.
[Evidence](../reports/verified/2026-11-01-space-split-recovery.json).

### SESSION-ACTIVE-06 —saved active page,1 November2026

Bounded verified156.80/187–188: schema4 retains optional active page, legacy1–3
admission/fallback, at-most-one validation, exact dedup transfer and live stale-review
checks. Native recovery resolves actual inserted pages after groups/splits and
focuses the selected WebContents after showing the window.187 restored bottom
origin but left keyboard focus top;188 repaired it.50focused tests, build/replay,
actual bottom save/restart/restore/Tab/Return, legacy fallback and private exclusion
passed. Actual later-active-duplicate GUI review/dedup/restore now passes:4saved→3restored,
retained exact URL2/bottom remains active/focused; source4tabs unchanged.
Without dedup, ordinary fourth tab was selected/focused; recoverable deletion and
recovery retained4URLs/group/split/active marker without opening pages.
Nondefault ratio/VoiceOver and broad lifecycle remain open.
[Evidence](../reports/verified/2026-11-01-snapshot-active-page.json).

### CAPTURE-01 —explicit native region capture,1 November2026

Bounded verified156.80/189–190: command search exposes upstream macOS capture,
with explicit copies-image label, regular-only/native enabled admission and weak
owner/visible-page checks after panel closure. Lokesh physically confirmed preview;
native Download History showed completed32.6KBPNG and the exact local selected
fixture crop was inspected.190build/exact replay/check_project passed. Automated
drag selected text; transient preview AX was later observed but dismissed between
calls. Pre-selection Escape/split bounds/races/VoiceOver remain unqualified; no
scrolling full-page capture claim. Captures stay outsideGit/theme export.
[Evidence](../reports/verified/2026-11-01-native-region-capture.json).

### CAPTURE-02 —keyboard-visible viewport capture,1 November2026

Bounded verified156.80/191: explicit visible-page option in same native pipeline,
keyboard command/preview/Download, ordinary rendered fixture1824x2078PNG and active
bottom-pane1772x1002PNG visually inspected, private command absent/source retained.
Native split close-view overlay appears in pane image; no pure-page-only or full
scrolling capture claim.93step build/exact replay/project check passed; initial
blank viewport during Keychain wait was not accepted. Full lifecycle/VoiceOver open.
[Evidence](../reports/verified/2026-11-01-native-visible-capture.json).

### CAPTURE-03 —renderer surface and explicit region selection,1 November2026

Bounded verified156.80/192–194: rendered split-bottom viewport excludes the native
close control. Lokesh reported193 region command showing a previous image;194
explicitly requests region mode even when accessibility detection is active. Two
actual native drags produced distinct selected-area PNGs; Escape dismissed the
overlay. Visible-page capture remained functional and private command search hid
capture. Build/replay passed. Physical recheck, VoiceOver region use, race/error,
protected media and broader DPI/multi-display checks remain open. Separate
keyboard-visible-page capture remains available. [Evidence](../reports/verified/2026-11-01-renderer-page-capture.json).

### CAPTURE-04 —completion target guard195

Controlled delayed callbacks exercise the exact production predicate: changed pane,
window move, missing/closing owner and null identities refuse delivery; unchanged
target accepts. Seven cases pass; removing active-pane validation makes the test
fail. Callback uses original-window weak lifetime and current active tab before
clipboard/preview. Build/replay passed. Actual active top-pane preview/download
produced an inspected renderer-only fixture PNG; private command excluded. Full
renderer timing, close/reload races and VoiceOver remain unqualified.

### PRIVACY-RESET-02 — scoped native review196

Command search opens an original native explanation before the upstream profile
time/category dialog or exact current-origin settings. Internal pages omit site
route. Review describes sign-out, download records versus actual files, bookmarks/
password boundaries and no secure-erasure claim. Weak owner and active-site checks
prevent stale routing; no custom deletion backend. Native screenshot inspected;
both routes, site confirmation Cancel and profile Cancel observed. All four seeded
storage markers remain after Cancel. Private command excluded. Build/exact replay
PASS. Actual deletion, post-clear preservation, signed-out sessions, saved-password
fixtures, exceptions and broader accessibility remain unverified.

### PRIVACY-RESET-03 —keyboard focus and synthetic clearing197

Bounded verified after explicit deletion authorization in fresh owned profile:
visible Tab focus, Space opens profile review, initial Cancel keyboard activation.
Current-site native deletion removes all4synthetic storage markers. Profile Alltime
selected history/cookies/cache/download records clears markers, history entry and
download record; actual downloaded file and bookmark remain. Other categories off.
Saved-password retention not proven by empty store. HTTP diskcache/time boundaries/
exceptions and broad accessibility unqualified. History counter reportedNone despite
a visible visit; deletion itself passed. [Evidence](../reports/verified/2026-11-01-privacy-reset-clearing.json).

### SERVICE-HISTORY-01 —unconfigured sync gate198–199,2 November2026

Shared service-capability gate closes History sync/cross-device promo eligibility
and History sign-in action handlers. Other-device route shows unavailable text
instead of working-looking cloud controls.199fixed a template lint failure through
Chromium's conditional-rendering convention. Build/exact replay PASS; actual local
visit appears in History, sync promo absent, other-device message visually inspected,
fixture rendered and privacy review keyboard smoke passed. Backend entry guards
source-inspected; direct handler tests and full WebUI suites not run. This is not
a sync implementation or a complete audit of every upstream service surface.

### PRIVACY-RESET-04 —counter scope investigation,2 November2026

Pinned HistoryCounter calls GetUniqueDomainsVisited; HistoryDatabase intentionally
excludes IP addresses and empty/unregistered TLDs. This explains loopback visit
versus None in the synthetic clearing review.197actual deletion removed the visit
and storage markers. No shared history-domain query changed. Counter remains a
local-history usability limitation; registered-domain/time-boundary qualification
is still open. [Source investigation](../reports/verified/2026-11-02-history-counter-scope.json).

### COMMAND-ALIAS-01 —native configured engine aliases200–201,2 November2026

Command input `@shortcut terms` resolves an eligible configured normal GET engine
through TemplateURLService, with upstream escaping. No engine list or preference
system duplicated. Rejects internal/starter, extension-handled, inactive, unsafe
and POST destinations. Destination re-resolved before selection.17parser cases
pass. Actual native-settings alias, reserved/Unicode terms, no request until
selection, deactivation refusal, private routing and no normal private-token result
passed bounded tests.200cold startup missed persisted alias until service load;
201registers load completion, loads and refreshes automatically. Actual201first
command after startup worked without Settings. Both builds/exact replay passed.
POST/extensions/stale-edit/close-load races and full accessibility remain unqualified.
[Evidence](../reports/verified/2026-11-02-command-search-alias.json).

### PRIVACY-SITE-DATA-01 —native site-data control discovery202

Command search exposes the existing site-data and clear-on-exit controls with
regular-profile entry and execution checks. Actual native route/default allow
observed; exact synthetic-origin exception editor accepted input then Cancelled.
Private command excluded. Build/replay PASS. Fixture adds explicit one-hour cookie
option for a valid persistence control; default remains session cookie. Actual
automatic cleanup/control preservation remains pending authorization/Keychain.
Upstream SessionDataService can resume skipped cleanup at startup and intentionally
preserve crash sessions; no immediate secure-erasure promise.
