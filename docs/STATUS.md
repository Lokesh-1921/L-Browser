# Current progress — L Browser

Updated **2026-10-20**. macOS Apple Silicon only. Android/Play, other desktop OS,
Intel and universal builds remain deferred.

## Native redesign in progress — 20 October 2026

Lokesh has now authorized the native redesign. Both repositories are on dedicated
`codex/l-browser-native-redesign` branches; checkpoint branches retain the pre-redesign
commits. A complete APFS copy-on-write branded output and a private copy of the
cleanly closed development profile are retained outside this repository. Bundle ID,
default profile path, Keychain namespace and security architecture are unchanged.

[The design specification](NATIVE-REDESIGN.md) maps the real native integration
points and stage acceptance. The first slice adds a Views tool rail beside the
actual vertical tab model, a local searchable native command bubble and native
appearance controls using ThemeService and the persisted sidebar controller.
Editable native tokens live in `project_l/design_tokens.h` in the exported patch.
No standalone browser mockup, duplicate tab list or insecure flag was introduced.

Source commits `ed134eb9d9` and its native type-include repair are exported after
the four accepted identity patches. The initial compile stopped because ColorRecipe
needed its complete C++ header; that repair is in the next patch. The first
formatting probe found no clang-format binary in the downloaded compiler package;
GN formatting and source whitespace checks ran. No warning/static-analysis option
was disabled. Tool checks pass (50 tests). The actual two-job native build is
running; new UI launch/browsing, screenshots and accessibility remain PENDING.
Prior identity evidence does not establish redesigned UI acceptance.

No push, release, signing, notarization, website, new source checkout or infrastructure
purchase is part of this task. Spaces, a project-owned local NTP, appearance transfer,
custom shortcut choice, additional density/toolbar controls and broad accessibility/
extension/permission QA remain later unaccepted slices. Do not expose placeholders.

## Private repository preparation — 20 October 2026

Current project presentation: **L Browser, authored and maintained by Lokesh**.
The tested app retains its provisional Project L native identity; no app/profile/
Keychain rename, interface redesign or Chromium rebuild was performed for this push.
Lokesh explicitly selected private repository access and the scoped all-rights-reserved
notice in [LICENSE.md](../LICENSE.md). The exact upstream Chromium license is copied
verbatim; upstream/third-party copyrights and obligations remain intact.

Destination: `https://github.com/Lokesh-1921/L-Browser.git`, inspected empty/private
with working existing authentication. The local `main` history was clean and had no
configured remotes. Preserve that history and push normally; no force-push, visibility
change, signing, binary publication or website deployment is part of this task.

Repository preparation checks:

- Inspected all 13 existing commits and 235 reachable objects, plus current tracked
  and non-ignored untracked files. Local credential-pattern scans found no matches;
  these scans are not a guarantee against every possible secret. Largest historical
  blob is the 3,065,613-byte native artwork patch; no blob exceeds 10 MiB.
- Native Chromium checkout is clean and exactly contains the four recorded product
  commits. All 33 changed paths are captured. Replayed the four binary/text patches
  from the pinned base in temporary local repositories; every intermediate full
  source-tree hash matches the native commits. No source download was needed.
- Added `product.py apply-patches` for contributors. Guards permit different Git
  committer metadata only when every exact reviewed source tree and linear parent/
  patch order matches. Build records retain actual and original commit provenance.
  A real Git replay regression accepts new committer metadata and rejects changed
  trees or extra commits. No native app/security setting changed.
- `python3 scripts/check_project.py`: PASS.
- `python3 -m unittest discover -s tests -q`: PASS, **50 focused tooling tests**.
- Existing baseline and product executable hashes still match their recorded build
  evidence. Reused that evidence; no new runtime/compatibility test is claimed.
- Preserved raw machine reports locally and removed them only from tracking. New
  sanitized evidence retains real results, pins/hashes and limits. Earlier non-secret
  paths and original provenance remain in unchanged history; optional local editor/
  assistant configuration, profiles, outputs, credentials and logs are excluded.
- Portable clone/setup/replay instructions replace this machine's absolute checkout
  path. Original artwork sources and the complete native patch payloads remain.
  Required service/dependency references and original patch headers are retained.

`git push -u origin main`: **PASS**. GitHub's `refs/heads/main` matched prepared
commit `92e367f0d6eb212a87a4188d523e956afb569239`; the repository API confirmed
`PRIVATE`, default branch `main`, and a clean synchronized working tree. Existing
history was preserved without force-push. This status follow-up records that result.
No browser release is ready; native interface redesign waits for Lokesh's separate
prompt. No account, payment or local setup action is needed for repository access
from this already authenticated machine.

## What works now

**Project L Browser 0.1.0-dev.1 has built and passed the native identity smoke gate
(milestone 3a). The recorded runtime check rendered Example Domain and the native version page.**
The clean upstream baseline passed first and is preserved separately. Themes,
accent/toolbar/NTP customization are the next native slice (3b), not implemented yet.

