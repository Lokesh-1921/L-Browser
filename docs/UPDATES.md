# Upstream updates and emergency releases

## Version tracking

`config/upstream.lock.json` is the build-input authority. Record the control-repo
commit, Chromium version/SHA, depot_tools SHA, patch series, GN args, DEPS and
dependency revisions, toolchain versions, artifact hashes, signing certificate
fingerprint, and test evidence for every candidate. Future About/version UI must
expose both product version and bundled Chromium version, without leaking secrets.

Product version proposal: `0.1.0-dev.1`, then `0.1.0-beta.1`, then `0.1.0` after
gates pass. Keep Chromium's engine version tracking intact. Android versionCode
must be monotonically increasing across website and Play channels for the same
package; reserve/record every used code, including failed submissions. The initial
value in product.json is only a proposal, not a tested manifest value.

## Routine update procedure

1. Check [official Chrome releases](https://chromereleases.googleblog.com/),
   [VersionHistory](https://developer.chrome.com/docs/web-platform/versionhistory),
   and [Chromium security](https://www.chromium.org/Home/chromium-security/).
   Run `python3 scripts/check_upstream.py --online` from this control repository.
   This is a manual tool, not a scheduled monitor. Review Android announcements
   and rollout notes; do not choose the largest version number automatically.
2. Determine which published fixes affect the current bundled revision. Record
   upstream announcement, CVEs/advisories where public, assessment and deadline.
   Unknown security applicability blocks a public release until resolved.
3. Resolve the new official tag to an immutable SHA; read that revision's build
   instructions and DEPS changes. Propose a reviewed lock update and compatible
   depot_tools pin in their own commit. Pins must advance deliberately, including
   build-tool security/compatibility updates; freezing forever is unsafe.
4. Preserve the old branch/patch series/evidence. Fetch only the required new tag
   into the Linux repo, create a new integration branch from that SHA, sync DEPS
   and run hooks. Never casually pull moving `main` into the product branch.
5. Build/launch clean new upstream first. Native build failures are diagnosed
   before reapplying product patches. Use a separate output if GN/toolchain
   settings changed; old outputs consume storage and must be archived intentionally.
6. Apply the ordered product patches with `git am` on the new branch. Resolve each
   conflict by reading the new upstream behavior, preserving security fixes. Run
   focused regression tests and inspect diff/stat/security-sensitive areas.
7. Rebuild, verify version/identity, run device smoke/security/data-migration cases,
   then full appropriate release gates. Exercise at least one actual engine update
   before first public release so this process is proven, not aspirational.
8. Increment Android versionCode, sign through the approved private-key workflow,
   verify both APK/AAB-generated APKs, archive symbols and provenance, prepare
   factual release notes. Publish/submit only under Lokesh's explicit authorization.

The current browser.py intentionally handles clean baseline only. A downstream
integration build command will be added after the baseline and patch process are
tested; do not loosen its exact-HEAD check to pretend a modified build is baseline.

## Emergency path

For a known-exploited/critical applicable issue: freeze feature merges, identify
the smallest current stable security update, advance the pin on a dedicated
security branch, rebase only necessary patches, and run clean build plus focused
navigation/private/permissions/TLS/install-upgrade smoke and required artifact
checks. Never ship a feature workaround that disables a mitigation. If a custom
feature blocks a security update, remove/disable that feature through a tested
patch instead of delaying the engine fix without a safety decision.

Document any reduced test scope and risk. Prioritize the fixed direct APK and
Play update through their respective controlled processes after authorization;
Play review is outside our timing control. Update release/support notices and
checksums from actual artifacts. Stop advertising affected downloads where safe
updates cannot be provided, preserving required source/license access.

Rollback means backing out a faulty product patch **on a safe current engine**,
then increasing versionCode. It does not mean reissuing an older vulnerable
Chromium build or bypassing Android's update/signing protections. Retain signing
continuity and data-migration compatibility. Conduct a short post-incident review
and add a focused regression test where valuable.
