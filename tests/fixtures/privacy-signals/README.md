# Privacy signal fixture

Run from the repository root on the Mac:

```sh
python3 tests/fixtures/privacy-signals/serve.py --port 53449
```

Open `http://127.0.0.1:53449/` in an owned disposable browser test profile.
Click **Run privacy signal checks**. The page reports the real navigation/request
header and `navigator.globalPrivacyControl` in the page, same-origin frame, cross-site loopback frame, dedicated worker and service worker. A missing result or timeout is not a pass.
Only explicit clicking registers the service worker and runs worker requests.
There are no remote resources, cookies, browsing logs or fabricated counters.

For the candidate GPC adapter, verify off → on → off with page reloads after
changing the native settings control. Expected enabled values are header `1` and
API `true`; when disabled, no GPC header and API `false`. Check private windows,
normal restart and live preference updates separately. This fixture does not
establish legal compliance, third-party honoring, anti-tracking or anonymity.
For live updates, click Run again without reloading: frame API/fetch results are
fresh requests through a bounded, origin/source-checked message channel. Navigation
headers remain the values recorded at each document's load; reload to check a new
navigation. Distinguish those historical values from current API/fetch results.
Do not use request headers supplied by a test script as evidence the browser sent
GPC; the server unit test only qualifies the echo fixture itself.

The service worker has no fetch handler or recurring tasks. Its registration is
local to this loopback origin/profile. Preserve regular user profiles and never
export the test profile into the source repository. Stop the server with Ctrl+C.

Fixture-only regression checks (not proof the browser sends GPC):

```sh
python3 -W error::ResourceWarning -m unittest discover -s tests -p test_privacy_signal_fixture.py
node --test tests/fixtures/privacy-signals/frame_protocol.test.js
```

The message-protocol checks use synthetic API/fetch values to catch stale frame
results, reject unexpected senders and preserve visible errors. Real browser
qualification still requires the native settings and observed request results.

Cross-site coverage uses a child at `http://localhost:PORT/cross-frame` while the
parent stays at `http://127.0.0.1:PORT/`. Open the parent using127.0.0.1 exactly.
Only the loopback listener is used; no external destination is contacted. The
fixture CSP allows the single localhost port for that frame; this does not change
browser CSP, site isolation or production pages. Frame messages accept only the
known127.0.0.1 parent origin/source, including for the cross-site child. The parent
uses an exact target origin and transferred reply port. Unknown parents fail
visibly rather than permitting broad cross-origin messaging.
