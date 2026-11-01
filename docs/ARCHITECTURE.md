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
The23October hardening additionally rejects all `!#` preprocessing directives,
unexpected control/Unicode line separators before splitting, and DNR-forbidden
wildcard domain anchors. It never evaluates list conditions or resolves includes.
This preserves a strict subset rather than implicitly importing another engine's
semantics. The original loopback rules remain unchanged.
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
An explicit HTTP Basic challenge additionally verified separate artificial alpha,
beta and private contexts, normal popup inheritance, private disposal and auth-cache
disposal after the entire owned browser exited. No dummy login was saved. This
same-origin/realm check does not qualify OAuth, client certificates or proxy auth.
The server serves fixed loopback resources only, with Host/Origin validation,
bounded allowlisted labels, no CORS and no request logging. Its worker intercepts
only its own state endpoint. Cleanup names only fixture stores. Tests neither read
nor export regular profile data. Full account, network-state, permission and
extension isolation remain distinct gates; these observations do not qualify156.


## ADR-CONTEXT-01 — profiles before same-window containers

**Decision: 23 October 2026; native macOS arm64.** Use Chromium local profiles for
separate browser identities and keep spaces as organizational saved groups within
one profile. Defer same-window containers until the complete context boundary has
a dedicated implementation and adversarial tests. No container control or claim
is shipped. This resolves the architecture question, not the remaining profile
or isolation qualification. No existing profile, cookie store or Keychain identity
is migrated or renamed by this decision.

