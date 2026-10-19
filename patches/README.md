# Native Chromium downstream patches

No product patches yet. Build and launch pinned clean macOS arm64 Chromium first.
The external Mac Chromium checkout becomes the integration repository after that
baseline passes. Create a downstream branch from its exact SHA; keep independent
commits for identity/profile/Keychain, native appearance, toolbar/NTP and each feature.
Export numbered git-format-patch files here and record their order in series.json.
Do not modify generated outputs or globally replace Chromium namespaces.

Rebase onto a reviewed fresh stable pin, apply patches with git am, inspect conflicts
and run native regression/security tests. Preserve prior branches and build evidence;
never roll users back to a vulnerable engine. See docs/UPDATES.md. The current
build script deliberately refuses source commits other than the clean baseline.
