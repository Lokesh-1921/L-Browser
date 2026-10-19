# Progress and continuation

Last updated: **2026-10-19**. Developer: Lokesh.

## Follow-up: building from the M4 Mac

On 2026-10-19, re-read README/status and rechecked official Chromium Android/Mac,
Docker VMM and UTM guidance. Native Mac Chromium desktop builds are supported on
Apple Silicon; Android Chromium still requires an x86-64 Linux build host.
Emulation was explained as an unverified experimental option, not configured or
represented as impossible. Android remains the primary target.

Added [a beginner's step-by-step guide](START-HERE.md), linked it from README, and
documented phone preparation, the supported Mac-controlled Linux workflow and the
borrowed-machine versus rental decision. No build scripts/product patches changed.

Executed `python3 scripts/device_probe.py` again: exit 1, `devices_seen: 0`,
`ready: false`. This is a blocked device check, not a runtime pass. Documentation
link and Git whitespace checks passed. Existing script-test results below are from
the earlier foundation verification; no Linux or browser tests were added/run.
No source/toolchain download, VM/software install, purchase or publication occurred.

## What works now

The local control project runs on this Mac: environment inspection, configuration
validation, focused workflow tests, online official-version/tag verification and
a USB device probe. Linux checkout/build orchestration is implemented with host,
disk, explicit-download, clean-source and exact-revision guards. Its actual Linux
fetch/build path remains untested. No browser source has been modified.

Milestone 1's **local feasibility/foundation work is verified** by environment
observations, official metadata checks and executed tooling tests. Milestone 2 is
blocked on infrastructure and device availability. No browser build, device launch,
customization feature, security audit, release artifact or website is complete.

## Changes this session

- Inspected the initially empty workspace and Mac tools/resources; preserved all
  unrelated work by creating only this project inside the empty directory.
- Selected direct announced stable Chromium with a small downstream patch strategy.
  Pinned Chromium 155.0.8059.84 and depot_tools; verified tag SHA online.
- Added centralized provisional identity, design tokens, future feature/preference
  definitions and baseline GN args. Config inputs are not implemented native UI.
- Implemented host preflight, guarded baseline workflow, dependency-cleanliness
  check, device probe, project validator, and read-only upstream checker.
- Added architecture/resources/cost/build guides, platform matrix, design spec,
  milestone acceptance, tests/checklists, update/emergency procedures, release
  gates and draft store/privacy/notices/network/website requirements.
- Kept patch series and release catalog empty. No signing secrets, source history,
  downloaded toolchain or generated browser output is committed.

## Verification

See [local tooling results](../reports/2026-10-19-tooling.json),
[environment](../reports/2026-10-19-environment.md) and
[official retrieval evidence](../reports/2026-10-19-source-audit.json).

| Check | Result |
|---|---|
| Environment/tool inspection | PASS; Mac arm64/16 GiB, roughly 264–271 GiB free |
| Project config validation | PASS; provisional independent packages, fixed baseline args, hidden unfinished features, no release entries |
| Focused workflow tests | PASS; 18 focused tests, see actual output in tooling report |
| Python source parsing | PASS for scripts and tests |
| Local Markdown link check | PASS after final documentation completion |
| Online stable metadata and tag | PASS; locked SHA matches, version in active release sample |
| Actual baseline CLI on Mac | Correctly refuses bootstrap/build before creating a checkout |
| USB phone probe | BLOCKED as expected: no connected device |
| Official document fetches | Reviewed current sources; some Gitiles 503/one Git transport failure recorded, successful official alternatives used |
| Linux source fetch/build | NOT RUN: no Linux machine |
| APK install/launch/browsing | NOT RUN: no APK and no connected phone |
| AAB/signing/Play/page-size/performance | NOT RUN |
| Website/Play publishing or infrastructure purchase | NOT PERFORMED |

## Known blockers and decisions

1. Lokesh confirmed no x86-64 Linux build machine. Obtain access to one; recommended
   Ubuntu x86-64, 32–64 GiB RAM, 1 TB SSD, at least 350 GiB free. Review actual
   provider quote and billing before purchase. No cloud account or billable service
   was created. [Resources/setup](INFRASTRUCTURE.md).
2. S25 Ultra not USB-connected/authorized. ADB is installed and its local daemon
   works. Device ABI/OS/page size are still unmeasured.
3. Proposed package/name are not frozen or applied; confirmation and native source
   work belong after baseline. Public licensing, key custody, support/domain,
   safety-provider eligibility and blocker-list choices remain release decisions.
4. All upstream browser capabilities in the matrix still need public-build/device
   verification. Do not attribute branded Chrome services to this product.

## Exact next actions

**Mac + phone now:** connect the S25 Ultra, enable USB debugging, approve this Mac,
then run:

```sh
cd /Users/human/Downloads/HumanBP
python3 scripts/device_probe.py
```

**Build blocker:** obtain access to the Linux machine described above. Follow
[INFRASTRUCTURE.md](INFRASTRUCTURE.md) to install basic tools, copy this small
repository and run the Linux preflight. Share its output (no passwords/private
keys), before starting the large download. Then follow [BUILD.md](BUILD.md) in order.

Next engineering session: inspect Linux preflight and current stable/security
status, resolve infrastructure/tool issues, perform the pinned clean fetch/build,
transfer the development APK, install/launch and record baseline evidence. Only
after that acceptance should we create native identity/customization patch commits.

If cloning/bootstrap fails, preserve the checkout and log. Resume the failed step
after diagnosis; do not delete work or disable protections. No browser milestone
can be accepted based only on these generated documents or script unit tests.