| Identity | Actual development build |
|---|---|
| App/executable | Project L Browser.app / Project L Browser |
| Native menu/About | Project L / About Project L Browser |
| Root bundle ID | dev.lokesh.projectl.browser.dev |
| Product / Finder version / bundle build | 0.1.0-dev.1 / 0.1.0 / 1 |
| Chromium engine | 155.0.8059.85, arm64 |
| Default profile | ~/Library/Application Support/Project L Browser Dev/Default |
| Keychain service / account | Project L Browser Dev Safe Storage / Project L Browser Dev |
| Artwork | Original L monogram, .icns/asset catalog, vector first-run logo and light/dark wordmarks |

No user-data-dir override is used for product launch: the real native plist hook
selects that profile. Chrome/Chromium profiles and Keychain items are not migrated.
The product's storage item is generated by Chromium's existing backend, not custom crypto
or an Apple Developer ID signing key.

## Implementation and source provenance

The Mac is an M4 with 16 GiB RAM, macOS 27.0.1 (26A434), Xcode 27.1 (27A9275),
SDK 27.0 and Metal Toolchain 27A266a. About 193 GiB free remained after work.
Source base: `0e66b94549a8bd85f03fbdf189b752d6e7b63c32`;
depot_tools: `adc980f99321774eacdec2efe93308d7b23a6c12`.
The clean native downstream history contains four commits:

1. `2af7487dd9`: native branding, version/profile plist action and Keychain namespace.
2. `f1c87736e3`: original app/catalog/product artwork.
3. `fbfe994038`: first-run vector assets and component product copy, found during GUI checks.
4. `5db865e0b5`: separate version-page wordmarks, found during screenshot inspection.

The exported series records exact commits, patch hashes and central identity input
hashes. The product builder refuses unrecorded commits, dirty source/dependencies,
changed patch/config hashes and invalid native host prerequisites. Project validation
allows downstream patches only after matching observed baseline evidence. Original
copyright text, resource IDs/placeholders, sandbox/site isolation, certificate
validation and upstream encryption/access-control code are retained.

New tooling: `scripts/product.py`, `branding.py`, `branding_assets.py`,
`render_icon.swift`, the native product GN config and focused identity safety tests.
The adapter consumes selected product fields; feature/settings/design JSON is still
specification until its own native adapter exists. No unfinished customization is
claimed as implemented. No source/toolchain download, public publishing or signing
key creation was needed.

## Actual builds and repairs

- The first prepare stopped on legal GRIT attribute spelling `name ="..."`.
  Corrected the parser and added regression coverage. Transforms now validate
  before writing. Completed only the pending owned files without reset or deletion.
- A new output directory passed GN generation but invalidated many Siso cache
  entries. That attempt was deliberately interrupted; its partial files/log remain.
- Preserved the complete baseline via APFS copy-on-write in
  `out/ProjectLUpstreamBaseline`, with the original record/executable hashes intact.
  Product builds reuse the original `out/ProjectLArm64Dev` cwd so GN/Siso can perform
  normal incremental checking. Copies are not hard links. Runtime paths were inspected.
- The guarded native product build passed: **5m21.69s, 946 Siso steps**, two local
  jobs and no remote execution. These are incremental measurements, not clean-build promises.
- GUI inspection caught separate vector and version wordmark assets. Their resource
  rebuilds passed: **36.55s / 466 steps**, then **7.72s / 10 steps**. The final app
  was relaunched and its new wordmark, profile and persisted markers rechecked.

