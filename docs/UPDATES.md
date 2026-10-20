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
