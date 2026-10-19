# Mac network inventory — pending actual captures

No Mac browser build has run. Product requirements are not measured absence of
traffic. Use disposable profiles and sanitize URLs/headers/tokens before sharing.

| Flow | Required evidence | State |
|---|---|---|
| First start/idle/experiments/component updater | Compile flags, endpoints, triggers, payload categories and consent | Not measured |
| Navigation/search/suggestions/DNS/secure DNS | User-directed traffic versus background/provider processing/terms | Not measured |
| Phishing/download protection | Authorized current provider/API, URL/hash data, quotas/privacy, warning/failure behavior | Not integrated/verified |
| Metrics/crash diagnostics | Actual flags/config/runtime/conditional transmissions and retention | Not measured |
| Keychain/TCC/geolocation/passkeys/PWAs | On-device OS versus remote provider behavior/eligibility | Not verified |
| Extensions/list updates/optional models | Ownership, licensing/update integrity, URL/data exposure | Not measured/implemented |
| Product update checks/downloads | Signed feed/artifact verification, data/logs and user controls | Not implemented |
| Website/CDN/support | Access logs, retention, support request handling, providers | Host/contact not chosen |

Record each actual domain/owner/purpose, source/config reference, default state,
trigger/data categories, TLS/auth, user controls, retention, provider contract and
capture reference. Do not weaken release TLS or intercept personal traffic to
inspect it. Conditional unobserved flows are unresolved, not absent. Re-audit
whenever Chromium, added frameworks or service configuration changes.

Google API keys do not grant restricted Chrome APIs. Safe Browsing commercial-use
terms/current API and Chromium compatibility require a separate review; Web Risk
is a separate service, not a drop-in private client. No credentials/provider or
paid integration selected. Adequate legally/technically authorized protection must
be resolved and tested before claiming it or passing the safety release gate.
