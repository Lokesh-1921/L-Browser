# Pinned native macOS arm64 baseline

Status on 2026-10-19: Xcode 27.1 is installed/selected, native preflight passes,
and the pinned source/dependency sync has passed. The native baseline build is
running. **Successful compilation and launch are not verified.** See [STATUS.md](STATUS.md) before starting work;
do not run a second sync/build alongside the active workflow.
Commands are for Mac Terminal. A Linux/container session must stop at preflight.
No Android SDK, x86 host, Rosetta, cross-build or universal output is involved.

## Resource assessment before download

Plan 30–60 GB network transfer (more is possible) and 150–220 GiB working space for
one lean source/build, plus Xcode separately. Policy: 200 GiB free before bootstrap,
40 GiB headroom for further work. Estimates are not measured guarantees. Recheck
free disk after Xcode installation. Use an unmetered connection/power and two build
jobs initially on 16 GiB RAM; allow hours, potentially an overnight session.

## 1. Verify prerequisites and source pin

```sh
cd /Users/human/Downloads/HumanBP
python3 scripts/preflight.py --mode bootstrap
python3 scripts/check_project.py
python3 -m unittest discover -s tests -v
python3 scripts/check_upstream.py --online
```

Current pin: stable Mac 155.0.8059.85 at
`0e66b94549a8bd85f03fbdf189b752d6e7b63c32`. Locked depot_tools revision is separate.
Source SDK minimum is 15, official SDK is 26.5/build 25F70; our local baseline policy
uses at least 26.5. SDK 27 is newer and requires real build validation. Do not force
an old incompatible Xcode or claim the local SDK is upstream's exact tested SDK.
Keep the compiler/tool dependencies selected by DEPS/hooks. No arbitrary SDK flags.

## 2. Explicitly start the large download, only after checks pass

```sh
cd /Users/human/Downloads/HumanBP
caffeinate -i python3 scripts/browser.py bootstrap --allow-downloads
```

Default large workspace: `~/project-l-work`, outside this repository. Bootstrap
requires it to be empty, pins depot_tools and uses the native upstream Chromium
solution configuration via gclient. `gclient sync --nohooks --no-history --revision
src@<locked SHA>` fetches the pinned source directly, rather than fetching today's
main and then replacing it. This adapts the standard depot_tools fetch configuration;
it does not change Chromium source. The initial source fetch has reached the exact
locked revision on this host; the final dependency sync exited 0 after the local
recovery documented below.

If interrupted, preserve the workspace and log. For a partially completed source
sync with pinned tools and the workspace marker already present:

```sh
cd /Users/human/Downloads/HumanBP
caffeinate -i python3 scripts/browser.py resume-sync --allow-downloads
```

A depot_tools clone failure before checkout/configuration may need targeted recovery;
share the error. Do not delete GB of work, reset local changes or repeatedly
bootstrap a nonempty directory. Resume never uses force/reset flags.

### Checkout recovery observed on this Mac

Finder created `.DS_Store` files in depot_tools and six dependencies. They were
preserved and excluded only through each affected repository's `.git/info/exclude`.
Tracked source changes still fail the clean-tree checks. Never use a blanket
`git clean` or ignore actual source changes to get past a check.

This Mac also had Git LFS filters configured without the executable. Preflight now
detects that condition. Installed the free native Git LFS 3.8.0 package using the
existing Homebrew installation; no global Git settings were changed:

```sh
HOMEBREW_NO_AUTO_UPDATE=1 HOMEBREW_NO_INSTALL_CLEANUP=1 HOMEBREW_NO_ANALYTICS=1 brew install git-lfs
git-lfs version
```

LiteRT's downloaded commit was present but its checkout was incomplete. Preserved
all partial working files under `~/project-l-work/recovery/` before retrying the
exact commit required by DEPS. Its mirror LFS endpoint returned HTTP 405. Pointed
only this repository's LFS endpoint at the same project's official GitHub origin:

```sh
git -C "$HOME/project-l-work/chromium/src/third_party/litert/src" config --local lfs.url https://github.com/google-ai-edge/LiteRT.git/info/lfs
```

This local Git configuration does not change the DEPS Git remote, source revision,
or tracked files. The subsequent checkout succeeded and `git status --porcelain`
was empty. Recovery details are outside Git in `~/project-l-work/logs/`.
For an incomplete checkout, inspect/preserve files before retrying; the endpoint
command alone is not a complete recovery procedure. No LFS download-error bypass,
source reset, security suppression or product patch was used.

