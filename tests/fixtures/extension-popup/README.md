# Local extension popup fixture

This Manifest V3 extension checks the native extension button, popup anchoring,
text focus, keyboard activation and dismissal. It has no permissions, host access,
background process, storage or network requests. It is not a shipped feature or
a general extension compatibility test. Input disappears when the popup closes.

In the development browser, open `chrome://extensions`, enable Developer mode,
choose **Load unpacked**, and select this directory. Pin **L Browser popup
verification** from the native Extensions menu. Test its popup in wide and narrow
windows, with Customize closed and after changing toolbar actions. Check Tab,
Shift+Tab, typing, activation and Escape. Verify the popup anchors to the extension
button without clipping its controls or covering the site identity unexpectedly.

Private-window access is off by default. Check that behavior before explicitly
allowing this fixture in private windows for a separate private-popup check.
Remove the fixture and restore Developer mode when finished. Never infer that
other extensions work from this limited test.


## Layout regression matrix

Use a fresh owned disposable profile, not a regular browsing session. Keep the
fixture unchanged and verify the loaded manager lists no special permissions or
additional site access. Leave Allow in Incognito off; do not grant new host/file/
private access merely to make the test pass. This fixture needs none of it.

- Check the popup after collapsing tabs and in temporary focus mode. Press Tab to
  enter its input, type artificial text, Tab to its button and Return. The live
  status must say **Popup interaction works.** Escape must close it.
- Use macOS Window → Move & Resize → Left for a reproducible narrow window. With
  expanded tabs, the pinned action may move out of the visible toolbar; confirm
  Extensions → L Browser popup verification remains usable.
- Repeat in native fullscreen, then exit fullscreen normally.
- With the existing [split fixture](../split-view/README.md), open the other
  origin using the real link context menu's Open Link in Split View. Enter different
  input text in both panes. Explicitly focus each pane, verify its URL, open the
  popup and check keyboard activation/Escape. Verify input focus and both values
  survive. Repeat in stacked layout and separate views without document loss.
- Optional denial-only prompt check: explicitly focus Orchard and click Request
  location permission. Inspect its exact origin, then Never allow. Never grant OS
  location access as a test shortcut. This does not qualify other permission paths.
- Open a private window and load the local fixture. The normal-only extension
  must not appear. Do not enable private access for this default-boundary test.

Popup creation is asynchronous. Observe the actual popup document and focused
control before sending keys; a checked action button alone does not prove popup
readiness. Native menu sizing is preferred when tool edge dragging is inconclusive.
Capture/inspect actual images, recording capture limitations and failed attempts.
Remove only this fixture, restore Developer mode, quit normally and preserve the
owned data directory. Repeat this matrix after an engine port; results from155
are not156 acceptance. No broad extension or VoiceOver claim follows.


Official references checked27October2026 for the macOS Chromium156 port:
[unpacked loading, pinning and popup workflow](https://developer.chrome.com/docs/extensions/get-started/tutorial/hello-world#load-unpacked)
and [incognito manifest semantics](https://developer.chrome.com/docs/extensions/reference/manifest/incognito).
These describe upstream behavior, not evidence that L Browser passed a test.
This fixture has no host/API permissions and private access stays off during
its default-boundary checks; storage-sharing behavior of other extensions is
not qualified by a permission-free popup test.
