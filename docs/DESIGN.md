# Native Mac design requirements

Latest direction, 21 October: **Crimson Flow** supersedes the restrained-only
default below. Obsidian surfaces, selective crimson light and bounded optional
motion; retain a calm Still/Focus option and existing saved themes. Shared native
palette: `project_l/crimson_tokens.h`, supplied to the internal start page via
load-time data. The previous palette remains available as Classic. First-stage
acceptance is tracked in STATUS; later media/widget/editor features stay hidden.

Native identity is implemented and smoke-tested: Project L names, original L artwork,
bundle IDs, profile and Keychain namespace. Native rail/sidebar tokens are consumed from
`project_l/design_tokens.h`. The wider contracts in config/ remain design inputs.
The implemented studio uses ThemeService, native preferences and a restricted
internal WebUI; see NATIVE-REDESIGN.md for the actual boundary.

Use a restrained porcelain/warm-graphite identity with iris accents, system typography, coherent point-
based spacing and unobtrusive animation. Respect macOS appearance, reduced motion,
increased contrast, full keyboard access and VoiceOver. Mac controls should follow
native desktop conventions, including clear focus, meaningful labels/tooltips,
Command-key shortcuts, proper menu validation, toolbar customization and fullscreen.
No copied Chrome logo, Google affiliation or protected artwork. An original app
icon/.icns, asset catalog, vector welcome logo and version-page wordmarks are now
applied through native patches. Editable artwork is in `scripts/render_icon.swift`
and `assets/identity/product_logo.svg`.

Prioritize browsing space, readable tabs and omnibox, reliable drag/drop and
trackpad scrolling/navigation. Test Retina and mixed-DPI external displays, window
resizing, multiple spaces, fullscreen, zoom, keyboard layouts/IME and accessibility.
No touch-phone toolbar assumptions or Android dp/sp resources in Mac code.

Theme controls must preserve the actual origin, certificate interstitials, permission
prompts and private-profile state. Private mode needs a text/icon distinction as
well as color. Preview changes with apply/cancel, persist them across restart and
provide an appearance-only reset. Never let NTP wallpaper or custom toolbar actions
replace trusted browser security surfaces with webpage content. Measure contrast;
configuration values alone are not accessibility verification.

Non-sensitive appearance/layout export schema v5 has a 64 KiB bound, strict allowlist,
validated enum/boolean values, duplicate/unknown-key rejection, future-version
handling, full-document validation before application and live preview. Exclude
cookies/history, passwords/passkeys, permissions, certificates, accounts, scripts
and remote widget HTML. Thirty-three fields cover implemented appearance, layout and scene
choices; native validation repeats across Mojo. Versions 1–3 imports preserve
newer choices. Native preview snapshots support Apply, Cancel and page-close
rollback; crash rollback is not journaled. See STATUS for build/runtime acceptance.

Essential, Workspace and Personal are presets over this same preference model.
Layout editing uses a constrained optional-action zone with native pinned actions,
keyboard move controls and an allowlisted palette. Navigation, site identity and
a route to settings cannot be removed. Workspace configures layout through the same preferences. Named spaces are
managed separately and do not isolate accounts or storage.

Real upstream vertical tabs, the native rail and filtered command actions now run
in the development build. Named spaces now use Chromium saved groups and focused-group layout with
profile-owned organization metadata; bounded runtime acceptance is in STATUS. Preserve keyboard, accessibility and
extension behavior. Every visible control must work and persist; unfinished features
stay off/hidden in release builds.

24October candidate156 native refinement: tonal command/category selections and
focused text-field borders now consume the shared profile palette. Crimson keeps
that accent when a saved group offers a temporary window color; stored space
colors remain unchanged. Light/dark/Fern preview and Cancel have bounded runtime
evidence. Contrast/forced-color source guards remain; full OS accessibility is open.
