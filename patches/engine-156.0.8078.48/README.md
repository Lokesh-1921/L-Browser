# Chromium156 port candidate

This separate series preserves the original155 patch files and branch. It is based
on `d0c02bfad08ec92a6ffcf989e53cd995e6381a4c` (156.0.8078.48). Each entry records its
source tree/hash and original155 commit. All78 patches replay to the exact captured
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
