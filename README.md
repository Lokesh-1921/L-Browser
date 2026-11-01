# L Browser

**Authored and maintained by Lokesh.** A native macOS Apple Silicon browser built
from Chromium with a small, reviewable downstream patch set. Android, Windows,
Linux desktop, Intel Mac and universal builds are deferred.

The unmodified Chromium baseline and branded development browser have compiled
and passed bounded native browsing checks. The current application still uses the
provisional name **Project L Browser 0.1.0-dev.1** and its existing profile/Keychain
names. Repository preparation does not rename installed data or alter the tested
native identity. A native interface redesign is now in progress;
see [its specification and acceptance stages](docs/NATIVE-REDESIGN.md).
The native rail, real vertical tabs, commands, local start page and appearance studio
have now compiled and received bounded runtime checks. The first Crimson Flow
stage adds a unified native obsidian/crimson frame, a bounded
animated start scene, real local clock and draggable focus timer. Existing profiles
keep their appearance until selecting **Customize → Crimson Flow → Apply**.
The full redesign is unfinished;
spaces now have bounded native checks; broader accessibility and compatibility
qualification remains open.

**Engine update review open (23 October 2026):** the preserved product is
155.0.8059.85. The 156.0.8078.48 clean baseline and native port compile/launch have
bounded evidence; scoped normal-start Keychain/restart checks passed after the authorized development identity addition. A later relink required an authorized same-app identity refresh; two normal cookie restarts then passed. Broader identity coverage remains open; see STATUS. Broader runtime and security gates remain open.
Candidate commands include real space search, read-only duplicate-tab discovery,
explicit URL/campaign-link copying with native review, and the existing native
Task Manager labelled as covering all windows;
this is not a promoted engine pin or public release.
The 156 candidate also has an explicit **Quick Peek link** context action: a real
same-profile preview with native site identity, guarded close and promotion into a
new tabbed window. Core normal/private interactions have bounded runtime evidence;
source-split promotion now has bounded normal/private, moved-source and refusal
checks; modifier-click and broader accessibility qualification remain open.
The preview uses Chromium’s read-only popup address display; promote it to a normal
tabbed window to edit the address. Cmd+L selects the real preview URL.
See [the open review](docs/UPDATES.md#open-engine-review--22-october-2026).

**Development stage:** no signed/notarized public app, installer, automatic updater
or download website is available. See [current results and limits](docs/STATUS.md).

## Start here

For an authorized contributor, in Mac Terminal:

```sh
git clone https://github.com/Lokesh-1921/L-Browser.git "$HOME/L-Browser"
cd "$HOME/L-Browser"
python3 scripts/check_project.py
python3 -m unittest discover -s tests -v
python3 scripts/preflight.py --mode bootstrap
```

The repository is private and requires access from Lokesh. These checks do not
fetch Chromium. Follow [setup](docs/START-HERE.md), [baseline build](docs/BUILD.md),
then [native patch replay](docs/IDENTITY.md#reproduce-from-a-fresh-clone).
First build and launch clean upstream with a separate development profile; only
then apply product patches. Budget 30–60 GB of network transfer and 150–220 GiB
working space plus Xcode, with two compilation jobs initially on a 16 GiB Mac.
These are planning estimates; full builds can take hours. Preflight checks the host.

For Lokesh's existing checkout, change to its actual repository directory and run
`python3 scripts/product.py launch` to open the existing app. Do not repeat bootstrap
merely to launch it. Keep component apps inside their complete output tree.

## Implemented and observed

- Native macOS arm64 Chromium using C++/Objective-C++/Views/Cocoa, GN and DEPS.
- Original L artwork, independent app/helper/framework IDs and native product name.
- Own default development profile and Keychain namespace; no automatic migration
  of Chrome/Chromium profiles or credentials.
- Native tool rail beside Chromium's real vertical tabs, with collapsible/resizable
  sidebar, local search across real tabs/bookmarks/history/actions (⇧⌘P), and
  the existing omnibox/security controls. The156 candidate also supports the native
  horizontal tab mode with commands/panels available through ⇧⌘P; temporary focus
  and the utility rail remain vertical-only. A searchable native shortcut editor
  configures command search/focus with conflict checks; upstream shortcuts stay
  native. Temporary per-window focus mode (⌥⇧⌘X) keeps the rail and site identity.
- Local internal start page and appearance studio: system/light/dark, accent,
  local image/WebM wallpaper and editable destinations. Customize retains its layout presets
  and adds Crimson Flow and Focus,
  tab density, sidebar width/collapse, constrained native toolbar actions/order/labels,
  content corners, optional start modules and reversible preview. The156 candidate adds up to16 named saved looks, duplication,
  draft Undo and four previous-library recoveries, using the same appearance schema;
  files and private content are excluded. Version 5 settings
  transfer validates appearance/layout only and migrates versions 1–4. Clock, timer and optional notebook support bounded move/resize, lock, reset and editing-session
  undo/redo with pointer, keyboard and button controls. Timer
  contents remain private local data and are excluded from appearance exports.
  Runtime coverage
  and untested cases are listed in STATUS; preview crash rollback is not journaled.
- Profile-local notebook panel for notes and checklist tasks, explicit saves, eight
  previous versions and cross-tab conflict review. Contents stay outside theme
  exports; browser storage clearing can remove them. Its optional widget uses the shared layout/editor. Complete crash/accessibility
  qualification remains unfinished.
- Named spaces over Chromium saved tab groups: native switching, names/icons/accents,
  order, real tab membership and selected-space restart restoration. Removing a
  space keeps its actual tabs/group. Spaces share the profile's cookies and logins.
- Candidate156 native session snapshots: explicitly review/save a window, selected tabs or a focused group/space's web URLs
  and pins, copied native group names/colors and complete two-page split layouts;
  rename, delete/recover and restore into a new window. Private windows
  cannot save snapshots; existing pages remain open. Forms, logins and page history are not captured. Original space registration
  IDs/icons/order are not cloned. Normal saved-space split reopening also has bounded
  evidence, including intentional unsplit, recoverable group close and window movement. Crash/corruption and wider
  session qualification remain open.
- Candidate156 custom hostname network rules, accessed through site information or
  command search: draft Apply/Cancel, per-site exceptions and memory-only Pause/
  Resume. Rules default off, exclude private windows and never block main-page
  navigation. This is a tested local-rule foundation; maintained ad/tracker lists,
  cosmetic filtering and authenticated list updates remain unfinished. Candidate150 adds an explicit per-page custom-rule count snapshot with bounded fixture checks; it is not an ad/tracker rating.
- Guarded source/tool pins, preflight, baseline/product builds and isolated launch.
- Smoke checks for HTTPS navigation, tabs, bookmarks, history, a small download,
  normal/private storage separation, certificate warnings and clean restart.

[Baseline evidence](reports/verified/2026-10-20-macos-baseline.json) and
[identity evidence](reports/verified/2026-10-20-macos-identity.json) and
[redesign evidence](reports/verified/2026-10-20-macos-native-redesign.json) describe dated
observations on one M4 Mac. They are not full security or compatibility qualification.
[Refinement evidence](reports/verified/2026-10-21-macos-personal-refinement.json) records
the newer customization checks and lifecycle repairs. Physical tab reorder was subsequently
confirmed by Lokesh; broader dragging and address-reset qualification remain open.
[Spaces evidence](reports/verified/2026-10-21-macos-spaces.json) records real membership,
restart, cross-window Customize and compact-rail observations separately.
[Command/shortcut/focus evidence](reports/verified/2026-10-21-macos-commands-shortcuts-focus.json)
records the newer native providers, editor, window layout and repaired category
controls. The recovery adapter now yields to native crash Restore; a disposable-profile
two-tab regression passed. Existing recovered duplicates were retained, and broader
session restoration remains unqualified. See [recovery evidence](reports/verified/2026-10-21-macos-space-recovery.json).
[Crimson Flow evidence](reports/verified/2026-10-21-macos-crimson-flow.json) records
the first scene/widget stage, exact patch replay and short resource measurements.
[Start-scene lifecycle repair](reports/verified/2026-10-22-start-scene-lifecycle.json)
fixes address-bar focus and cross-tab motion/theme synchronization. Bounded local WebM wallpapers now have decoder, preview, persistence and lifecycle
checks; the full widget editor is unfinished. See the dated local-media evidence
and [validation instructions](tests/fixtures/local-media/README.md).
[Local-media evidence](reports/verified/2026-10-22-local-video-wallpaper.json) separates
actual VP8/VP9 decoding and persistence from automated lifecycle checks.
[Scene performance evidence](reports/verified/2026-10-22-start-scene-performance.json)
records paced requests, brush caching and bounded process measurements.
Password/passkey lifecycle, extension compatibility, TCC/default-browser handling,
accessibility, performance, signed upgrades and minimum macOS support need broader
verification. Restricted Google services, Sync, DRM and proprietary codecs are not
configured or promised. Background connections still require an inventory.
Sandboxing, site isolation, certificate validation and native encryption are retained.
A strict experimental filter compiler and deterministic network fixtures now probe
Chromium’s existing filtering engine; a built-in protection center is not yet shipped.

## Repository structure

| Path | Purpose |
|---|---|
| `config/` | Chromium/depot_tools pins, native identity/GN inputs and future customization specifications |
| `patches/` | Ordered native identity/UI changes, binary resource inputs, patch hashes and full source-tree hashes |
| `assets/identity/`, `assets/start/` | Editable artwork and internal start-page authoring sources, captured by native patches |
| `scripts/`, `tests/` | Build/launch/branding/packaging tools, checks and disposable browsing fixtures |
| `docs/` | Setup, architecture, testing, updates, release gates and roadmap |
| `reports/verified/` | Sanitized verification summaries; private raw reports remain local |
| `LICENSE.md`, `LICENSES/` | Original-contribution rights notice and upstream Chromium license |
| `releases/catalog.json` | Empty until actual releases pass verification |

Chromium, depot_tools, toolchains, builds and profiles remain outside this repository,
normally under `~/project-l-work`. All existing native product changes are captured
in the patch series. Pinning inputs does not promise byte-identical builds or keep
an engine secure indefinitely; follow [security updates](docs/UPDATES.md).

[Architecture](docs/ARCHITECTURE.md) · [Features](docs/FEATURES.md) ·
[Testing](docs/TESTING.md) · [Security](SECURITY.md) · [Release workflow](docs/RELEASE.md) ·
[Repository maintenance](docs/REPOSITORY.md) · [Licenses](LICENSE.md)

Lokesh's original code and artwork are **all rights reserved**, with no reuse grant.
Chromium and third-party components retain their own licenses and applicable rights
and obligations. L Browser is independent of Google and The Chromium Authors.
