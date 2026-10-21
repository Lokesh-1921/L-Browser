# Local command-provider fixtures

These three static pages have distinct titles and no remote resources. They are
test inputs, not shipped browser UI. From the repository root:

```sh
python3 -m http.server 53431 --bind 127.0.0.1 \
  --directory tests/fixtures/command-search
```

In the development browser, open `http://127.0.0.1:53431/alpha.html` in a normal
window, bookmark it with a distinctive test-only title, and visit beta.html.
Close Alpha and confirm it remains searchable under History and Bookmarks without
an Open tabs match. Opening a saved-page result should create a foreground tab;
opening an existing-tab result should reuse its actual tab and window.

Open private.html in an Incognito window. Search for Nocturne there, then search
for Lantern. Only tabs belonging to the private profile and browser actions may
appear; regular-profile history/bookmark results must not. Search Nocturne in the
normal window to check the other direction. The input field can check Escape focus
restoration without inspecting or modifying real website forms.

Use only disposable fixture bookmarks/tabs for cleanup. Preserve pre-existing
bookmarks, history and profiles. Stop the local server with Ctrl+C after testing.
