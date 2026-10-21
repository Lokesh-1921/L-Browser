# macOS Apple Silicon milestones

The 2026-10-19 macOS-only instruction replaces the Android-first sequence. No
Android/Play, other desktop OS, Intel or universal build is an active dependency.

| Milestone | Required evidence | State |
|---|---|---|
| 1. Native host and executable foundation | Detect actual Darwin/arm64/APFS/tools/SDK, pin stable Mac, run preflight/tool tests, implement guarded checkout/build/isolated launch | Host/preflight gate passed; tooling suite now passes 53 tests |
| 2. Unmodified baseline | Exact clean source/tools, successful native `chrome` build, real window/HTTPS rendering/version/isolated profile/smoke results | Basic gate accepted 2026-10-20; dated evidence and broader unrun checks recorded |
| 3a. Independent development identity | App/helper/framework IDs, original icon/name, real native default profile and own Keychain storage; native build and observed persistence | Accepted 2026-10-20; 10 bundle executables checked arm64; encrypted-cookie/Keychain restart smoke passed; signed upgrade QA remains open |
| 3b. First customization | Native persisted themes, accent/toolbar/NTP slices, release-visible service entry point cleanup; tests for every exposed setting | Native start/Customize, v2 transfer, presets/density/toolbar/layout live in development; broader setting/accessibility acceptance remains open |
| 4. Advanced customization/privacy | Native vertical tabs/workspaces/command search after source audit; preferences transfer, blocking, per-site controls and service/licensing review | Partial native integration: real vertical tabs, named spaces, local provider search, scoped shortcut editing, focus mode and appearance transfer observed; blocking/privacy/service work remains open |
| 5. Hardening | Browser/extension/Keychain/TCC/default-handler/session/URL tests, accessibility/Retina/trackpad, measured performance and real security-update drill | Bounded runtime regression evidence recorded; full VoiceOver/performance/update qualification remains open |
| 6. Mac release candidate | Non-component branded arm64 app, DMG, Developer ID/entitlements/notarization/stapling, working verified signed updater, notices/privacy/evidence | Not started |
| 7. Website and distribution | Real screenshots, actual signed/notarized downloads/checksums/version/source/notes/support; private QA then explicit public authorization | No website/release exists |

Public release can be narrow but must be safe and maintainable. No promise of all
customizations at once. No accounts/sync, unverified proprietary services or Android
extensions. Existing native browser features are preserved and tested first.
Files generated, unit tests passing or a process starting do not complete milestone 2.
No deadline until the first actual build/performance/update measurements exist.
