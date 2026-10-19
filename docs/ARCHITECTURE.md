# ADR 001: Android Chromium with a small downstream patch set

Decision recorded **2026-10-19**. Status: selected for the local foundation; no
browser build verified. Owner: Lokesh.

## Route comparison

| Route | Feature access and Android support | Maintenance and licensing | Build and customization |
|---|---|---|---|
| Direct Chromium fork (selected) | Full browser architecture, native Android app, engine and browser UI access | We own timely security integration; Chromium BSD-style plus many third-party obligations | Large Linux build; strongest fit for native UI/preferences; small patches reduce update conflicts |
| Maintained Chromium-derived browser | Can reuse its Android integrations if it actually ships Android | Must audit exact release freshness, Chromium SHA/lag, licenses, trademark removal and source obligations; inherits extra patches and service choices | May accelerate a particular feature but increases integration surface and dependencies |
| Embedded Chromium engine | Embedder provides engine APIs; full tabs, profiles, downloads, permissions and browser UI need integration | Embedder and engine updates remain our responsibility; license varies by engine distribution | CEF is a desktop-oriented example, not an Android browser foundation; content_shell is a testing shell, not the complete browser |
| Android System WebView | Android rendering component; app manages its UI and state; access differs from the complete Chromium browser | Device/provider updates engine; app still owns security and integration; system component notices plus app dependencies | Easiest small app, but cannot meet the requested full Chromium-fork architecture |

These are engineering judgments, not benchmark results. [Chromium Android docs](https://chromium.googlesource.com/chromium/src/+/main/docs/android_build_instructions.md),
[CEF's own project](https://github.com/chromiumembedded/cef),
[Android WebView documentation](https://developer.android.com/develop/ui/views/layout/webapps/webview),
and [Chromium license](https://chromium.googlesource.com/chromium/src/+/main/LICENSE)
support the platform/licensing distinctions.

We are **not recommending another fork as the base**. No unverified claim about
Brave, Vivaldi, Cromite, or another fork's current lag or redistribution rights is
needed to justify the selection. If that decision changes, record a fresh audit
of its latest release, actual Chromium SHA, security lag, license files, notices,
build instructions, patch count, and redistribution conditions first.

## Chosen foundation

Use the public complete-browser `chrome_public_apk` baseline. Pin announced Android
stable 155.0.8059.84 to SHA `5869fe313571d75152b77813cf0a4ee26a4e6df0`.
The lock also pins depot_tools. Never build a release from moving `main`, an
unreviewed maximum version number, or a floating toolchain. DEPS pins dependencies;
hooks fetch upstream's matching tools. This is reproducible input selection, not
a claim of byte-identical APK reproducibility across hosts.

The announcement and version API differ because early rollouts overlap stable.
The 2026-10-19 API sample includes 156.0.8078.39 at 0.0025 fraction; choose the
October 15 announced stable for initial evidence. Recheck freshness before any
first download or public build. [Announcement](https://chromereleases.googleblog.com/2026/10/chrome-for-android-update_01464551208.html).

## Native boundaries

```text
Mac: product repository → SSH / file transfer → x86-64 Linux builder
                                              depot_tools (pinned)
                                              Chromium src (pinned) + DEPS
                                              GN → autoninja / Siso
Mac ← development APK + build provenance ←    chrome_public_apk
 ↓ USB ADB
Galaxy S25 Ultra: install, launch, browsing and regression evidence
```

Keep browser UI and lifecycle in existing Android Java/C++/resource code. Use
upstream preference and feature-flag conventions, native settings screens, and
existing unit/instrumentation tests. A product config adapter may later generate
resources/constants; never implement a parallel browser engine or a JavaScript
toolbar overlay above web content. The website is a separate distribution surface.

Upstream areas to inspect at the pinned SHA before editing: `chrome/android`,
`chrome/browser/ui/android`, `chrome/browser/preferences`, `chrome/app`,
`components`, `content`, and `build/config/android`. These are orientation points,
not promises that a particular resource identifier or GN package knob exists.

## Downstream strategy

Keep this management repo small. After baseline launch, use a downstream branch
in the real Chromium repository. One concern per commit. Export reviewed commits
with `git format-patch`; store the ordered patch series here. No wholesale history
vendoring or search-and-replace of Chromium's namespaces. A native package rename
must audit manifest authorities, services, intents, providers, native loading,
shortcuts, resources, generated code, WebAPK integrations, and tests.

Proposed package: `dev.lokesh.projectl.browser`; separate development variant
`dev.lokesh.projectl.browser.dev`. Neither is implemented yet. Confirm permanent
identity before public distribution because changing it creates a different app.
Baseline retains upstream's identity and must coexist with Chrome; after patching,
verify the new package in the built manifest and on the phone.

## Consequences

Native integration gives extensive control and brings a serious security-update
obligation. Public release waits for a repeatable baseline, small tested patches,
third-party/service audits, and funded build capacity for emergency updates. A
solo developer should ship a narrow, stable first release, expanding customization
only after the update pipeline works. No accounts or cloud sync in version one.
