# Privacy worksheet — no published policy or audited binary

First release is a local native Mac browser with no product accounts/cloud sync,
no hidden telemetry, affiliate insertion or developer browsing-history collection
as requirements. These are not verified guarantees about upstream Chromium yet.

Inventory actual profile storage, history/site data/cache/bookmarks/preferences,
Keychain-backed credential behavior and separate private-profile limits. Explain
clear-now versus quit/crash/force-quit limits; private browsing does not hide traffic
from sites/network operators and saved downloads/bookmarks may remain.

Audit first start/idle, search and suggestions, DNS/secure DNS, phishing/download
checks, geolocation, metrics/crash hooks, component/extension/list/app updates,
PWA integrations, optional translation, macOS service/TCC flows and website/support
logging. Record destination, data type, trigger, user control/consent, retention,
provider terms and evidence. Do not claim zero telemetry/connections from a config
boolean or an idle capture that missed conditional flows.

Before publication provide verified developer/security/support contacts, effective
date, stable policy URL, permissions/revocation/deletion instructions, service
providers, update checks and external policies, target audience and relevant
jurisdictional review. No compliance certification is implied. Hosting/account
choices and actual binary/network behavior are unresolved. No Play Data safety
submission is part of this release target.


Development notebook: user-entered notes/tasks are stored at the internal start-
page origin in the current normal Chromium profile. Saves retain up to eight older
versions for recovery. Contents are not sent to a product server and do not enter
appearance exports. This is browser profile storage, not a Keychain-encrypted note
vault. Unsaved drafts are held in memory; ordinary close warnings do not establish
crash recovery. Clearing browser storage/profile data can remove notes and recovery
versions. Removing current text does not immediately erase prior retained versions.
The notebook is unavailable in private windows; release-wide privacy/network auditing
remains unfinished. No forensic erasure or remote backup is promised.


Candidate156 custom network rules: domain lists, exceptions and mode are unsynced
preferences in the regular profile. These can reveal a user's site interests;
they belong with private profile data, not source control or appearance exports.
They are not encrypted by a separate L Browser vault. The current implementation
loads no provider list, contacts no filter-update service and reports no invented
blocked-request statistics. Applying rules changes matching for new requests and
does not reload existing pages. Main-page navigation and generated/cached worker
responses remain outside this hook. Private windows deliberately receive no such
protection and cannot edit the normal profile's policy. Private browsing is not
anonymity. Corrupt/future data is retained with editing disabled rather than erased.
The broader Chromium network/privacy audit and maintained-list integration remain
release gates; these development observations are not a published policy.

Temporary site pauses are profile-wide for regular windows, memory-only and
limited to32hosts. They do not change the saved exception list. Explicit Pause
and Resume affect new requests immediately; Cancel does not undo those actions.
A valid saved-rule change, restart or component reload clears them. Rejected
invalid policies may retain prior session rules; the UI reports unavailable. No
pause state or domain lists belong in appearance exports, telemetry or source Git.

Candidate156 permission observations (27October): Chromium can apply restrictive
regular-profile permission rules in private windows. In an owned local fixture,
a private-only location denial did not change the normal Ask rule; after the
tested private window closed, a fresh private window prompted again. Resetting a
normal Block to Ask required another explicit request and native origin-labelled
prompt. No location was granted/read during these tests; the original normalBlock
was restored. This does not qualify every permission, OS/TCC state, previously
granted-access revocation or all private-window lifetimes.

Custom-rule count snapshots read only our component's existing per-tab aggregate.
They exclude allow actions, remain memory-only and do not export request URLs or
history through this UI. Explicit Refresh updates the displayed snapshot. A new
page/restart begins a new count; changing rules need not clear earlier blocks.
These numbers are custom-rule actions, not an ad/tracker taxonomy or protection
rating. Wider network/extension auditing remains required.
