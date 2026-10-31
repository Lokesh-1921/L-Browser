# Chromium security updates and Mac application updates

No public version/updater exists. The Chromium lock is the build-input authority.
Track product version, monotonic CFBundleVersion, bundled Chromium version/SHA,
control commit, depot_tools, ordered patch series, GN/SDK/toolchain/DEPS/dependency
revisions, signed artifact hashes, Developer ID identity and actual test evidence.
Keep About/version UI truthful. A pin selects inputs; it does not maintain itself.
The current development app has product version 0.1.0-dev.1 (Finder 0.1.0/build 1)
and engine 155.0.8059.85. The native plist records both; the version page reports
the engine. Evaluate security freshness using the engine version/commit, never
the product version alone. See the dated identity evidence for this artifact.

## Engine maintenance

While supporting a public release, review official desktop releases/security news
daily, triage known-exploited/critical fixes the same day, and prepare urgent tested
updates as soon as practical. These are internal operating targets, not an SLA.
No automation/monitor was silently created. Use `python3 scripts/check_upstream.py
--online` and review desktop announcements/actual nonzero Mac serving fractions.
Never select numerically highest early/zero-rollout versions automatically.

The checker exits **0** only when the pinned tag matches and the inspected sample
contains the pin at nonzero rollout with no newer active version or unknown
fraction; **2** means security/freshness review is needed; **1** means metadata
verification failed or the pinned tag does not match. A matching immutable tag
alone is not a freshness pass. The small release sample is not a vulnerability
applicability assessment or proof of security. The command never changes the lock.

### Candidate-scoped recovery records

The manual source/build tooling now stores new transitions in
`.project-l-engine-update-VERSION.json` under the local work directory. The
legacy `.project-l-engine-update.json` stays byte-for-byte unchanged. A matching
legacy record is read as a fallback; a later guarded write creates the separate
version record. Inspect alone never migrates or writes. Both engine_update.py and
engine_port.py share this reader. This is not an application auto-updater.

State schema remains1. Version, commit, branch, output and prior recovery identity
are validated. The same version cannot be reused with another commit or prior
checkpoint. Conflicting, corrupt, unknown-schema, oversized, symlink and nonregular
records refuse safely. A valid legacy record for a different candidate remains
untouched; an invalid legacy record is never silently ignored. Writes are owner-only,
atomic, fsynced, and clean up temporary files after failure. The existing shared
operation lock still serializes all candidates in the one source checkout.

Real read-only updater/port inspect passed against156.48, with unchanged legacy
marker and compiled product record and no new state file. Temporary-workspace tests
cover coexistence, first-write migration, identity conflicts and interrupted writes.
No candidate was switched or source/dependency sync started by this change.

Explicit reviewed candidates live under `config/engine-candidates/VERSION.json`.
Both tools accept `--candidate-version`; omitting it retains156.48. The selector
checks exact version/filename/commit/platform/schema and does not download or
promote anything. An unknown or unreviewed version refuses rather than guessing.

A new transition can be prepared from a captured, compiled port:

```sh
python3 scripts/engine_port.py prepare-update --candidate-version 156.0.8078.80 --from-candidate-version 156.0.8078.48
python3 scripts/engine_update.py inspect --candidate-version 156.0.8078.80
```

Preparation validates the existing baseline association, ordered patches, exact
source branch, compiled record/executable, SDK, free space and idle output. It
creates only the target's recovery record. It does not switch source or fetch.
Repeating matching preparation is a byte-preserving no-op; conflicts refuse.
Before checkout, sync rechecks predecessor record/series/executable hashes, source
branch and exact fetched tag. Keep all existing baseline associations and artifacts.

After reviewing current storage/network/build budgets, the guarded acquisition
step is:

```sh
python3 scripts/engine_update.py fetch --candidate-version 156.0.8078.80 --allow-downloads
```

It uses the shared operation lock, requires prepared recovery, checks the active
pin/predecessor/disk/SDK and fetches only the exact tag from official Chromium.
It does not check out source or run dependency sync. An existing matching tag
avoids another download; a different tag is never force-replaced. Network failure
or commit mismatch preserves recovery/source for inspection. Further guarded sync
and clean-baseline build remain separate steps and require `--allow-downloads`.
A product port still requires a newly built and observed clean baseline.

