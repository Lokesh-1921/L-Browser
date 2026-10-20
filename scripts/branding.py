#!/usr/bin/env python3
"""Small native branding adapter. Inputs here become reviewed Chromium commits."""
import hashlib
import json
import re
from pathlib import Path

from browser import REPO, sha256_file

IDENTITY_KEYS = ("display_name", "short_name", "mac_app_name", "mac_development_bundle_id",
                 "mac_development_profile_directory_name", "mac_development_keychain_service",
                 "mac_development_keychain_account", "product_version", "mac_short_version",
                 "mac_bundle_version")


def identity(product):
    data = {key: product[key] for key in IDENTITY_KEYS}
    for key, value in data.items():
        if not isinstance(value, str) or not re.fullmatch(r"[A-Za-z0-9 .-]+", value):
            raise ValueError(f"Unsafe native identity value: {key}")
    if data["mac_app_name"] != data["display_name"] + ".app":
        raise ValueError("App filename must match the native executable/product name")
    bundle = data["mac_development_bundle_id"]
    if not re.fullmatch(r"[a-z][a-z0-9-]*(\.[a-z][a-z0-9-]*){2,}", bundle) or bundle.startswith(("org.chromium.", "com.google.", "com.apple.")):
        raise ValueError("Independent development bundle ID required")
    for key in ("mac_development_profile_directory_name", "mac_development_keychain_account"):
        if data[key] in (".", "..", "Chrome", "Chromium", "Google Chrome"):
            raise ValueError("Independent data/storage namespace required")
    if not data["mac_development_keychain_service"].startswith(data["mac_development_keychain_account"] + " "):
        raise ValueError("Keychain service and account must identify the same product channel")
    return data


def identity_hash(product):
    return hashlib.sha256(json.dumps(identity(product), sort_keys=True).encode()).hexdigest()


def baseline_gate(pins, root=REPO):
    if not (pins.get("baseline_build_verified") and pins.get("baseline_launch_verified")):
        raise ValueError("Observed clean baseline build and launch are required first")
    evidence = json.loads((root / pins["baseline_verification_report"]).read_text())
    if not evidence.get("baseline_basic_gate_accepted") or any(
            evidence["build"].get(key) != pins[key] for key in ("chromium_commit", "depot_tools_commit", "chromium_version")):
        raise ValueError("Baseline runtime evidence does not match the pinned source/tools/version")
    return evidence


def rebrand_messages(text, product):
    """Change product copy only, retaining attribution, XML IDs and placeholders.

    Changed English messages receive new translation IDs and use GRIT's existing
    fallback_to_english. Localized product copy must be qualified before release.
    """
    full, short = product["display_name"], product["short_name"]
    def transform(match):
        opening, body, closing = match.groups()
        name_match = re.search(r'\bname\s*=\s*"([^"]+)"', opening)
        if not name_match:
            raise ValueError("Unrecognized GRIT message opening; inspect before rebranding")
        name = name_match.group(1)
        if name in ("IDS_ABOUT_VERSION_COMPANY_NAME", "IDS_ABOUT_VERSION_COPYRIGHT"):
            return match.group(0)
        body = re.sub(r"\bChromium\b(?! Authors)", full, body)
        if name in ("IDS_SHORT_PRODUCT_NAME", "IDS_APP_MENU_PRODUCT_NAME") and full in body:
            body = body.replace(full, short)
        if name == "IDS_SHORT_HELPER_NAME":
            body = body.replace(full, short)
        if name == "IDS_SHORT_PRODUCT_DESCRIPTION":
            body = f"\n          {full} is a Chromium-based web browser for macOS. Development build.\n        "
        if name == "IDS_SETTINGS_UPGRADE_UP_TO_DATE":
            body = "\n      Development build; automatic updates are not configured\n    "
        return opening + body + closing
    return re.sub(r"(<message\b[^>]*>)(.*?)(</message>)", transform, text, flags=re.S)


