# Mac application, DMG and public release gates

Scope: website-distributed native macOS arm64 only. No build/app/DMG/signature/notary
result exists. Local development remains possible without a paid distribution
account once prerequisites work. An unsigned/ad-hoc development build is not a
public release. No Gatekeeper/SIP/certificate/sandbox bypass is an install method.

## Identity and configurations

Before product patches: clean baseline build + actual launch/smoke evidence.
Then independently brand app/framework/helpers, icon/menus/About, bundle ID,
URL/file handlers, profile and Keychain namespaces. Proposed stable ID:
`dev.lokesh.projectl.browser`; dev suffix `.dev`. Stable profile proposal:
`~/Library/Application Support/Project L Browser`. Confirm permanent identity before
publication; changing it later affects updates, handlers, Keychain and user data.

`macos-baseline.gn` is an optimized component development configuration. It stays
inside its output tree and is not packaged. `macos-release-candidate.gn` is separate,
non-component, with public Chromium defaults; it is prepared but not built or signed.
No Google Chrome branding/credentials/restricted entitlements are used. A product
release build command will be reviewed after baseline/identity patches exist.

Human-facing product version starts provisionally at 0.1.0-dev.1; mac_short_version
is 0.1.0 for CFBundleShortVersionString and CFBundleVersion is a monotonically
increasing numeric build value. Preserve/expose bundled Chromium version separately.
Verify actual plist minimum OS and all executable/framework/helper slices. The
source's current minimum 13.0 is a starting point, not a tested compatibility claim.

## Signing and Apple account responsibilities

Public website distribution requires Lokesh's Apple Developer Program/account,
Developer ID Application certificate/private key and team identity, accepted
agreements and notarization credentials. Review current membership pricing before
enrolling; no membership purchase or credential creation now. Xcode installation
and the local baseline do not require public-distribution signing setup.
[Apple Developer ID](https://developer.apple.com/developer-id/).

Store private keys/certificates in Keychain with controlled export/backup; use a
separate secured recovery copy and verify recovery. Public identity/fingerprint may
be recorded; passwords/API private keys must not appear in source/logs/CLI arguments.
Notary authentication can use a supported API-key or Apple-ID/app-specific-password
workflow; let official tools prompt/store credentials in Keychain. Do not paste
credentials into this chat. Domain hosting and update-signing keys are separate.

Use the selected revision's `chrome/installer/mac/signing` tooling and actual
`sign_chrome.py --help`, auditing nested components and native Chromium entitlements.
The documented packaging build target is `chrome/installer/mac` alongside `chrome`;
inspect it in our actual source/output before running. Apply correct Developer ID,
hardened runtime, timestamping and necessary JIT/helper entitlements in proper order.
Do not replace this with blanket `codesign --deep`, strip entitlements or pretend
self-signing grants Apple's Developer ID/library-validation rights. `--development`
is not the public signing mode; Google/internal identities are not usable by us.
[Upstream signing guide at pin](https://chromium.googlesource.com/chromium/src/+/155.0.8059.85/chrome/installer/mac/signing/README.md).

## Documented notarization/stapling sequence — do not run yet

Once a branded non-component app is correctly Developer-ID-signed, verify it, archive
it preserving symlinks, submit to Apple, wait for Accepted and inspect the log on
failure. Staple/validate the app, create/sign the DMG, notarize/staple/validate that
final DMG, then test a real quarantined download under normal Gatekeeper on a clean
supported Mac. No public release with a pending/failed notary job.
[Apple notarization](https://developer.apple.com/documentation/security/notarizing-macos-software-before-distribution),
[workflow details](https://developer.apple.com/documentation/security/customizing-the-notarization-workflow).

The following are exact command forms for a **later approved candidate**, not
commands to run against the current nonexistent app. They prompt for artifact paths
and the Keychain profile name rather than embedding credentials:

```sh
read 'project_l_app?Absolute path to the signed candidate .app: '
read 'project_l_notary_profile?Notary Keychain profile name: '
codesign --verify --deep --strict --verbose=2 "$project_l_app"
xcrun notarytool store-credentials "$project_l_notary_profile"
ditto -c -k --sequesterRsrc --keepParent "$project_l_app" "$HOME/project-l-notary.zip"
xcrun notarytool submit "$HOME/project-l-notary.zip" --keychain-profile "$project_l_notary_profile" --wait
xcrun stapler staple "$project_l_app"
xcrun stapler validate "$project_l_app"
spctl --assess --type execute --verbose=2 "$project_l_app"
```

Review/approve Apple uploads and inspect the actual result before continuing each
step. Never script past a rejected job. `store-credentials` is configured by Lokesh
with the official prompts; no existing profile or credentials are assumed. A notary
submission does not publish a website. Public distribution is still separately gated.

## Disk image preparation

`python3 scripts/package_dmg.py --help` provides a guarded **local development image**
packager for a future branded non-component candidate with matching provenance. It
refuses today's unbranded/component baseline, uses ditto to preserve the bundle,
stages an Applications shortcut and writes an ignored DEVELOPMENT.dmg + checksum.
It never signs/notarizes/uploads. On this macOS 27 host, `hdiutil create` reports
it is deprecated; `diskutil image create from --help` was inspected and the script
uses its supported folder/volumeName/format syntax. No image has been generated.

Public packaging will require a separately reviewed signed-candidate path; never
rename DEVELOPMENT.dmg and call it a release. The final signed/stapled DMG hash is
calculated after all mutations, not copied from an earlier unsigned artifact.
Validate volume mount/install/drag-to-Applications, bundle signatures and actual
Gatekeeper behavior. Website/CDN must preserve exact bytes; no quarantine-removal
instructions, `spctl --master-disable`, SIP changes or misleading 'damaged app' workarounds.

## Public release blockers

- App/Chromium build, launch, native browsing, extensions, profiles and Keychain/TCC tests.
- Independent identity/profile/helper IDs and correct native default-handler behavior.
- Actual minimum macOS and arm64-only app/helper/library inventory verified.
- No unpatched applicable critical/known-exploited Chromium issue; tested update/rebase drill.
- Working authenticated signed update metadata/artifacts and upgrade/recovery tests.
- Developer ID/hardened runtime/notarization/stapling/Gatekeeper/clean-Mac evidence.
- Truthful privacy/network/service inventory, licensing/notices/source availability,
  real screenshots and measured claims only; original-work rights notice and all upstream obligations reviewed.
- Final release catalog with versions, CFBundleVersion, sizes/checksums/HTTPS paths,
  release notes/support details and explicit authorization to publish.

See TESTING.md, UPDATES.md and WEBSITE.md. No result is accepted merely because a
script, archive, signature command, checklist or screenshot was generated.