Do not overwrite legacy state or change the default candidate to evade a refusal.
Current preserved156.48 launch remains:
`python3 scripts/engine_port.py launch --test-profile gpc-176 --capture-test-stderr`
only if that test app is absent.

### 156.80 clean baseline —31 October

[Build and bounded runtime evidence](../reports/verified/2026-10-31-engine-156-80-baseline.json)
records the successful unmodified arm64 build and owned-profile launch. Actual
HTTPS/secure site info, version/profile, tab restore, private browsing and GPU/site
isolation diagnostics passed in the recorded scope. The macOS sandbox route is
unavailable and the revision field is zero-filled; neither is treated as positive
provenance. Git/source/build hashes establish the exact revision separately.

The new port's baseline association is captured under
`patches/engine-156.0.8078.80/baseline.json`. Preserve a complete clean output
checkpoint before applying patches. Broader runtime/security/release gates remain
open; this is permission to proceed with the native port, not a release claim.
Old output cleanup is authorized only after the new branded L Browser works,
while preserving profiles, credentials, source, patches and required evidence.

### 156.80 staging —31 October

[Actual acquisition/sync/patch assessment](../reports/verified/2026-10-31-engine-156-80-staging.json)
records successful guarded exact-tag acquisition and dependency sync in the existing
checkout. The preserved156.48 port branch and compiled-record/series/executable
hashes still match the preparation checkpoint. No recovery marker was overwritten.
An isolated index accepted all177 captured patches without changing working source;
this is applicability assessment, not a port build or runtime pass.

The single clean-baseline build is running with two jobs in
`out/UpstreamArm64-156.0.8078.80`. Check STATUS for its process/log before starting
anything. Exact-revision Mac/Arm instructions were read from fetched Git objects;
no Rosetta, new checkout or security bypass was introduced. Default156.48 product
commands intentionally refuse while another source branch is selected. Do not
bypass that provenance guard or switch source under the running build.

After actual successful build/provenance, launch the clean baseline with:

```sh
python3 scripts/engine_update.py launch --candidate-version 156.0.8078.80
```

Observe real HTTPS browsing/version/profile/security behavior before applying the
product patches. Only then create/capture the156.80 port and its baseline evidence
association. No new product build, active pin promotion or release is claimed yet.

### Latest review —31 October 2026

[Public advisory/tag/SDK assessment](../reports/verified/2026-10-31-engine-security-review.json)
confirms the29October desktop announcement for156.0.8078.79/.80, including21 fixes
and a critical MediaStream issue (CVE-2026-76024). Applicability/backport clearance
for retained155 and candidate156.48 is unresolved and blocks release. The official
156.80 tag resolves to fb096c0011f9d50f0a264a9376420cdea9c421e3; its SDK metadata
still specifies26.5/25F70. Installed27.2 requires fresh real build evidence for the
new revision, not an assumed certification. The metadata's deployment target13.0
is not minimum-runtime qualification. Current Macarm64 metadata shows156.80 serving;
157 remains a small early rollout and is not automatically selected.

Recommend156.80 as the next stable maintenance candidate for review. This does not
promote a lock or prove individual fixes. GPC177 and cross-site checks are now
checkpointed. The existing update script's singleton state deliberately refuses
another candidate; preserve156.48 state/provenance while extending that guarded
workflow before another sync. Do not overwrite its recovery marker to bypass it.
149GiB free and12GiB per observed candidate/preserved-clean output were measured;
new transfer/output size is not yet bounded. Recheck resources and explain budget
before any substantial download. No new source fetch/sync/build/deletion occurred.

### Previous review —30 October 2026

[Official metadata and tag evidence](../reports/verified/2026-10-30-upstream-security-refresh.json)
records a checker timeout (exit1), followed by a successful bounded HTTPS fallback
against the same official endpoints. The active Mac arm64 sample includes
156.0.8078.80 at fraction1 and157.0.8103.26 at fraction0.005, alongside other156
variants. Neither retained155.0.8059.85 nor candidate156.0.8078.48 appears in this
active sample. The immutable156.48 tag still matches its recorded base; that is
not a security-freshness pass. Advisory applicability remains unresolved and blocks
public release. No new version is automatically selected from rollout fractions.

