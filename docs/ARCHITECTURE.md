# ADR 002: native macOS Apple Silicon first

Accepted by Lokesh's explicit 2026-10-19 instruction. This supersedes Android-first
ADR 001; historical material remains in Git at `ec78e09` and in local dated reports.
First release: native macOS arm64, website distribution. Android/Play, Windows,
Linux desktop, Intel and universal builds are deferred.

## Selected architecture

A small downstream patch set on current stable Chromium's complete desktop browser.
Pinned Mac stable: 155.0.8059.85, SHA
`0e66b94549a8bd85f03fbdf189b752d6e7b63c32`. Official October 15 announcement and
Mac arm64 VersionHistory agree; inspected higher 156 entries had zero serving
fraction. Pin depot_tools and DEPS too. Inputs are pinned, not claimed byte-identical.

Use Chromium's native C++/Objective-C++/Views/Cocoa, profiles/preferences, GN and
platform integrations. Preserve Blink/V8/content, browser UI and process architecture.
No Electron, System WebView, Safari/WebKit shell or mock browser. A prebuilt Chrome
binary with renamed files would not establish our maintainable source fork.

This is a local Darwin arm64 execution environment, not remote Linux. The M4 is a
supported native host; no Rosetta or x86 build machine is required. Full Xcode and
APFS/SDK readiness are the actual prerequisites. Scripts must refuse a remote Linux
session for native Mac builds while still allowing local project-file preparation.

The first baseline was unmodified. Native `chrome` target → component development
Chromium.app → isolated dev profile → real launch/browsing evidence → small product
commits. Component builds stay in their output tree. A separate non-component
candidate is needed for packaging/signing. Baseline source/tool cleanliness and
output provenance are guarded; runtime correctness still requires real tests.

## Product boundaries

Central provisional identity: `dev.lokesh.projectl.browser`, separate dev suffix,
`Project L Browser.app`, and `~/Library/Application Support/Project L Browser` for
future stable data. The development channel now uses `dev.lokesh.projectl.browser.dev`,
its native Project L names/icon, `Project L Browser Dev` default data/cache and
`Project L Browser Dev Safe Storage` Keychain service. The dated identity report
records actual build/GUI/encrypted-cookie persistence evidence. Stable identity is
provisional. The baseline retains org.chromium.Chromium and a dedicated explicit
profile in the external workspace. Never rename an app bundle by hand and call
its embedded framework/helpers/provider IDs branded.

After baseline, audit app/framework/helper bundle IDs, icons, About/menu strings,
URL/file handlers, default-browser registration, profile and crash-report paths,
Keychain item names/access control and signed update identity. Keep real Chromium
notices. Keychain namespace/identity changes need migration and upgrade tests; do
not share or overwrite regular Chrome's credentials. Keep non-sensitive appearance
prefs distinct from browsing/profile data. No accounts/cloud sync in first release.

The native identity adapter consumes selected product JSON fields and guards input
hashes against the exported patch series. The broader feature/design JSON remains
a specification. Implemented appearance values now use a typed internal Mojo boundary,
ThemeService and the native preference registry; start-page authoring sources and
ordered patches capture the actual adapter. Use existing preference
registries and native resource conventions; hidden feature flags default off.
Never implement customization as webpage content over
the origin/security UI. Vertical tabs/workspaces come after baseline and need real
lifecycle, restoration, keyboard and accessibility engineering.

## Maintenance

This small repository manages pins, scripts, config, docs and an ordered patch
series. Large source/toolchains/output/profiles live outside it. The checkout has
four identity/artwork commits followed by separated native UI, internal start-page
and integration repair commits; patches/series.json records every exact tree.
Keep separate commits for appearance, toolbar/NTP and each feature; export reviewed
patches here. Rebase onto
fresh stable pins, resolving upstream security changes carefully. Test at least
one real security-update/rebase drill before public release.

Extension infrastructure is upstream desktop functionality; test compatibility
before claiming support or store availability. Chrome Sync, restricted APIs, DRM
and proprietary codecs are separate eligibility/licensing/integration questions.
The native Keychain is retained, not replaced with custom crypto. Secure updates,
Developer ID/notarization, privacy and source/license obligations are release gates.
See [native identity details](IDENTITY.md). The complete baseline output was preserved
with APFS copy-on-write before its original build directory was reused for the product.


## Native redesign boundary

