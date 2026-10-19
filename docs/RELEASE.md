# Android and desktop release gates

Official rules checked **2026-10-19**; recheck at candidate time and in Lokesh's
actual Play Console. There is no APK/AAB/signing key or store account inspection
yet. Everything below is preparation, not submission or legal certification.

## Current Android requirements

| Area | Verified rule / project gate | Remaining evidence |
|---|---|---|
| Target API | New phone/tablet submissions and updates require Android 16/API 36+ from August 31, 2026 | Inspect final manifest target, target platform stability and current Console checks; minSdk is separate |
| 64-bit / native code | Our first target is arm64; preserve applicable Play 64-bit support | Inspect every native dependency and delivered ABI |
| Memory page size | Current Android guidance requires 16 KiB support for API 35+ Play apps; page states updates without it are blocked from February 1, 2027 | Inspect ELF LOAD/RELRO and ZIP alignment; test real 4/16 KiB runtimes before our first release regardless of deadline |
| Play format | New apps use AAB; APK is the direct website install artifact | Verify `chrome_public_bundle` at the chosen pin, delivery modules, APK sizes and Play-generated splits |
| Signing | App signing protects installed APK updates; upload key authenticates uploads to Play | Approve key ownership strategy, protect backups, verify certificate continuity |
| Testing track | Personal accounts created after November 13, 2023 require 12 testers continuously opted in for at least 14 days before applying for production access | Lokesh's account type/date, tester activity/feedback and production-access answers; acceptance not automatic |
| Account | Play registration has a US$25 one-time fee plus verification requirements | Lokesh completes payments, identity/contact and applicable physical Android-device verification |
| Permissions/policies | Request only necessary permissions, comply with sensitive-permission and user-data rules | Audit merged manifest, runtime prompts, package visibility declarations, user-facing disclosure and actual network behavior |
| Public website APK | Android developer verification rollout also affects off-Play distribution | Recheck current rollout/regions, Console registration and package/certificate ownership requirements before public distribution |

