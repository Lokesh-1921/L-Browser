# Network inventory — all browser rows pending measurement

No release build has been captured. Product intention alone is not evidence.
Never ship 'no tracking' or 'zero telemetry' claims based on this empty inventory.

| Flow to inspect | Required record | State |
|---|---|---|
| First start / idle / experiments / component updater | Domains, trigger, payload categories, settings, binaries, purpose, terms | Not measured |
| Navigation / default search / suggestions | User request vs background processing, provider terms, redirection audit | Not measured |
| DNS / secure DNS / connectivity/captive portal | System vs app endpoints, provider, failure/enterprise behavior | Not measured |
| Safe Browsing / download safety | Authorized provider/API, URL/hash data, retention, quota, warnings | Not configured/verified |
| Metrics / crash reporting / diagnostic hooks | Compile flags, endpoints, consent, transmission; absence verified by audit | Not measured |
| Geolocation / credential provider / PWA minting | OS or external service, package/certificate eligibility, privacy terms | Not verified |
| Blocker lists / translation / widgets | List/model license, update origin/integrity, consent and data exposure | Not implemented |
| Website hosting / support | Access logs, retention, contact handling, third parties | Hosting/contact not chosen |

For each actual endpoint add owner, source code/config reference, default state,
data type, TLS/auth, consent/control, retention, legal/contract basis and a capture
reference. Use test profiles and sanitize logs; network logs can contain sensitive
URLs, headers and tokens. Do not intercept personal traffic or weaken TLS in the
release binary to inspect it. Mark unobserved conditional flows as unresolved,
not absent. Review again whenever upstream or services change.

Safe Browsing's public API terms distinguish noncommercial use from commercial
use (Web Risk is the commercial product); API keys do not by themselves establish
browser integration rights. The older v4 overview is deprecated. Review the
current supported API, terms, quotas and whether upstream can integrate it; a
server-side URL API is not a ready-made private Chromium client. No provider or
billable integration is selected. If adequate protection cannot be legally and
technically supplied, explicitly resolve that safety/release blocker before launch.
