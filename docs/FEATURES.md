# Platform feature matrix

Recorded 2026-10-19. This describes the intended direct Chromium base and work
required, **not features verified in Project L**. No APK has run. Upstream Android
can differ from branded Chrome and from desktop; source presence does not prove
shipping support. Every A/C entry still needs the pinned-build device checklist.

Codes: **A** available upstream; **C** requires configuration/integration and
verification; **D** requires development; **E** external service/agreement; **F**
deferred; **U** unsupported in the selected release/base. Combinations describe
different parts of the feature. Desktop is planning only until Android is stable.

## Browsing

| Capability | Android | macOS later | Evidence/limit and intended handling |
|---|---|---|---|
| Address/search bar | A | A | Keep native omnibox, origin and security indicators |
| Selectable search engines | C | C | Review shipped engine list, suggestions, privacy disclosures and provider terms; no hidden redirection |
| Back/forward/reload/stop | A | A | Test redirects and partial loads |
| Home | C | C | Verify platform setting/visibility; preserve user choice |
| Multiple tabs | A | A | Test normal/private separation and low-memory recovery |
| Tab search | F | C | Do not assume desktop UI exists on Android; inspect pinned source before scope |
| Tab groups | C | C | Verify public-build flags and tablet behavior; retain local groups without sync |
| Pinned tabs | D/F | A | Android implementation deferred until native UX/source audit |
| Recently closed tabs | C | A | Verify public Android menu/history behavior and restoration |
| Session restoration/crash recovery | A | A | Does not guarantee OS/process-kill durability of the last unsaved action |
| Bookmarks and folders | A | A | Local storage; no account/sync claim |
| History and browsing-data controls | A | A | Test time ranges, cookies/site data and private-session limits |
| Download progress/cancellation | A | A | Test notifications, permissions, destination and lifecycle |
| Download resume | C | C | Server Range/validator support and interrupted state matter; never promise all files |
| Find in page/sharing | A | A/C | Native sharing differs by platform |
| Printing/Save as PDF | C | C | Depends on Android print service and pinned UI; no full PDF-editor promise |
| Desktop-site mode | A | A | Test per-site persistence and layout |
| File upload | A | A | Use system picker; test cancellation and MIME/URI grants |
| Camera/microphone/location | C | C | Browser-site permission plus OS permission; deny/revoke must work |
| Fullscreen media | C | C | Test rotation, system bars and exit behavior |
| Default-browser role | C | C | Explicit system role flow; never auto-assign without user action |
| External intents/deep links | C | C | Validate schemes, user gesture and fallback; do not send internal/file URLs to arbitrary apps |
| Address/form autofill | C | C | Audit public build's local storage/integrations and sensitive-data handling |
| Payment autofill/Google payment integrations | E/F | E/F | Not assumed available from Chromium source alone |
| Local password management | C | C | Audit Android backend/UI and credential protection before claiming support |
| Google Password Manager integration | E/F | E/F | Requires supported provider and eligibility; no promise |
| Passkeys/WebAuthn | C/E | C/E | Android credential provider, package/cert association and devices need verification; site login differs from browser sync |
| PWA offline pages | C | C | Depends on each site's service worker/cache; no general offline-web guarantee |
| Add-to-home-screen shortcut | C | C | Test lifecycle and correct origin/icon; distinguish shortcut from installable PWA |
| WebAPK/full PWA integration | E/D | C | Android WebAPK minting/service eligibility is separate from public APK compilation |

## Customization

| Capability | Android | macOS later | Handling |
|---|---|---|---|
| System/light/dark | C | C | Adapt existing native theme paths and preference storage |
| AMOLED | D | F | First custom theme after baseline, with clear private-session distinction |
| Accent colors | D | D | Curated accessible palette first; arbitrary color picker only after contrast validation |
| Typography/text scaling | C/D | C/D | Respect OS font scaling first; no bundled proprietary font |
| UI density | D | D | Compact never reduces Android hit targets below 48 dp |
| Accessible contrast | C/D | C/D | Measure every theme/state, including disabled controls and focus |
| Toolbar top/bottom | C/D | F | Inspect existing native features first; test IME, insets, fold/tablet and origin visibility |
| Configurable action buttons | D | D | Stable layout with reachable essential actions and accessibility labels |
| NTP wallpaper | D | D | Local system picker; constrained image size; controls readable over any image |
| NTP shortcuts/search | C/D | C/D | Preserve local upstream capabilities; no affiliate inserts |
| Optional NTP widgets | F | F | No network widgets/services in first release |
| Phone/tablet tab presentation | C/D | F | Reuse responsive upstream surfaces before introducing new display modes |
| Gestures | D/F | F | Preserve system back, TalkBack and one-handed reach; opt-in alternatives |
| Keyboard shortcuts | C/D | C/D | Retain platform conventions; external-keyboard testing |
| Per-site preferences | C/D | C/D | Keep existing permission/zoom/desktop-site settings; extend only needed controls |
| Settings search | C/D | C/D | Verify upstream Android surface, index custom settings only once implemented |
| Reset customization | D | D | Reset our appearance prefs; never silently delete site data/passwords |
| Versioned non-sensitive import/export | D | D | Size limit, strict schema/allowlist, atomic validation and preview; no credentials/history export |
| Preview before applying | D | D | Theme preview with explicit apply/cancel; security UI remains protected |