The SDK27.2-triggered GPC rebuild remains in progress in the existing output. Do
not interrupt it, sync dependencies under it or start a second build. After bounded
GPC qualification, review current official advisories and stable serving metadata,
then choose and execute the next engine-update drill. No pin promotion, additional
source download, signing or publication occurred in this review.

### Previous review —27 October 2026

[Fresh official metadata/tag check](../reports/verified/2026-10-27-upstream-security-refresh.json)
returned review-required(exit2) for retained155.0.8059.85; its immutable tag matches.
Nonzero Macarm64 versions include156.0.8078.48/.47 and155.0.8059.86. Candidate156.48
still matches the official immutable tag d0c02bfad08ec92a6ffcf989e53cd995e6381a4c.
Its clean baseline and152-patch product have compiled/launched with bounded evidence;
SDK27 use is actual bounded build evidence, not upstream official SDK certification.
Selected Skia/CSS/Paint/WebRTC/accessibility engine prefixes remain unmodified by
our candidate patch set. That narrow diff check does not establish per-fix safety.
Retained155 critical applicability/backport proof and broader candidate regression,
Keychain/signing/update/license/network gates remain open. No lock promotion,
source/dependency download or public release occurred. The older drill below is
historical context; STATUS and dated evidence describe current port progress.

### Open engine review — 22 October 2026

