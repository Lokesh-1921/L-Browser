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
