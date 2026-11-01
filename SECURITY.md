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

## Fingerprinting threat model and implementation boundary

Decision recorded **30 October 2026**, for the native macOS Chromium product.
This is an architecture requirement, not an implemented fingerprinting defense
or a completed privacy audit.

The protected interest is reducing unintended correlation of browsing across
sites and browsing contexts. Adversaries include a site collecting identifying
signals itself and third parties combining observations from embedded resources,
frames or scripts. Relevant signals include request headers, language, viewport,
fonts, graphics/audio output, hardware/API capabilities and persistent state.
Blocking known network destinations and limiting storage address parts of this
problem; neither establishes resistance to an allowed site's fingerprinting.

The boundary is the browser and its supported profile/private contexts. A local
administrator, malware, a compromised browser process or an authorized extension
with sufficient access is outside this web-adversary model. IP addresses,
authenticated accounts and information a user deliberately submits remain
correlation paths. Spaces are organization within a profile, not an anonymity or
storage boundary. Private windows and separate profiles must not be described as
unlinkable identities. GPC expresses a preference; it does not conceal identity.

Preserve maintained upstream behavior before adding a new mitigation. Do not
randomize individual APIs, spoof another browser's identity, disable isolation,
or add an inconsistent collection of overrides. A candidate must define its
site/profile/private scope, lifetime, interaction with permissions and workers,
compatibility exceptions and migration behavior. Evaluate a maintained approach
and its exact source/dependency licenses before incorporating third-party code.
No source from reference browsers is authorized merely by this decision.

Before exposing any dedicated protection control, require:

- Repeatable local fixtures covering top-level pages, cross-site frames, workers,
  fresh and persistent profiles, private windows and permission states. Fixtures
  must record synthetic observations locally, without visiting a remote
  fingerprinting service or collecting ordinary browsing history.
- A comparison against the same engine/configuration without the proposed change,
  including repeat visits, restarts, multiple windows and intentional setting
  changes. Check cross-context leakage and contradictory signals.
- Web compatibility checks for graphics, media, authentication and accessibility,
  plus measured CPU/memory impact and a safe exception/recovery path.
- Review of whether the change adds a more identifying combination of signals.
  Small local samples cannot prove population anonymity or quantify real-world
  uniqueness. Any such claim needs an appropriate methodology and separate review.

Current decision: dedicated fingerprinting defenses remain **planned**. Existing
upstream defenses, profile isolation, custom blocking rules and GPC qualification
must be documented separately with their actual evidence. No arbitrary API
spoofing, fingerprint resistance score, anonymity claim or Tor-equivalence claim
is introduced.

Primary references checked **30 October 2026**: [W3C fingerprinting guidance](https://www.w3.org/TR/fingerprinting-guidance/) and [Chromium security FAQ](https://chromium.googlesource.com/chromium/src/+/main/docs/security/faq.md).
These are general web-platform/upstream guidance, not verification of L Browser's
macOS behavior. The W3C document discusses mitigation limits and consistency;
the Chromium FAQ distinguishes its privacy and security threat models.