Logs are under `~/project-l-work/logs/`: `product-identity-prepare.log`,
`product-identity-build.log` (interrupted), `product-identity-incremental.log`,
`product-identity-final-build.log`, `product-identity-wordmark-build.log` and
`product-launch.log`. Earlier baseline setup/failures remain in Git history,
local readiness reports (not tracked) and
[build recovery notes](BUILD.md#checkout-recovery-observed-on-this-mac).
Failed/interrupted attempts were not relabeled as passes.

## Verification

[Identity evidence](../reports/verified/2026-10-20-macos-identity.json) records the exact
artifact, conditions, hashes and limits. [The original baseline evidence](../reports/verified/2026-10-20-macos-baseline.json)
remains separate. Native accessibility state/screenshots were inspected in the
working conversation; no browser profile, screenshot capture or credential was committed.

| Check | Actual result |
|---|---|
| `python3 scripts/check_project.py` | PASS |
| `python3 -m unittest discover -s tests -q` | PASS: 49 focused tooling tests, not Chromium browser_tests/unit_tests |
| Native preflight and pinned source/tools/ordered patch/dependency checks | PASS; memory/newer-SDK warnings retained |
| Guarded `python3 scripts/product.py build --jobs 2` | PASS final native arm64 product build |
| Root app + framework + helpers | PASS: 10 plist prefixes are independent Project L IDs and all 10 checked executable slices are arm64 |
| Native identity/artwork | PASS: app/menu/About names, original welcome SVG, favicon and final version-page wordmark visible; bundled .icns matches generated original |
| Version/profile/flags | PASS: real version UI shows 155.0.8059.85 (arm64), Project L executable and own Default path without user-data-dir/security-bypass flags |
| Basic browsing | PASS smoke: real HTTPS rendering, multiple tabs, form echo, local HTTP 302 redirect and Back navigation |
| Bookmark/download | PASS smoke: named bookmark persisted; native 61-byte download completed and SHA-256 matched |
| Private storage | PASS bounded smoke: normal/private cookies and localStorage separated; normal data unchanged after private window closed |
| Certificate error | PASS smoke: correct expired.badssl.com origin and native privacy warning; no proceed/bypass action |
| Security diagnostics | Observed GPU Sandboxed=true / Apple M4 Metal; Process Internals Site Per Process. Diagnostic evidence, not full enforcement audit |
| Native Keychain | PASS metadata-only lookup found own service/account; no secret requested or printed; creation/modification timestamp unchanged across restart |
| Encrypted persistence | PASS: disposable cookie had 0 plaintext bytes and 51 encrypted bytes (v10); fresh browser read normal cookie/localStorage again |
| Clean restart/restoration | PASS smoke: native-menu quit, fresh guarded launch, manual prior two-tab window restore, named bookmark/data persisted |
| Baseline preservation | PASS original record/main hash and whole-tree copy; isolated CLI launch process seen. Post-relocation GUI recheck NOT VERIFIED because the UI selector timed out/selected an extra instance |
| Full password/passkey/Keychain consent/lock/deny/signed upgrade/migration | NOT RUN |
| Full extension/TCC/default handler/accessibility/performance/network/security qualification | NOT RUN |
| Product themes/toolbar/NTP/transfer/blocker/updater/non-component release/signing/notarization/DMG/website | NOT IMPLEMENTED/NOT RUN as applicable |

The baseline UI selector opened temporary bare Chromium instances during binding.
Stopped only those exact test processes without login/import or deleting profiles;
removed registration of two generated duplicate copies. Regular Chrome registration
was not changed. The owned isolated baseline remains separately available. The
new product's unique ID works with native UI inspection, including after restart.

The outer staged whitespace check initially reported literal context/signature
spaces inside generated mail patches. Those bytes were preserved. Control text
passed with patch payloads excluded; `git log --check <pin>..HEAD` passed for all
four actual native commits. No compiler/static-analysis setting was suppressed.

## Known limits and release blockers

This is a component development build that stays inside its complete output tree.
No Developer ID signing, hardened release/notarization/stapling, distributable DMG,
verified updater, website or public release exists. App plist minimum 13.0 is not a
supported-version test claim; only macOS 27.0.1 has been run-tested.

Google sign-in/sync/search/AI/protection-service entry points remain in upstream
UI. No Google keys/accounts, Sync service, DRM or proprietary codec capability is
configured or claimed. Remove or integrate these entry points truthfully before
public distribution. Logs show upstream background registration failures; network
inventory/service eligibility is still required. Do not claim zero background traffic.

Changed product messages fall back to English where old translations no longer
match. Localized copy needs qualification. Upstream non-official revision display
uses LASTCHANGE.dummy, and the user-agent retains the Intel Mac convention; Git/
artifact evidence and native architecture identify this arm64 build.

Component logs still contain duplicate Objective-C class warnings for
ANGLESwapCGLLayer and CrashpadHTTPBodyStreamTransport. No crash observed in these
checks; investigate on the future standalone candidate. Cookie encryption proves a
bounded native storage path; saved-password lifecycle, lock/deny/consent, signed
upgrade access and profile/Keychain migration remain unrun. Broader checks and a
security-update drill remain required before release. No performance superiority
claim or complete sandbox/privacy/security audit is made.

## Your next step

On Lokesh's existing build machine, the About Version tab shows the engine and
independent profile. Commands below assume the clone location in README.md; use
the actual existing repository directory if different. Keep its app in the build folder. To reopen later, **Mac Terminal**:

```sh
cd "$HOME/L-Browser"
python3 scripts/product.py launch
```

App: `~/project-l-work/chromium/src/out/ProjectLArm64Dev/Project L Browser.app`.
Records there: `project-l-product-build.json`, `project-l-product-launch-request.json`
and separate `project-l-product-runtime-verification.json`. Build/request records
retain false runtime flags from creation time; the later runtime report records
observed results and hashes the build record.

No build or download is active. The disposable loopback fixture server is stopped;
its named bookmark and harmless text download are retained. No purchase/account input blocks the accepted identity milestone. The current task is repository preparation and Git push only; native interface redesign waits for Lokesh's separate instruction. See [IDENTITY.md](IDENTITY.md) and [ROADMAP.md](ROADMAP.md).
