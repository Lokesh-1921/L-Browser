# L Browser native interface specification

The early stages below are historical design decisions, followed by later personal/
Crimson refinements; they do not replace the current implementation inventory.
Current appearance transfer is v5, not the early v2 example. For all26 master-section
states, actual evidence and unfinished work see [FEATURE-STATUS](FEATURE-STATUS.md).

Accepted direction, 20 October 2026. Implement incrementally in the existing Mac
arm64 Chromium checkout; source base and identity storage remain unchanged.

## Composition and visual language

A quiet full-height left tool rail sits beside the real vertical tab sidebar.
The rail contains commands, bookmarks, history, downloads and appearance; every
control invokes native browser behavior. The sidebar retains upstream pinned and
ordinary tabs, groups, tab search, favicons/loading/audio, menus and drag/drop.
A compact top navigation area retains Back/Forward/Reload/Stop, the real omnibox,
site identity, bookmark and extension controls. No fake tab model or webpage shell.
The content surface receives remaining space. Native titlebar/traffic lights,
window sizing/drag/fullscreen and popup anchoring remain Chromium's responsibility.

Use ink neutrals and an indigo accent, 4-point spacing, system typography, modest
8-point control corners and restrained borders. Solid surfaces are the initial
implementation: no added blur or transparency dependency. Native high-contrast,
private mode and user-supplied themes keep their upstream palette and indicators.
Frame/tab colors must not recolor certificate warnings or permission content.
Tokens consumed by native source are centralized in project_l/design_tokens.h;
config/design-tokens.json documents the intended wider system. Unconsumed fields
remain specifications. Avoid new animation; upstream reduced-motion handling stays.

## Native integration map at Chromium 155.0.8059.85

| Surface | Actual implementation |
|---|---|
| Window/frame/fullscreen | views/frame/browser_view.cc; frame/layout/browser_view_layout_impl.cc; browser_frame_view_mac.mm + browser_native_widget_mac.mm |
| Real tabs/sidebar | frame/vertical_tab_strip_region_view; tabs/common/TabStripView + TabStripCollectionController + TabStripModel |
| Width/collapse/session | tabs/vertical_tab_strip_state_controller + tab_strip_prefs |
| Toolbar/omnibox | toolbar/toolbar_view; location_bar/location_bar_view; omnibox/OmniboxViewViews; upstream optional WebUI toolbar |
| Color system | ui/color/chrome_color_mixers, ColorProvider and ThemeService |
| Rail/commands | native Views in frame/l_browser_rail_view; existing browser commands and accelerator systems |
| Start/studio | new_tab_page_third_party resources/Mojo handler; ThemeService and native preferences |
| Menus/shortcuts | browser_commands, accelerator_table, browser_commands_mac and native app menu |
| Spaces | evaluate profile-owned tab groups/focus controllers after core tab behavior passes; never claim storage isolation |
| NTP/settings | inspect existing new_tab_page and third_party_ntp WebUI handlers/resources; keep APIs restricted to internal origins |

## Executable stages and acceptance

1. **Window/real tabs/rail:** checkpoint source and complete component build; native
   rail plus real vertical tabs/default layout, central native tokens. Build, render
   HTTPS, create/close/restore/pin/reorder tabs, resize/collapse, private/multiple
   windows/fullscreen and inspect screenshots. No cosmetic-only milestone acceptance.
2. **Commands/appearance:** native searchable actions, established Cmd+L/Cmd+T kept;
   browser color scheme/palette and sidebar settings use real persisted preferences.
   Check keyboard/Escape/focus, light/dark, settings persistence and contrast scope.
3. **Spaces:** named organizational groups within one profile, rail switching,
   safe deletion/reassignment, migration/restart tests. Profile isolation is separate.
4. **New tab/studio expansion:** own fast internal page, real shortcut editing,
   optional local-only modules; validated appearance transfer/wallpaper limits.
   No dead controls or remote content feeds. Use native/internal privileged plumbing.
5. **Refinement:** supporting surfaces, VoiceOver/keyboard/contrast, permission and
   extension popups, performance measurements and broader regression coverage.

Each stage needs observed native runtime evidence, reviewable source commits and
exported patches; files/tool tests alone do not complete it. Deferred items remain
hidden and explicitly unimplemented. Public distribution remains separate. Lokesh’s latest instruction authorizes
ordinary verified-milestone pushes to the private feature branch. Existing all-rights-reserved and upstream notices remain.

## Checkpoint and recovery

