# Native Mac design requirements

Native identity is implemented and smoke-tested: Project L names, original L artwork,
bundle IDs, profile and Keychain namespace. Appearance tokens and future preference
contracts in config/ remain design inputs. Implement each setting using Chromium's
native preference/resource system after this accepted baseline/identity stage.

Use an original restrained indigo/ink identity, system typography, coherent point-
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

Plan non-sensitive preference export schema v1 with 64 KiB bound, strict allowlist,
validated enum/boolean values, duplicate/unknown-key rejection, future-version
handling, full-document validation and atomic application with a preview. Exclude
cookies/history, passwords/passkeys, permissions, certificates, accounts, scripts
and remote widget HTML. No implementation or migration is claimed yet.

Vertical tabs/workspaces/command search are later native slices. Model tab/profile
ownership and restoration before UI work; preserve keyboard, accessibility and
extension behavior. Every visible control must work and persist; unfinished features
stay off/hidden in release builds.
