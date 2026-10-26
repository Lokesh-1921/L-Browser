# Official sources checked — native Mac pivot

Checked **19 October 2026, Asia/Kolkata**. Primary sources were read through web
browsing and direct small HTTPS metadata/document requests for the initial audit.
The subsequent Xcode follow-up performed the real pinned checkout/build attempts;
those outcomes are recorded in current status. The original machine-specific audit is retained locally, outside the tracked file set.
Earlier Android/Play source reports are historical, not current Mac requirements.

## Chromium build and stable pin

- [Mac instructions at 155.0.8059.85](https://chromium.googlesource.com/chromium/src/+/155.0.8059.85/docs/mac_build_instructions.md):
  native Mac/Xcode/SDK/APFS, public GN/autoninja `chrome` target and app launch.
- [Arm Mac instructions at pin](https://chromium.googlesource.com/chromium/src/+/155.0.8059.85/docs/mac_arm64.md):
  Apple Silicon supported natively, arm64 default, no Rosetta requirement. We do
  not adopt old quarantine-removal advice as a public installation method.
- [Pinned SDK config](https://chromium.googlesource.com/chromium/src/+/155.0.8059.85/build/config/mac/mac_sdk.gni)
  and [SDK minimum](https://chromium.googlesource.com/chromium/src/+/155.0.8059.85/build/config/mac/mac_sdk_overrides.gni):
  official SDK 26.5/build 25F70, declared minimum SDK 15, source deployment/launch
  minimum 13.0. Our >=26.5 local policy is conservative project policy; a newer
  SDK needs separate build verification, and source minimum is not a runtime test. SDK 27 was subsequently build/smoke-tested on the recorded host.
- [Desktop stable announcement, October 15](https://chromereleases.googleblog.com/2026/10/stable-channel-update-for-desktop_01886704284.html):
  desktop stable .84/.85; [Mac arm64 serving data](https://versionhistory.googleapis.com/v1/chrome/platforms/mac_arm64/channels/stable/versions/all/releases?filter=endtime=none&order_by=version%20desc&page_size=20)
  shows .85 at fraction 1 in the checked sample and higher 156 rows at zero fraction.
- [Tag metadata](https://chromium.googlesource.com/chromium/src/+/refs/tags/155.0.8059.85?format=JSON):
  exact SHA `0e66b94549a8bd85f03fbdf189b752d6e7b63c32`. Some short/long Gitiles
  URLs returned 503; successful official alternatives supplied the actual pin/docs.
- [depot_tools pin](https://chromium.googlesource.com/chromium/tools/depot_tools/+/adc980f99321774eacdec2efe93308d7b23a6c12),
  [Chromium fetch configuration](https://chromium.googlesource.com/chromium/tools/depot_tools/+/adc980f99321774eacdec2efe93308d7b23a6c12/fetch_configs/chromium.py)
  and gclient source: inspected native solution/config/sync flags. Our direct pinned
  gclient sync avoids first retrieving moving main; the pinned checkout and dependency sync subsequently passed.

## Apple distribution and native updates

- [Xcode compatibility](https://developer.apple.com/xcode/system-requirements):
  Xcode 27.1 is a stable compatible choice for this macOS 27.0.1 host and includes
  SDK 27. It is now installed/selected and first-launch setup passes. Compatibility with Chromium's
  chosen source was subsequently established for this host by the recorded build and smoke checks.
- [Developer ID](https://developer.apple.com/developer-id/) and
  [account capabilities](https://developer.apple.com/help/account/basics/about-your-developer-account):
  local development versus public signing/account responsibilities; no enrollment
  or fee payment authorized/performed.
- [Apple notarization](https://developer.apple.com/documentation/security/notarizing-macos-software-before-distribution)
  and [custom workflow](https://developer.apple.com/documentation/security/customizing-the-notarization-workflow):
  Developer ID, hardened runtime/timestamp, notarytool, result inspection and stapling.
  The HTML is JS-based; Apple's same-page .md versions were directly retrieved/read.
- [Chromium signing at pin](https://chromium.googlesource.com/chromium/src/+/155.0.8059.85/chrome/installer/mac/signing/README.md):
  non-component candidate, own identity, nested signing/entitlements and native
  packaging driver. No Google/internal identity, development-mode public signing,
  system security disablement or guessed signing target is used.
- [Sparkle publishing](https://sparkle-project.org/documentation/publishing/):
  reviewed candidate native updater's archive and optional signed-feed requirements.
  No dependency/version chosen or installed; exact version/license/security and
  freshness/rollback model must be reviewed before integration.
- Local `hdiutil create -help` reports deprecation on macOS 27; `diskutil image
  create from -help` confirms folder source, format/volumeName syntax. These were
  help-only reads, not generated images. Development image script uses that API.

Storage/download/parallelism estimates are engineering budgets, not official
minimums or measured build sizes/times. Public Google APIs/DRM/codecs/services,
third-party lists/frameworks, Chromium/dependency licenses and security updates
remain separate reviews. Do not attribute proprietary Chrome capabilities to a
public-source build. Recheck sources at pin updates and before public release.

## Xcode follow-up: Git LFS recovery

Checked again **19 October 2026** after actual dependency checkout errors:

- [Git LFS installation](https://git-lfs.com/) and
  [Homebrew formula](https://formulae.brew.sh/formula/git-lfs): verified the native
  `brew install git-lfs` command and current 3.8.0 package; installed locally.
- [Git LFS configuration](https://github.com/git-lfs/git-lfs/blob/main/docs/man/git-lfs-config.adoc)
  and installed `git-lfs help config`: `lfs.url` supports a repository-local LFS
  endpoint without modifying tracked `.lfsconfig` or global user configuration.
- [Official LiteRT repository](https://github.com/google-ai-edge/LiteRT): same
  project as the DEPS mirror. The mirror LFS endpoint returned HTTP 405 locally;
  the official GitHub LFS endpoint allowed checkout of the unchanged pinned commit.
- [Pinned depot_tools initialization](https://chromium.googlesource.com/chromium/tools/depot_tools/+/adc980f99321774eacdec2efe93308d7b23a6c12/ensure_bootstrap):
  inspected the actual script/usage; initializes Python/CIPD without syncing the
  tool Git repository. Probed the resulting Python and GN executables locally.
- [Apple additional Xcode components](https://developer.apple.com/documentation/xcode/downloading-and-installing-additional-xcode-components)
  plus installed `xcodebuild -help`: verified Metal Toolchain download/show commands
  after actual shader compilation failed. `-showComponent` reported build 27A266a
  uninstalled; the download command reported 838.9 MB. Installation outcome is
  recorded separately in current status, not inferred from starting the command.

## Security freshness review — 22 October 2026

- [Mac arm64 active release sample](https://versionhistory.googleapis.com/v1/chrome/platforms/mac_arm64/channels/stable/versions/all/releases?filter=endtime=none&order_by=version%20desc&page_size=20):
  duplicate zero-fraction rows coexist with nonzero rows; 156.0.8078.48 is active.
  The checker deduplicates nonzero versions and compares numeric components.
- [October 20 desktop stable announcement](https://chromereleases.googleblog.com/2026/10/stable-channel-update-for-desktop_02018666648.html):
  newer stable announcement includes critical fixes. Applicability triage for our
  older engine is incomplete; no affected-CVE or safety conclusion is invented.
- [Candidate tag](https://chromium.googlesource.com/chromium/src/+/refs/tags/156.0.8078.48?format=JSON):
  `d0c02bfad08ec92a6ffcf989e53cd995e6381a4c`.
  Candidate [Mac instructions](https://chromium.googlesource.com/chromium/src/+/refs/tags/156.0.8078.48/docs/mac_build_instructions.md),
  [Apple Silicon instructions](https://chromium.googlesource.com/chromium/src/+/refs/tags/156.0.8078.48/docs/mac_arm64.md),
  [official SDK inputs](https://chromium.googlesource.com/chromium/src/+/refs/tags/156.0.8078.48/build/config/mac/mac_sdk.gni)
  and [SDK minimum](https://chromium.googlesource.com/chromium/src/+/refs/tags/156.0.8078.48/build/config/mac/mac_sdk_overrides.gni)
  were read through official Gitiles JSON/TEXT responses. SDK 26.5/build25F70,
  minimum SDK15; no new build, runtime-minimum or SDK27 compatibility claim.


## Context isolation architecture — 23 October 2026

- [Mozilla Multi-Account Containers](https://support.mozilla.org/en-US/kb/containers):
  Firefox desktop extension behavior, simultaneous accounts/site assignment and
  private-browsing limitation. Reference benefit only; no source/service adopted.
- [Chromium Site Isolation design](https://www.chromium.org/developers/design-documents/site-isolation/):
  process/site security and threat model; does not supply a user container system.
- [Chromium security FAQ](https://chromium.googlesource.com/chromium/src/+/main/docs/security/faq.md):
  local-user/private-mode limitations and downstream update responsibility. Some
  sections are historical; no old experimental fingerprinting goal is treated as
  a shipped guarantee.
- Existing local source inspected at155 product616daf6 and156 candidate d0c02bf
  for BrowserContext/Profile, StoragePartition/config, SiteInstance/WebContents,
  content-settings/download/extension services and NetworkContext. Paths and
  acceptance gaps are in [ADR-CONTEXT-01](ARCHITECTURE.md#adr-context-01--profiles-before-same-window-containers).
  Exact156 Gitiles reads failed in the web tool; local Git source supplied that
  evidence. The156 build is still unverified. No extra checkout or dependency.


## Strict filter syntax review — 23 October 2026

- [Chromium DNR RuleCondition](https://developer.chrome.com/docs/extensions/reference/api/declarativeNetRequest#type-RuleCondition):
  URL filters use bounded ASCII patterns and reject an initial domain anchor followed
  immediately by a wildcard. Packed invalid rules may be ignored; compiler acceptance
  is insufficient evidence of native installation.
- [uBlock Origin pre-parsing directives](https://github.com/gorhill/uBlock/wiki/Static-filter-syntax#pre-parsing-directives):
  `!#` conditional/include directives influence list contents. L Browser's strict
  experimental subset rejects them rather than evaluating or silently skipping them.
- [ABP current filter guide](https://help.adblockplus.org/adblock-plus-help-center/how-to-write-filters):
  rechecked anchor/exception/resource semantics; no example lists or vendor source copied.
  No full ABP/uBO compatibility or third-party-list adoption claim.


## Native network capture — 23 October 2026

- [Chromium NetLog instructions](https://www.chromium.org/for-testers/providing-network-details/):
  native exporter workflow, keeping its tab open and stopping explicitly, sensitive
  capture limits and startup diagnostics. No external upload/viewer used.
- Pinned155 source inspected for capture-mode/constants and endpoint candidates:
  `content/browser/network_service_instance_impl.cc`, `net/log/net_log_capture_mode.h`,
  `net/log/net_log_util.cc`, `google_apis/gcm/engine/gservices_settings.cc`,
  `components/component_updater/component_updater_url_constants.cc`,
  `components/activity_reporter/constants.h`. Default mode is best-effort stripping,
  not a reason to share raw logs; endpoint constants are not complete attribution.

## Native productivity settings —25 October 2026

- [Chrome desktop site-search documentation](https://support.google.com/chrome/answer/95426?hl=en):
  editable name/keyword/query-template site searches. This is reference behavior,
  not proof of L Browser acceptance. The candidate's existing command controller
  IDC_EDIT_SEARCH_ENGINES opens its native search settings/editor; no alias engine
  or external service is copied into the project. Query-template execution and
  persistence require a local fixture check. Private/guest command routes are hidden.
- [Chrome desktop performance documentation](https://support.google.com/chrome/answer/12929150?hl=en-GB):
  Memory Saver can deactivate eligible background tabs and reload them when used;
  keep-active exclusions and protected activity matter. macOS is in desktop scope,
  mobile is outside this project. Candidate IDC_PERFORMANCE opens the existing
  settings page. Settings persistence alone does not qualify actual deactivation,
  protection of forms/media/capture or battery/resource gains. No RAM/CPU hard limit
  is implemented. The pinned native source remains the implementation authority.

## Opt-in network defaults —25 October 2026

- [Chrome desktop address-bar privacy](https://support.google.com/chrome/answer/13730681?hl=en):
  enabled autocomplete can send typed text to the selected provider; disabling
  automatic suggestions retains local suggestions. Reference behavior only;
  actual candidate settings, endpoint-start samples and explicit stored opt-in
  checks are recorded separately. Other providers and all outbound paths unqualified.
- [Chrome desktop performance settings](https://support.google.com/chrome/answer/12929150?hl=en):
  speculative preloading is configurable; disabled-default settings alone do not
  prove every preconnect/prefetch path is absent. Pinned profile/preloading registry
  source determines defaults; no saved choices or policies are rewritten.

## Native network-policy integration —25 October 2026

- [Chromium DNR reference](https://developer.chrome.com/docs/extensions/reference/api/declarativeNetRequest):
  session/static/dynamic lifecycle, atomic rule validation, resource/domain/top-domain
  conditions and precedence. Browser source at156.0.8078.48 is authoritative for
  RulesMonitorService/ApiCallQueue/verified matcher install, component/private policy
  and loader lifetime. Request-start absence alone is not a block verdict.
- [Peter Lowe list overview](https://pgl.yoyo.org/as/) permits combination/reposting;
  [inclusion policy](https://pgl.yoyo.org/as/policy.php) explains dedicated domains
  and validation. No explicit definitive commercial redistribution grant was
  established for the exact prospective artifact; the site's separate
  [McRae terms](https://pgl.yoyo.org/license/) apply only to works marked that way
  and contain a commercial restriction. Applicability unresolved: no list was
  incorporated, stored as a build input or relabeled public domain. Proceed with original
  local fixture data while a separately licensed, reproducible production pack is
  evaluated. No original L Browser contribution license was changed.


## Additional filter-data candidate —26 October 2026

- [HaGeZi DNS blocklists repository license](https://github.com/hagezi/dns-blocklists/blob/main/LICENSE):
  current primary repository file identifies GPLv3. Not treated as MIT/permissive
  data and not incorporated into L Browser. No list bytes, conversion or updater
  dependency were added. A separate data-pack provenance/redistribution assessment
  is still required; this observation neither relicenses Lokesh's contributions
  nor establishes all aggregation/component compatibility. Platform scope: filter
  data under investigation for native macOS, not an implemented protection claim.

## Per-page custom-rule aggregates —26 October 2026

- [Chromium DNR API](https://developer.chrome.com/docs/extensions/reference/api/declarativeNetRequest):
  reviewed feedback permissions, matched-rule API and action-count badge behavior.
  Scope: Chromium desktop API; pinned156 native ActionTracker is authoritative.
  Our adapter reads its existing aggregate only for our enabled component and an
  exact regular-profile page. No feedback permission, URL/history retrieval or
  badge configuration is added. Allow actions are excluded by the existing tracker;
  navigation/tab/component lifetime remains upstream. Not an ad/tracker taxonomy
  or proof that every request path is filtered. Runtime acceptance recorded separately.

## Browsing-data review —27 October 2026

- [Chrome desktop data-removal help](https://support.google.com/chrome/answer/2392709?co=GENIE.Platform%3DDesktop&hl=en):
  time/category selection and explicit final action; downloaded-file versus history
  distinction. Scope: desktop reference only, not proof of L Browser behavior.
  Candidate151 delegates to its pinned native command/dialog; actual review/Cancel
  checked, removal semantics not newly qualified. Google account/sync behavior is
  not configured or promised in L Browser.
