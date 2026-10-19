# Native design specification

Proposal only, not browser UI implementation. Central inputs:
`config/product.json`, `config/design-tokens.json`, `config/features.json`.

Use an original restrained identity: indigo/ink surfaces, a simple future L mark,
system typography, 4 dp spacing scale, 16 dp surface corners, clear hierarchy and
short transitions. No Chrome logo, Google affiliation, imitation screenshots,
proprietary font bundle or third-party icon artwork has been added. Produce an
adaptive Android launcher icon and themed monochrome layer in milestone 3, then
verify launcher masks and sizes on-device. Product name is still provisional.

First customization slice: native system/light/dark/AMOLED selection, persisted
in the existing appropriate preference store, with preview, apply/cancel and reset
for appearance only. Use upstream theme machinery; no global resource rewriting.
The config definitions must be adapted into real resource/native preference code
with migration/version handling and tests. Do not show a setting just because it
is listed in JSON. Every visible setting must change behavior and persist across
process restart.

The actual origin, security interstitials, permission prompts and private state
remain recognizable and protected from user themes, wallpapers and custom action
buttons. Never hide the address bar with a fake page-origin bar. Private browsing
must be distinguished by text/icon as well as color. Keep security-critical UI in
the trusted browser layer, outside web content.

Android constraints: at least 48 dp touch targets even in compact mode, OS font
scale up to 200%, TalkBack labels/focus order, switch access, visible focus, and
WCAG AA contrast targets (4.5:1 normal text; 3:1 large text and meaningful controls).
These are design targets, not verified accessibility compliance. Respect reduced
motion; use no essential animation. Each theme/accent combination needs measurement.

Prioritize reachable actions on the large phone, keep the viewport spacious, and
test edge-to-edge insets, keyboard opening, IME composition, landscape, split-screen,
tablet widths, gesture navigation and external keyboards. The toolbar-position
feature may reuse an upstream option only after source/runtime verification. It
must never conflict with system back or TalkBack. Orientation changes should not
discard input, active permission dialogs or tab state.

Preferences transfer: bounded 64 KiB JSON with schema_version=1, explicitly
allowlisted non-sensitive IDs and enum/boolean values. Reject unknown versions,
duplicate/unknown keys, wrong types, excessive size and unsafe resource paths.
Never import executable code, remote widget HTML, permissions, browsing history,
cookies, certificates, accounts, passkeys or passwords. Validate the entire file
before an atomic commit; preview a human-readable diff and support cancel. Future
migrations must have real tests. JSON config here is not that implementation.
