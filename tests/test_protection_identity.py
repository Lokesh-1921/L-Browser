# Copyright 2026 Lokesh. Original contributions: all rights reserved.
import base64
import copy
import json
from pathlib import Path
import subprocess
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import protection_identity as identity


class ProtectionIdentityTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads((identity.ROOT / 'config/protection-component.json').read_text())

    def test_public_key_is_accepted_by_openssl(self):
        public = identity.validate(self.data)
        result = subprocess.run(['openssl', 'pkey', '-pubin', '-inform', 'DER', '-pubcheck', '-noout'],
                                input=public, capture_output=True)
        self.assertEqual(result.returncode, 0)

    def test_stable_id_and_deterministic_header(self):
        self.assertEqual(self.data['extension_id'], 'pedhnikealiikonblpgnpodebakbjfdc')
        self.assertEqual(identity.render_header(self.data), identity.render_header(copy.deepcopy(self.data)))
        self.assertNotIn('PRIVATE KEY', identity.render_header(self.data))

    def test_changed_public_key_digest_or_id_rejected(self):
        for field, value in [('public_key_base64', base64.b64encode(b'x' * 400).decode()),
                             ('public_key_sha256', '0' * 64), ('extension_id', 'a' * 32)]:
            bad = copy.deepcopy(self.data); bad[field] = value
            with self.subTest(field=field), self.assertRaises(ValueError):
                identity.validate(bad)

    def test_extra_secret_path_and_wrong_policy_rejected(self):
        for change in [{'private_key_path': '/never'}, {'schema_version': True},
                       {'key_algorithm': 'RSA-1024'}, {'release_or_update_signing': True},
                       {'purpose': 'Mac release signing'}, {'public_key_base64': '!!!'}]:
            bad = {**self.data, **change}
            with self.subTest(fields=list(change)), self.assertRaises(ValueError):
                identity.validate(bad)


if __name__ == '__main__':
    unittest.main()