## Privacy, safety and integrations

| Capability | Android | macOS later | Handling |
|---|---|---|---|
| Isolated private browsing | A/C | A/C | Reuse upstream off-the-record profiles; verify no normal-profile writes |
| Clear data on exit | D | D | Android can kill process without exit callback; offer reliable clear-now and defined next-start policy, never a guarantee on force-stop |
| Site-data/permission management | A/C | A/C | Test revoke, normal/private separation, OS settings links |
| Secure DNS | C/E | C/E | Verify public UI/network behavior; provider choice/terms/network disclosures |
| Tracker/content blocking | D/E | D/E | No custom blocker implemented. Native request matching, maintained licensed lists, update integrity, site exceptions and compatibility testing needed |
| Sandboxing/site isolation/certificate checks | A | A | Preserve actual platform/upstream defaults; audit that downstream introduces no disabling flags |
| Phishing/malware protection | E/D | E/D | Keep upstream integration paths; provider eligibility, current API, terms/quota and functional tests are release blockers |
| No hidden telemetry/history collection | C | C | Product intent, not an audited claim yet; inventory upstream network requests before release |
| Network/service transparency | D | D | Maintain endpoint inventory and privacy policy from real captures/build flags |
| Browser cloud accounts/sync | F | F | Excluded from first release; no home-grown cryptography |
| Google Chrome Sync | U/E | U/E | Restricted Google APIs; not included or promised |
| Google API access | E | E | Per-API credentials/quotas and terms review; developer keys alone do not grant Chrome capabilities |
| Widevine/DRM | E/F | E/F | Android device DRM APIs do not establish browser certification or redistribution rights |
| Proprietary codecs | E/F | E/F | Build availability, distribution rights and patent obligations are separate; do not flip branding/codec flags blindly |
| Paid external services | F | F | No purchase/integration without explicit cost decision |

## Advanced features

| Capability | Android | macOS later | Assessment |
|---|---|---|---|
| Reader mode | D/F | C/F | Evaluate local readability and public-source UI; no hosted distillation assumed |
| Translation | E/F | E/F | API/model distribution, download size, licenses and privacy require independent decision |
| Workspaces | D/F | D/F | Substantial lifecycle/restore/product work; not just named tab groups |
| Split view | D/F | C/D/F | Audit current platform source first; accessibility, process lifecycle and navigation need tests |
| Vertical tabs | F | C/D/F | Desktop-only exploration after Android stabilization; don't assume a specific Chrome UI ships in public build |
| Multiple user profiles | U/F | A/C/F | Desktop profiles exist; Android normal/private is not equivalent to desktop profile management |
| Memory-saving controls | C/D/F | C/F | Preserve upstream memory handling; do not promise desktop controls on Android |
| Extensions | U/F | C/E/F | Desktop extension system ≠ Android extension support; store distribution and APIs need separate review |

## Evidence rule

An A/C row cannot appear as a product marketing claim until it has a build hash,
device/OS, test date and observed result. D/F/E/U rows stay hidden in release UI
unless the dependency is resolved and tested. The native feature flags will default
off until implementation; the current JSON only describes those future contracts.

Primary references: [Chromium public Android targets](https://chromium.googlesource.com/chromium/src/+/155.0.8059.84/docs/android_build_instructions.md),
[Chromium source](https://chromium.googlesource.com/chromium/src/+/155.0.8059.84/),
[Google API restrictions](https://www.chromium.org/developers/how-tos/api-keys/),
[Android Credential Manager](https://developer.android.com/identity/sign-in/credential-manager),
[Safe Browsing](https://developers.google.com/safe-browsing/), and
[Web Risk](https://cloud.google.com/web-risk/docs). This matrix intentionally leaves
conditional integrations unresolved instead of attributing proprietary Chrome
behavior to an untested public Chromium build.
