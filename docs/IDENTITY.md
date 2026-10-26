# Native development identity — milestone 3a

The clean upstream baseline passed before these changes. This is the identity
slice only; themes, toolbar, new-tab customization and release signing are later.
Use `config/product.json` as the identity source. `scripts/branding.py` generates
native inputs and refuses unsafe names/paths; changing identity inputs invalidates
the recorded patch hashes until new native commits are reviewed/exported.

| Item | Development identity |
|---|---|
| App/executable | Project L Browser.app / Project L Browser |
| Short native menu name | Project L |
| Root bundle ID | dev.lokesh.projectl.browser.dev |
| Helper/framework IDs | Derived by upstream GN from the root ID; inspect every built plist |
| Product version / bundle build | 0.1.0-dev.1 / 1; Finder short version 0.1.0 |
| Engine | Pinned Chromium 155.0.8059.85; framework/helper engine versions retained |
| Default data | ~/Library/Application Support/Project L Browser Dev |
| Default cache | ~/Library/Caches/Project L Browser Dev, through Chromium's native path mapping |
| Keychain service / account | Project L Browser Dev Safe Storage / Project L Browser Dev |

Future stable identity remains separately configured. No existing Chrome/Chromium
profile or Keychain item is imported, renamed, copied or migrated automatically.
Moving an existing encrypted profile into the new namespace would not establish
safe migration; explicit migration/upgrade tests are required first.

## Native changes

Four source commits are exported in `patches/series.json`:

1. Native identity: standard `branding_file_path` GN argument selects the generated
   BRANDING file. Existing GN rules derive app, framework and helper names/IDs.
   A GN plist action sets product version metadata and `CrProductDirName` before
   bundling. Launch does not use `--user-data-dir`, so tests exercise the real
   default-directory hook. Browser ownership markers protect pre-existing folders.
   The shared KeychainPassword implementation receives only new service/account
   defaults on macOS. Existing upstream key generation, crypto, access controls,
   errors and current encryption provider remain intact. No mock backend or bypass.
2. Artwork: original vector L monogram, app .icns and Apple asset catalog, product
   logos and small wordmarks. The editable vector source is `scripts/render_icon.swift`;
   local Apple tools generate the bitmap/catalog inputs. Required Chromium notices
   and The Chromium Authors attribution remain.
3. Native vector first-run assets and component product copy, caught by real window
   checks after the initial identity build.
4. Separate light/dark version-page wordmarks, also caught by screenshot inspection.

Product wording is adapted only in branded GRIT message bodies, keeping resource
names, placeholders, URLs and copyright attribution. Changed strings use upstream's
English fallback when translations no longer match. Localized product copy is not
qualified for release yet. Automatic updates are explicitly described as unconfigured.
This work does not enable Google Sync/APIs, DRM, proprietary codecs or public services.

## Reproduce from a fresh clone

Examples assume the control repository is at `~/L-Browser`; use its actual directory
if different. First follow [BUILD.md](BUILD.md): check storage/Xcode, fetch the exact
pins, compile unmodified upstream, launch it and record your own observed baseline
smoke results under ignored `reports/local/`. Historical project acceptance does
not prove that a new machine's build works. Quit the baseline before product work.

Set your Git author name/email through your normal local Git configuration before
applying patches. Then, from the control repository in Mac Terminal:

```sh
cd "$HOME/L-Browser"
python3 scripts/product.py apply-patches
caffeinate -i python3 scripts/product.py build --reuse-baseline --jobs 2
python3 scripts/product.py launch
```

`apply-patches` requires clean pinned upstream, matching tools/workspace and a local
baseline build whose executable hash matches its record. It creates a new native
branch and applies the four exported patches with `git am`. It does not regenerate
artwork, discard files or replay preparation on an already patched checkout.
The build preserves the complete baseline first. Do not use `prepare` for ordinary
reproduction: it is the original identity-generation path and refuses an existing series.

Original patch commit IDs remain provenance; replayed IDs can differ with committer
metadata. The guard checks every exact full source-tree hash and linear parent/order
from the pinned ancestor, plus patch/config hashes. New build records retain both
the actual IDs and original series IDs. A failed patch application stops for review;
preserve its state and inspect `git status`, without reset or blind retry.

## Build and preserve the baseline

