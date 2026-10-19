# Project L Browser

Lokesh's Android-first Chromium browser product. Provisional name; independent
branding lives in `config/product.json`. **There is no compiled browser or release
yet.** This is an executable build-management foundation for a genuine Chromium
fork. No WebView wrapper, Custom Tabs application, Electron application, or browser
simulation has been substituted.

## Start here

New to the setup? Follow the [step-by-step M4 Mac guide](docs/START-HERE.md) first.

1. Read [current progress](docs/STATUS.md) and [the architecture decision](docs/ARCHITECTURE.md).
2. Review [Linux resources, costs, and setup](docs/INFRASTRUCTURE.md).
3. Follow [the baseline build guide](docs/BUILD.md) only on an inspected Linux builder.
4. Use [the feature matrix](docs/FEATURES.md), [roadmap](docs/ROADMAP.md), and
   [device checklist](docs/TESTING.md) to evaluate each milestone.

On the **Mac**, in Terminal:

```sh
cd /Users/human/Downloads/HumanBP
python3 scripts/preflight.py --mode inspect
python3 scripts/check_project.py
python3 -m unittest discover -s tests -v
python3 scripts/check_upstream.py --online
python3 scripts/device_probe.py
```

The final command needs one USB-debugging-authorized Android device. It installs
nothing. The online check makes small official metadata requests, never a source
checkout and never an automatic update.

## What is in this repository

| Directory | Purpose |
|---|---|
| `config/` | Exact upstream/tool pins, proposed branding, native design/settings inputs, baseline GN args |
| `scripts/` | Host preflight, guarded Linux checkout/build, device probe, metadata/config checks |
| `tests/` | Focused build-workflow safety checks; no simulated browser tests |
| `patches/` | Ordered, reviewable downstream patches after baseline verification |
| `docs/` | Architecture, setup, design, maintenance, release, and continuation guides |
| `reports/` | Dated evidence and limitations, without device identifiers or credentials |
| `releases/` | Release catalog, currently empty because no release exists |

The real browser source will live in `~/project-l-work/chromium/src` **on Linux**,
outside this repository. Preserve the native C++/Java/Android resource architecture,
Blink/V8/content components, GN/DEPS, and upstream tooling. Product JSON is a
specification until tested native code consumes it; changing JSON alone does not
change Chromium.

The Mac is the editor, SSH controller, APK receiver, and USB testing station.
Android compilation requires an x86-64 Linux machine. Docker on an M4 does not
turn it into that supported host. Desktop Apple Silicon work comes later.

## Maintenance and release

Read [the update procedure](docs/UPDATES.md), [security policy](SECURITY.md),
[release checklist](docs/RELEASE.md), and [sources checked on 2026-10-19](docs/SOURCES.md).
All browser behavior remains unverified until an actual APK is tested. No public
publishing, infrastructure purchase, signing-key creation, or Play submission has
been performed. The project code's public license and permanent package identity
must be decided before redistribution; upstream licenses always remain applicable.