The native Views rail and vertical tab region use Chromium's existing tab model,
collection controllers, commands, accelerator and accessibility infrastructure.
`project_l/design_tokens.h` provides the native palette/layout constants. The
omnibox, toolbar, site identity and permissions remain native Chromium controls.
Theme changes close the existing omnibox popup through its native owner before
frame regeneration, preserving the upstream popup-state checks.

The normal-profile `new_tab_page_third_party` WebUI serves the local start page
and appearance studio. Its Mojo handler validates the complete typed appearance
state before updating ThemeService/prefs. Its navigation endpoint classifies text
with Chromium's search provider and accepts HTTP/HTTPS only. No such API is exposed
to ordinary websites. Off-record and guest windows do not expose this studio;
their existing private pages and separation stay upstream. Extension NTP overrides
remain available. See [the design specification](NATIVE-REDESIGN.md).

The new Customize integration uses one native preview transaction per profile.
The handler snapshots user preferences (including whether a value was unset), the
complete pinned-action order and a native ThemeService reinstaller. Apply keeps the
preview; Cancel, navigation or handler destruction restores it. Crash rollback is
not journaled. Settings use the existing profile PrefService and native
PinnedToolbarActionsModel; optional actions do not replace site identity or
navigation. Local wallpaper is committed separately on Apply and excluded from
exports. Build/runtime acceptance of this integration is tracked in STATUS.

Appearance/layout export v5 is a strictly validated 33-field document with six
allowlisted native action names. Versions 1–3 preserve current values of newer
layout/scene/widget fields. No executable themes, custom CSS or ordinary-site access to
these APIs is supported.

Named spaces use Chromium saved tab groups and focused-group layout. A
bounded version-1 profile registry stores stable local IDs, group GUIDs, fallback
names/colors, icons, order and selection. Tab membership/session data stays in
Chromium, without a second tab list. Normal/private boundaries and Keychain remain
unchanged. The saved-group service is used locally; no product cloud service or
account integration is added. Spaces do not isolate accounts or storage.

Explicit switching focuses the existing group window. Startup waits for the local
service/session restoration; it reopens a selected closed space only from the
initial window and does not steal a group from another window. Removing a space
unregisters its organization metadata, retaining the tabs/group. An emptied space
reopens with a native start tab. Unknown/malformed registry versions are rejected
without overwriting stored data. Registry data is outside appearance transfer.
The native rail looks up the one Customize preview owner before navigation so
space/window switching does not create competing appearance transactions.

## Local video boundary (2026-10-22)

The start page uses Chromium's existing file picker, sandboxed media pipeline and
origin-scoped IndexedDB blob storage. `local_video.ts` owns validation, the single
version-1 asset record and playback lifecycle. No filesystem path, native file-read
endpoint, shell command, remote download, added library or proprietary codec is
introduced. The original file is never modified. This deliberately uses a bounded
blob transaction rather than a filesystem media library: one video of at most
32 MiB plus a WebP poster of at most 512 KiB. Replacing/removing the slot releases
the prior stored reference; Chromium owns blob garbage collection, with no secure
erasure claim. Other open pages may retain their old preview until notification.

Header/container, actual decoder first frame, duration and dimensions are checked
before preview. WebM is the accepted container; VP8/VP9 fixtures must actually play
before claiming their support. Limits: 180 seconds, at most 1920×1080 pixels (also
portrait), each dimension at most 1920. No MP4/MOV/H.264/HEVC/DRM support promise.
The pinned build's generated media flags have proprietary codecs/HEVC off and
libvpx/AV1 decoders on; flags alone are not playback evidence.

Apply stores blob/poster/playback settings together in one IndexedDB transaction.
Cancel does not write the candidate; page retirement revokes blob handles. Native
appearance uses the existing single-owner Customize transaction. These two stores
are not one crash-atomic transaction; preview process-crash rollback remains open.
Only explicit file selection supplies bytes. No persistent file handle, filename
or machine path is stored. CSP allows blob media/images on this internal origin;
ordinary sites receive no new API or access. Guest/private pages do not expose it.
Theme exports use the strict versioned appearance allowlist (currently v5) and exclude all media,
asset identifiers, playback settings and private widget content.

Playback is muted and looping, pauses on hidden/freeze/pagehide, resumes on actual
visibility, and stops on disposal. A generated poster replaces motion for explicit
Pause, performance Still, reduced motion or playback failure; forced colors hide
media. No document-focus test or animation-throttling bypass. A video replaces the
procedural animation while preserving the clock/timer's light heartbeat. There is
no OS battery/Low Power Mode adapter yet. Clearing/evicting this origin's storage
can remove imported assets; re-import remains necessary. Quota/write errors retain
the prior transaction and show an error.

