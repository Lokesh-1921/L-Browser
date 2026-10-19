# Native Mac resources and storage

Current supported host: this M4 Mac running macOS, using a native arm64 Terminal,
full Xcode, compatible SDK and APFS checkout volume. Remote Linux/container sessions
cannot perform this supported Mac build. The scripts reject them; they would only
prepare files/commands for a local Mac. No x86 machine or rental is required.

Inspection on 2026-10-19: macOS 27.0.1, arm64, 10 logical CPUs, 16 GiB memory,
approximately 272 GiB free on the APFS Data volume. Git/Python/CLT/SDK 27.0 are present.
Full Xcode, GN, autoninja and gclient are not ready. GN and the matching compiler/
build tools arrive through pinned depot_tools/Chromium dependencies, not an unrelated
Homebrew Chromium formula.

## Space and time budget

Engineering estimates, not upstream minimums or measurements: 30–60 GB network
transfer initially, potentially more with retries/updates; 150–220 GiB workspace
for shallow source/dependencies, a lean component output and temporary files.
Xcode may need tens of GB separately. Our policy is 200 GiB free before bootstrap,
40 GiB free before further build/sync work. macOS needs headroom for swap. Disk can
run out mid-build; these gates reduce risk but do not guarantee completion.

The current free space is plausible for one carefully managed build after Xcode,
not unlimited outputs. Remeasure after installation. No automatic cleanup or file
deletion is performed. Keep Chromium outside Downloads/HumanBP; do not put toolchain,
profiles, outputs or credentials in Git. Output/symbol archives later need their
own capacity plan. An external fast APFS SSD is optional only if actual space needs
justify it; no purchase is recommended now.

Use two compilation jobs initially, even though the CPU has ten logical cores.
Close large apps and inspect Activity Monitor's memory pressure/swap during builds.
Do not disable macOS virtual memory. Reduce to one job if needed; increasing jobs
is an experiment after measuring. Full builds may take hours; there is no estimate
until we measure this exact host/configuration. Keep power connected and use
`caffeinate` while fetching/building. Compilation may still heat the laptop and
reduce interactive responsiveness.

No Docker/VM, Rosetta installation, paid compiler service or remote-execution
account is configured. Existing upstream security/static-analysis behavior stays
on. See [official Mac instructions](https://chromium.googlesource.com/chromium/src/+/155.0.8059.85/docs/mac_build_instructions.md)
and [native Arm Mac support](https://chromium.googlesource.com/chromium/src/+/155.0.8059.85/docs/mac_arm64.md).

Xcode/local tools are available without a public-distribution account. Later,
Developer Program membership/Developer ID and website hosting/domain costs require
an explicit decision and current quote. No account, purchase or public upload has
been made. [Next local setup action](START-HERE.md).
