# Native split regression fixture

Original fixture code and text: Copyright © 2026 Lokesh. All rights reserved.

Run each command in a separate Terminal, from the project directory. Serve only
this disposable fixture directory on loopback, not the repository or profile.

```sh
python3 -m http.server 53441 --bind 127.0.0.1 --directory tests/fixtures/split-view
python3 -m http.server 53442 --bind 127.0.0.1 --directory tests/fixtures/split-view
```

Use an owned disposable browser profile. Open `http://127.0.0.1:53441/left.html`,
then split with the actual native tab/link menu or New split view command. Open
`http://127.0.0.1:53442/right.html` in the other pane. Distinct ports are distinct
origins; neither page has privileged browser APIs or unsolicited external requests.

Type disposable text into both inputs. Check focused-pane Cmd+L, navigation/back,
find, divider resizing, orientation, separation without document loss, context-menu
existing-tab selection, private windows and native session restoration. Download
bytes should match download.txt. Location is requested only by clicking its explicit
button: inspect the native origin and deny; do not grant OS location access merely
to pass a test. Page fullscreen is explicit and should exit with Escape.

Do not use real credentials or sensitive form data. This fixture does not test
unsaved-form close protection, media/capture or extension compatibility. Full
session restoration must be enabled explicitly in the disposable profile; do not
silently alter a contributor's real startup policy.