def native_files(product):
    data = identity(product)
    full, short = data["display_name"], data["short_name"]
    branding = ("COMPANY_FULLNAME=The Chromium Authors\nCOMPANY_SHORTNAME=The Chromium Authors\n"
        f"PRODUCT_FULLNAME={full}\nPRODUCT_SHORTNAME={short}\n"
        f"PRODUCT_INSTALLER_FULLNAME={full} Installer\nPRODUCT_INSTALLER_SHORTNAME={short} Installer\n"
        "COPYRIGHT=Copyright @LASTCHANGE_YEAR@ The Chromium Authors. All rights reserved.\n"
        f"MAC_BUNDLE_ID={data['mac_development_bundle_id']}\nMAC_CREATOR_CODE=LkPL\nMAC_TEAM_ID=\n")
    header = ("// Generated from Project L config/product.json; regenerate through the branding adapter.\n"
        "// Existing Chromium crypto algorithms/access controls remain unchanged.\n"
        "#ifndef PROJECT_L_IDENTITY_H_\n#define PROJECT_L_IDENTITY_H_\n\nnamespace project_l {\n"
        f"inline constexpr char kKeychainService[] = {json.dumps(data['mac_development_keychain_service'])};\n"
        f"inline constexpr char kKeychainAccount[] = {json.dumps(data['mac_development_keychain_account'])};\n"
        "}  // namespace project_l\n\n#endif  // PROJECT_L_IDENTITY_H_\n")
    return {"project_l/BRANDING": branding, "project_l/identity.h": header,
        "project_l/identity.json": json.dumps(data, indent=2) + "\n",
        "project_l/BUILD.gn": 'source_set("identity") {\n  sources = [ "identity.h" ]\n}\n',
        "project_l/set_app_identity.py": '''#!/usr/bin/env python3
"""Native GN action over upstream's generated plist, before app bundling."""
import json
import plistlib
import sys
from pathlib import Path

source, identity, output = map(Path, sys.argv[1:])
info = plistlib.loads(source.read_bytes())
product = json.loads(identity.read_text())
info["ProjectLChromiumVersion"] = info["CFBundleShortVersionString"]
info["CFBundleShortVersionString"] = product["mac_short_version"]
info["CFBundleVersion"] = product["mac_bundle_version"]
info["ProjectLProductVersion"] = product["product_version"]
info["CrProductDirName"] = product["mac_development_profile_directory_name"]
output.write_bytes(plistlib.dumps(info))
'''}


def require_replace(text, before, after):
    if text.count(before) != 1:
        raise ValueError("Upstream adapter context changed; inspect the pin instead of guessing")
    return text.replace(before, after, 1)


def apply_identity(src, product):
    updates = native_files(product)
    for relative in updates:
        path = src / relative
        if path.exists():
            raise ValueError(f"Preserve existing native adapter file: {path}")
    path = src / "chrome/BUILD.gn"
    text = path.read_text()
    action = '''  action("project_l_app_identity") {
    script = "//project_l/set_app_identity.py"
    sources = get_target_outputs(":chrome_app_plist")
    inputs = [ "//project_l/identity.json" ]
    outputs = [ "$target_gen_dir/project_l_app_identity.plist" ]
    deps = [ ":chrome_app_plist" ]
    args = rebase_path(sources + inputs + outputs, root_build_dir)
  }

'''
    text = require_replace(text, '  mac_app_bundle("chrome_app") {', action + '  mac_app_bundle("chrome_app") {')
    text = require_replace(text, '    info_plist_target = ":chrome_app_plist"', '    info_plist_target = ":project_l_app_identity"')
    updates[str(path.relative_to(src))] = text
    path = src / "components/os_crypt/common/keychain_password_mac.mm"
    text = require_replace(path.read_text(), '#include "build/branding_buildflags.h"',
        '#include "build/branding_buildflags.h"\n#include "build/build_config.h"\n#if BUILDFLAG(IS_MAC)\n#include "project_l/identity.h"\n#endif')
    text = require_replace(text, '#else\nconst char kDefaultServiceName[] = "Chromium Safe Storage";',
        '#elif BUILDFLAG(IS_MAC)\nconst char* const kDefaultServiceName = project_l::kKeychainService;\nconst char* const kDefaultAccountName = project_l::kKeychainAccount;\n#else\nconst char kDefaultServiceName[] = "Chromium Safe Storage";')
    updates[str(path.relative_to(src))] = text
    path = src / "components/os_crypt/common/BUILD.gn"
    text = require_replace(path.read_text(), '      "//crypto",\n    ]',
        '      "//crypto",\n    ]\n    if (is_mac) {\n      deps += [ "//project_l:identity" ]\n    }')
    updates[str(path.relative_to(src))] = text
    for relative in ("chrome/app/chromium_strings.grd", "chrome/app/settings_chromium_strings.grdp",
                     "components/components_chromium_strings.grd"):
        path = src / relative
        updates[relative] = rebrand_messages(path.read_text(), product)
    # Validate all upstream contexts/transforms before changing any file.
    for relative, content in updates.items():
        path = src / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content)
