# Browser verification plan

All browser cases below are **NOT RUN**. Tool tests are separate. Begin with the
baseline smoke test, then run the relevant cases for each small native change.
Use disposable test accounts/files, never real passwords/history in shared logs.

For each result record: ID, app version/Chromium SHA/APK hash, device/OS/API/ABI/page
size, display/font/keyboard settings, network conditions, steps, expected and actual
behavior, pass/fail/blocked, and sanitized evidence path. Use the baseline report
template and store private captures in ignored `reports/local/`.

## Device cases

| ID | Actions | Pass condition |
|---|---|---|
| BASE-01 | Install APK; open launcher, HTTPS page, chrome://version; open installed Chrome separately | Correct pin, actual page rendering, independent apps, no startup crash |
| NAV-01 | Type URL/search; back/forward/reload/stop/home; HTTP→HTTPS and multi-hop redirects | Native origin updates correctly, navigation/state reliable |
| NAV-02 | Test malformed URL, Unicode/punycode origin, whitespace, huge input, invalid port | No crash, misleading origin, or privileged scheme execution |
| NAV-03 | Test popup with/without gesture; cross-origin login redirect; disposable login/logout | Popup policy and origin attribution correct; session usable |
| TAB-01 | Open/close/switch many tabs; normal/private; groups and recently closed if exposed | Correct content/state, no data leakage or unexpected loss |
| REST-01 | Background/reopen, rotate, kill app process, relaunch; separately test actual crash recovery | Restoration behavior recorded, no normal/private mix; limits explicit |
| MEM-01 | Repeat tabs/media under controlled memory pressure, record OS kills/reloads | Browser remains usable and restores safely; don't claim no tab eviction |
| DATA-01 | Bookmark/folder create/edit/delete; history search/delete; clear selected time ranges/site data | Changes persist and deletions match scope |
| DL-01 | Download known harmless file; inspect progress, cancel; interrupt Wi-Fi/app | Correct file/content, progress/cancel; supported server resume verified |
| DL-02 | Downloads with redirects, wrong MIME, duplicate names, insufficient storage | No silent overwrite/unsafe auto-open; meaningful error handling |
| PRIVATE-01 | Establish normal cookie/localStorage/cache; open same site privately; close all private tabs/restart | Normal and off-record storage isolated; private session not restored as normal |
| PRIVATE-02 | Private download/bookmark; screenshot/recents behavior; clear data | Explain that downloads/bookmarks can remain; not anonymity from sites/ISP/employer |
| CLEAR-01 | Site-data clear, clear-now, configured clear-on-exit if implemented; force-stop/reboot | Accurate documented behavior; never rely on Android exit callback |
| PERM-01 | Allow/deny/revoke camera/mic/location at site and OS levels, restart | Correct origin/prompt, no access after revoke; no repeated abusive prompts |
| FILE-01 | Picker upload image/document/camera; cancel; limited URI grants | Correct result, no broad-storage permission workaround or exposed file paths |
| MEDIA-01 | Fullscreen video/audio, rotation, background, interruptions, Bluetooth | Correct exit/focus/audio lifecycle; no DRM claim from a clear-media test |
| INTENT-01 | mailto/tel/intent/custom scheme; dangerous file/content/javascript/data inputs; malicious fallback | Gestures and upstream scheme policy enforced; no arbitrary app launch or local data disclosure |
| DEFAULT-01 | Request default-browser role; accept/decline; launch external HTTPS link | System role honored with truthful UI; safe fallback |
| PWA-01 | Eligible test site's shortcut/PWA install, offline service worker, uninstall | Record shortcut vs WebAPK and actual offline behavior; do not conflate |
| CRED-01 | Disposable autofill/password/passkey flows and provider choices | Claim only tested public-build integrations; verify OS/package/cert requirements |
| THEME-01 | Every exposed theme/accent/density; preview cancel/apply; process restart; reset | Changes visible, persisted, reversible; security/private UI distinct |
| PREF-01 | Valid import, unknown version/keys, duplicates, oversized/truncated/wrong-type data, malicious paths | Full validation before atomic apply; no sensitive fields accepted/exported |
| BLOCK-01 | Known harmless tracker fixtures; first/third-party requests; exceptions/list update/corruption | Correct matching, no broken essentials, licensed provenance, recoverable failure |
| TLS-01 | Valid HTTPS and controlled expired/self-signed/hostname-mismatch sites | Certificate interstitial works; no bypass flags or ignored cert errors |
| SAFE-01 | Provider's official harmless phishing/malware test fixtures | Verdict/warning/privacy behavior verified under authorized provider terms |
| A11Y-01 | TalkBack, switch/keyboard navigation, 200% fonts, all themes, reduced motion | Reachable labeled controls, stable focus, measured contrast and touch targets |
| LAYOUT-01 | Phone/tablet, landscape, split screen, IME, cutouts/insets, gesture nav | No clipped controls, lost input, origin/permission spoofing or system gesture conflict |
| PAGE-01 | Inspect all ELF/native ZIP alignments; launch actual 4 KiB and 16 KiB environments | Both work without compatibility crutches; Galaxy alone may cover only one |
| UPDATE-01 | Signed older→newer APK; Play-generated splits; website↔Play same-identity update | Data retained, signing/versionCode compatibility; never downgrade vulnerable engine |
| NET-01 | Clean install idle/start/search/browse/private/download/update using capture/net logs | Every product/service endpoint has purpose, data, trigger, retention/terms record |

## Focused automation

Use actual upstream test targets discovered with `gn ls` on the pinned checkout;
do not invent a universal test target. Native changes should extend the relevant
existing unit/instrumentation tests and run Chromium's applicable presubmit checks.
Add regression cases for preference migrations, atomic import, URL/intent policy,
off-record isolation and blocker matching. Avoid tests that only mirror a UI implementation.
Build workflow tests here exercise download/host/source guards; they do not validate
Blink, website compatibility, security protections or browser behavior.

## Performance evidence

No benchmark results exist. Use the same APK/build type, S25 Ultra OS/build,
temperature/battery/power mode, refresh rate, network, page set and tab count. Avoid
profiling a debug APK and comparing it with a production browser as a product claim.

Measure first cold startup separately from warm startup; repeated runs after a
defined cooldown with at least ten samples, median and p95, counting failures.
Record time to visible UI and first meaningful page separately. Capture process
memory after idle, five tabs, twenty tabs and media with `adb shell dumpsys meminfo`
for the **verified manifest package**, including renderer processes and measurement
limits. Record process deaths/reloads and battery/thermal state. Use system traces
for input latency and scrolling/frame behavior; record dropped frames and workload.
For downloads record known size/hash, server Range capability, throughput, interruption
duration and successful hash after resume. Preserve raw samples and scripts privately.

Before branding, baseline needs BASE-01 and a small navigation/tab/private smoke set.
Before release, all relevant cases must have evidence; unsupported integrations
remain hidden or block release if required for safety. No comparative superiority
claim without a repeatable, fair protocol and data.
