# Mac network inventory — partial development capture

Native Mac builds have run. Most flows still need full qualification; requirements
are not measured absence of traffic. Use disposable profiles and sanitize URLs/
headers/tokens before sharing.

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

## Bounded AI-entry-point audit — 2026-10-22

Native `603388d792bda512ef941c47facc95f41eba8f4f` adds an explicit embedder
configuration gate: unconfigured AI Mode is unavailable regardless of experiments/
cached eligibility. Startup scheduling and direct eligibility-request entry points
return before creating a request. Normal/private Cmd+T, sidebar new tab and HTTPS
navigation were observed without the former AI button/placeholder. No provider,
account or AI capability was added. Other service entry points remain under audit.

An owned disposable profile's default-mode diagnostic NetLog was parsed only after
normal quit: 9,040 events / 163 URL events, **zero** `/async/folae` eligibility URL
events, with ordinary HTTPS navigation present. This bounds one captured session;
it is not a claim about every trigger or absence of all network traffic. The
logging launch produced an upstream unsupported-switch notice; the app was then
restarted normally, without this diagnostic option. Internal eligibility debug UI
was refused by the existing debug-page gate; it was not enabled or counted as a pass.
Raw captures/paths/query data remain ignored and are not public release evidence.

Sanitized observed HTTP(S) hosts: accounts.google.com, android.clients.google.com,
dns.google, example.com, fonts.gstatic.com, update.googleapis.com and www.google.com.
These are URL-event destinations, not unique request counts or proven successful
transmissions. Exact triggers/payloads/consent/retention for the upstream Google
flows remain unresolved; DNS/search, component/update, account/push and font source
paths require attribution before public privacy claims. Visiting diagnostic pages
and the disposable profile's existing configuration may affect this sample. No
claim of telemetry-free/background-connection-free behavior is made.
