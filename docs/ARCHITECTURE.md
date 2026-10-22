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

Appearance/layout export v3 is a strictly validated 21-field document with six
allowlisted native action names. Versions 1 and 2 preserve current values of newer
layout/scene fields. No executable themes, custom CSS or ordinary-site access to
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
Theme exports remain the exact v3 appearance allowlist and exclude all media,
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