Both repositories have checkpoint/before-native-redesign-20261020 branches and
codex/l-browser-native-redesign development branches. The complete prior branded
component output is preserved by APFS copy-on-write in
out/ProjectLIdentityCheckpoint-20261020. This is outside Git. Reuse the original
out/ProjectLArm64Dev working directory for incremental compilation with two jobs;
do not start another checkout. Never overwrite a profile/Keychain namespace to
recover a UI build. Preserve any new local edits before changing branches.


## Start page and appearance boundary

The existing `new_tab_page_third_party` internal WebUI supplies L Browser's local
start page. Its native Mojo handler exposes only typed appearance state and
bounded web navigation. Chromium's custom-link handler remains the source of
truth for editable/reorderable destinations. The native omnibox and default search
provider classify searches; the page does not construct a replacement search URL.
Private pages and extension new-tab overrides keep their upstream routing.

Customize now has a v2 integration for browser scheme, accent, profile-wide sidebar
width/collapse, compact/comfortable tabs, supported optional toolbar actions and
order/labels, content corners, reduced motion and start-page modules/background.
Three presets use these same preferences. Edit layout highlights the constrained
native pinned-action zone and provides a palette plus keyboard move controls.
Navigation, origin/security information and native settings remain available.
Build/runtime acceptance is tracked in STATUS; source presence is not acceptance.

The 15-field v2 export excludes wallpaper and browsing data. Version 1 imports
retain newer layout values. A profile-owned native preview snapshot supports Apply,
Cancel and page-close/navigation rollback, including full pinned-action order and
the previous native theme. One preview per profile prevents competing snapshots.
Crash rollback is not journaled. Wallpaper stays in local internal-origin storage,
with format/size/pixel limits, and is committed separately on Apply. No remote
widget or wallpaper service is configured.

Right-hand sidebar placement remains deferred, without a placeholder control.
Command/focus shortcuts and per-window focus layout are now implemented in the
native frame integration; bounded acceptance and limits are in STATUS.
Named spaces use the native
group adapter below; no cookie/account isolation is implied.

The native rail opens the existing studio tab directly and explicitly focuses its
WebContents, including repeated hash-route reopening. The temporary quick popup
was removed. No duplicate appearance layer remains.

The spaces adapter reuses TabStripModel's Get/SetFocusedGroup and native collection
layout. A bounded profile registry gives spaces stable identity/order/selection;
saved groups own their real membership and session backend. Safe removal,
new-tab assignment, empty-space reopening and cross-window activation have bounded
native checks below. No cookie/account isolation is implied.


## Personal environment refinement — 20 October

