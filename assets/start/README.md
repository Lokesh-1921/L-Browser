# L Browser internal start-page sources

These are the authoring copies of the resources captured in native patch 0009
and follow-up fixes in patches/series.json. They run in Chromium's trusted, profile-scoped internal WebUI,
not in a website or simulated browser shell. Reproduce the exact exported patches;
copying these files alone does not install a browser feature. Editing an authoring
copy requires copying it into chrome/browser/resources/new_tab_page_third_party
in the native checkout, building and testing it, then committing and exporting a
new ordered patch. Never edit an already reviewed patch in place. Native compilation
and observed runtime results are recorded separately in docs/STATUS.md.

The start page reuses Chromium's real custom-link component and native search
classifier. The Mojo handler accepts only bounded HTTP/HTTPS navigation and a
validated, typed appearance state. Ordinary websites receive none of these APIs.
Private windows retain Chromium's separate private new-tab page.

Appearance schema v1 is flat, bounded to 64 KiB, and rejects unknown, missing,
duplicate, wrongly typed and out-of-range members before applying any values.
The native boundary validates the typed state again. Export excludes URLs,
wallpaper contents/paths, shortcuts, browsing data and credentials. Changes save
immediately; Cancel restores the opening values while the page remains open.
This is not a durable rollback transaction if the browser crashes or navigates.
Wallpaper is local profile storage, PNG/JPEG/WebP up to 2 MiB and 4096 pixels on
each axis; no remote wallpaper feed is fetched. It is not included in exports.

Run the focused parser cases with the existing checkout's pinned Node runtime:

```sh
"$HOME/project-l-work/chromium/src/third_party/node/mac_arm64/node-darwin-arm64/bin/node" tests/appearance_schema_test.mts
```

Original contributions are copyright 2026 Lokesh, all rights reserved. Retained
Chromium portions and imported Chromium components keep their upstream licenses.
