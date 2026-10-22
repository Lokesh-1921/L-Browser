# Native feature audit — 21 October 2026

This audit separates source presence, bounded runtime observations and release
qualification. It follows the existing native redesign rather than replacing it.
Evidence reports in `reports/verified/` describe the build and conditions checked.
“Verified” below means the listed checks only, not complete compatibility coverage.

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
| Richer widget layout/data and named presets | Planned | Clock/timer geometry and editing Undo/Redo have bounded checks; notes/checklist and the named preset library remain open. |
| Snapshots, duplicate detection and recoverable archive | Not implemented | Real tab model, non-destructive new-window/space restore, private-window exclusion and lifecycle protection for unsaved work/media/capture. Archive default off. |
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
| AI assistance | No product integration selected | Upstream omnibox AI/sign-in affordances were observed; audit/hide unavailable service affordances before release. No history/content transmission or paid provider added. |
| VPN / proxy service | External service not selected | Native manual proxy settings are distinct from a VPN; no custom VPN, credentials or infrastructure. |
| DRM / proprietary media | Requires licensing/entitlements; unconfigured | Probe actual build codecs and legal redistribution/access. Local video support must report unsupported formats rather than changing licensing silently. |
| Public app signing / notarization / update hosting | Requires credentials/infrastructure decision | Developer ID and notarization access, signed update metadata/client verification, owned HTTPS distribution; local development is independent. |

## Custom implementation and observed scope