Pinned depot_tools has auto-update disabled. Its Python/CIPD runtimes still need
initialization: the first GN attempt stopped with `python3_bin_reldir.txt not
found`. The workflow now runs that revision's native `ensure_bootstrap`, probes
`python-bin/python3 --version`, and checks the tool Git pin/cleanliness again.
This initializes dependencies without updating the pinned tool repository.
The actual probe returned Python 3.11.8; the GN wrapper returned
`2562 (cfcd774b98f3)`. A direct initial bootstrap invocation lacked the tool PATH
and printed a background helper error; the verified retry used the workflow's
correct environment. The existing gsutil `.boto` deprecation warning was retained;
its credential contents were not inspected or changed.

The subsequent build generated its GN graph and compiled native arm64 objects
with Siso `--offline -local_jobs=2`. It then stopped at ANGLE's Metal shader
compilation: Xcode's separately downloaded Metal Toolchain was missing. The
enhanced preflight now executes `xcrun --sdk macosx metal --version`, rather than
assuming first-launch/SDK checks prove every compiler is ready. The native
`xcodebuild -downloadComponent MetalToolchain` reports 838.9 MB for this install.
Preserve the output directory and resume after the compiler probe passes; the
completed objects can be reused. See current status for the installation/build
result; this observation is not a successful full browser build.

## 3. Build clean upstream

```sh
cd /Users/human/Downloads/HumanBP
set -o pipefail
caffeinate -i python3 scripts/browser.py build-baseline --jobs 2 2>&1 | tee "$HOME/project-l-baseline-build.log"
```

The script checks exact source/tool revisions and Git worktree cleanliness,
runs hooks, records actual dependency revisions, generates GN files with unused-
argument checking, and invokes `autoninja -C out/ProjectLArm64Dev -j2 chrome`.
The prepared configuration uses native mac/arm64, `is_debug=false`,
`is_component_build=true`, symbol level 1 and no remote execution. This optimized
component **development build is not a distributable release**. It retains upstream
security architecture. Keep it in its output tree because component libraries can
be referenced outside the .app. No warnings/static-analysis/security bypasses.

Expected outputs inside `~/project-l-work/chromium/src/out/ProjectLArm64Dev/`:

- `Chromium.app`
- `project-l-build.json` after successful compilation/version/arm64 checks
- `project-l-dependency-revisions.json`

The build JSON records source/tool/DEPS, SDK/Xcode details, job count, plist identity,
main executable architecture/hash and false launch/browsing flags. It is provenance,
not a full cryptographic audit of every helper/library/tool or byte-identical-build
proof. Keep logs. Release verification checks every shipped executable separately.

## 4. Launch with a separate development profile

```sh
cd /Users/human/Downloads/HumanBP
python3 scripts/browser.py launch-baseline
```

Uses `~/project-l-work/profiles/macos-baseline`, with an ownership marker. It refuses
unowned existing profiles and symlink escapes. It never uses your regular Chrome,
Chromium or future product profile. It opens `https://example.com` with the local
upstream binary. Keychain/macOS prompts can appear; inspect them normally. We do
not mock the Keychain or suppress permission/security systems. Terminal launches
can affect TCC attribution; public signed-app permission testing is separate.

The separate user-data directory isolates browser files, not the app's identity or
Keychain service name. This unbranded baseline can still use Chromium's existing
Safe Storage item. Use disposable browsing/credentials; a product-specific Keychain
namespace and its migration tests come with native branding after this baseline.

A launch request is recorded, with window/browsing verification still false. Process
creation alone does not mean the browser works. In the real window:

1. Confirm the HTTPS page actually renders and navigation/tabs work.
2. Open `chrome://version`; verify 155.0.8059.85 and the isolated profile path.
3. Inspect `chrome://sandbox` and record actual platform sandbox diagnostics; do not
   equate a screenshot or UI label with a complete security audit.
4. Check normal/private isolation, bookmarks, a harmless download and persistence.
5. Close/reopen and confirm restoration behavior. Keep your ordinary browser separate.

Fill [the baseline evidence template](../reports/templates/baseline.md) under ignored
`reports/local/`. Baseline acceptance requires observed window/rendering/version
and smoke-test results, not just a script exit status. We cannot mark it passed yet.

## After baseline acceptance

Only then introduce identity and customization patches. The separate
`config/gn/macos-release-candidate.gn` uses a non-component build; it is prepared,
not compiled, signed or approved for public distribution. The current build command
intentionally builds clean upstream only. Add a reviewed downstream build command
once actual baseline evidence and patches exist. See [release workflow](RELEASE.md).
