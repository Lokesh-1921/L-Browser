# L Browser internal start-page sources

These are the authoring copies of the resources captured in native patch 0009
and follow-up fixes in patches/series.json. They run in Chromium's trusted, profile-scoped internal WebUI,
not in a website or simulated browser shell. Reproduce the exact exported patches;
copying these files alone does not install a browser feature. Editing an authoring
copy requires copying it into chrome/browser/resources/new_tab_page_third_party
in the native checkout, committing and exporting a new ordered patch, then building
and testing that exact state. A generated patch is not runtime acceptance. Never
edit an already reviewed patch in place. Native compilation
and observed runtime results are recorded separately in docs/STATUS.md.

The start page reuses Chromium's real custom-link component and native search
classifier. The Mojo handler accepts only bounded HTTP/HTTPS navigation and a
validated, typed appearance state. Ordinary websites receive none of these APIs.
Private windows retain Chromium's separate private new-tab page.

Appearance/layout schema **v5** is bounded to64KiB and33 fields, including one
array of six allowlisted native action names. Unknown/missing/duplicate fields,
wrong types/versions and invalid geometry/color values are rejected before applying.
Versions1–4 migrate while retaining newer current/fallback layout values. Native
Mojo validation remains a separate boundary. Export includes appearance/layout
only: no URLs, shortcut contents, imported media/paths, notes/tasks/timer contents,
browsing state or credentials.

The existing profile-owned preview snapshots preferences, full native pinned-action
order and ThemeService state. Apply keeps the preview; Cancel/navigation/page-close
restores it. Crash rollback is not journaled. Media has separate internal-origin
storage and commit handling; complete crash-atomic media/preference updates remain
unqualified. Image wallpaper accepts PNG/JPEG/WebP up to2MiB/4096pixels per axis.
Local video accepts a controlled32MiB WebM slot, bounded180seconds and1080p-equivalent
pixels, actual decoder probe/poster, muted playback and validated settings. See
[the local-media checks](../../tests/fixtures/local-media/README.md) for actual
VP8/VP9 coverage; no proprietary codec or arbitrary local-file-reading claim.

The production scene, widget layout/editor, local-media and notebook modules are
separate authoring files. Notebook contents use a versioned, transactional profile
store with conflict detection and eight previous versions. Notebook record v2 adds
one optional, validated HTTP/HTTPS source link; reading v1 migrates current and
history in memory without writing until an explicit edit/save. Unknown versions
are refused. Old binaries cannot read v2, so this is not a downgrade guarantee.
Source links are private notebook data, opened only by an explicit click; they are never theme
exports or Git inputs. Normal/private access and complete storage/OS qualification
are described in the dated evidence, not established by a Node test.

Run a source-level regression with the existing pinned Node runtime and local
TypeScript import resolver:

```sh
"$HOME/project-l-work/chromium/src/third_party/node/mac_arm64/node-darwin-arm64/bin/node" --import ./tests/register_ts.mjs tests/appearance_schema_test.mts
"$HOME/project-l-work/chromium/src/third_party/node/mac_arm64/node-darwin-arm64/bin/node" --import ./tests/register_ts.mjs tests/flow_scene_test.mts
```

23October audit: all nine `tests/*_test.mts` modules passed, including29 production
scene lifecycle cases,90 appearance validation/migration cases,47 local-video cases
and notebook/widget regressions. This preserves existing regression coverage; it
is separate from native compilation, decoder/storage/GUI and accessibility evidence.

Original contributions are copyright 2026 Lokesh, all rights reserved. Retained
Chromium portions and imported Chromium components keep their upstream licenses.

Built-in scene/layout presets share `built_in_presets.ts` and the existing
appearance schema/native adapter. Midnight Glass and Porcelain currently use
solid static surfaces; named preset selection never creates a separate store,
changes notebook contents or deletes local media.