Sources: [Target API](https://support.google.com/googleplay/android-developer/answer/11926878),
[64-bit](https://developer.android.com/google/play/requirements/64-bit),
[16 KiB](https://developer.android.com/guide/practices/page-sizes),
[AAB](https://developer.android.com/guide/app-bundle),
[signing](https://developer.android.com/studio/publish/app-signing),
[testing](https://support.google.com/googleplay/android-developer/answer/14151465),
[registration](https://support.google.com/googleplay/android-developer/answer/6112435),
[permissions](https://support.google.com/googleplay/android-developer/answer/9888170),
[developer verification](https://developer.android.com/developer-verification).

The current page-size page has a later update-blocking date than older policy
summaries commonly repeat. We recorded the actual retrieved wording; do not use
that date as an excuse to ship incompatible native code. Chromium uses GN, so
generic Gradle/AGP advice is not a reason to replace its packaging pipeline.

The pinned source's build docs describe a minimum API 29 development target; final
manifest inspection decides the supported OS range. A source constant alone is
not proof of Play eligibility. Target SDK, minimum SDK, ABI, page size and supported
Android versions are different properties. Verify them in both website APK and
Play-generated APKs, including any preview-platform restrictions.

## Signing decision before generating a key

A development/debug certificate is suitable for local testing and must never be
the production identity. A production app-signing key authorizes updates users
install; an upload key is a separate credential used for Play uploads. An APK signed
with the upload key normally cannot update a Play APK signed with the app key.

For seamless updates between website and Play, proposed strategy: Lokesh owns and
securely backs up a production app-signing key, provides that key when enrolling
in Play App Signing, and retains it for website APK signing. Use a separate upload
key for AAB uploads. Before choosing, review operational risk and current Play
enrollment/rotation rules. A Google-generated app key cannot simply be exported
later for arbitrary local signing. Alternatively, different package identities
would be different apps with separate data and update paths.

Do not generate keys until this decision and permanent package identity are
confirmed. Keep passwords in a password manager, not command arguments, logs or
environment dumps. Back up encrypted key material and recovery instructions in at
least two separately secured locations; test recovery without exposing secrets.
Keep only public certificate fingerprints in release metadata. Use OS keychain or
a properly configured secret store for later automation. Ignore rules are a backup
guard, not secret management. Upload-key reset and app-signing-key recovery/upgrade
are different procedures; a lost private app key can destroy direct-update continuity.

## Candidate sequence

1. Build development APK, then complete identity/core/customization and hardening
   milestones. Do not produce a signed release from the current debug GN config.
2. Create a separately reviewed release build configuration using supported args
   from that pin, retain security defenses, archive symbols/toolchain metadata.
3. Build native APK and AAB targets. Inspect manifests, permissions/authorities,
   exported components, versionCode/versionName, debug status, engines and notices.
   Verify ABI/ELF/ZIP alignment; use `zipalign -c -P 16 -v 4` against the actual APK
   with SDK build-tools, and the official ELF checks linked in the Android guide.
4. Sign with the approved workflow and verify using Android `apksigner verify`
   and the approved public certificate fingerprint. Do not invent tool paths:
   discover the actual pinned SDK tools and read their help at that milestone.
   Native bundle signing is a separate step; APK signing commands are not AAB signing.
5. Use the verified official bundletool/Play path to validate the AAB and install
   device-generated APKs. Test install/upgrade and cross-channel continuity with
   the actual production certificate/versionCode strategy. Test on minimum OS,
   current OS, 4/16 KiB and tablet configurations, beyond the S25 Ultra.
6. Run applicable TESTING cases, audit release services/data safety, gather real
   screenshots, source/license artifacts and checksums, finalize store text.
7. Lokesh completes account/content rating/target audience, developer verification,
   testing/production access, and any permission declarations. Prepare a staged
   rollout/emergency release plan. Explicit publication/submission authorization
   remains required; preparing materials does not grant it.

## Data safety, permissions, services and licenses

Never answer 'no data collected' just because product telemetry is off. Inspect
upstream features, search suggestions, DNS, Safe Browsing, crash/metrics hooks,
component updates, translation/geolocation and all third-party code. Distinguish
on-device data, developer-controlled transmission, user-directed site traffic,
ephemeral processing and provider retention using Play's exact definitions. A
browser's unrestricted user browsing is not accurately summarized by a blanket
collection declaration. Complete the form from real behavior and current rules.
[Data safety instructions](https://support.google.com/googleplay/android-developer/answer/10787469).

Prefer system file/media pickers and scoped access. Do not add SMS/call logs,
background location, all-files access or broad package visibility as shortcuts.
Some browser integrations can trigger policy declarations; review actual need
and permitted use before keeping a manifest permission. Permission presence and
actual data transmission are distinct facts.

Preserve Chromium and all bundled third-party notices in-app and in distribution.
Chromium's top-level BSD-style license does not replace licenses of dependencies,
blocking lists, codecs or added artwork. Maintain a component/license register,
generate notices using the selected revision's actual supported licensing tooling,
review reciprocal/source-disclosure obligations, and provide corresponding source
where required. Choose our own patch/repository license before public distribution;
no license has been assigned on Lokesh's behalf yet. No Google affiliation or
protected Chrome branding. See [license preparation](release-materials/NOTICES.md).

## Desktop later

After Android is stable, establish a **separate** native macOS arm64 baseline using
Chromium's current Mac build instructions; Android's Linux restriction is not a
blanket restriction on desktop Mac builds. Check disk/RAM/Xcode requirements on the
M4 before downloading. Plan native desktop UI/preferences/profile migration,
Developer ID signing, hardened runtime/entitlements, notarization and stapling,
distribution disk image, signature verification and a maintained secure updater.

Investigate an established signed-update framework/protocol appropriate to the
native Chromium app; never roll custom cryptography or trust only an unsigned
version JSON. Review key custody, TLS, rollback prevention, update signing and
recovery. Recheck Apple's current program fees/terms before any purchase. No iOS
work is in scope. No desktop binaries, updater, signing or notarization are present.
