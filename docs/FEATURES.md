# macOS arm64 feature matrix

Updated 2026-10-22. The native baseline and Project L identity have passed bounded
browsing smoke tests; see [actual identity results](../reports/verified/2026-10-20-macos-identity.json).
A = available in upstream desktop architecture, C = configuration/integration,
D = development, E = external service/rights, F = deferred, U = unsupported in
current scope. These architectural labels are not full release qualification;
each applicable row still needs its complete tests on the release candidate.

| Capability | Status | Implementation/verification boundary |
|---|---|---|
| Own native name/icon/bundle/profile/Keychain namespace | D, development verified | Native arm64 build, 10 app/framework/helper IDs, own default profile and encrypted-cookie/Keychain persistence passed; signed upgrade/password lifecycle remains open |
| Omnibox, navigation, redirects, home, search engines | A/C | Keep native behavior; inspect search/suggestion endpoints and provider terms |
| Tabs, tab search/groups/pinning, recently closed | A/C | Preserve upstream; test keys, menus, drag/drop and restoration |
| Bookmarks/folders/history/site-data settings | A/C | Local data and actual deletion/time-range semantics |
| Downloads, cancel/progress/resume | A/C | Resume depends on server Range/validators; test interruptions and quarantine handling |
| Private browsing and desktop profiles | A/C | Off-record isolation plus explicit separate profile testing; not anonymous networking |
| Session/crash restoration and memory handling | A/C | Process/low-memory behavior and data-loss limits need measurement |
| Find/share/print/PDF/file upload/desktop-site controls | A/C | Native macOS dialogs, file grants, destinations and compatibility |
| Camera/mic/location/fullscreen media | A/C | Site permissions plus macOS TCC, gestures and fullscreen spaces |
| Local autofill/password management | A/C | Public Chromium backend and native Keychain integration must pass actual credential tests |
| Passkeys/WebAuthn | C/E | Device/provider/package/signature integration, not a promised Google service |
| System/light/dark appearance | C/D, development observed | Native ThemeService, live studio, persistence, reset and Cancel; separate black theme unimplemented |
| Accent, typography and density | D, partial | Porcelain/graphite plus iris/palette/custom accent; system type retained. Compact/comfortable tab rows implemented in the new integration; runtime acceptance in STATUS. Typography choices unimplemented |
| Toolbar action/layout customization | C/D, bounded development observed | Six optional native actions, order/labels, constrained editing, presets and reversible preview. GUI palette/keyboard/native overflow and Cancel passed; broad action/drag matrix remains open. Essential navigation/site identity protected; arbitrary placement unsupported |
| New-tab wallpaper/shortcuts/search | C/D, partial | Internal local start page, real custom links and native HTTP/HTTPS classification; local bounded wallpaper needs broader malformed-file testing |
| Optional network widgets | F | No services/widgets in first release |
| Settings search/reset/validated non-sensitive transfer | C/D, partial | Upstream settings search retained; Customize v4 import/export/reset with strict 28-field schema and v1–v3 migration; 77 parser checks pass. Native GUI acceptance is separate |
| Vertical tabs | A/C, development observed | Real upstream TabStripModel/Views sidebar default, collapse/resize/pin/unpin observed; physical reorder confirmed by Lokesh; detach/merge/large-list qualification pending |
| Named spaces | D, development observed | Native saved-group adapter, real membership, name/icon/accent/order, safe unregister and selected-space restart; same profile storage. Crash Restore duplication was repaired with a bounded regression; broader restore/drag/VoiceOver matrices remain open |
| Two-page split view | A/C/D, partial | Native split commands and real panes have bounded layout/focus/permission/download/session evidence; broader lifecycle/VoiceOver/media still unqualified |
| Keyboard shortcuts/command search | A/C/D, development observed | Native local tab/bookmark/history/action providers, category filtering and keyboard execution; two configurable product shortcuts with conflict checks, Apply/Cancel/reset and restart persistence. Established shortcuts remain native/read-only in the guide |
| Focus mode | C/D, development observed | Temporary per-window native layout hides tabs, preserves rail/origin/navigation and saved sidebar state. Normal/private/window/fullscreen/narrow checks are bounded in STATUS |
| Trackpad gestures/native menus/Retina/appearance | A/C | Verify scroll, back/forward, full screen, multiple displays/scales and reduced motion |
| Default-browser registration and external links | C | Own bundle/URL handlers, macOS consent, gesture/scheme safety and signed-app behavior |
| Desktop extensions | A/C/E | Upstream infrastructure; test specific extension APIs/store installation/update policies before claims |
| PWA install/offline behavior | C | User/site service workers and native app integration, not universal offline support |
| Clear-now/site permissions/data controls | A/C | Profile-specific clearing, correct dialogs, site/OS revocation |
| Clear-on-exit | D | Define force-quit/crash limits; never promise an exit callback always runs |
| Secure DNS | C/E | Actual provider/network behavior and disclosure; no automatic provider agreement |
| Tracker/content blocking | D/E | No blocker implemented; native matcher, maintained licensed lists and site exceptions required |
| Sandbox/site isolation/certificate validation | A, preserve | Audit actual platform diagnostics and downstream flags; no disabling protections |
| Phishing/malware protection | C/E/D | Authorized provider/current API/rights/quota/privacy and harmless-fixture tests; safety release blocker |
| No hidden telemetry/redirection/history collection | C, audit pending | Product requirement; verify upstream background traffic and full endpoint inventory |
| Reader mode/local memory-saving controls | C/F | Inspect public-build availability/flags first; test actual behavior |
| Translation | E/F | API/model rights, downloads, cost and data handling need separate decision |
| Chrome Sync/Google browser account integration | U/E | Restricted Google capabilities are not provided by compilation or a developer key |
| Product cloud accounts/sync | F | Excluded from first release; no custom cryptography |
| Widevine/DRM/proprietary codecs | E/F | Separate eligibility, patents/redistribution and technical tests |
| Signed automatic updates | D/E, release blocker | Choose maintained updater, verify signed feed/artifact/rollback rules and full upgrade/recovery tests |
| Android/Play/Windows/Linux desktop/Intel/universal | F | No build scripts or first-release promises for these targets |

Retain working upstream capabilities. Do not rebuild them just to create settings.
Config feature flags remain future design inputs and are not the adapter for these
native changes. Command/focus shortcut editing and named spaces now have bounded
native acceptance recorded in STATUS. General remapping of upstream shortcuts,
non-US layouts and OS-level custom shortcut conflicts remain unqualified.
New density and toolbar options have bounded build/runtime checks recorded in STATUS.
A feature is
marketable only after recording app/build hash, device/macOS, date and actual result.
Source architecture is not evidence of provider rights or branded Chrome parity.
