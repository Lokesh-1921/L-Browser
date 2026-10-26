# Explicit preview fixtures

From the repository root on the Mac:

```sh
python3 tests/fixtures/quick-peek/serve.py --port 53445
```

Use an owned disposable profile. Open `http://127.0.0.1:53445/` normally. The
`/counts` endpoint contains only bounded route names/counts, not headers, query
strings or input contents. Compare destination counts before/after hover/menu
and explicit Quick Peek. No routes serve arbitrary local files or accept writes.

Verify actual origin/redirects, draft retention on promotion, Escape/owner focus,
normal/private profile treatment, denial of location, explicit popup/download,
fullscreen Escape and omission of unpromoted previews from session restoration.
Do not grant location or use a sensitive account. Readable source fixtures are
not proof that the native preview feature passed these tests.
