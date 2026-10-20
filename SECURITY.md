# Security and maintenance policy

L Browser has a locally tested development build and no supported public releases.
No public vulnerability contact has been configured yet; establish and verify one
before distribution.
Never publish credentials, private browsing data, or unpatched exploit details in
public issues. For Chromium upstream vulnerabilities, use its official reporting
process: https://www.chromium.org/Home/chromium-security/reporting-security-bugs/.

Preserve the browser sandbox, platform isolation, certificate validation,
permission boundaries, safe URL/intent handling, upstream mitigations and static
analysis. No insecure flags to make tests or features work. Customization cannot
disguise origins, warnings, permissions or private mode. Review new native C++/Objective-C++ code
and dependencies carefully; delegate parsing to existing vetted components.

Lokesh owns upstream update triage and release readiness. The operational target
is daily official release/security review while a public version is supported,
same-day triage for actively exploited/critical issues, and urgent tested release
as soon as practical. These are internal targets, not a support SLA. A solo
developer needs backup build capacity and time; if maintenance cannot be sustained,
stop new distribution and clearly inform existing users through the release/support
channels. Never silently leave a vulnerable product advertised as current.

Unpatched critical/known-exploited Chromium issues affecting the bundled revision
block release. High-severity issues require explicit applicability review and a
documented repair decision; unknown status is not a pass. Do not obtain embargoed
information through unauthorized access. Keep security update changes separate
from feature work and use the smallest patch set possible.

See [the update and emergency procedure](docs/UPDATES.md) and
[release gates](docs/RELEASE.md). No audit, penetration test, malware-protection
integration, or security superiority is claimed by this repository.

Mac public releases additionally require real Developer ID/hardened runtime,
notarization/stapling/Gatekeeper evidence and an authenticated signed update path.
Preserve native Keychain/TCC boundaries; no credential/profile sharing with Chrome.
Local development does not require public signing, but is never advertised as a
public-ready release. No macOS system protection is disabled for development.
