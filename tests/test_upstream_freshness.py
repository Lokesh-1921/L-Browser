# Copyright 2026 Lokesh. Original contributions: all rights reserved.
import io
from pathlib import Path
import sys
import unittest
from unittest.mock import patch
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import check_upstream as cu


class UpstreamFreshnessTests(unittest.TestCase):
    pin = '155.0.8059.85'

    def summary(self, *rows):
        return cu.summarize_releases({'releases': [{'version': v, 'fraction': f} for v, f in rows]}, self.pin)

    def test_zero_fraction_newer_does_not_select_early_release(self):
        r = self.summary(('156.0.1.1', 0), (self.pin, 1))
        self.assertFalse(r['security_review_required'])
        self.assertEqual(r['newer_nonzero_versions'], [])

    def test_duplicate_zero_rows_do_not_hide_nonzero_newer(self):
        r = self.summary(('156.0.1.1', 0), ('156.0.1.1', 0), ('156.0.1.1', 1), (self.pin, .8))
        self.assertTrue(r['security_review_required'])
        self.assertEqual(r['newer_nonzero_versions'], ['156.0.1.1'])

    def test_numeric_ordering_and_deduplication(self):
        r = self.summary(('156.0.1.9', .1), ('156.0.1.10', .2), ('156.0.1.10', .1), (self.pin, 1))
        self.assertEqual(r['newer_nonzero_versions'], ['156.0.1.10', '156.0.1.9'])

    def test_missing_pin_and_unknown_fraction_require_review(self):
        for rows in [[], [('154.0.1.1', 1)], [(self.pin, None)], [(self.pin, 1), ('156.0.1.1', None)]]:
            self.assertTrue(self.summary(*rows)['security_review_required'])

    def test_invalid_metadata_is_not_a_pass(self):
        for value in [-1, 2, True, float('nan'), float('inf'), '1']:
            with self.subTest(value=value), self.assertRaises(ValueError):
                self.summary((self.pin, value))
        for data in [{}, {'releases': None}, {'releases': [None]}, {'releases': [{'version': 'future', 'fraction': 1}]}]:
            with self.subTest(data=data), self.assertRaises(ValueError):
                cu.summarize_releases(data, self.pin)

    def test_metadata_read_is_bounded(self):
        with patch.object(cu.urllib.request, 'urlopen', return_value=io.BytesIO(b'x' * (2 * 1024 * 1024 + 1))), self.assertRaises(ValueError):
            cu.read_json(cu.URL)

    def test_matching_tag_with_newer_serving_release_returns_attention(self):
        data={'releases':[{'version':'156.0.8078.48','fraction':1}]}
        pin=cu.json.loads((cu.ROOT/'config/upstream.lock.json').read_text())
        with patch.object(sys,'argv',['check_upstream.py','--online']), patch.object(cu,'read_json',return_value=data), patch.object(cu,'read_tag',return_value={'commit':pin['chromium_commit']}), patch('sys.stdout',new=io.StringIO()):
            self.assertEqual(cu.main(),2)

    def test_tag_mismatch_precedes_freshness_result(self):
        data={'releases':[{'version':self.pin,'fraction':1}]}
        with patch.object(sys,'argv',['check_upstream.py','--online']), patch.object(cu,'read_json',return_value=data), patch.object(cu,'read_tag',return_value={'commit':'mismatch'}), patch('sys.stdout',new=io.StringIO()):
            self.assertEqual(cu.main(),1)


if __name__ == '__main__':
    unittest.main()
