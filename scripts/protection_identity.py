#!/usr/bin/env python3
# Copyright 2026 Lokesh. Original contributions: all rights reserved.
"""Validate public component metadata and render its native constants. No key creation."""
import base64
import binascii
import hashlib
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
FIELDS = {'schema_version', 'purpose', 'created_on', 'key_algorithm',
          'public_key_format', 'public_key_base64', 'public_key_sha256',
          'extension_id', 'release_or_update_signing'}


def validate(data):
    if not isinstance(data, dict) or set(data) != FIELDS:
        raise ValueError('Unexpected public identity fields')
    if type(data['schema_version']) is not int or data['schema_version'] != 1:
        raise ValueError('Unsupported identity schema')
    if (data['purpose'] != 'development-only browser-owned protection component identity' or
            data['key_algorithm'] != 'RSA-3072' or
            data['public_key_format'] != 'DER SubjectPublicKeyInfo' or
            data['release_or_update_signing'] is not False or
            not isinstance(data['created_on'], str) or
            not re.fullmatch(r'[0-9]{4}-[0-9]{2}-[0-9]{2}', data['created_on'])):
        raise ValueError('Invalid public identity policy')
    value = data['public_key_base64']
    if not isinstance(value, str) or not 256 <= len(value) <= 2048:
        raise ValueError('Invalid public key length')
    try:
        public = base64.b64decode(value, validate=True)
    except (ValueError, binascii.Error):
        raise ValueError('Invalid public key encoding') from None
    if base64.b64encode(public).decode() != value:
        raise ValueError('Noncanonical public key encoding')
    digest = hashlib.sha256(public).hexdigest()
    expected_id = ''.join(chr(ord('a') + int(c, 16)) for c in digest[:32])
    if data['public_key_sha256'] != digest or data['extension_id'] != expected_id:
        raise ValueError('Public key digest or Chromium identity mismatch')
    return public


def render_header(data):
    validate(data)
    key = data['public_key_base64']
    literals = '\n'.join('    "' + key[i:i+72] + '"' for i in range(0, len(key), 72))
    return f'''// Copyright 2026 Lokesh. Original contributions: all rights reserved.
// Public development component identity from config/protection-component.json.
// No private key is required to build or load this component.
#ifndef PROJECT_L_PROTECTION_COMPONENT_IDENTITY_H_
#define PROJECT_L_PROTECTION_COMPONENT_IDENTITY_H_

namespace project_l {{
inline constexpr char kProtectionComponentId[] =
    "{data['extension_id']}";
inline constexpr char kProtectionComponentPublicKey[] =
{literals};
}}  // namespace project_l

#endif  // PROJECT_L_PROTECTION_COMPONENT_IDENTITY_H_
'''


if __name__ == '__main__':
    data = json.loads((ROOT / 'config/protection-component.json').read_text())
    print(render_header(data), end='')
