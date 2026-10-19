# Milestones and acceptance

No deadline is promised before the first measured build and upstream-update drill.
Progress means evidence, not generated files. Keep one concern per commit.

| Milestone | Acceptance evidence | Current state |
|---|---|---|
| 1. Feasibility/foundation | Inspected workspace/tools/storage, current official source checks, architecture/resources, platform matrix, runnable guards and tests | Local foundation verified; Linux provisioning is next |
| 2. Upstream baseline | Inspected supported Linux builder; exact clean pin; successful APK build and provenance; install alongside Chrome; render HTTPS page and verify version on S25 Ultra | BLOCKED: no Linux machine; no connected phone |
| 3. Independent identity | Native patch commits; confirmed permanent package and dev suffix; own launcher/adaptive icon/name; manifest/provider audit; install/update/coexistence evidence | Not started; waits for milestone 2 |
| 4. Core browsing + first customization | Browsing checklist passes; theme choice visibly works, persists, resets and respects accessibility; release hides unfinished features | Not started |
| 5. Broader customization/privacy | Tested toolbar/NTP/prefs transfer; blocker design/list licenses/update path/exceptions; network inventory and privacy audit | Not started; phase smaller slices |
| 6. Hardening | Automated relevant upstream tests; manual compatibility/accessibility; measured performance; 4/16 KiB testing; successful security-update drill | Not started |
| 7. Android candidate + website | Signed APK/AAB verified on devices/generated splits; source/licenses; truthful store materials; private website QA; explicit publishing authorization | Not started; no public artifact exists |
| 8. Desktop | Android stable and update maintenance sustainable; native Apple Silicon baseline, UI adaptation, signing/notarization/updater design | Deferred |

First public scope: dependable essential browsing, original identity, a small set
of persisted accessible appearance options, clear data/permissions, and actual
security maintenance. Extensive customization remains the product direction;
release only tested slices. Cloud accounts, sync, Android extensions, workspaces
and translation are out of the first release unless we make a separate decision.

Before each milestone: record acceptance scope and unresolved dependencies.
After each change: run relevant checks; record pass/fail/blocked and actual artifact
hashes, then update STATUS. A single-phone smoke test does not replace compatibility
or security testing. No website, store submission or release becomes public without
Lokesh's explicit instruction.
