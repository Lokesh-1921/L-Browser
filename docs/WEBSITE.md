# Distribution website acceptance specification

Implementation scheduled for milestone 7, after real APKs and screenshots exist.
No website, domain, host, Site object, deployment or public link was created.
This avoids unsupported feature claims and fake download buttons while baseline
work is blocked. A private responsive site can be built earlier if useful, but it
must say 'in development' and derive claims only from tested release metadata.

Required routes/content: product overview with verified features and real UI
screenshots; downloads; versioned release notes; support; privacy; licenses/source
notices. A clear Android-first status; desktop marked as future until available.
Use central provisional branding, original design, accessible keyboard/focus,
system/reduced-motion preferences, phone/tablet/desktop layout and no analytics
unless separately chosen and disclosed. Minimize dependencies and hosting cost.

`releases/catalog.json` is currently empty. Until a real release passes gates,
the website must render a plain unavailable/in-development state with **no download
anchor**. Do not use '#', fake filenames, empty URLs or placeholder store links.
No invented testimonials, user counts, performance comparisons or security badges.

Each downloadable release needs product/Chromium version, versionCode, channel
(stable/experimental clearly distinct), date, supported OS/ABI, actual file size,
SHA-256, verified HTTPS artifact location, signing-certificate fingerprint,
release notes, known issues, matching notices and source availability. Website
and catalog validation must fail on missing/mismatched artifacts or metadata.
External download URLs are not an automatic hosting/deployment authorization.

Safe install guidance: prefer the verified Play listing when available. For the
website APK explain device/OS compatibility, exact site/source, checksum and
signature verification, Android's per-app install permission, update-channel
compatibility and revoking temporary installer permission afterward. Never tell
users to disable Play Protect, device verification or browser certificate warnings.
Explain that a debug/development build is not a stable public release.

Hosting decision requires current free-tier, artifact size/bandwidth and logging
review. APK downloads can consume much more bandwidth than the static page.
Show costs before recommending purchases, keep credentials private, validate
security headers/TLS/accessibility/links and real downloads in a private preview,
then wait for Lokesh's explicit instruction before making anything public.
