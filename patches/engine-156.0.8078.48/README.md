# Chromium156 port candidate

This separate series preserves the original155 patch files and branch. It is based
on `d0c02bfad08ec92a6ffcf989e53cd995e6381a4c` (156.0.8078.48). Each entry records its
source tree/hash and original155 commit. The78 original ports plus seven integration/feature commits replay to the exact captured
native tree. This is **not** a verified156 product or a promoted active pin yet.

After the guarded156 clean baseline is built and actually checked, and with a clean
source tree on that exact upstream commit, create a separate integration branch.
Do not run these commands while any build/sync/Git operation or candidate app runs.
Preserve existing branches/outputs/profiles. From the product repository:

```sh
python3 scripts/check_patch_candidate.py --candidate d0c02bfad08ec92a6ffcf989e53cd995e6381a4c --series patches/engine-156.0.8078.48/series.json
```

Replay into the existing Chromium checkout uses the listed order, never a wildcard:

```sh
cd "$HOME/project-l-work/chromium/src"
git switch -c codex/l-browser-port-156.0.8078.48 d0c02bfad08ec92a6ffcf989e53cd995e6381a4c
python3 - <<'PORT'
import json, subprocess
from pathlib import Path
repository = Path('/Users/human/Downloads/HumanBP')  # Use your product repository.
folder = repository / 'patches/engine-156.0.8078.48'
series = json.loads((folder / 'series.json').read_text())
subprocess.run(['git', 'am', *[str(folder / entry['file']) for entry in series]], check=True)
PORT
```

The development host already has this branch and replay; **do not repeat it** there.
Read STATUS for actual running processes. Original155 output remains untouched;
clean156 was cloned with APFS copy-on-write to
`out/UpstreamArm64-156.0.8078.48-CleanCheckpoint` before reusing its original output
for the incremental product build. Component apps must remain inside their complete
output tree. Candidate source/replay evidence is in the dated reports; product
compile/runtime and active-pin promotion remain separate acceptance gates.

All original-contribution and Chromium/third-party rights/notices remain unchanged.
No private media, profiles, toolchains, signing secrets or compiled apps are included.

Patch0079 fixes dependencies exposed by156 module boundaries. The first compile
was gracefully stopped after the full GN check found missing direct edges/private
header exposure; no objects were discarded. GN's configured full check passes
36,119 targets. Actual compilation/runtime qualification remains in progress.
Format-patch context whitespace is intentional; strict replay checks added source
lines with `--whitespace=error-all` without modifying any patch bytes.

Patch0080 uses156 native group-focus lifecycle APIs. Four affected native object
targets compile; full app verification is pending. For continuation use
`python3 scripts/engine_port.py inspect`, then its `build` command **only when idle**.
It requires the preserved clean-baseline marker; see the existing checkpoint and
UPDATES. baseline.json associates the explicitly reviewed runtime evidence. No
profile or compiled binary is stored in this series.

Full candidate product compilation now passed. The guarded build command produced
a zero-action validation pass/provenance record; `engine_port.py launch` opens only
the owned candidate test root after source/app/hash validation. Bounded native
smoke checks have open first-run, services and interaction gates. Active155 remains
unchanged. Read current STATUS before performing any launch or build.

Patch0081 closes unconfigured Google Lens eligibility at the native entry
controller. Cmd+L on HTTPS no longer shows the entry, while ordinary selected-engine
search rendered actual results. This does not claim a complete Google service or
background-network audit. The candidate continuation refuses app/helper output
use before rebuilding; quit normally first. See dated service evidence and STATUS.

Patches0082–0085 add explicit native copy review and refine origin visibility,
readable foreground and keyboard focus. Six production-parser tests run in the
clean_link_tests native target. Private fixture clipboard/unchanged-navigation/
signed-style/Escape/Space activation evidence is dated separately; normal-start
Keychain and wider qualification gates stay open. No input URL history is retained.

Patches0086–0088 connect native command search to the existing saved-space adapter
and supply required typed Views metadata/public API. Configured full GN check and
five-action build pass; All/Spaces filtering, Return selection of a real group and
private exclusion have dated evidence. The scoped authorized Keychain identity
addition enabled owned normal-profile encrypted-cookie restart checks; this does
not promote156 or establish a public signature/signed upgrade.

Patches0089–0092 unify concrete native tonal/focus colors and preserve the profile
accent through focused spaces in Crimson. Original space colors and other theme
paths remain. The first visual failures and pre-build correction are recorded;
final light/dark/Fern/Cancel/private observations and exact replay are dated in
2026-10-24-native-crimson-controls.json. No broad accessibility qualification.

Patches0093–0094 add read-only exact-URL duplicate discovery to existing commands,
a bounded native helper/test target and clear filtered-empty status. Actual
normal variants/cross-window/private/keyboard checks and6 native tests are in
2026-10-24-duplicate-tabs.json. No tab closing, persisted index or auto-archive.