Official references checked **2026-10-22**, desktop Chromium/web-platform scope:
[Chromium audio/video](https://www.chromium.org/audio-video/) documents build-dependent
container/codec support and proprietary distinctions;
[storage guidance](https://web.dev/articles/storage-for-the-web) documents asynchronous
origin storage, quota errors and eviction;
[IndexedDB blob support](https://developer.chrome.com/blog/blob-support-for-Indexeddb-landed-on-chrome-dev)
is the historical platform capability, not current quota guidance. No sample code
or third-party browser source was incorporated. Actual local integration evidence
and limits belong in STATUS and the dated media report.


## Widget geometry and editing (2026-10-22)

Clock and timer geometry uses the existing profile PrefService/Mojo appearance
state. Seven new fields extend v3 to v4; old timer positions keep their keys.
Imports validate the entire document before preview and migrate v1–v3 with current
newer fields as fallback. Exports contain layout only, with no clock reading,
timer deadline, media identifier, notes or browser data. The shared preview-pref
registry owns observation and Cancel/page-close rollback for the new fields too.

`widget_layout.ts` holds pure bounded geometry and a 50-change editing history;
`widget_editor.ts` handles controls and pointer/keyboard events. They do not store
a second persistent layout. Pointer moves update a local draft; only gesture
completion sends the native preview. Escape, pointer cancellation and focus loss
restore the gesture opening state; window-level completion recovers outside-handle
release. Layout history lives only for the current editing session and affects
layout fields, never theme or timer contents. Apply keeps the native preview;
Cancel/tab closure restores the opening preferences. Process-crash rollback remains
unqualified and is not journaled.

Clock/timer widths are 264–480 CSS pixels; heights 240–456 / 288–456. Edits snap
to 24 CSS pixels (normalized positions may round by a pixel). The display clamps
width to the viewport, retains intrinsic content height, and resolves collisions
with a 16-pixel gap. Narrow stacking never writes responsive fallback coordinates
to preferences. The clock has deterministic layout priority; an edited target is
resolved around the other widget. Optional layout locking disables spatial edits;
Undo, Reset and unlocking remain reachable. Editing hides optional start-page
search/greeting/destinations temporarily, keeping native navigation and origin
controls intact. There are no widgets over ordinary web pages.

Single-click movement/size buttons complement dragging and keyboard handles.
[W3C dragging guidance](https://www.w3.org/WAI/WCAG22/Understanding/dragging-movements.html),
checked 2026-10-22 for the internal WebUI interaction, informed this choice; no
complete WCAG/VoiceOver conformance claim. Automated controller tests and real
native input evidence are recorded separately. Source-level tests use a scoped
Node module hook for Chromium-style `.js` imports into TypeScript; tested on Node
26.0.0. [Official hook API](https://nodejs.org/api/module.html#moduleregisterhooksoptions)
checked 2026-10-22. No new runtime dependency or third-party source was incorporated.


## Profile-local notebook boundary

`notebook_model.ts`, `notebook_store.ts` and `notebook_view.ts` separate validation,
transactional persistence and the explicit local editor. One version-1 record
holds the current note/tasks and eight previous saves. Bounds: 8,192 UTF-16 note
characters / 32 KiB UTF-8, 32 tasks of 1–256 characters, unique bounded identifiers,
ordered safe-integer revisions and bounded timestamps. Unknown fields, unsupported
versions, invalid task IDs and invalid history order reject without overwriting.
No imported HTML executes: contents render through input values or textContent.

One IndexedDB readwrite transaction compares the expected revision and writes both
current content and history, with strict durability requested and success reported
only after transaction completion. Conflict handling preserves the local draft,
shows the newer save and requires an explicit choice. BroadcastChannel carries only
revision notifications; the validated store is authoritative. A hidden page, or a
closed panel with its widget disabled, owns no channel or polling/render loop. Before-unload and Escape warn about unsaved
work; memory-only drafts are not promised after process crashes. Clearing/removing
content is recoverable within the eight-save bound, not forensic erasure.

No server, remote provider, new permission, general file reader or custom crypto.
This internal origin is unavailable off-record and uses distinct Chromium profile
storage. Notes are not password-vault encrypted; browser site-data clearing or
profile loss may remove them. Contents/history are never part of the appearance
schema, exported theme JSON or Git. Raw verification data stays in owned profiles.
The optional notebook widget uses this same record/editor: saved note excerpt,
first three tasks and actual completion count. Appearance v5 adds visibility and
four bounded geometry fields (264–480 × 264–456 CSS pixels); versions 1–4 preserve
newer notebook choices. The shared three-widget resolver avoids collisions with
every previously placed widget and stacks when needed. No content enters layout
history. A generation guard retires async refreshes on hide/open/save and ignores
out-of-order responses; pending notifications during a load/save refresh afterward.

Primary API reference checked **2026-10-22** for this native Mac build's internal
WebUI: [Indexed Database API](https://w3c.github.io/IndexedDB/), including transaction
scheduling, commit/abort and durability. This is a living Editor's Draft. The strict
request and actual abort retention were observed separately; no universal sudden-
power-loss guarantee is inferred from the API. The native build uses Chromium's
existing WebUI bundler to keep modular sources within the original resource-ID
reservation; no new build framework or runtime dependency was introduced.

## Protection engine decision — initial integration seam

**2026-10-22, native macOS/pinned Chromium; investigation and original fixture only.**
The next protection implementation should first reuse Chromium's declarative
network-request (DNR) matcher, with a browser-owned component and native site UI,
rather than create a second interception path inside Network Service. This is a
provisional integration choice pending the deterministic runtime acceptance below;
it does not ship a blocker through this document or through a test extension.
The product must work without the user installing an extension, and controls stay
hidden until the native adapter, filtering, exceptions and lifecycle are verified.

Inspected local seams: `extensions/browser/api/declarative_net_request/` includes
RulesetManager, RulesMonitorService, RequestAction and ActionTracker;
`extensions/browser/api/web_request/web_request_api.h` owns supported request proxies,
including WebSocket paths. ActionTracker resets per-document/tab records and exposes
matched actions, but its counts include more than blocking; do not relabel a raw
match count as blocked ads. Candidate native adapter must count actual selected
block decisions only, by bounded local category metadata, without storing URLs or
transmitting browsing data. No production observer/counter hook is implemented yet.

| Candidate | License / maintenance boundary | Decision and gaps |
|---|---|---|
| Existing Chromium DNR | Chromium's license/third-party obligations already apply; security maintenance follows our exact engine pin | First candidate: network evaluation, explicit resource types, priorities and exceptions. Rules limited by native engine bounds. Service-worker generated/CacheStorage responses do not traverse this hook; worker network fetches do. Original cosmetic-selector handling is a separate constrained component, never the sole network protection. |
| Brave adblock-rust | MPL 2.0; covered source/file obligations remain separate from original proprietary files | Not incorporated. More complete filter-format engine, but adds a Rust/FFI/update/dependency surface. Retain as fallback if DNR cannot meet necessary semantics; review exact release/dependencies before adoption. |
| EasyList/EasyPrivacy data | Repository default dual GPLv3-or-later / CC BY-SA3-or-later, with externally referenced exceptions | Not incorporated. A separate attributed CC BY-SA data pack is a candidate; derived/converted data retains applicable sharing obligations. Original app code is not relicensed by this investigation. Exact source revisions, notices, conversion coverage, exception files and distribution terms must be reviewed before bundling. |

Primary sources checked **2026-10-22**:
[Chromium DNR API](https://developer.chrome.com/docs/extensions/reference/api/declarativeNetRequest),
[Chromium license](https://chromium.googlesource.com/chromium/src/+/main/LICENSE),
[adblock-rust license](https://github.com/brave/adblock-rust/blob/master/LICENSE),
[Mozilla MPL FAQ](https://www.mozilla.org/en-US/MPL/2.0/FAQ/),
[EasyList license statement](https://easylist.to/pages/licence.html),
[CC BY-SA3 legal text](https://creativecommons.org/licenses/by-sa/3.0/legalcode.en).
This is an engineering dependency assessment, not permission to erase required
notices or a certification of all future distribution combinations.

Required first adapter gates: main-frame/subresource/frame/redirect/first-party/
third-party/WebSocket/worker-fetch allow-and-block fixtures; precedence and site
exceptions; normal/private/profile isolation; tab/window/navigation lifetime;
strict bounded data parsing with unsupported-filter accounting; safe cosmetic
selector subset; actual counter attribution; measured CPU/memory/site compatibility.
The loopback fixture under `tests/fixtures/protection/` establishes observable
requests and deliberate worker bypass cases before a product claim. It never reads
ordinary browsing data. Its tiny unpacked DNR fixture probes the existing engine,
not a substitute for the native product.

List-update requirements remain a release gate: version/hash/provenance/license and
conversion report, hard byte/rule/regex limits, reject executable filters, validate
before atomic install, keep last-known-good data, recover partial writes and reject
downgrades/unauthenticated remote data. Initially only reviewed packaged data may
ship; no remote update endpoint, provider, key or hosting was selected. A later
independent updater must reuse maintained signature verification, not invent crypto.
Standard/stricter/temporary-off and per-site exceptions must expose their actual
behavior; no permanent-ad-blocking/anonymity or blanket fingerprinting claims.

The original `scripts/filter_pack.py` now prototypes a **strict network-only subset**
with byte/line/rule/pattern/domain bounds, request exception priority, domain/party/
resource conditions and deterministic source hashes. Any unsupported restriction
or exception rejects the whole pack; no partial pack is emitted. This deliberately
refuses regex/cosmetic/scriptlets/important/document/rewrite options until properly
implemented, rather than broadening a rule by dropping them. It downloads/installs
nothing, has no production UI and does not yet qualify third-party maintained lists.
The six original loopback filters reproduced exactly and their compiled rules were
loaded into native Chromium for actual allow/block/worker checks. Current format
reference checked **2026-10-22**: [ABP current filter documentation](https://help.adblockplus.org/adblock-plus-help-center/how-to-write-filters); the older cheatsheet labels itself outdated.

Further pinned-source inspection: `ComponentLoader::Add` requires an own component
public key and allowlisted identity; do not copy another product's key, follow old
1024-bit example commands blindly, or bypass the allowlist. This is separate from
Developer ID/notarization and authenticated update keys. `RulesMonitorService` is
shared between normal/off-record contexts: private exceptions/counters require
explicit ephemeral tab/context scoping, not writes to shared persistent dynamic
rules. This is a privacy acceptance gate for the native adapter. `ActionTracker`
has a supported service accessor, but raw matches include allow actions.

GPC inspection found existing Blink/content support plus force/test/UniversalOptOut
gates in this pin; it is not a finished L Browser profile preference. Frame/worker
network paths and live preference propagation must be verified together before a
product control is shown. No test/force flag was enabled as a substitute.

### Browser-owned component identity — 22 October

Lokesh explicitly authorized one development component identity. OpenSSL generated
an RSA-3072 key outside the repository; only the DER SubjectPublicKeyInfo public
key, SHA-256 and Chromium-derived ID are in `config/protection-component.json`.
ID derivation follows the pinned `components/crx_file/id_util.cc` (first16 SHA-256
bytes, extension alphabet), not custom cryptography. `protection_identity.py`
validates public metadata and deterministically renders the native constants.
The private key is not a build input. Preserve it in its owner-only development
identity directory outside Git; never substitute it for Developer ID or update
signing. No public-signing/update credentials were created.

The native Mac loader adds an own, exactly allowlisted Manifest V3 component in
regular profiles. It requests only `declarativeNetRequest`, with no script, host
permission, background worker, update URL, remote list or bundled rule. Its manifest
sets `incognito: not_allowed`; the upstream utility checks this before the usual
component-private allowance. Guest/system profiles are excluded by the loader.
This is an inert, tested integration seam; no protection switch or blocking claim
is exposed. The next native policy adapter still needs validated packs, selected
block counters, site exceptions and private-window lifecycle qualification.

Runtime diagnostics observed COMPONENT/ENABLED/REQUIRE_KEY at the expected own ID
before and after normal restart, DNR-only permission and no background listeners
or worker keepalives. HTTP fixture traffic remained baseline9 labels in both
normal/private windows with zero rules. That does **not** qualify private filtering
or prove an exception policy. Required upstream licenses remain unchanged.


## Profile storage verification boundary — 23 October

The owned profile-isolation fixture exercises upstream storage with two separate
local profiles and private sessions, not a new container implementation. The155
product kept artificial cookie/local/IndexedDB/cache/worker labels separate; an
explicit popup inherited its owning context, normal data persisted after restart
and a fresh private session discarded the previous private labels. No real account
or credential is involved. Spaces remain organizational and share profile storage.
The server serves fixed loopback resources only, with Host/Origin validation,
bounded allowlisted labels, no CORS and no request logging. Its worker intercepts
only its own state endpoint. Cleanup names only fixture stores. Tests neither read
nor export regular profile data. Full account, network-state, permission and
extension isolation remain distinct gates; these observations do not qualify156.
