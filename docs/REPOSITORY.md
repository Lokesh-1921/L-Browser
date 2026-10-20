# Repository maintenance

L Browser is authored and maintained by Lokesh. This private repository contains
build management source and native Chromium patches. Its destination is
<https://github.com/Lokesh-1921/L-Browser>. Keep repository visibility private.

## Reproducible source

`config/upstream.lock.json` pins Chromium and depot_tools. Chromium's DEPS and native
sync/hooks select dependencies. `patches/series.json` records each patch hash,
original native commit, exact full source-tree hash and central identity-input hash.
Apply in order through `product.py apply-patches` after your own clean baseline
build and observed launch. See [IDENTITY.md](IDENTITY.md).

`git am` preserves patch authorship but uses the applying contributor's committer
identity/time, so commit IDs can differ. The product guard requires the pinned
ancestor, exact number and order of linear commits and every reviewed source-tree
hash, alongside patch/config hashes and clean source/dependencies. It rejects
merges, extra commits and changed source trees. New build records capture actual
commit IDs and original patch provenance separately. This validates reviewed
source state; it does not promise byte-identical compiled output.

The artwork patch's binary payloads are upstream-native `.icns`, `.car` and PNG
resource inputs, not an application distribution. Their editable vector, Swift
renderer, PNG sources and catalog definition are included. Preserve mail-patch
bytes and headers; do not strip context/signature spaces or change historical
attribution. Chromium and depot_tools are fetched separately rather than vendored.

## Before committing or pushing

Review `git status --short`, `git diff`, then the final staged diff. Run:

```sh
python3 scripts/check_project.py
python3 -m unittest discover -s tests -v
git diff --cached --check -- . ':!patches/*.patch'
git diff --cached --stat
```

Inspect tracked and non-ignored untracked files for credentials, browser data,
oversized files and local captures. `.gitignore` does not remove tracked files.
To untrack a local-only file while preserving its copy, use
`git rm --cached -- <path>` after review. Do not delete checkouts, profiles or builds.

Push normally and preserve local/remote history. If a secret appears in history,
stop pushing, revoke/rotate it through its provider, then agree on remediation
with Lokesh. Do not print secret values or rewrite history automatically.
A source push does not publish an application or website.

## Historical records and attribution

Old commits retain their provisional names, branch labels, local-path reports and
tooling provenance. These are history, not product endorsements. Current tracked
files omit raw machine reports and optional local editor/assistant configuration;
local copies remain intact. `AGENTS.md` stays because its contributor/build safety
rules are needed to maintain the project.

Chromium/third-party notices and technical names remain. The official
`google-ai-edge/LiteRT` URL is needed for the documented dependency recovery.
Generated-file comments identify the branding adapter's reproducible inputs.
Original patch authorship is preserved. No promotional tool attribution is added.
Lokesh's original contributions are covered by [LICENSE.md](../LICENSE.md).
