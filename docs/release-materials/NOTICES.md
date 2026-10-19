# License and attribution preparation

No public code license has been selected for Lokesh's original work. Decide it
before publication; this does not alter upstream or third-party obligations.

| Component | Known starting point | Required release work |
|---|---|---|
| Chromium | BSD-style top-level LICENSE with notice/redistribution conditions | Preserve exact pin's license/copyright notices and review all bundled dependencies |
| Third-party Chromium components | Per-component licenses/README.chromium | Inventory what the actual artifact includes; generate and verify in-app/distribution notices |
| Product patches/scripts | Lokesh's original work, no public license assigned | Choose compatible public licensing and attribution explicitly |
| Content-blocking matcher/lists | Not selected, installed or downloaded | Verify current maintained versions, license choices, attribution and source/share-alike obligations separately |
| Fonts/icons/wallpapers | Native system font planned; no copied artwork | Keep original/licensed provenance; wallpapers are user-chosen local files |
| Codecs/DRM/Google services | Not authorized by Chromium's source license alone | Separate eligibility, terms, patent/redistribution and technical integration review |

Do not strip Chromium authors' copyright when changing display branding.
Keep `chrome://credits` or an equivalent accessible notices surface functional,
verify generated credits match the shipped binary, include additional product/list
notices, and host required corresponding source/patches/license texts as applicable.
Do not assume publishing patches alone satisfies every reciprocal license; assess
the exact combined distribution and provide all required source/build information.
Archive the inventory with each release hash. Use the selected source revision's
license tooling only after inspecting its documented CLI; no guessed generation
command is provided here. A license audit is a release blocker, not completed work.
