# Pinned upstream baseline build

Status: scripts locally checked; **Linux download/build/install/launch not run**.
Control scripts target Python 3.10+ (Ubuntu 22.04 system Python is sufficient);
Chromium's own tools manage their required Python/runtime dependencies.
Do not skip the unmodified baseline. Do not run these build commands on macOS.
Read [resource and transfer costs](INFRASTRUCTURE.md) first. Commands below assume
the small repository was copied to `~/project-l-control` on the Linux builder.

## 1. Inspect and check the lock — Linux

```sh
cd "$HOME/project-l-control"
python3 scripts/preflight.py --mode bootstrap --path "$HOME/project-l-work"
python3 scripts/check_project.py
python3 -m unittest discover -s tests -v
python3 scripts/check_upstream.py --online
```

Stop on failed preflight or stale/unverified pins. The online tool lists release
metadata and checks the tag SHA; it does not decide whether a security update is
needed. Review the newest Android stable announcement before the initial fetch.
Pin changes must be reviewable commits, never an unattended upgrade.

## 2. Fetch source and tools — Linux, only after requirements are understood

```sh
cd "$HOME/project-l-control"
tmux new -s project-l
python3 scripts/browser.py bootstrap --work "$HOME/project-l-work" --allow-downloads
```

This explicit command permits a large source/toolchain download. It checks host
and disk first, requires an empty workspace, pins depot_tools, uses upstream's
Android fetch configuration, and then syncs the exact Chromium revision. Initial
`fetch` briefly retrieves current upstream before we select stable; this can cost
extra transfer. Dependencies are then synced at the stable DEPS. No custom code is
applied. depot_tools auto-update is disabled for this build, not ignored forever.

Detach tmux with **Ctrl+B, then D**; reconnect with `tmux attach -t project-l`.
If a command fails, retain its output and checkout. The bootstrap script deliberately
does not delete or overwrite a partial workspace. Do not repeatedly re-run it or
delete many GB of work: inspect the failure and resume the specific failed upstream
step with us. A transient Gitiles 503 is not a reason to choose a random revision.

## 3. Install dependencies — Linux

```sh
cd "$HOME/project-l-work/chromium/src"
build/install-build-deps.sh
```

Upstream may ask for sudo and download/install OS packages. Review its output.
No separate Android SDK/NDK/JDK is manually substituted; Chromium's DEPS/hooks
manage the matching toolchain. Android Studio is optional for later analysis.

## 4. Build — Linux

```sh
cd "$HOME/project-l-control"
python3 scripts/browser.py build-baseline --work "$HOME/project-l-work" --jobs 8
```

The script checks exact clean source and pinned tools, refuses modified Git
dependencies using gclient recurse before and after hooks, generates GN
files with unused-argument checking, and builds the documented `chrome_public_apk`
target. We use `use_remoteexec=false` because no remote compiler service exists.
This is a debug development build, not a Play candidate. GN's defaults retain
upstream safety/static-analysis behavior. We do not add flags that disable security.

Expected outputs:

```text
~/project-l-work/chromium/src/out/ProjectLBaseline/apks/ChromePublic.apk
~/project-l-work/chromium/src/out/ProjectLBaseline/project-l-build.json
~/project-l-work/chromium/src/out/ProjectLBaseline/project-l-dependency-revisions.json
```

The JSON records source/tool revisions, GN args, DEPS and APK hashes after a
successful build, with device launch still false. It captures actual dependency
revisions and checks Git worktree cleanliness. This does not cryptographically verify
every downloaded tool/CIPD file or prove byte-identical APK reproducibility. Before
release, archive full logs, toolchain versions, symbols and license evidence too.

For a recorded build log in the Linux tmux session, use this instead of the
plain build command (the first line preserves failures through the log pipe):

```sh
set -o pipefail
python3 scripts/browser.py build-baseline --work "$HOME/project-l-work" --jobs 8 2>&1 | tee "$HOME/project-l-baseline-build.log"
```

## 5. Transfer — Mac

In the same Mac Terminal where `project_l_ssh` was set (or enter it again):

```sh
cd /Users/human/Downloads/HumanBP
mkdir -p artifacts/baseline
scp "$project_l_ssh:project-l-work/chromium/src/out/ProjectLBaseline/apks/ChromePublic.apk" artifacts/baseline/
scp "$project_l_ssh:project-l-work/chromium/src/out/ProjectLBaseline/project-l-build.json" artifacts/baseline/
scp "$project_l_ssh:project-l-work/chromium/src/out/ProjectLBaseline/project-l-dependency-revisions.json" artifacts/baseline/
shasum -a 256 artifacts/baseline/ChromePublic.apk
```

Compare the printed hash with `apk_sha256` in the transferred JSON. Keep development
artifacts private; the ignored artifacts directory is not a download website.

## 6. Authorize the S25 Ultra — Mac and phone

On Samsung, enable developer options by tapping **Settings → About phone →
Software information → Build number** seven times. Enable **USB debugging** in
Developer options, connect by USB, unlock the phone, and approve this Mac's RSA
fingerprint. Samsung security settings may require user action to allow USB
debugging or APK installs; follow the actual prompt. Do not disable Play Protect,
APK verification, certificate checks, or browser security to work around failures.

```sh
cd /Users/human/Downloads/HumanBP
python3 scripts/device_probe.py
adb install -r artifacts/baseline/ChromePublic.apk
```

No device, unauthorized device, or several devices causes the probe to stop.
The expected ABI is `arm64-v8a`; the probe measures it rather than trusting the
phone model. A page size of `4096` means this phone test is not a 16 KiB test.
The baseline's launcher name is **Chromium**. Tap it, open `https://example.com`,
then `chrome://version`; record revision/version and successful rendering. Verify
Chrome remains installed and independently opens. Never uninstall Chrome to make
installation work. If an older independently installed Chromium conflicts, inspect
package/signing information first; uninstalling it could destroy its profile.

Record results in a copy of [the evidence template](../reports/templates/baseline.md)
under `reports/local/`; remove serials, URLs with tokens and private browsing data
before sharing. Building an APK alone does not complete milestone 2.

## Upstream commands and future AAB

The documented upstream targets are `chrome_public_apk` and `chrome_public_bundle`.
Our baseline uses the APK first. Use `gn ls out/ProjectLBaseline` to inspect targets
on the pinned source before extending scripts. `ChromePublic.aab` is not evidence
of Play acceptance: manifest/API, signing, package identity, module delivery,
size/alignment and device-generated APK testing remain release gates.
[Official baseline instructions](https://chromium.googlesource.com/chromium/src/+/155.0.8059.84/docs/android_build_instructions.md).
