# Native Chromium downstream patches

The clean macOS arm64 baseline passed on 20 October 2026. The external checkout
now has a recorded downstream branch from that exact pin.
The ordered series contains separate native identity/Keychain and original artwork
commits. Build/runtime acceptance is recorded separately in docs/STATUS.md.
Keep independent commits for identity/profile/Keychain, native appearance, toolbar/NTP and each feature.
Export numbered git-format-patch files here and record their order in series.json.
Do not modify generated outputs or globally replace Chromium namespaces.

Rebase onto a reviewed fresh stable pin, apply patches with git am, inspect conflicts
and run native regression/security tests. Preserve prior branches and build evidence;
never roll users back to a vulnerable engine. See docs/UPDATES.md. The current
baseline builder deliberately refuses source commits other than clean upstream.
The separate product builder checks exact ordered source trees and patch/config hashes.
For a new checkout, follow `product.py apply-patches` in
[the native identity guide](../docs/IDENTITY.md#reproduce-from-a-fresh-clone).

Mail patches retain Git's literal context/signature spaces and binary payloads;
do not strip them to satisfy an outer text whitespace check. Check control text
with `git diff --check -- . ':!patches/*.patch'`, and check the actual native source
commits with `git log --check <upstream-pin>..HEAD` in the Chromium checkout.
