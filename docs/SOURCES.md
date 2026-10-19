# Official source checks — 2026-10-19

Date checked: **19 October 2026, Asia/Kolkata**. Requirements change; recheck before
the first large fetch and each release. See the [HTTP audit](../reports/2026-10-19-source-audit.json)
for direct retrieval URLs/statuses/response hashes. These hashes identify retrieved
content, not authenticity certificates or permanent policy guarantees. Cached web
search views were cross-checked with direct HTTPS reads where needed. No large
source download occurred.

## Build inputs and instructions

- [Official Android build instructions](https://chromium.googlesource.com/chromium/src/+/main/docs/android_build_instructions.md):
  x86-64 Linux, 8 GB RAM minimum, 100 GB free disk minimum; Mac Android builds
  unsupported. Our larger resource policy is an engineering recommendation.
- [Instructions at selected stable tag](https://chromium.googlesource.com/chromium/src/+/155.0.8059.84/docs/android_build_instructions.md):
  checked APK and bundle target names, GN/autoninja workflow and development minimum
  API 29. Build commands use this source, not invented Gradle targets.
- [Linux build instructions](https://chromium.googlesource.com/chromium/src/+/main/docs/linux/build_instructions.md):
  Ubuntu build infrastructure and toolchain context. This does not validate emulated
  Apple Silicon builds or a particular rented machine.
- [15 October Android stable announcement](https://chromereleases.googleblog.com/2026/10/chrome-for-android-update_01464551208.html):
  announced Android 155.0.8059.84. [Immutable tag resolution](https://chromium.googlesource.com/chromium/src/+refs/tags/155.0.8059.84?format=JSON)
  returned `5869fe313571d75152b77813cf0a4ee26a4e6df0`.
- [VersionHistory API](https://versionhistory.googleapis.com/v1/chrome/platforms/android/channels/stable/versions/all/releases?filter=endtime=none&order_by=version%20desc&page_size=20):
  checked announced stable was served; 156.0.8078.39 also appeared at fraction
  0.0025. This is why the numerically newest item was not automatically chosen.
- [Pinned depot_tools](https://chromium.googlesource.com/chromium/tools/depot_tools/+/adc980f99321774eacdec2efe93308d7b23a6c12):
  exact revision resolved from upstream main metadata during inspection.
  Read its fetch.py and gclient.py for workflow option checks.
- [Pinned Android GN config](https://chromium.googlesource.com/chromium/src/+/155.0.8059.84/build/config/android/config.gni):
  inspected, but final merged manifest/SDK eligibility is still unverified; do not
  conflate a source default with the delivered APK's target SDK.

## Play and Android distribution

- [Target API](https://support.google.com/googleplay/android-developer/answer/11926878):
  API 36+ for new phone/tablet submissions and updates from 31 August 2026.
- [Native page sizes](https://developer.android.com/guide/practices/page-sizes):
  16 KiB compatibility, ELF and ZIP checking, runtime verification; retrieved page
  states update blocking from 1 February 2027 for noncompliance. Our first-release
  gate requires compatibility now. No alignment/runtime check has run yet.
- [64-bit support](https://developer.android.com/google/play/requirements/64-bit):
  applicable native-architecture requirement; arm64 first release planned.
- [App Bundles](https://developer.android.com/guide/app-bundle):
  AAB required for new Play apps; website APK is a separate artifact.
- [Signing](https://developer.android.com/studio/publish/app-signing):
  distinction between app signing and upload keys; supply an owned app key if
  independently signing the same app across stores. Actual key strategy not chosen.
- [New personal-account testing](https://support.google.com/googleplay/android-developer/answer/14151465):
  accounts created after 13 November 2023 need at least 12 continuously opted-in
  testers for 14 days before production-access application.
- [Registration](https://support.google.com/googleplay/android-developer/answer/6112435):
  US$25 one-time registration, account verification and applicable device checks.
- [Permissions](https://support.google.com/googleplay/android-developer/answer/9888170):
  sensitive permissions have restrictions; inspect actual manifest/use rather than
  adding broad permissions for convenience.
- [Data safety](https://support.google.com/googleplay/android-developer/answer/10787469):
  declarations include relevant third-party code/data behavior; privacy policy
  required. No data-safety answers are asserted yet.
- [Android developer verification](https://developer.android.com/developer-verification):
  off-Play rollout also needs review; current page describes initial regions and
  broader 2027 rollout. Do not presume an APK website escapes verification rules.

## Architecture, services and rights

- [CEF project](https://github.com/chromiumembedded/cef): embedded Chromium framework,
  BSD licensing and desktop integration context. Not selected as the Android base.
- [Android WebView](https://developer.android.com/develop/ui/views/layout/webapps/webview):
  Android embedding component; not substituted for a full browser fork.
- [Google API keys/restrictions](https://www.chromium.org/developers/how-tos/api-keys/):
  API eligibility and browser sign-in restrictions. Chrome Sync not promised.
- [Safe Browsing documentation](https://developers.google.com/safe-browsing/) and
  [deprecated v4 overview](https://developers.google.com/safe-browsing/v4): public API
  commercial-use restrictions and need to use current supported API documentation;
  [Web Risk](https://cloud.google.com/web-risk/docs) is a separate commercial product.
  No provider rights or integration are established by a key or a successful compile.
- [Chromium LICENSE at pin](https://chromium.googlesource.com/chromium/src/+/155.0.8059.84/LICENSE):
  top-level BSD-style terms; not a substitute for dependency/license/source audit.

## Infrastructure price reference

- [DigitalOcean pricing](https://www.digitalocean.com/pricing/droplets): regular
  CPU-optimized 16 vCPU/32 GiB/200 GiB listed at US$0.50/h, US$336 monthly cap.
  Storage insufficient for our policy without an extra volume; tax/storage and
  other charges are not included in that figure. No order made.
- [Hetzner AX42](https://www.hetzner.com/dedicated-rootserver/ax42/): verified
  hardware-class example; price was not reliably exposed, so no price is quoted.

## Verification limitations

Some Gitiles URLs returned transient HTTP 503 responses; alternate official tag
metadata and the pinned build docs succeeded. A `git ls-remote` attempt failed
with a transport error; it was not a clone. Gitiles JSON tag resolution and the
online check both independently returned the locked SHA. No claim that every URL
or workflow has executed on Linux is made. No upstream/fork freshness, policy or
price should be treated as valid indefinitely from this dated inspection.