Direction: “L Browser: a personal browsing environment shaped around the user.”
Porcelain surfaces (#faf9f6/#eeece6), warm graphite (#242321/#2e2c2a) and a
restrained iris accent form one native palette. Accent choice must tint selection
without discarding the neutral composition. Keep security/forced/private palettes
upstream. Use a compact native new-tab action, quiet tab spacing and a single
navigation header. Hide automatic NTP bookmark rows while preserving explicit
user/managed choices and the native toggle. Preserve all existing custom links;
new profiles start without remote suggested/default destinations.

Implementation order: (1) audit interactions/tokens, (2) unified native/start
surfaces, (3) versioned density/toolbar/layout editing and reversible preview,
(4) persistent spaces after actual tab lifecycle acceptance, (5) categorized
commands/shortcut editing/focus mode, (6) visual/accessibility regression. Each
integration must compile/launch and record its own runtime scope. Keep missing
features hidden; do not call failed drag or unrun VoiceOver/extension checks passed.

## Spaces integration contract — 21 October

The manual reorder gate passed by Lokesh's report. Implement spaces as an adapter
over Chromium saved tab groups and focused-group layout, with no second tab list.
Each space has a stable local UUID, a saved-group GUID, name, icon and native group
accent. The profile-owned, versioned registry stores bounded organization metadata
only; Chromium remains responsible for tabs, sessions, navigation and restoration.
New tabs in a selected group use Chromium's focused-group insertion. All tabs is
always reachable. Pinned tabs remain global under upstream focus behavior.

Explicit switching reuses a group's existing window, rather than duplicating its
WebContents. Restore focus only where that group was actually restored; never
steal tabs or switch unrelated windows. Removing a space unregisters organization
metadata only and keeps its tabs/group accessible in All tabs. Existing groups
can be registered again. An empty space reopens with a new local start tab.
Private/guest windows retain upstream tabs and do not expose persistent spaces.

Acceptance: native create/name/icon/color/switch/order, real membership changes,
new-tab assignment, rename, safe removal, restart selection and multiple windows.
Observe these in the built app separately from schema/source checks. Space data is
excluded from appearance exports. Preserve existing profile data and Keychain.

## Spaces implementation and bounded acceptance

Native patches 0028 onward implement the contract above. A native manager handles
create, name/icon/accent, order, switching, registering an existing group, moving
a current unpinned tab in the same window, and removal with tabs retained. Names
are bounded to 48 UTF-16 units; the registry supports up to 16 spaces and four
geometric icons. All nine native group colors remain selectable. The first six
spaces have direct rail shortcuts; all are reachable through the manager.

Observed: create/switch/rename/style/order, real membership/new-tab insertion,
empty-space reopening after a last-tab move, safe removal, selected-space restart,
existing-window activation, private exclusion and Customize ownership across
spaces/windows. Compact-rail switching/Customize and narrow/private layout checks passed;
corrupt/future registry, broad migrations/drag/VoiceOver/performance remain open.
The upstream permanent group-deletion confirmation is preserved.

Spaces are optional organization over saved tab groups, not a separate tab or
account system. Removing a space preserves its group, which can be registered
again with Use current group. Appearance Reset/Cancel and import/export do not
clear tab membership or space data. No default user bookmarks/shortcuts were added.

## Commands, shortcuts and focus contract — 21 October

Go anywhere is a native Views search surface, separate from the secure omnibox.
It queries actual same-profile tabs across windows, local bookmarks and the local
history backend, plus native browser actions. Categories and bounded results keep
keyboard selection predictable. No search text is sent to a network provider.
Private/guest surfaces exclude bookmark/history providers. Saved-page navigation
accepts HTTP/HTTPS without embedded credentials; existing tabs are activated by
live identity, not reopened from cached URLs. Closed/moved targets are re-resolved.

The shortcut editor exposes the two downstream commands (search and focus)
with native menu/standard-command conflict checks and a searchable read-only guide
to established shortcuts. Upstream bindings remain managed by macOS/Chromium.
Only bounded, versioned keyboard preferences persist; invalid/future data falls
back safely without rewriting the original document. No browsing data is exported.

Focus mode is temporary per-window layout state, not a profile or security mode.
It hides the tab column while keeping the slim utility rail, address/security
controls and an explicit exit control. It must not rewrite saved sidebar width,
collapse state, spaces or Customize's reversible appearance snapshot. Switching
windows/private windows must not leak that transient layout state.

Build and bounded native keyboard/runtime observations are recorded in STATUS.
Broad VoiceOver, international layouts and system-level remapping remain unqualified.

The command categories use native filter buttons, with selected styling and an
accessible current-category description. Private contexts expose only All, Tabs
and Actions. A nested category menu hit MenuController::SelectByChar under keyboard
automation and was removed from this surface; no upstream assertion was disabled.
Final button acceptance is recorded separately from that failed menu check.

Shortcut editing uses a dedicated native rail anchor and explicit activation.
Pending non-sensitive edits stay open across window changes until Cancel/Close;
Apply commits both bindings, Reset restores only these bindings. The two editable
commands are command search and focus mode; established browser bindings remain
native, with a searchable reference. Native menu/Chromium conflicts are rejected;
OS symbolic hotkeys and international layouts need broader qualification.

The frame keeps focus layout per-window and separate from profile appearance.
The final command-query dismissal restores the previous control only on explicit
Escape/Close in an active owner, avoiding focus theft during deactivation.
Source integration: frame/l_browser_commands_view.cc, l_browser_shortcuts_view.cc,
l_browser_shortcut_conflicts_mac.mm, l_browser_rail_view.cc, the vertical region
and tabbed layout; preference names/grammar in project_l and tab_strip_prefs.

Crash Restore duplicated a saved-space group during this stage. Data was retained;
reconciliation between saved-space opening and delayed native recovery remains a
release blocker. No broad session-restoration or full accessibility pass is implied.


## Crash-startup recovery contract — 21 October

A saved-space reopen is not a replacement for full session restoration. Native
crash recovery owns the decision to restore previous windows. The space adapter
remembers whether this startup followed a crash and never automatically reopens
saved URLs during that startup, including after dismissal. It may focus a matching
group that Chromium actually restored. After recovery, explicit space selection
remains available. A later clean startup retains the existing selected-space reopen.

While the native crash acknowledgment or session restore is pending, space opening
is unavailable, with a “Finish session recovery first” explanation. Both native
acknowledgment and restore completion refresh controls after the restorer cleanup.
Callbacks are weak-bound; no polling, session-file rewriting, tab deletion or URL
based deduplication is added. Already duplicated recovered groups are preserved;
the adapter does not guess which WebContents contains valuable state.

Acceptance uses an owned disposable profile, real saved groups, controlled main
process termination, native Restore/dismissal, normal exit/restart and retained
pages. This bounded test does not establish arbitrary multi-window/form-state,
extension, media or repeated-crash recovery correctness.


## Search within Customize

A bounded local index links to 18 existing setting groups. Results select the
existing section and focus its live control; no parallel preference state or
privileged page API is added. Query data is temporary, not exported/persisted or
sent to a service. Return chooses the first result, arrows move between input and
results, and the first Escape clears search before a subsequent Escape cancels
preview. Native Apply/Cancel and the same versioned appearance model remain in use.


## Native split ownership and session contract

Reuse Chromium's SplitTabCollection/TabStripModel and MultiContentsView. Each pane
is an existing TabInterface owning its own WebContents, navigation, document,
permissions and lifecycle. A split relates exactly two adjacent real tabs in one
window/profile/group; it is not a second tab list or embedded webpage. Upstream
context menus select an existing tab or open a link/new tab in a split. No tab
crosses a normal/private profile boundary. Separate views removes only the split
relationship and retains both tabs, their documents and navigation state.

The active pane is TabStripModel's active tab. Native page focus updates that model;
Cmd+L, navigation, find, downloads, extensions and commands retain native routing.
The built-in active border, inactive-origin label, arrange menu, close-view buttons
and resizable divider remain in place. Side-by-side and stacked layouts use native
visual data. A command may focus the other actual tab, switch layout (resetting
its divider to 50/50), or separate the views without closing them. Revalidate the
active split on execution; do not retain raw pane identities in command results.

Chromium SessionService records split IDs, layout and ratio with full sessions.
Continue-where-left-off and native crash Restore can restore that data; this needs
runtime qualification. Saved tab groups in this revision do not serialize split
relationships: a space reopened from saved URLs recovers pages without promising
split/form/back-forward state. Do not silently change the user's startup policy.
Session snapshots, cross-window movement, page fullscreen and permission/popup
anchoring need independent acceptance; source reuse alone does not qualify them.

Commands add discoverability to these existing native behaviors. No release-ready
split guarantee is made until its bounded and outstanding checks are recorded.


### Split integration acceptance, 21 October

Patch 0051 adds command access to native split creation, orientation, pane focus
and non-destructive separation. Bounded real-page checks and full-session restart
are in the split evidence report. The feature remains incompletely qualified:
direct inactive-page AX link activation produced stale toolbar/capture state until
explicit focus. Keep that case, VoiceOver, split extensions and broad lifecycle
coverage open; do not describe native source reuse as full acceptance. The active
test instance received user interaction, so it was retained rather than forcibly
closed. Sensitive session/profile data and captures remain outside Git.

## Crimson Flow — updated direction, 21 October

Lokesh explicitly superseded the restrained-only direction. Preserve the existing
native browser and source/identity, with optional expressive local scenes and a
calm mode. First stage uses a ThemeService/ColorProvider theme supplier, shared
native tokens delivered as internal load-time data, and one bounded Canvas2D
ribbon layer. Chromium's window key must preserve this supplier when it has no
own override. Private, extension, policy and accessibility palettes keep their
boundaries. Existing themes are not migrated; only newly created profiles receive
the new default. Explicit Crimson/Focus previews use the same Apply/Cancel owner.

The responsive start composition removes the old 14vh/160px top reservation.
Functional clock and focus timer sit in browser-owned NTP content, never over an
ordinary page. Timer layout positions are bounded appearance preferences; timer
contents/deadlines remain local private origin data, excluded from exports. The
first stage supports timer dragging/grid snapping, collision clearance, keyboard
arrows and reversible arrangement. It does not claim the full resizable widget
editor, undo/redo, notes/checklists/download widgets or a browsing utility panel.

Appearance v3 adds six typed fields: native visual style, scene mode/quality,
show-timer and normalized timer x/y. Both native Mojo and import validation enforce
the same bounds. V1/v2 imports preserve newer settings. Still stops the animation
loop; Balanced caps drawing at 20Hz/960×540, Expressive 30Hz/1280×720. These are
caps, not measured frame rates. One heartbeat updates visible clock/timer content;
hidden or suspended pages stop it. Native address-bar focus does not mean the
page is hidden (patch 0060). Focused widgets, arrangement, Customize and
macOS reduced motion pause decorative rendering. Solid fallbacks preserve contrast.

Local video import, format/codec inspection, media asset storage/controls, richer
widget state/migrations, battery/Low Power integration and the remaining named
presets are subsequent stages, without placeholder controls or unsupported claims.

### Scene visibility regression, 22 October

Cmd+T keeps keyboard focus in the native omnibox. Rendering must use document
visibility and real canvas size, not document.hasFocus. A poster is painted even
before a background tab is selected. One generation owns its frame/heartbeat;
visibility, freeze/page-show and context/resize events reconcile it. Final pagehide
retires listeners and ResizeObserver. The shared native preview preference registry
also owns cross-page observation; ThemeService color changes refresh Appearance.
See the dated lifecycle evidence and production-class regression test.

### Bounded rendering cadence, 22 October

Patch 0063 retains the same ribbon geometry and drawing caps. A cancellable cadence
wake schedules the next RAF instead of requesting every display frame and skipping
most draws. A shared gradient brush is rebuilt only after appearance/size/context
changes. Static/hidden/page retirement still cancel all scheduled work. Twenty-nine
production-class regression checks cover lifecycle and caching. Short browser-tree
and renderer measurements are in the dated performance report, with workload,
shared-RSS caveats and the first unsettled Still sample retained.

### Split focus follow-up, 22 October

On the current 70-patch binary, inactive links in both side-by-side panes selected
that pane and updated its URL; the test also passed with native omnibox focus.
Stacked top-pane activation passed. Both real pages rendered after initial restore
loading completed. The earlier stale UI observation did not reproduce, and no
speculative focus change was made. It remains a monitored case, with full
VoiceOver qualification open. The existing permission-free extension fixture
opened in stacked view, handled keyboard input/activation and dismissed to the
active document. This does not qualify other extension APIs or lifecycle paths.
The fixture was removed and Developer mode restored afterward. See the dated
retest evidence; previous failure records remain intact.

### Command chains: first bounded native workflow (candidate164)

Open **Commands → Manage command chains**. The initial Writing tab entry is an
unsaved starter draft. Save explicitly, close the editor, search for the saved
name in Commands, inspect the numbered action review, then choose **Run reviewed
chain**. Saving or pasting a definition never runs it.

The advanced editor accepts this versioned declarative format:

```json
{
  "version": 1,
  "chains": [
    {
      "name": "Reading start",
      "steps": [
        {"action": "open_url", "url": "https://example.com/"},
        {"action": "focus_address"}
      ]
    }
  ]
}
```

The initial actions are `new_tab`, `open_url` and `focus_address`. Candidate166
also supports `enter_focus`: idempotent focus entry through the existing rail,
available only with vertical tabs. Run preflights layout before any earlier
tab-opening step; it never changes the tab layout to enable focus.
`open_url` always opens a new foreground tab in the original normal window; it
never replaces an existing page. Up to eight chains with eight actions each are
accepted within32KiB. Names must be distinct and visible. URL steps require full
HTTP/HTTPS URLs without credentials. Unknown actions, fields, versions and duplicate
JSON keys are refused. These definitions cannot run shell commands, scripts,
permission changes, tab closing or browsing-data removal.

**Load previous as draft** restores one prior saved configuration for review;
Save keeps the draft. Closing without saving leaves the saved version intact.
A stale editor or run review must be reopened after another window changes the
saved configuration. One previous version is kept; this is not unlimited history.
There is no file-import/export button in this first stage. Pasting JSON is an
explicit editor operation; manually copying it includes any URLs it contains.

Definitions and their prior version are profile-local sensitive configuration.
They are excluded from appearance/shortcut exports and Git, and this feature adds
no encryption or cloud backup. Private and guest windows do not expose them.
Actions are dispatched without waiting for website loading; normal redirects,
download handling and permission prompts remain Chromium's responsibility. If
the original window becomes unavailable, dispatch stops and keeps existing work.
Space creation, split layouts, arbitrary shortcuts and website
interaction are not supported chain actions yet. Dated evidence distinguishes
native tests, observed browser behavior and still-open qualification.

### Command-chain split integration (candidate169, bounded runtime verified)

The pending `split_opened_urls` action pairs the last two pages opened by earlier
`open_url` actions in the same run. It uses Chromium's tab/split model and native
side-by-side layout, retaining existing tabs. The schema requires two earlier URL
steps and allows at most one split action. New-tab placeholders do not qualify.

The adapter refuses destroyed, moved, cross-profile, pinned, already-split or
incompatibly grouped pages. It records actual navigation outputs rather than
inferring page ownership from active selection. Partial work stays open on refusal.
Compiler failures and repairs are recorded in STATUS. Sixteen native tests,
169 exact replay and product build passed. Actual fourth-chain Run rendered both
pages in native split, preserved the original tab, updated the focused address,
and retained a typed draft through Separate Views. Private search excluded it.
Broader split permissions, extensions, fullscreen and crash coverage is unchanged.

### Bounded space chain action (candidate171, bounded verification passed)

`{"action":"create_space","name":"Research"}` may appear only as the first
step. It creates/selects a space through the existing native saved-group adapter;
subsequent URL actions retain Chromium navigation/group semantics. Names are
bounded visible text. Duplicate names, full capacity, pending recovery, private
profiles and managed space preferences refuse before any step executes.
The Run review names the space and explains that spaces do not isolate accounts.
Save never executes. This action does not rename, delete or reuse an existing space.
Schema/store17 tests, product build and exact replay pass. Native creation, URL
membership, duplicate refusal and private exclusion received bounded checks.
After local macOS authorization, restart retained the two-tab group and fixture
URL; duplicate-run refusal persisted. This does not qualify all crash/race paths.

### Existing-space selection in chains (candidate172, bounded verification passed)

`select_space` is a first step with an exact `name` and canonical lowercase UUID
`id`. The advanced editor supplies read-only current name/ID references from the
existing space adapter. Review includes both values. Rename or deletion makes an
old definition refuse until explicitly edited; selection never falls back by name.
It refuses shared groups and spaces currently open in another window, preserving
the chain's original owner. A closed saved group may reopen through the existing
controller in that owner. Private/guest profiles cannot use saved chains.
The parser preserves the bounded version1 schema and rejects extra fields,
noncanonical IDs and selection after another step.18 native tests, product build
and exact replay passed. Actual original-owner selection/new URL membership,
other-window/missing-ID/name-mismatch refusals, private exclusion and normal restart
received bounded checks. Recoverable native Close group followed by explicit Run
also reopened the saved members before appending its URL. Concurrent rename remains open.
No space/tab copy is stored in chains.

Candidate172 also received an actual composed-workflow check: first-step space
creation, two explicit URL tabs, native split and focus entry dispatched5/5.
Both pages rendered inside the new group; Exit focus retained the typed draft and
restored its three-tab presentation (including the native initial New Tab).
Switching back retained the original three-tab space. No new rebuild was needed
for this integration check; the source matched the verified172 build.

### Native draft composer (candidate173)

Commands → Manage command chains → Compose chain without JSON opens native name,
space, URL and option controls. Existing-space choices carry stable IDs. Update
draft runs the same strict schema; it does not save or execute. Cancel retains the
previous draft. A matching name only replaces when the replacement checkbox is
explicitly enabled. Save, numbered review and explicit Run remain separate.
The advanced JSON editor remains available for supported noncanonical sequences.
20 focused tests/build/replay and bounded actual Cancel/validation/keyboard/Save/
Run/private checks passed. Existing-chain form prefilling remains the next change;
this first composer requires entering fields when replacing an existing chain.

Candidate174 adds a compatible-draft picker to the native composer. Loading restores
all represented fields and resets replacement permission. Advanced new-tab or
interleaved orderings are excluded rather than silently normalized. Loading a
focus-only chain clears stale URLs and split/address options. After explicit
replacement and Save, the edited chain survived restart and dispatched its five
actions with real page rendering.21 tests/build/replay passed. Missing-target form
disabling is implemented but still needs its dedicated runtime case.


### Snapshot restore selection —156.80 patches178–179

Session snapshots now offer “Skip repeated URLs in this restore”. This defaults
off and is a temporary choice for the panel, not a saved profile preference.
The existing snapshot parser/store remains the source of truth; a bounded
restore-selection helper preserves the first occurrence and its pin state for
exact repeated URLs. Query strings and fragments are retained. Native preview
shows the actual planned rows and counts; restore uses the same helper.
Only the copied restore plan changes. New-window ownership, profile admission,
stale-library guards and original snapshot data are preserved. Checked/unchecked,
persistence and private exclusion have bounded evidence; full assistive and split/
organization restoration matrices remain open.
