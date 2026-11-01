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


## Returning-profile idle capture — 23 October 2026

A native155 owned interaction profile was restarted without diagnostic launch
flags. Native `chrome://net-export/` retained **Strip private information**, JSON,
then Start/Stop while a local start page was visible. No website navigation, search
input, private window or extension action occurred during the capture. Stop showed
**Log file written**; the owned app quit normally. This is a returning-profile
sample after startup, not a clean first-start capture or a complete inventory.

The74.397-second event span contains3,957 events and12 HTTPS request-start events:

| Reviewed destination | Request-start events | Attribution boundary |
|---|---:|---|
| android.clients.google.com | 2 | Exact fixed route classification matches GCM registration; caller/trigger/payload still need review. |
| dns.google | 6 | Exact fixed route classification matches DoH; provider configuration and actual queries not exported. |
| update.googleapis.com | 1 | Fixed update route; component/activity updater source constants overlap, precise caller unresolved. |
| www.google.com | 2 | Route/caller and purpose not yet attributed. |
| safebrowsing.googleapis.com | 1 | Request attempt does not establish authorized/configured or successful protection. Terms/API/warnings remain a separate gate. |

These count `URL_REQUEST_START_JOB` begin events, **not** successful HTTP responses,
unique connections or proven payload transmission. Three paths remain unclassified;
queries, bodies, headers, URLs and raw capture are not committed. No zero-traffic or
telemetry-free claim follows from this sample. Source endpoint constants inspected
at native616daf6: `google_apis/gcm/engine/gservices_settings.cc`,
`components/component_updater/component_updater_url_constants.cc` and
`components/activity_reporter/constants.h`. These suggest categories, not complete
caller attribution. No DNS, service, privacy or security setting was changed.

An earlier bounded command-line diagnostic attempt produced an empty file even
after normal quit. It is a failed capture, not evidence of no traffic. The cause
remains open. The actual native export succeeded without diagnostic launch flags.
[Sanitized evidence](../../reports/verified/2026-10-23-idle-network.json) separates
this result from the test suite. Raw logs stay outside Git in an owner-only folder.

For repeatable review, use an owned disposable profile and the native exporter;
keep the export tab open, use **Stop Logging**, confirm **Log file written**, then
quit normally. Never upload a raw NetLog to an external viewer for this workflow.
The original `scripts/netlog_summary.py` reads at most16MiB and exports aggregate
request-start counts, no URLs/paths/queries/headers/userinfo/source IDs. Hostnames
are excluded by default. Include only explicitly reviewed exact lowercase hosts:

```sh
python3 scripts/netlog_summary.py "$HOME/project-l-work/logs/network-audit-20261023/native-idle-155.json"
python3 -m unittest discover -s tests -p test_netlog_summary.py -v
```

`--allow-host dns.google` opts only that exact host into a local summary; other
hosts remain aggregate-only. Five safety tests cover payload suppression, explicit
host scope, invalid URLs/schema and bounded reads/errors without echoing raw input.
All140 Python checks and project validator pass. This tool does not capture traffic,
intercept TLS, decrypt browser storage or qualify network absence. Recheck the
ported156 product, first start, idle repeats, private/search/suggestions/extensions/
permissions/updates, outcomes and complete provider/data-retention terms before
publishing a privacy policy.

## Candidate177 GPC integration — bounded runtime31October2026

The proposed explicit GPC control uses the existing profile boolean (default off)
and Chromium's request/API paths. Enabling it is intended to send Sec-GPC:1 on web
requests and expose the matching Navigator/WorkerNavigator value. The control
states this is a preference signal, not request blocking or guaranteed honoring.
The broader geographic eligibility/history service remains disabled. No new
remote provider, account, filter update feed or credentials are introduced.
Upstream GPC diagnostic/UMA hooks remain present; this change does not turn on
metrics consent or upload. A full network/consent audit is still a release gate.
Actual on/off/live changes, same-origin frame/worker/private and saved-on restart
observations are recorded in reports/verified/2026-10-31-native-gpc.json. This
bounded signal evidence is not general privacy or network-absence qualification.
