# Profile and private-session isolation fixture

This loopback fixture uses artificial `alpha`, `beta` and `private` labels. It
never accesses another browser, credentials or a real account. It qualifies a
bounded storage boundary, not every authentication/network/extension path or
same-window containers. Spaces within a profile intentionally share storage.

From the project repository, run:

```sh
python3 tests/fixtures/profile-isolation/serve.py
```

The server binds only `127.0.0.1:53444`, serves fixed files, refuses foreign Host
and mutation Origin headers, limits JSON writes to 64 bytes and emits no request
logs. No CORS or arbitrary file-serving endpoint is present. The service worker
scope is `/fixture/`; it answers only its own `/fixture/worker-state` endpoint.
The mock HttpOnly cookie endpoint reports only an allowlisted artificial label.
This is not a real authentication service. Persistent cookies expire in one hour.

Quit regular L Browser normally before using the native UI tool: it selects the
frontmost application window. Keep its regular profiles untouched. In another
Mac Terminal, from the project repository, create a new disposable data root and
launch the already-built product:

```sh
fixture_profile=$(mktemp -d "$HOME/project-l-work/profiles/isolation.XXXXXX")
open -n -a "$HOME/project-l-work/chromium/src/out/ProjectLArm64Dev/Project L Browser.app" --args --user-data-dir="$fixture_profile" --no-default-browser-check
```

Keep that Terminal open to retain the variable for a normal restart. A profile
directory is private test data; never add it to Git. This command launches the
preserved product, **not** the separate Chromium 156 candidate. Check the tested
engine and executable provenance before labeling any result.

1. Open `http://127.0.0.1:53444/fixture/`. **Read fixture stores** must show null
   markers and no worker in a new profile. Reading creates only this fixture's
   empty IndexedDB/cache; absence of marker values is the assertion.
2. Select alpha, **Save fixture label**. Five store markers plus the worker
   context must equal alpha; worker registration must be true. The stores are
   JavaScript/HttpOnly cookies, localStorage, IndexedDB and CacheStorage.
3. **Open same-context popup**, then Read there: values must equal alpha. Close
   the popup normally. Do not disable popup protections if this is blocked.
4. Open a private window with Cmd+Shift+N. Read must be empty. Save private and
   verify all markers. Close **all** private windows, create another and Read:
   values must again be empty. The normal profile must still hold alpha.
5. Profiles → Add Profile creates another local profile. Do not sign in or grant
   account permissions. Name it Isolation Beta. Read must be empty, then Save
   beta. Switch back through Profiles: alpha must remain unchanged.
6. Quit through Project L → Quit. Verify the process exited before relaunching
   the same command with the retained `fixture_profile`. Open both profiles from
   the native picker/menu and read again. Alpha and beta must persist separately.
   Normal storage persistence does not imply arbitrary tabs/forms are restored.
7. In each profile, **Remove only fixture data**, reload and Read: markers must
   be null and worker registration false. Cleanup in beta must leave alpha
   intact until alpha is explicitly cleaned. Close fixture pages/browser normally
   and stop this server with Ctrl+C. Preserve the data roots; no directory purge.

Native page initialization can temporarily show an old document after navigating.
Confirm the actual fixture URL/title before clicking or recording results. Record
an ignored/failed navigation separately rather than treating an omnibox string as
proof of a loaded page. Broader startup-navigation timing remains a follow-up.

Automated server safety checks and JavaScript syntax checks:

```sh
python3 -m unittest discover -s tests -p test_profile_isolation_fixture.py
node --check tests/fixtures/profile-isolation/app.js
node --check tests/fixtures/profile-isolation/worker.js
```

These do not establish browser isolation. Record actual browser observations
separately. Passwords/passkeys, permission grants, extensions, HTTP cache/network
state, crashes, cross-profile opener attacks and complete account isolation need
additional fixtures. Retain raw screenshots only under ignored `reports/local/`.