The first separate-output attempt regenerated GN successfully but invalidated Siso
cache entries because the build directory changed. It was interrupted deliberately;
partial output and `product-identity-build.log` are retained, not counted as a pass.

The chosen incremental workflow preserves the complete verified baseline in
`out/ProjectLUpstreamBaseline` with APFS copy-on-write, then uses the original
`out/ProjectLArm64Dev` path for product dependency checking and compilation. Copies
are not hard links. Original baseline build records remain unchanged; a separate
preservation record identifies the relocated complete output tree and its hash.
`launch-baseline` selects that archive and validates its record. Relative Mach-O
runtime paths were inspected; moving the whole component output keeps its libraries
together. Each app must remain in its own complete output tree.

Initial commands already executed in this workspace (do not repeat prepare):

```sh
cd "$HOME/L-Browser"
python3 scripts/product.py prepare
caffeinate -i python3 scripts/product.py build --reuse-baseline --jobs 2
```

Preparation encountered a legal GRIT `name ="..."` attribute spelling; the first
parser refused it. The parser was corrected and now validates all transformations
before writing. Only the pending files from that attempt were completed, without
resetting source or discarding work. The focused regression covers this spelling.

For subsequent builds on the recorded downstream branch:

```sh
cd "$HOME/L-Browser"
python3 scripts/check_project.py
python3 -m unittest discover -s tests -v
caffeinate -i python3 scripts/product.py build --jobs 2
python3 scripts/product.py launch
```

The builder requires clean source/tools/dependencies, exact ordered downstream
source trees, patch hashes and matching identity inputs. Unreviewed GN argument changes
fail project checks. The baseline build command still requires clean pinned upstream;
it intentionally refuses the downstream branch. No fresh source download is needed.

## Acceptance evidence required

- Actual successful native arm64 product build and all app/helper/framework plist IDs.
- Original icon visible in the actual app; native app/menu/About names reflect Project L.
- Version UI shows the correct engine, executable and default Project L profile without
  a user-data-dir override; baseline archive remains separately launchable.
- Valid HTTPS, tabs, bookmark and disposable download smoke; security warnings and
  private state stay clear. Real sandbox/site-isolation diagnostic observations.
- Own native Keychain item metadata, without printing its secret. A disposable
  persistent cookie is encrypted on disk and read again after clean browser restart.
- Never silently access or migrate Chrome/Chromium Safe Storage. No mock Keychain,
  password-store fallback, signing secret, consent bypass or public readiness claim.

Keychain lock/deny, saved-credential lifecycle, signed upgrade/migration and hardened
runtime behavior remain broader release tests. If macOS asks Lokesh to unlock the
Keychain, he enters his password locally; do not request or capture that password.

The identity gate passed on 20 October: native build, actual names/icon/wordmarks,
10 bundle IDs/arm64 executables, native profile, real Keychain metadata and encrypted
cookie persistence after clean restart. See [the evidence](../reports/verified/2026-10-20-macos-identity.json)
and [STATUS.md](STATUS.md). Google service entry points are still upstream development
UI; remove/integrate them truthfully before any public release. The copied baseline's
post-relocation GUI check was blocked by UI-selector ambiguity; its original build
record/executable hashes are preserved and its isolated CLI launch process was seen.


## Development signature check —26 October

The candidate component app remains linker-signed ad-hoc: its plist is not bound
and it has no sealed resources. Strict resource verification failed; this is not
a release signature or a qualified trusted bundle. Its main executable hash is
unchanged from the earlier scoped refresh, and the existing read-only ACL helper
found the155 and156 trusted paths. Neither fact establishes complete bundle trust
or successful authorization persistence. Actual Keychain prompts recurred after
a relink and an unchanged restart. Local user approval unblocked requests; the
full cause remains unresolved. No password bytes, ACL writes or fallback crypto
were used in this investigation.

The exact156 upstream `chrome/installer/mac/signing/README.md` requires a
non-component build for its signing pipeline. The available Apple Development
identity was counted/classified only; it was not used, printed or exported. A
supported non-component signing candidate, identity/account choice, entitlements,
Keychain upgrade checks and later Developer ID/notarization remain separate gates.
Keep the current component output in its tree. Do not replace this limitation with
blind bundle signing, weaker Keychain trust or Gatekeeper/SIP/firewall changes.
See the26October development-signature evidence report for exact bounded results.