| Requirement | Classification | Evidence and remaining work |
|---|---|---|
| Independent native app, profile and Keychain | Implemented and verified | Dated identity report; namespaces unchanged by redesign. Public signing and upgrades remain open. |
| Native rail/frame/real vertical tabs | Implemented and verified | HTTPS, normal/private windows, collapse, resize and fullscreen received bounded checks. Drag reorder is Lokesh’s physical mouse/trackpad confirmation; detach/merge remains unverified. |
| Native tab lifecycle and indicators | Implemented but partly unverified | Create, close, reopen, pin and local audio were observed; large collections and broader drag/lifecycle regression remain open. |
| Density, optional toolbar actions/order/labels and layout editing | Implemented and verified | Refinement evidence covers constrained action zone, keyboard movement and persisted preferences. Essential navigation/security controls are retained. |
| Presets, palette, local wallpaper and start modules | Implemented and verified | Bounded refinement observations; malformed wallpaper, complete reset and OS-appearance matrix remain unverified. |
| Apply/Cancel/page-close rollback and v1–v3→v4 import | Implemented and verified | Runtime preview/cancel and schema cases are separate evidence. Preview rollback after a process crash is incomplete. |
| Persistent named spaces | Implemented and verified within a bounded scope | Real saved groups, membership, ordering, safe unregister and clean restart were observed. The crash-startup race is repaired and a disposable two-tab Restore/dismiss regression passed; broader recovery remains unqualified. No cookie/account isolation. |
| Searchable settings | Implemented and verified within Customize | Local index jumps to existing control groups including new scene options; native browser-settings search remains upstream. Query, keyboard jump, no results, Escape and Apply/Cancel/restart received bounded checks. |
| Commands across tabs/bookmarks/history/actions | Implemented and verified | Final category controls, private-provider exclusion, keyboard execution and focus restoration have bounded command evidence. |
| Editable shortcuts and conflict detection | Implemented and verified for two actions | Search/focus only; native/macOS-menu conflicts, Apply/Cancel/Reset and restart checked. General rebinding, international layouts and OS symbolic shortcuts remain unverified/unimplemented. |
| Focus mode | Implemented and verified | Per-window, temporary; preserves sidebar preferences, rail and site identity. Normal/private/fullscreen/narrow checks recorded. |
| Extensions | Implemented but incompletely verified | One local no-permission MV3 popup observed in normal layout. Broader extension, focus/split popup and permission anchoring remain unverified. |
| Accessibility | Implemented but unverified as a complete experience | Native labels/roles/focus and selected keyboard flows observed. Full VoiceOver, contrast, reduced transparency and assistive-technology regression remain open. |
| Crimson Flow first scene | Implemented; bounded runtime checks | Unified native frame and NTP tokens, top-band removal, single capped canvas, local clock/timer, pointer/keyboard arrangement, Apply/Cancel, light preview and private-window distinction observed. Full OS accessibility/performance qualification remains open. |
| Local WebM wallpaper | Verified in bounded scope | Generated VP8/VP9 playback, corrupt/oversized rejection, Cancel/Apply/removal, Cmd+T, restart, actual hidden/visible and Still traces. 47 validation/lifecycle checks are separate. No proprietary codecs or arbitrary file-reading API. |
| Full widget canvas | Planned | Clock/timer resize, lock and undo/redo now have bounded checks; extra widgets, native utility panel, battery adaptation and named-preset library remain open. |
| Native split view | Native integration implemented; product qualification incomplete | Commands reuse real tab/split model and MultiContentsView. Two pages, focus action, layouts, separation/input retention, picker, deny-origin prompt, download, page fullscreen, private window and full-session restart received bounded checks. Earlier inactive-page activation showed stale UI; the 2026-10-22 retest did not reproduce it in either layout. A permission-free popup fixture passed stacked input/dismissal. Full VoiceOver, broader extensions, cross-window/media and recovery remain unqualified. |
| Quick Peek | Not implemented | Needs a managed-page lifecycle, explicit origin and safe promotion/dismissal. |
| Named session snapshots | Not implemented | Sensitive normal-profile data; restore non-destructively to a new window/space, excluded from appearance exports and Git. |
| Duplicate cleanup, archive and multi-select workflow | Not implemented as a product workflow | Native tab search exists. Automated archiving must remain off until lifecycle safeguards are verified. |
| Search aliases, explicit clean-link action, gesture editor | Not implemented as product features | Inspect upstream engine shortcuts first; never silently modify navigation URLs. Native per-site zoom and ordinary copy-link action remain available. |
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
| CUSTOM-01 | One usable customization system | Custom **In progress** | Existing native preferences and v4 export allowlist; media/private contents separate | Current theme/density/actions/preview evidence retained; clock/timer resize/undo verified in bounded scope; notes/checklist and presets next. |
| PRIVACY-01 | Understandable network/cosmetic protections | **Planned**; no built-in blocker shipped | Inspect network hooks, engine/list formats and proprietary-license compatibility before incorporation; signed/validated list-update design | Deterministic allow/block/exception/redirect/frame fixtures, measured counters and overhead required. No misleading protection controls. |
| SESSION-01 | Named recoverable tab collections | Native sessions/groups; custom snapshots **Planned** | Real tab model; private exclusion; sensitive local schema, interruption-safe writes | Restore to new window/space without overwriting forms; corruption/deletion/recovery fixtures. |
| SPLIT-01 | Two real pages in one window | Native integration **Implemented, partly unverified** | Existing MultiContentsView/tab model; earlier inactive-pane observation monitored | Prior evidence retained; current link/focus retest and permission-free popup pass in bounded scope. Full VoiceOver/extensions/recovery remain gates before expansion. |
| PEEK-01 | Explicit link preview | **Planned** | Browser-owned WebContents lifecycle/origin/permission handling | Escape/focus, promote, downloads/popups tests; no hover fetch or iframe substitute. |
| SERVICES-01 | Optional account/provider tools | **External dependency / Deferred** | Provider, data flow, license, credentials, cost and user decision | Existing service table remains authoritative; no paid infrastructure, AI/VPN/sync or unavailable working-looking button added. |


| ID | User benefit / reference | Upstream basis / status | Boundaries | Acceptance/evidence / next action |
|---|---|---|---|---|
| WIDGET-01 | Arrange local tools without drag-only interaction; W3C guidance in ARCHITECTURE | Existing native preview/prefs + original WebUI modules; **Verified**, bounded | Two widgets only; normalized positions, bounded size, profile-wide layout, private timer contents separate | Actual pointer resize/move, keyboard resize/undo, click controls, lock/reset/Cancel, page-close and restart, narrow/light/dark/private checks; dated widget evidence. Full VoiceOver/OS/device matrix open. |
| WIDGET-02 | Notes/checklist and richer optional tools | **Planned** | Sensitive local data excluded from layout exports/Git; reuse layout and lifecycle | Add bounded private data schema, interruption-safe storage and deletion/recovery before showing controls. |
