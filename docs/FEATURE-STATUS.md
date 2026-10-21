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
| Video wallpapers, richer widget layout/data and named presets | Not implemented | Controlled app-owned media import/codec probing first; resource/size limits, Apply/Cancel, responsive keyboard resize, safe migrations and private export exclusion. |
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
| Apply/Cancel/page-close rollback and v1/v2→v3 import | Implemented and verified | Runtime preview/cancel and schema cases are separate evidence. Preview rollback after a process crash is incomplete. |
| Persistent named spaces | Implemented and verified within a bounded scope | Real saved groups, membership, ordering, safe unregister and clean restart were observed. The crash-startup race is repaired and a disposable two-tab Restore/dismiss regression passed; broader recovery remains unqualified. No cookie/account isolation. |
| Searchable settings | Implemented and verified within Customize | Local index jumps to existing control groups including new scene options; native browser-settings search remains upstream. Query, keyboard jump, no results, Escape and Apply/Cancel/restart received bounded checks. |
| Commands across tabs/bookmarks/history/actions | Implemented and verified | Final category controls, private-provider exclusion, keyboard execution and focus restoration have bounded command evidence. |
| Editable shortcuts and conflict detection | Implemented and verified for two actions | Search/focus only; native/macOS-menu conflicts, Apply/Cancel/Reset and restart checked. General rebinding, international layouts and OS symbolic shortcuts remain unverified/unimplemented. |
| Focus mode | Implemented and verified | Per-window, temporary; preserves sidebar preferences, rail and site identity. Normal/private/fullscreen/narrow checks recorded. |
| Extensions | Implemented but incompletely verified | One local no-permission MV3 popup observed in normal layout. Broader extension, focus/split popup and permission anchoring remain unverified. |
| Accessibility | Implemented but unverified as a complete experience | Native labels/roles/focus and selected keyboard flows observed. Full VoiceOver, contrast, reduced transparency and assistive-technology regression remain open. |
| Crimson Flow first scene | Implemented; bounded runtime checks | Unified native frame and NTP tokens, top-band removal, single capped canvas, local clock/timer, pointer/keyboard arrangement, Apply/Cancel, light preview and private-window distinction observed. Full OS accessibility/performance qualification remains open. |
| Live video wallpaper and full widget canvas | Not implemented | Static local image support remains; video/codecs, resizing, undo/redo, extra widgets, native utility panel, battery adaptation and named-preset library are later stages. No fake controls exposed. |
| Native split view | Native integration implemented; product qualification incomplete | Commands reuse real tab/split model and MultiContentsView. Two pages, focus action, layouts, separation/input retention, picker, deny-origin prompt, download, page fullscreen, private window and full-session restart received bounded checks. Inactive-page AX activation showed stale UI until focus; full VoiceOver, split extensions, cross-window/media and broad recovery remain unqualified. |
| Quick Peek | Not implemented | Needs a managed-page lifecycle, explicit origin and safe promotion/dismissal. |
| Named session snapshots | Not implemented | Sensitive normal-profile data; restore non-destructively to a new window/space, excluded from appearance exports and Git. |
| Duplicate cleanup, archive and multi-select workflow | Not implemented as a product workflow | Native tab search exists. Automated archiving must remain off until lifecycle safeguards are verified. |
| Search aliases, explicit clean-link action, gesture editor | Not implemented as product features | Inspect upstream engine shortcuts first; never silently modify navigation URLs. Native per-site zoom and ordinary copy-link action remain available. |
| Release, secure updates and security-update drill | Incomplete | Source pin/update procedure exists; no signed/notarized public release or updater is claimed. |

Priority order: automatic new-tab scene lifecycle and regression, measured animation
optimization, existing customization/media/widgets, tabs/spaces/sessions, then split/
Quick Peek and productivity/privacy/onboarding. Preserve inactive-pane accessibility
and extension acceptance gates. Do not start every deferred feature simultaneously.