The reference benefit is simultaneous accounts and explicit site assignments.
[Mozilla's desktop container documentation](https://support.mozilla.org/en-US/kb/containers),
checked2026-10-23, describes its Firefox extension and disables containers in
private browsing. Its implementation/services are not assumed available to Chromium;
no Mozilla source, extension, VPN, account or sync service is adopted.

### Source findings and boundaries

Inspected the retained155 product commit
`616daf6f9f73fe43c7d27e868e1086d49929184d` and the unmodified156 candidate
`d0c02bfad08ec92a6ffcf989e53cd995e6381a4c`. The latter is compiling, not runtime
qualified. Both have `Profile : BrowserContext` and
`ChromeContentBrowserClient::GetStoragePartitionConfigForSite(BrowserContext*,
site)`, which routes ordinary browsing to the default partition and treats
extension/isolated-app cases separately. That hook has no per-tab user container
argument. Coloring or grouping a tab therefore supplies no storage boundary.

`StoragePartition` exposes network/cookie, DOM storage, IndexedDB, CacheStorage and
worker services. `WebContents::CreateParams` includes an owning browser context
and SiteInstance; navigation/process/partition identity must remain coherent.
**Engineering inference:** a container selected after navigation cannot be made
correct by swapping only cookie access or recoloring the existing WebContents.
A future implementation must propagate identity before document/worker creation
and through later navigations, openers and restoration. This is not a claim that
Chromium makes all finer-grained isolation impossible.

| Boundary | Actual source seam and current evidence | Required before a container claim |
|---|---|---|
| Cookies and authentication | `StoragePartition`/`NetworkContext`; fixture verifies JS/HttpOnly labels across normal profiles/private sessions. Same-origin Basic-auth separation/private disposal/restart disposal passed on155. Client certificates, proxy/OAuth auth, password/autofill and passkeys remain unqualified. | Cookie/HTTP-auth challenges, cross-context login and credential selection; no copying credentials during tab moves. |
| localStorage, IndexedDB, CacheStorage | Partition-owned services; separate profile marker values verified on155. | Same origin in concurrent contexts, child frames, workers, redirects, persistence and clear-data scoping. |
| Service/shared/dedicated workers | Partition/SiteInstance-dependent worker services. Fixture verifies only a scoped service worker reading its own cache. | Registration, control, messaging, worker fetch, shared-worker identity and background lifetime across contexts. |
| Popups and child tabs | CreateParams opener and SiteInstance handling. Explicit normal popup inherited its profile in the fixture. | Inherit intended identity across window.open, rel/noopener, redirects, cross-origin frames, popup promotion and external links; forbid silent context transfer. |
| Permissions and site settings | BrowserContext permission delegate plus profile-keyed HostContentSettingsMap; changing storage partitions does not establish an independent permission policy. | Explicit permission ownership, revoke/one-time grants, prompt origin/anchoring, device/capture paths and private lifetime. |
| Downloads | BrowserContext DownloadManager and profile-keyed DownloadCoreService. Downloaded files are user files outside a hypothetical container. | Correct initiating context, danger decisions, history/metadata, notifications and restore/open/reveal semantics. No file isolation claim. |
| Extensions | Profile/browser-context services and private access policy. Only permission-free normal popup/default private exclusion qualified. | Context-aware tabs/requests/host access, content scripts, background APIs, popups, extension storage and cross-context messages. |
| Network state | Partition NetworkContext exposes HTTP-auth/cache operations; broader network services and policy have other scopes. | Cache/auth/connections, proxy credentials, DNS/HSTS/client hints and service-worker paths audited individually; no anonymous identity or distinct-IP claim. |
| Preferences, browser services and recovery | Profile-owned services, native session/space models, history and appearance. Existing Keychain integration is a product namespace, not a new vault per space. | Versioned context IDs, ownership through split/Peek/session restore/crash, site clearing and profile deletion. Never serialize private sessions as normal ones. |

Relevant inspected source paths (relative to those exact native commits):
`content/public/browser/{browser_context,storage_partition,storage_partition_config,web_contents}.h`,
`content/browser/site_instance_impl.cc`,
`chrome/browser/chrome_content_browser_client.cc`,
`chrome/browser/profiles/profile.h`,
`chrome/browser/content_settings/host_content_settings_map_factory.cc`,
`chrome/browser/download/download_core_service_factory.cc`,
`chrome/browser/extensions/chrome_extensions_browser_client.cc`,
`services/network/network_context.cc`. Exact-revision Gitiles reads were unavailable
in the web tool; these findings came from the existing local Git objects/files,
without source changes or downloads.

### Chosen behavior and rejected shortcuts

Use the existing Profiles menu/picker and Chromium profile lifecycle; selecting a
profile opens its own browser window. Keep data in that profile. Moving an identity
means an explicit new navigation in the chosen profile, not transplanting live
WebContents or exporting cookies. Future site-opening rules must be explicit and
profile-bound, never silently applied to private browsing or executable schemes.

Do not use non-primary OTR IDs as persistent containers: the inspected desktop
`OTRProfileID::CreateUnique` contract restricts them to cases without extension
applicability. Do not use guest/webview storage, alternate URL origins, cookie
rewriting, disabled security checks or multiple engines as a shortcut.

The threat model covers websites attempting unintended access across chosen
browsing contexts and accidental account mixing. Profiles/containers are not
protection from software running as the same macOS user, an administrator or a
compromised browser process. They do not prevent same-account server correlation
or provide anonymity. Preserve Chromium's separate sandbox/site-isolation defenses;
[site isolation](https://www.chromium.org/developers/design-documents/site-isolation/)
protects site boundaries rather than defining user account containers. The
[security FAQ](https://chromium.googlesource.com/chromium/src/+/main/docs/security/faq.md)
explains local-user and private-mode limits; both checked2026-10-23.

### Acceptance and reopening the decision

The23October [profile fixture](../tests/fixtures/profile-isolation/README.md)
provides bounded155 storage/popup/private/restart evidence. It uses artificial
labels, not real account credentials, and does not prove all rows above. Repeat
on the ported156 product, then extend with controlled auth/frame/message/permission/
extension fixtures before broadening claims. Retain native profile names/icons/
colors and private indicators; do not merge profiles or delete data in a migration.

Reconsider same-window containers only with a reviewed immutable context-ID model,
complete service ownership map, all relevant lifecycle/error tests, security review
and a sustainable patch/rebase cost. Until then, profile-based separation is the
implemented path and containers remain deferred. This does not defer unrelated
customization, protection, session or productivity work.

## Explicit link copying (156 candidate)

The existing command provider exposes Chromium IDC_COPY_URL. A separate native
review uses project_l/clean_link.cc for a bounded, non-persistent proposal. It
removes only utm_source, utm_medium, utm_campaign, utm_term, utm_content and utm_id;
unknown fields, their order/encoding and fragments remain. Encoded keys and
recognized authentication/signature markers keep the entire link unchanged.
Credential-bearing/non-HTTP(S)/oversized links are not reviewable. This conservative
heuristic does not recognize every signed URL; the review warns that parameters
can matter and always offers the original.

The Views dialog shows the origin, original and proposed serialized URL, plus
removed key names. Only an explicit copy action writes the native clipboard,
with private marking, current-page revalidation and Chromium sharing-policy
checks. No navigation rewriting, remote suggestion, retained URL list or theme
export field is added. The rail owns the dialog through the existing delegate/
widget lifecycle. Cancel is the safe initial keyboard focus; native Escape remains.
Native utility tests exercise the production parser rather than a second-language
implementation. Runtime scope is recorded separately in STATUS.

### Read-only duplicate discovery —24October candidate156

Native commands derive a bounded snapshot from the current profile's real tab
models across windows. `project_l/tab_duplicates` compares full committed
Chromium-canonical HTTP(S) URLs; query, fragment and scheme remain significant.
No maintained second tab list, persistent index or remote query. At execution,
URL/count/ownership are revalidated; selecting a row activates its existing page
and never closes it. The off-record collection stays separate. Limits1000 tabs,
8KiB addresses and8 displayed rows are explicit in source/UI/testing docs. No
claim that same URL means identical form state, or that all such tabs are safe
to close. Snapshot/archive and general command registry remain separate work.


## Named appearance library —156 candidate,24 October

`preset_library.ts`, `preset_store.ts` and `preset_view.ts` extend the existing
Customize transaction and version5 parser; they do not add another preference
adapter. Up to16 named appearance/layout snapshots are stored in the internal
start-origin IndexedDB. A strict version1 document has a monotonic revision, four
previous libraries,48-character visible names and a256KiB bound. Unknown/private
fields and future versions fail closed without overwriting storage. Each write
compares the opening revision inside the same strict-durability IDB transaction.
Corrupt/unavailable library storage disables library controls; other Customize
controls remain usable. No background observer or ordinary-website API is added.

Library edits remain in memory until Apply; Cancel/page close drops them. Saved
looks preview through the native single-owner customization adapter. Media remains
in its existing separate slot and never enters a look; notebook, timer contents,
URLs, credentials and sessions are excluded. Existing appearance Export exports
only current appearance. Native/media/library writes are not a cross-store
crash-atomic transaction. A later Apply failure attempts each independent store
compensation; revision checks refuse to overwrite newer library changes. Previous
libraries provide bounded recovery, not a profile backup. Site-data deletion can
remove this store. Private/guest start-page admission stays denied.

Runtime/model evidence is in `2026-10-24-saved-looks.json`. Quota/eviction/corruption/
concurrent native-failure and complete accessibility cases remain open.

Development identity caveat, checked24 October: linker ad-hoc designated
requirements use a particular executable CodeDirectory hash. A native relink can
invalidate a previously trusted development build even when its path is unchanged.
Observed Keychain lookup waits recurred after the earlier successful88-build
authorization; current identity refresh is pending, no secret/key replacement or
cryptographic fallback. This is separate from future stable Developer ID signing.
[Apple requirement language](https://developer.apple.com/library/archive/documentation/Security/Conceptual/CodeSigningGuide/RequirementLang/RequirementLang.html),
[Apple code-signature identity](https://developer.apple.com/library/archive/documentation/Security/Conceptual/CodeSigningGuide/AboutCS/AboutCS.html).


## Native session snapshots —24 October candidate156

`project_l/session_snapshots.{h,cc}` is an original bounded data module with an
11-case native test target. Its version1 document keeps up to16 named collections
of128 canonical HTTP(S) URLs/pin flags, plus8 recoverable deletions. Intentional
duplicates and order are retained. A2MiB document cap,8KiB URL cap, exact keys,
UUID IDs, visible names and monotonic revision checks reject unknown/future/
corrupt/unsafe/stale data. Invalid data is retained without mutation. URLs are
sensitive profile data, excluded from Git and appearance exports.

`l_browser_sessions_view` is a separate native Views adapter, opened through
Session snapshots in commands. It registers one unsynced profile dictionary;
private/guest contexts cannot open or execute it. Review reads the owner's real
TabStripModel (up to256 tabs, refusing larger partial scans), skips internal,
credential-bearing and pending-navigation pages, and shows exact URL/pin scope.
Save rechecks current pages and revision. Explicit recoverable deletion preserves
pages; when recovery is full, an unchecked named-oldest approval is required.
Normal profile writes use PrefService; this is not a custom crash-atomic journal.

Restore uses Chromium's asynchronous initialized-window creator, verifies the
regular profile/path, then native Navigate for each URL with pin placement. It
opens a new window and never replaces the source pages. Partial/policy failure
gets an explicit warning; saved data remains unchanged. Only URLs and pinning are
saved: no forms, credentials, navigation history, group/space/split layout or
arbitrary webpage state. Those richer scopes remain separate acceptance work.

The multi-step panel stays open across window comparisons; explicit Close/Escape
restores prior focus only in the active owner. Opening waits for actual command
widget closure. Saved/recovery choices use bounded scrollable focusable buttons;
a nested-combobox keyboard check hit the upstream MenuController::SelectByChar
DCHECK and is recorded as a failure, with no suppressed assertion. Runtime and
interruption/corruption coverage must be assessed independently of model tests.


Follow-up: that existing same-app identity refresh subsequently returned success
after local user authentication. Current executable normal navigation and two
normal encrypted-cookie restarts passed bounded checks. No password bytes, key
replacement or new signing key; see24October identity-refresh evidence. This
does not make ad-hoc development identity stable across future relinks.


## Native bubble anchors across tab layouts —24 October

`l_browser_bubble_anchor` validates the preferred rail control is drawn with
nonempty visible/screen bounds. Hidden rail/old-toolbar layouts fall back to the
actual active native tab view, then a visible toolbar; unavailable layout returns
no anchor, never an invalid bubble rectangle. Commands activate explicitly.
Shortcut, snapshot, link-review and existing space-manager surfaces share this
selection. Manage spaces waits for actual command-widget closure and rechecks the
same saved-group/recovery readiness as the rail. No second registry or timed delay.

The optional horizontal mode uses upstream IDC_TOGGLE_VERTICAL_TABS/profile pref.
Temporary per-window focus remains vertical-only: enabling vertical tabs would
otherwise change every window's profile preference. Horizontal command search
hides focus; the shortcut editor states the constraint. Mode transfer/preset
integration and full horizontal compatibility/accessibility remain unfinished.

## Scoped snapshot review —25 October candidate156

`project_l/session_snapshot_review` is a pure, bounded review module shared with
the native adapter and tests. The real owner TabStripModel supplies selection,
pinning and focused-group membership. Missing groups and internal-only selections
never fall back to the whole window. Save recaptures the scope and checks both
review equality and the profile library revision; changed pages or another editor
require fresh review instead of silent overwrite.

Dormant restored pages may lack a frame commit. The adapter reads the existing
public NavigationController restored entry only for an empty frame URL, needed
reload, restored noninitial entry and no pending navigation. No activation, fetch
or pending destination is used. Snapshot restoration remains URL/pin-only into a
new window.25 native tests and the dated scoped runtime report cover bounded cases;
raw stored-type corruption, interrupted writes and complete accessibility remain open.

## Snapshot preference admission —25 October candidate156

The separate `session_snapshot_store` adapter uses public PrefService metadata
before typed access. A present user value that resolves to the registered default
is rejected: Chromium can ignore a wrong stored type, which must not be interpreted
as a fresh empty snapshot library. It does not call GetUserPrefValue as a corruption
probe because that API emits a diagnostic dump on wrong types. Real PrefService
fixtures cover this behavior and preservation of the artificial raw value.

Initialization/read errors, read-only stores, policy/extension/recommended values,
unknown/future/malformed documents and missing/wrong registrations refuse access.
Writes re-read admission and revision, require the exact next revision and validate
the complete document before one SetDict. Normal PrefService disk persistence is
retained; this does not add a crash-atomic journal, repair a corrupt parent node,
guarantee power-loss recovery or permit private/guest callers. The native UI still
checks regular-profile admission separately. No reset discards unavailable data.

## Built-in service shortcut admission —25 October candidate156

`services::GeminiShortcutConfigured()` remains closed pending an explicit provider/
account/terms/data-sharing integration decision. Chrome autocomplete and native
settings legacy/categorized lists use that admission; KeywordProvider reuses the
client gate for exact lookup and suggestion pruning. Filtering uses upstream stable
starter-pack IDs, never display names or URL substrings. It does not delete stored
entries or affect a user engine with the same name/keyword. Original templates,
local scopes, default search and ordinary website navigation retain their models.
The modern settings experiment and wider optional-service audit remain unqualified.

### Native local domain-policy seam —25 October 2026

Candidate116–117 adds `project_l/network_protection_policy.{h,cc}` and a small
ComponentLoader-owned `LBrowserNetworkPolicy`. The profile-local, unsynced
`l_browser.protection.network_policy` default is an empty dictionary (off).
Explicit version1 documents contain only mode (`off`, `third-party`, `subresources`),
blocked_domains and site_exceptions. Lists are bounded4096/128; canonical ASCII
host validation, labels/lengths, duplicate rejection and Chromium public/private
suffix checks prevent accidental registry-wide entries. Explicit local hosts and
canonical IPv4 are supported for local services. No source list/provider is bundled.

The adapter constructs one fixed block rule; it cannot install redirects, header
modification, regex, scriptlets, arbitrary DNR operations or main-frame blocking.
Request-domain matching includes subdomains. Third-party classification belongs to
Chromium's native matcher. Site exceptions use156's top-domain condition, not just
the immediate initiator. A complete policy is validated before calling the existing
RulesMonitorService's atomic session-rule update. Changes coalesce while an update
is active; callbacks are weak, observers removed on loader Shutdown, and state
reset before own-component reload/unload. Factory dependencies declare the matcher
lifetime. Native parser/update errors never echo domains or imported diagnostic text.

Malformed, wrong-type or future documents are preserved and not partially applied.
A rejected replacement leaves the current session rules; session rules do not
survive restart and there is no last-known-good journal yet. Invalid startup policy
therefore installs nothing. No protected-state UI claim can be made from a saved
mode alone. No dynamic-rule persistence, remote download, update key, third-party
source, background worker or extra extension permission is added. The existing
incognito-not-allowed boundary remains: private traffic is deliberately unfiltered
at this stage, not silently claimed protected. Site-center UI, actual decision
counters, production lists/cosmetics, update validation/rollback and wider private,
profile/policy/performance qualification remain required.

Native116 model tests passed10 cases.117 product build and exact replay passed;
actual local normal/private request and worker tests have bounded evidence in
STATUS. Cold WebUI-omnibox navigation failed twice in unchanged upstream state
validation;118 selects Chromium's existing Views popup for native macOS presentation
rather than relaxing assertions or adding delays. This is a presentation fallback,
not a claim to have repaired the underlying optional WebUI race. Runtime repair
checks now pass in bounded scope on119; no protection UI is exposed yet.


## Guarded native custom network editor —26 October

Candidate120–126 adds a real PrefService adapter and native Views editor over the
same bounded domain policy and DNR component. The editor is in command search;
it is not yet integrated in PageInfo. Exact reviewed-document comparison prevents
a stale window overwriting newer settings. Controlled/read-only, uninitialized,
malformed and future preferences are refused and retained. Reset is only a draft
until Apply. Private/guest windows cannot open this editor.

A successful preference write is distinct from matcher acknowledgment. Observed
backend state becomes active/off only after native callback and expected session
rule count; failed/unavailable states do not claim protection. Native row rebuilds
are deferred until the event returns. Hostname Return submission handles key press
only because TextfieldController also receives release events. Only the form
scrolls/flexes; status, actions and scope remain visible after row population.

Twenty native model/store cases and bounded actual UI/request checks are recorded
in the26October editor report. Lists/cosmetics/updates/counters, PageInfo controls,
full private protection and broad accessibility remain independent acceptance gates.

Candidate127 adds a regular HTTP/HTTPS PageInfo entry into that same editor.
BrowserView owns a weakly bound rail action; PageInfo's actual WindowClosing
callback posts it without retaining the closing view or WebContents. Private and
guest windows get no opener. Security/cookies/site settings remain upstream and
above the optional entry. The editor reviews the current committed origin when
opened; opening PageInfo does not change a policy or fetch another site.

Candidate128–129 adds bounded in-memory site pauses to the same native policy
owner.32temporary hosts merge within the128combined-exception bound only after
full model validation. No pause enters PrefService or appearance exports. A valid
changed saved document clears them; malformed/future documents retain previous
installed rules and report unavailable. Restart/component-owner replacement clears
the in-memory state. UI Pause/Resume is explicitly immediate for new requests;
Cancel only cancels draft rule edits. Same-profile regular windows share the pause;
private traffic stays deliberately excluded.24native cases and actual3→9→3,
valid-rule-change clearing, cross-window and restart checks are in the pause report.


## Quick Peek integration decision —26 October, implementation in progress

Use a real untrusted-source Chromium popup Browser with its own real tab model,
profile, normal WebContents delegate/helpers and address/security controls. Create
it only on explicit safe HTTP/HTTPS context-menu action, retaining upstream DLP
admission, referrer sanitization and initiator metadata; no hover fetch/iframe.
The popup is omitted from session restoration and does not trigger startup restore.
A native control bubble offers Close and upstream ShowAsTab promotion into a new
normal window, transferring the same WebContents. Escape defers to active modal/
permission/fullscreen UI; standard browser close keeps beforeunload/download checks.
Normal history/profile rules apply; private uses the actual private profile, not
the original profile. Owned Views controller uses weak window references and widget
observation. No cloud service or API permissions are introduced. Modifier-click and
broader lifecycle/accessibility qualification remain separate.134 built and exposed
a controls-focused two-Escape defect;135 routes native dialog cancellation through
the same guarded close path and passed one-Escape/parent restoration. Actual same-
document promotion, permission denial, beforeunload cancellation, fullscreen exit,
download, explicit child popup, navigation/back and bounded private isolation passed
on135.136 adds explicit private title/control wording, observed in the running private
window. Normal exit with Continue where you left off restored ordinary tabs but
omitted an unpromoted preview. Crash/stress/extension/VoiceOver qualification remains
open. Evidence: reports/verified/2026-10-26-native-quick-peek.json.


## Shortcut preference transactions —26 October

The existing version1 command-search/focus preference has one native store adapter.
An empty registered dictionary means supported defaults; valid existing documents
remain compatible. Unknown/future/wrong-type/uninitialized data is retained and
cannot be overwritten through Apply or Reset. Controlled/read-only effective values
remain readable. A full reviewed-document comparison prevents stale editor writes.
Reset edits the local draft only; Apply validates model and native conflicts,
Cancel drops it, and Refresh explicitly reloads. No data-store duplication/export.
AppKit uppercase key equivalents encode Shift even without its mask bit; normalize
effective Shift before folding case, retaining real reserved-menu protection.
The startup-restore/early-Quit hang observed during a future-document fixture remains
an independent open reliability investigation; no broad session implementation
change or signing/security bypass is justified from that single observation.


## Explicit native Quit during recovery —26 October

The normal Mac command dispatcher already rejects nested synchronous restoration,
but native termination bypassed it.142–144 delays explicit Quit only while that
creation phase is active and an existing window can host a cancellable native sheet.
An upstream restoration-complete observer signals tab/window creation, not page
loads; a coalesced weak retry runs on the next UI task after unwind. Cancel drops
subscription/intent/queued work. Original quit/download/beforeunload checks still
run afterward. Power-off and no-window paths stay upstream; no session-file or
crypto changes/timeouts.6 native task tests and actual queued-exit→restart/tab/key
preservation have bounded evidence. Actual sheet Cancel interaction remains open
because recovery completed before the attempted click. Never infer it from tests.
After scheduling Quit, check process state before UI reads: the native tool may
reopen a default-profile instance when its target exits. Do not interact with a
regular profile as if it were the disposable candidate.


## Non-sensitive shortcut transfer —26 October

The existing native editor owns the only settings transaction. A collapsed section
exports current saved bindings to version1 clipboard JSON and previews explicitly
pasted text. The format has only kind/version/two binding strings,4KiB/depth4 bounds,
known schema/native conflict checks, no executable content or raw preference dump.
Import stages fields without updating the reviewed persistence snapshot; Apply must
still reject a concurrently changed document. Private/unsupported/read-only editors
cannot enable transfer. No file reads, automatic clipboard reads, browsing-data
exports or network service. Scroll the reference viewport before shrinking action
rows; new actions/disclosure share existing ALWAYS keyboard focus behavior. Native
clipboard transfer follows macOS system configuration, including any user-chosen
system clipboard integration; no L Browser upload/sync service is introduced.

## Read-only custom-rule snapshots —26 October

Candidate150 reuses ActionTracker's existing in-memory per-tab action aggregate,
which excludes allow actions before optional badge handling. A const getter adds
no request collection. The native own-component bridge requires active confirmed
rules, component location and exact regular-profile WebContents, retaining upstream
navigation/tab/unload cleanup. Off/unavailable has no numeric answer. The existing
editor captures a weak WebContents plus WeakDocumentPtr; explicit Refresh refuses
a changed/nonprimary/deleted document and never reloads preferences or drafts.
There is no timer, feedback permission, URL history export or new persistence.
Current own rules produce only block/allow actions, so the aggregate is presented
as custom-rule blocks, never advertisement categories or whole-site protection.
Changing policy need not reset prior blocks; UI explains the memory/page scope.

## Scoped privacy review navigation —27 October

151 delegates review to upstream IDC_CLEAR_BROWSING_DATA, regular-only, preserving
the actual category/time/final-confirmation flow.152 uses the same command search
for current-site permissions/data. It captures a display origin plus weak tab and
WeakDocumentPtr; execution rechecks exact profile, document, origin and live tab
ownership before ShowSiteSettings. Only regularHTTP/S credential-free committed
URLs qualify. No URL path/query/fragment is passed as a permission origin; no new
permission store, data remover or silent reset is introduced. These routes improve
review discoverability; they do not complete the custom privacy-reset requirement.

## Reviewed-site lifecycle regression boundary —27 October

Patch153 moves the command adapter's passive snapshot into `ReviewedSiteTarget`.
The only captured state is weak WebContents, WeakDocumentPtr and canonical origin.
Capture/Resolve require the exact live non-OTR BrowserContext and credential-free
HTTP/S; Resolve also requires the original document to remain primary. Window
ownership stays in the native adapter and is looked up immediately before opening
upstream settings. A closed tab never falls back to reopening a saved URL; a
same-origin reload invalidates review while a same-document fragment may retain it.
There is no observer/timer/persistence or new permission grant. Seven tests exercise
real WebContents/document lifecycle in Chromium's content harness; they do not
constitute live renderer, window-drag, sensor or accessibility qualification.
The current integrated-app acceptance state is in STATUS and the dated report.


## Resource inspection command —27 October

Candidate155 exposes upstream IDC_TASK_MANAGER through the same native command
registry and command enablement/dispatch as other browsing actions. The label
explicitly says all windows: this inspector is browser-wide, not profile-isolated.
Private/guest command results omit it using the existing regular-only admission.
No background sampler, custom resource meter, stored history or resource cap is
introduced. Existing upstream action/lifecycle metrics hooks remain; effective
network/telemetry behavior still needs the existing broader audit. Native process
termination controls remain upstream; qualification used only reading and closing,
never End Task. Instantaneous samples are not controlled performance comparisons.


## Quick Peek promotion into source split — candidate157, bounded verification

The explicit context menu passes its actual source WebContents; the controller
retains a weak reference rather than whichever tab happens to be active later.
`l_browser_peek_split` resolves the current source owner through the exact profile's
browser collection. Admission requires a normal tabbed owner, matching actual
BrowserContext/Profile, ordinary credential-free web pages, and an open unpinned
source that is not already split. Private contexts retain their exact private
profile; no parent-profile substitution or URL-based source lookup is allowed.

Promotion uses upstream detach/insert to transfer the live preview tab, then forms
a two-page native split with the source as pivot. No second navigation, iframe or
saved URL recreation occurs. Weak owners/pages are checked after transfer and
split/activation callbacks. If the split cannot be formed after transfer, the
preview remains a normal tab; neither page is intentionally closed. The existing
standalone new-window promotion remains available. Pending preview permissions,
modal dialogs and fullscreen prevent this action until resolved normally.

The preview observes committed primary navigation and widget activation to update
button admission; initial loading must not leave the button permanently disabled.
Execution repeats admission. Closing/moving/pinning the source cannot retarget a
newly active tab. Original Chromium sandbox, origin UI, permission anchoring,
profile/session and split ownership remain authoritative. Normal/private live transfer,
closed/moved/pinned/already-split source guards and native separation have bounded
runtime evidence in reports/verified/2026-10-27-quick-peek-source-split.json.
Source-close enablement can remain stale until activation; execution rechecks and
explains refusal without transferring the page. Broader lifecycle checks remain open.


## Bounded command chains — candidate164, bounded verification

The first native chain adapter supports only `new_tab`, `open_url` and
`focus_address`. The existing native command updater/dispatcher and navigator
remain authoritative. This deliberately excludes website scripting, shell access,
permissions, closing/clearing, background execution and service-backed automation.
Actions dispatch synchronously; URLs load normally afterward, without invented
page-ready delays. Partial dispatch keeps pages already opened and reports its count.

One profile preference stores a strict version1 document and one prior document
in a single write. The editor compares the full opening value before saving,
retains unsupported or managed state, and can load the prior version as a draft.
Eight chains/eight actions each and32KiB JSON bound work; URLs require explicit
HTTP/HTTPS without credentials, controls or backslashes. Structural-member counting
rejects duplicate JSON keys after normal parser validation. Saving/importing text
never executes it. An unsaved starter draft only demonstrates native actions.

Command search exposes saved names and opens a separate read-only numbered review of canonical origins/full URLs.
The review text is display-only; execution uses an immutable captured validated
chain and repeats equality with the current saved model. Run revalidates the saved document and exact regular-profile owner,
then checks a weak original window and command availability between steps. Private
and guest entry points are omitted and refused by the adapter; no private-parent
substitution. Chain URLs are private configuration, outside appearance/shortcut
exports, source control and logs. No new remote provider or privileges are added.

This is not the full command-registry/space/split/focus automation milestone. Native
model tests are separate from UI, navigation, restart, private and race evidence.

Normal/private admission, explicit Save/review/Run, true local navigation, prior
version recovery, stale editor/review refusal, owner teardown and saved definition
restart checks have dated bounded evidence in
`reports/verified/2026-10-27-bounded-command-chains.json`. Broader lifecycle,
accessibility and expanded action sets remain open.


Candidate166 adds `enter_focus` through the existing rail's weak window action.
Entry sets the native mode true and updates its existing Exit label; it is not a
toggle or second preference. Availability is checked for all steps before dispatch
and again at execution. Horizontal layout is refused without starting earlier
steps or switching the user's layout. Independent value selection fixes the
non-first-chain iterator invalidation found in165; actual second/third reviews
and idempotence/recovery/preflight have bounded evidence in the dated166 report.
Older binaries refuse unsupported action documents and preserve them; no downgrade
readability guarantee is made. Space/split actions remain unavailable.

## Explicit GPC integration decision (candidate175; 30 October 2026)

Use Chromium156's existing Global Privacy Control request/API implementation and
its registered universal_optout.enabled preference, default false. Its existing
preference watcher updates renderer preferences. Do not enable the geographic
eligibility/history service merely to expose a deliberate privacy choice. Enable
the setting-controlled core through normal feature overrides, preserving explicit
engine override precedence; never use the Force signal path. The native settings
control explains that a signal is not request blocking or guaranteed compliance.

The official project site links [the W3C specification](https://w3c.github.io/gpc/),
checked30October2026. HTTP Sec-GPC and Navigator/WorkerNavigator behavior require
actual loopback verification. The177 repair and bounded normal/private evidence
are recorded in reports/verified/2026-10-31-native-gpc.json. Platform preference
resolution must preserve the embedder profile choice unless DevTools explicitly
overrides it, including false. Existing Chromium licenses apply; no third-party engine/list/source
was incorporated. Profiles/private contexts and updates still require testing.


## Session snapshot split recovery —1 November 2026

The existing local snapshot library admits version1 and version2. Version2 adds
optional pair metadata to individual URL/pin entries: a bounded snapshot-local
pair number, stacked/side-by-side choice and finite divider ratio (0.05–0.95).
Exactly two adjacent, unpinned entries must agree on metadata. Unknown fields,
malformed/incomplete pairs and future versions refuse without replacing stored
data. Existing version1 libraries remain readable; explicit successful writes
encode version2. Older applications must refuse that newer library rather than
silently downgrade it. Keep development profiles separate during this transition.

Capture reads Chromium TabStripModel/SplitTabData. Scope filtering and explicit
URL deduplication dissolve orphaned pair metadata instead of pairing unrelated
pages. Review/save compares the layout as well as URLs/pins to reject stale review.
Restore creates ordinary browser-managed pages in a new regular-profile window,
then uses Chromium RestoreSplit with fresh native IDs only for surviving exact
page pairs. Existing windows/snapshots are untouched. If a pair cannot be restored,
its available pages remain ordinary tabs and the user is informed. This is URL/
layout recovery, not recovery of forms, login state or arbitrary renderer state.

Native group names, colors and space membership are the next organization adapter;
they are not implied by split recovery. The UI must disclose that boundary until
those fields are captured and replayed through the actual group controller.


### Native group organization —version3,1 November2026

Version3 adds optional snapshot-local group key, bounded name and validated native
color to each member. v1/v2 remain readable; explicit writes upgrade. Membership
must be contiguous and visual metadata consistent; split partners must share a
group. The pure parser validates known color enums without localized UI resources;
the native adapter checks Chromium's current color map. Groups restore through
TabStripModel before splits, with fresh IDs and expanded state. Existing groups,
space registry identities and account storage remain unchanged. Spaces can explicitly
register copied groups through their existing controller; snapshots do not reuse
original space UUIDs or imply independent cookies/logins. Group names longer than
48characters or invalid metadata refuse, without truncating or replacing data.

Actual explicit snapshot recovery works in bounded tests. Ordinary selected-space
reopen after normal Quit currently returned unpaired tabs; upstream saved-group
split persistence is a separate unresolved path, not qualified by these snapshots.


### Ordinary space reopen —local GUID layout references

The saved-group model in this revision has tab/group references, URLs and visuals
but no split-layout fields. L Browser now stores only pair references to its saved
group/tab GUIDs with orientation/ratio in `l_browser.spaces.split_layouts`. Chromium
remains the only tab/URL source of truth. The native adapter resolves the backend's
LocalTabID using TabInterface handles, not session IDs. Strict version1 metadata is
bounded to128pairs/64KiB; wrong-type, managed, malformed and future preferences are
retained without overwrite. It is private local organization data, not theme data.

Native split notifications update stable completed changes; intermediate divider
updates and closing-all teardown are skipped. A delayed native mapping waits on
existing service/model refresh events without timers or reloads. Explicit unsplit
removes its stored references. Reopening applies only exact surviving same-group,
adjacent unpinned members in this window; live user layouts take priority and no
other window is modified. Missing/deleted references are never matched by URL or
position. Native observer/model shutdown and broader crash/race cases remain subject
to qualification; bounded normal-restart and intentional-unsplit checks now pass.

### Snapshot active page —schema4 (native187)

Snapshot tab metadata optionally marks one active page. Legacy1–3collections stay
readable with first-page fallback. Explicit writes encode4; older builds must refuse
newer data without overwriting it. Capture uses the real model active index, distinct
from multiselection; filtering can leave no active marker. Exact-URL dedup transfers
the marker to the retained first occurrence. Multiple/malformed markers are refused.
After creating actual pages/groups/splits, restoration resolves the saved marker via
the inserted weak WebContents and native ActivateTabAt, rather than assuming indices
survive pin placement. Existing tabs/windows are not activated or rewritten.
50focused model/store tests passed; runtime acceptance is recorded separately.