Official Mac arm64 metadata now includes active **156.0.8078.48**. The
[October 20 stable announcement](https://chromereleases.googleblog.com/2026/10/stable-channel-update-for-desktop_02018666648.html)
lists critical security fixes. Their applicability to the current 155 build has
not been fully triaged; unknown applicability is a release blocker, not a pass.
The current development build remains 155.0.8059.85; do not call it current stable.

Candidate tag **156.0.8078.48** resolves to
`d0c02bfad08ec92a6ffcf989e53cd995e6381a4c`. Its Mac build inputs still declare
SDK 26.5/build 25F70 and SDK minimum 15. Native Apple Silicon development remains
supported. SDK 27 compatibility was demonstrated only for our existing 155 build;
it requires a new real build for 156. SDK minimum is not runtime qualification.
Subsequent23October drill: the exact candidate was fetched into the existing
repository, dependencies synced successfully, and its separate clean arm64 build
compiled with two jobs and passed bounded native launch checks on23October. No product port or
active lock update is claimed yet; see STATUS for the live process/log checkpoint.

Before integration, retain the current captured-patch checkpoint and build evidence,
inspect storage (179 GiB free at assessment) and process state, then execute the
clean-upstream/patch-port drill below on a separate integration branch. Reuse the
existing source/dependencies; do not overwrite the current feature branch or
assume patches apply. Retain the tested output until the new baseline and product
pass. Budget additional output/dependency space and hours of build time; the
current output alone occupies about 51 GiB. Recheck current official release
metadata before selecting the final candidate.

For each update: assess applicable public advisories, resolve the new stable tag,
read that revision's Mac/Arm/SDK requirements, propose a reviewed lock/tool update,
preserve old branches/evidence and create a new integration branch from the pin.
Sync DEPS/hooks; build/launch clean new upstream first, then apply ordered product
patches with git am. Resolve conflicts by understanding upstream changes, not
blanket replacement. Run focused regressions and appropriate full release gates.
A different SDK/config gets its own output; budget disk before retaining two.

Increment product/bundle versions; archive symbols/logs/license/source evidence.
Complete one real engine-update/patch-rebase drill before first public release.
`browser.py` intentionally builds exact clean upstream only. The separate
`product.py build` now checks the recorded downstream commits/patches/config and
builds the native development identity after baseline acceptance.

## Secure Mac updater design gate

Evaluate a maintained native framework such as current Sparkle after the baseline,
with an exact reviewed release/license/security pin. Its current publishing docs
support cryptographically signed archives and opt-in signed feeds/release notes
(`SURequireSignedFeed`). This is a candidate integration design, not installed code
or proof that every Sparkle version authenticates all metadata. Verify the exact
chosen version/API and threat model before implementing.
[Primary publishing documentation](https://sparkle-project.org/documentation/publishing/).

Requirements: own embedded public update key, authenticated feed/release notes and
artifact signatures, TLS, independently verified Developer ID/team/bundle identity,
arm64/macOS/version constraints, strict parsing and size bounds, rejection of
unsigned/modified/replayed/downgrade metadata/artifacts, interruption recovery and
key rotation/revocation. Assess freeze/expiry guarantees explicitly; signed content
alone does not prove freshness. Use established framework/protocol/cryptography,
never home-grown signing or a shell script trusting a remote JSON download URL.
An SHA-256 checksum alone is not an authenticated update source.

Keep update signing private keys in Keychain/a vetted secret store, separately
from website hosting and Developer ID private keys. Never pass secret material as
CLI arguments or commit it. Test signature failures, hostile redirects/feed data,
safe extraction, rollback prevention, copied app permissions, running instances,
profile migration and Keychain continuity. The release must fail closed if these
controls cannot be demonstrated. No public 'automatic updates' claim until tested.

## Emergency releases

Freeze feature changes for applicable critical/known-exploited issues; advance to
the safe stable engine and reapply the smallest necessary patch set. Disable a
faulty custom feature through a reviewed patch if it blocks the security update,
never disable the sandbox/site isolation/TLS validation. Build and run focused
navigation/private/Keychain/permissions/install-upgrade smoke plus required signing
and artifact gates. Document any reduced test scope honestly.

Prepare signed/notarized/stapled update artifacts and authenticated update metadata,
release notes and support notice. Publication/upload still needs Lokesh's explicit
authorization. Keep recovery build capacity/credentials available. Rollback means
removing a faulty product patch on a safe current engine with a higher bundle
version, not reissuing an older vulnerable engine. If safe maintenance cannot be
sustained, stop advertising affected downloads and inform users while preserving
required license/source access. Review the incident and add useful regressions.

## Non-destructive patch compatibility assessment

After fetching and verifying a reviewed candidate's exact commit in the existing
source repository, run from this management repository:

```sh
python3 scripts/check_patch_candidate.py --candidate <exact-reviewed-40-character-SHA>
```

The command validates patch hashes and applies the ordered series to a temporary
Git index, stopping at the first conflict. It does not fetch, switch branches,
change the real index/source/lock/dependencies, start a build or access profiles.
Git may retain newly written loose objects. Exit0 means clean virtual application,
2 means a port is needed,1 means assessment unavailable. Even exit0 requires the
new clean baseline, compilation and runtime qualification. First test coverage
includes unchanged real index/HEAD/files on success and conflict, dirty-source and
bad-hash refusal. Active-base assessment reproduced the known78-patch product tree.
Actual156 assessment returned2 at the first branding patch: the upstream strings
context changed. The source was not modified; porting awaits the clean baseline.

## Guarded native candidate baseline

`config/engine-update-candidate.json` is a reviewed candidate, **not the active
build lock**. `engine_update.py` uses the existing source/dependencies and retains
the product branch/output, active lock and ordinary workspace marker. It records
candidate ownership/recovery outside Git, refuses concurrent operations and source
edits, and uses a separate output with two compilation jobs. Pre-sync permits
unstaged dependency commit-pointer transitions only; every repository's source
and staged changes are still checked. The pinned `gclient recurse --scm=git` can
download changed GCS packages before executing its command. This workflow instead
reads `.gclient_entries` as bounded AST/literal data and checks existing Git roots
directly, without evaluating DEPS or downloading during the cleanliness check. Post-sync/pre-build checks remain strict.
The first transition-guard failure was corrected before dependency synchronization.

Inspect process/log state before any continuation. From the management repository:

```sh
python3 scripts/engine_update.py inspect
caffeinate -i python3 scripts/engine_update.py sync --allow-downloads
caffeinate -i python3 scripts/engine_update.py build --allow-downloads
```

Run dependent commands only after the previous process succeeds. Explicit flags
acknowledge that sync/hooks can transfer severalGiB or more; a new output can use
50–80GiB and a full two-job build can take hours. Planning policies require120GiB
free before sync and100GiB before build; these are local headroom policies, not
upstream minimums. Do not start an ordinary product build on the candidate branch.
The existing recorded155 app remains launchable. Do not automatically switch back
and resync older dependencies; preserve the candidate state for inspection.

After clean candidate compilation, from the management repository run:

```sh
python3 scripts/engine_update.py inspect
python3 scripts/engine_update.py launch
```

Launch acquires the existing operation lock without waiting; it refuses active
sync/builds, incomplete state, changed source/GN/DEPS/revision-record/app hashes,
wrong version/identity/architecture or a duplicate candidate process. Its new
owned profile is `~/project-l-work/profiles/engine-baseline-156.0.8078.48` for this
candidate; unowned, differently marked or symlinked paths are refused. The marker
records the exact candidate SHA. It never reuses regular/product/old-baseline data
and never changes the active lock or marks runtime checks passed. Logs and request
records remain outside Git. This is local provenance checking of the main
executable/recorded inputs, not verification of every component library/helper or
public artifact authentication. No download/build is initiated by launch.

In the actual window, verify HTTPS rendering/navigation, Cmd+T/close/reopen,
`chrome://version` engine/revision/profile path, new normal/private windows, resize,
fullscreen and site information. Inspect `chrome://gpu` and
`chrome://process-internals/#site-isolation` as platform diagnostics; neither a
process nor a screenshot proves a complete sandbox audit. Verify private fixture
separation without accessing regular profiles. Quit normally and check restart.
Record failures/skips honestly in dated evidence. Only then port reviewed product
patches on an integration branch, record exact trees/hashes, rebuild and run
regressions before advancing the active lock/marker. No release or signing occurs.

A single dependent build may be queued with
`python3 scripts/engine_update.py build --wait-for-sync --allow-downloads`.
It waits on the existing guarded operation's file lock, then repeats readiness and
completed-sync validation. It does not compile concurrently with sync; a failed
sync leaves a stage the build refuses. Check processes before queueing; do not
start multiple waiting builds. The lock-order regression proves a waiting build
cannot enter early. This is a local dependent operation, not a scheduled monitor.


### Read-only port surface map — 23 October

While the original clean156 baseline compiles, the optional assessment can identify
upstream changes among reviewed downstream patch paths without editing its checkout:

```sh
python3 scripts/check_patch_candidate.py --candidate d0c02bfad08ec92a6ffcf989e53cd995e6381a4c --surface
```

Exit2 still means a real port is required. Current series touches112 paths;25 also
changed upstream, including frame/layout, real vertical tabs, pinned actions,
themes, resource IDs, component loader and AI eligibility. The first actual virtual
apply still fails in `0001-native-macos-identity.patch` at
`chrome/app/chromium_strings.grd`. No real source patch was applied. The map does
not establish how many patches conflict, API compatibility or build/runtime success.
It refuses an empty path set rather than scanning every upstream path and refuses
rename/copy metadata requiring explicit review rather than emitting an incomplete
map. Plain applicability assessment remains available without `--surface`.

The candidate must finish compiling and pass its real clean baseline launch before
native porting. Keep active155 lock, original outputs and captured78-patch history;
never replace earlier patches in place or overwrite the working browser/profile.
[Sanitized surface assessment](../reports/verified/2026-10-23-port-surface.json)
records the exact current overlap and limits. This is maintenance tooling, not a
completed security upgrade.

### Clean156 baseline accepted —23October

The original build completed56,893 actions in7h12m33.71s reported elapsed time.
Actual isolated native HTTPS/site identity, version/profile, tabs, normal/private
storage boundaries, restart and fullscreen passed bounded checks. Exact provenance,
startup/library warnings and limits are in the
[baseline report](../reports/verified/2026-10-23-engine-156-baseline.json).
Active155 pin and all78 original patches remain unchanged; next is a separate
reviewed156 port and product build/runtime acceptance. This is not public release
or engine-security triage completion.

### Separate156 source port —23October

The78 original155 patches/branch remain intact. A separate
`patches/engine-156.0.8078.48/series.json` records the78 ported commits, individual
patch hashes/trees and original commit mappings. Read its README before replay;
this machine already has the integration branch, so do not apply twice.

```sh
python3 scripts/check_patch_candidate.py --candidate d0c02bfad08ec92a6ffcf989e53cd995e6381a4c --series patches/engine-156.0.8078.48/series.json
```

The existing assessment tool defaults to the active155 series. Its explicit series
option confines files to the repository patches directory and refuses symlinks;
all application remains in a temporary index. Actual78-patch replay matches the
captured final tree exactly.13 focused cases and all148 Python tests passed.
Nine reviewed conflict points preserve upstream156 message removals, new sidebar
layout/controller ownership and GN target separation. No upstream security change
was intentionally reverted to make an old product hunk fit. This source review is
not proof of comprehensive security compatibility.

GN generation passed and a two-job incremental product compile is running; source
and runtime acceptance are separate. The clean156 output was preserved as a whole
APFS clone before reusing its original build directory. Do not run active155
product tooling against the156 source: the active lock/series remain unchanged
until product build/runtime verification. Dated
[port evidence](../reports/verified/2026-10-23-engine-156-port.json) and STATUS
record the actual state, log and next action.

### Product-port continuation guards

`python3 scripts/engine_port.py inspect` validates the separate captured port's
exact linear history/trees, every patch hash/branding input, baseline evidence and
archive, current DEPS/gclient, active workspace and depot_tools pin. It does not
infer completion from an app directory or change the active lock.

After checking that no compiler/download is active:

```sh
python3 scripts/engine_port.py build
```

The driver refuses concurrent operations and insufficient headroom, runs full GN
header checks and two-job incremental compilation using the retained original156
output, then repeats input validation and verifies app identity/version/arm64 before
recording local provenance. It performs no sync/hooks/pin promotion. Failed commands
or changed inputs cannot write a new success record. Actual complete-build recording
and product runtime acceptance are still pending; bounded safety tests are separate
from observed browser behavior. Do not start this while the current full build runs.

The first port compile exposed missing explicit GN dependencies and the removed
SetFocusedGroup API. Patches0079/0080 resolve those using156 ownership and lifecycle
APIs. Full GN check and four affected native objects now pass; full app still builds.
All original155 patch bytes/history remain intact. Git treats format-patch context
whitespace as patch syntax; strict isolated replay still rejects source whitespace
errors. Current official metadata was refreshed23October with the same reviewed156
version serving; the active155 lock remains behind. Announcement retrieval returned
HTTP429, so advisory-detail triage is still open.

### Ported product compile and bounded smoke —23October

The80-patch candidate now compiles. Resumed full build:730actions/9m30.40s; guarded
continuation then validated the graph with zero compile actions in4.36s and wrote
provenance. `python3 scripts/engine_port.py launch` verifies the exact record/source/
app and opens an owned isolated product-candidate profile through Launch Services.
It refuses an existing L Browser process or unowned/symlink profile and never marks
runtime accepted.12 driver safety cases and160 Python tests pass.

Actual native frame/start, HTTPS, real tabs, bounded command providers and focus-mode
behavior work. Initial profile-picker content was empty; native New Window opened
the working browser. Spaces input/private/restart/media/Keychain and broader matrix
remain open. Patch0081 now gates unconfigured Lens eligibility, with actual omnibox and ordinary search checks. Active pin stays155.
See the dated port report and current STATUS; successful compilation is not a
completed security upgrade or public-release acceptance.

## Advisory refresh —23 October2026

The official [20October desktop announcement](https://chromereleases.googleblog.com/2026/10/stable-channel-update-for-desktop_02018666648.html)
was retrieved successfully after the earlier429. It lists353 security fixes and
six Critical entries: CVE-2026-113341 (Skia),113279 (Accessibility),113072 (CSS),
113280 (Paint),113271 (Accessibility) and113303 (WebRTC). All six IDs have the
CVE-2026- prefix. This is upstream's report, not independent exploit verification.

The selected Mac156.0.8078.48 tag matches that release. The retained155 pin is not
cleared for public release: review any backports/applicability explicitly. The
156 port has clean-baseline/source/compile evidence but pending normal-start
Keychain/runtime gates. Critical applicability remains open until the complete
source/configuration/replay review and native acceptance are recorded. No advisory
count substitutes for that review. No public distribution or update publication.

A read-only default-Keychain status query returned unlocked/readable/writable,
while the owned candidate sample waited in item lookup. These are distinct checks:
status is not item authorization. That status probe accessed neither item bytes nor ACLs. A subsequent scoped metadata-only comparison found the decrypt ACL trusts the preserved155 path and lacks the156 path; Lokesh later explicitly authorized adding the verified156 identity. Only the copied decrypt ACL application list was extended, retaining155 and all other ACLs; metadata readback found both identities. No password data was requested/returned or key replaced/exported. Owned normal navigation and encrypted-cookie restart now pass bounded checks; broader Keychain lifecycle and engine release gates stay open.
API status semantics checked23October against [Apple's documentation](https://developer.apple.com/documentation/security/seckeychainstatus-values).


##24 October security and development-identity continuation

The read-only official checker ran again and exited2: immutable155 tag matches,
but newer nonzero Mac arm64 releases include156.0.8078.48/.47 and155.0.8059.86.
No pin/source/toolchain download or promotion occurred. The20October desktop
announcement was rechecked successfully. The six Critical IDs listed above are
conservatively treated as potentially affecting retained155 until a specific
backport/non-applicability determination is documented.156.0.8078.48 matches the
vendor's fixed release; this is not independent exploit or per-fix verification.

A read-only candidate diff found no downstream edits in the selected Skia, Blink
CSS/paint, WebRTC or core accessibility source prefixes. This does not prove every
fix/dependency/build path or eliminate product interaction risk. The OSCrypt Mac
diff retains upstream password/key handling and changes only own service/account
identity and its header/build dependency. [Dated triage and exact scope](../reports/verified/2026-10-24-engine-security-triage.json).

The156 port and subsequent native features are captured and compile; saved-look
checks are bounded runtime evidence. Normal pages later waited again in Keychain
lookup after a native relink. The trusted-app path was still present, but linker
ad-hoc identity is specific to a code hash. Refresh of the same previously
authorized development app identity is pending in macOS SecurityAgent; no success
claimed, key value requested, key reset or fallback encryption. The UI tool denies
SecurityAgent access; local user authentication is a handoff if requested. No
stable signing identity/key is created without Lokesh's explicit decision.
[Apple identity requirements](https://developer.apple.com/library/archive/documentation/Security/Conceptual/CodeSigningGuide/RequirementLang/RequirementLang.html),
[code-signature tracking](https://developer.apple.com/library/archive/documentation/Security/Conceptual/CodeSigningGuide/AboutCS/AboutCS.html), checked24October.

Next gates: finish that existing operation, qualify normal navigation and encrypted
state across two normal quits/relaunches, then remaining profile/private/session/
permission/extension/accessibility/security checks. Do not replace old evidence
with a broad pass, promote the active pin from a unit test, or ship retained155.
The public signing/notarization/updater/license/network inventory gates remain.


24October follow-up: the existing authorized refresh returned success after Lokesh
completed local system authentication. Metadata retained exactly155+156 trusted
entries, with no password data requested. Current source/build/main hash verified;
normal local/HTTPS navigation and two normal quits/relaunches retained both
artificial cookies and local/IDB/cache/scoped worker stores. Fresh private fixture
remained empty. Read-only lengths of the two named fixture-cookie records were
0 plaintext/51 encrypted bytes, with no values read. The earlier startup failures
remain recorded. [Exact identity/runtime scope](../reports/verified/2026-10-24-keychain-identity-refresh.json).
Later relinks may change ad-hoc identity again; broader Keychain and release gates
remain open, no automatic ACL refresh or new signing identity is implemented.
