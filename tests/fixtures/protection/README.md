# Protection request fixtures

Original fixture code/data: Copyright © 2026 Lokesh. All rights reserved.
This is deterministic test infrastructure, **not a shipped protection center**.
No external filtering engine or third-party list is incorporated.

From the project directory:

```sh
python3 tests/fixtures/protection/serve.py --port 53443
```

The server binds only 127.0.0.1, serves three named assets, accepts only controlled
loopback Host/Origin values, and keeps at most eight in-memory runs / 128 fixed
case labels each. No cookies, authorization, request bodies, personal URLs or
browser state are logged. Closing it drops its disposable counters. It does not
serve repository/profile files. Run unit tests with
`python3 -m unittest discover -s tests -p test_protection_fixture.py`.

Open `http://127.0.0.1:53443/` in an owned disposable normal profile. No cases run
until clicking their explicit button. With no blocker, fetch/script/image/frame/
redirect/WebSocket cases must reach the server; compare client results and the
received labels. A frame load event alone never proves its destination loaded.
127.0.0.1 versus localhost tests different sites; different ports alone would not.
Service-worker cases explicitly install only this origin's worker: generated and
CacheStorage responses never reach the server, while its fetch does. Cleanup
removes only this fixture's worker/cache; close fixture tabs to release controllers.

The optional `dnr/` unpacked **test fixture** uses Chromium's existing declarative
network engine. It has no script, host permissions, remote fetch, update URL, UI
or general browsing claim. Load only in an owned test profile via Extensions →
Developer mode → Load unpacked, choosing this exact directory; remove it afterward
and restore Developer mode. Fixed rules target only port 53443 loopback paths.
They block selected third-party HTTP resources, one WebSocket and the worker fetch;
first-party ordinary fetches stay allowed. Main-frame navigation is excluded.
Expected with these rules: the main request run reaches allowed + first-party
tracker-fetch + redirect, but no redirected/third-party tracker resources or socket.
The worker run still gets generated/cached responses, but its fetch fails with no
tracker-worker server hit. This probes engine semantics, not cosmetic filtering,
site exceptions, provider lists, update trust, overhead or all request paths.

References checked 2026-10-22: [Chromium DNR API](https://developer.chrome.com/docs/extensions/reference/api/declarativeNetRequest),
[WebSocket RFC 6455](https://datatracker.ietf.org/doc/html/rfc6455#section-4.2.2).
The minimal opening handshake uses standard-library SHA-1/Base64 exactly as the
protocol specifies; it is not a new cryptographic protection or general socket server.

## Bounded compiler contract

`scripts/filter_pack.py` is an original experimental network-format subset, not
full ABP compatibility or a production update installer. Inspect an original input:

```sh
python3 scripts/filter_pack.py tests/fixtures/protection/dnr/filters.txt
python3 -m unittest discover -s tests -p test_filter_pack.py
```

Bounds: 4 MiB UTF-8, 100,000 lines, 30,000 rules, 2,048-character ASCII URL patterns
and 100 ASCII domain scopes per rule. It supports common anchors/wildcards, resource
inclusions/exclusions, party/domain scopes, case sensitivity and higher-priority
request exceptions. Main-frame blocking is excluded. Cosmetic/fragment, regex,
scriptlet, whole-site document exceptions, important, rewrite/redirect and unknown
options are not supported. **Any unsupported line rejects the entire pack**; the
CLI returns 2 with a line/reason report and no partial rules. Never drop a modifier
or exception and install broader matching rules. Hashes identify input, not its
authenticity or license. No downloads, executable imports, update scheduling or
installation occurs. Reviewed third-party data/provenance/notice and an authenticated
update design remain independent gates.

The six checked fixture rules reproduce from `filters.txt`; the test compares exact
output. The overlapping lower-priority block on `allowed` checks that its request
exception wins. The compiled fixture was actually loaded and request/worker cases
retested in the native browser. References checked 2026-10-22:
[ABP current format documentation](https://help.adblockplus.org/adblock-plus-help-center/how-to-write-filters)
and Chromium DNR above. No example list or third-party source was copied.

Input reads are bounded before parsing, including when a file grows after selection.
Oversize/invalid UTF-8/unreadable files return1 and emit no rules; unsupported-filter
reports return2. This compiler has no install side effects in either failure case.


Compiler syntax hardening,23October: preprocessing directives beginning `!#`
(including conditional/include directives) reject the entire pack. They are not
ordinary comments: ignoring them could merge conditional branches or omit required
rules. This subset does not evaluate conditions or load included files. Unexpected
control/Unicode line separators are rejected before splitting; LF/CRLF and ordinary
comments remain supported. DNR-forbidden `||*` domain anchors are rejected rather
than being emitted for possible silent native rejection. The original six fixture
rules still reproduce exactly.17 focused and135 total Python checks pass.

Current primary references checked2026-10-23:
[uBlock Origin pre-parsing syntax](https://github.com/gorhill/uBlock/wiki/Static-filter-syntax#pre-parsing-directives)
explains why these lines affect list contents;
[Chromium DNR rule conditions](https://developer.chrome.com/docs/extensions/reference/api/declarativeNetRequest#type-RuleCondition)
define the supported URL-pattern constraints. No third-party code or list was
incorporated. These checks validate this developer compiler; they do not implement
the production protection center or authenticated list updates.

###156 browser-owned policy fixture —25 October

The worker fixture now separates same-host and alternate-host network fetches;
generated/cache responses still never hit the server. The displayed summary counts
actual received fixed labels by controlled host, followed by the original trace.
This allows native AX verification without mistaking a frame load event for success.

Candidate116–119 has a default-off native domain-policy adapter (no general blocker
UI/list yet). In a separately marked synthetic profile, a third-party localhost
policy yielded3 first-party request labels instead of baseline9; worker network
labels changed2→1 while generated/cache responses stayed usable. An explicit127
site exception restored9/2; private stayed9/2. Subresource mode preserved localhost
main navigation but DevTools showed its first-party app.js/favicon blocked by
client. A future-version document installed nothing and survived normal Quit
unchanged. See the dated native-network-policy report for exact limitations.
Do not seed these preferences into an existing user profile or call fixture
counts real-world blocked-ad statistics. Production data/license/update, native
center/counters, live replacement races and broader profiles/private qualification
remain open. No third-party list or source was incorporated.
