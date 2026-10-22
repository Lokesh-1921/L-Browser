# Copyright 2026 Lokesh. Original contributions: all rights reserved.
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import filter_pack as fp


class FilterPackTests(unittest.TestCase):
    def rule(self, text):
        return fp.compile_filters(text.encode())[0][0]

    def test_anchors_and_case_are_data(self):
        r = self.rule('||tracker.example^$script,match-case')
        self.assertEqual(r['condition'], {'urlFilter': '||tracker.example^', 'isUrlFilterCaseSensitive': True, 'resourceTypes': ['script']})

    def test_main_frame_excluded_from_default_scope(self):
        self.assertEqual(self.rule('||tracker.example^')['condition']['excludedResourceTypes'], ['main_frame'])

    def test_exception_has_higher_priority(self):
        self.assertGreater(self.rule('@@||tracker.example^')['priority'], self.rule('||tracker.example^')['priority'])
        self.assertEqual(self.rule('@@||tracker.example^')['action'], {'type': 'allow'})

    def test_party_domain_and_negative_type_scope(self):
        c = self.rule('||tracker.example^$third-party,~image,domain=site.example|~login.site.example')['condition']
        self.assertEqual(c['domainType'], 'thirdParty')
        self.assertEqual(c['initiatorDomains'], ['site.example'])
        self.assertEqual(c['excludedInitiatorDomains'], ['login.site.example'])
        self.assertEqual(c['excludedResourceTypes'], ['main_frame', 'image'])
        self.assertEqual(self.rule('||tracker.example^$~third-party')['condition']['domainType'], 'firstParty')

    def test_positive_minus_negative_types(self):
        self.assertEqual(self.rule('||tracker.example^$image,script,~image')['condition']['resourceTypes'], ['script'])

    def test_unsupported_rule_never_partially_installs(self):
        for line in ['@@||site.example^$document', '||tracker.example^$script,unknown', '||tracker.example^$redirect=noop', 'site.example##.ad', 'site.example#$#script', 'site.example#@?#.ad', '/tracker.*/', '||tracker.example^$badfilter', '||tracker.example^$important']:
            with self.subTest(line=line), self.assertRaises(fp.FilterPackError) as error:
                fp.compile_filters(('||ordinary.example^\n' + line).encode())
            self.assertFalse(error.exception.report['installable'])
            self.assertEqual(error.exception.report['unsupported'][0]['line'], 2)

    def test_invalid_and_contradictory_scopes(self):
        for options in ['domain=one.example,domain=two.example', 'domain=site.example|~site.example', 'domain=*.example', 'domain=', 'third-party,~third-party', 'script,~script', 'script,script', '']:
            with self.subTest(options=options), self.assertRaises(fp.FilterPackError):
                self.rule('||tracker.example^$' + options)

    def test_unbounded_patterns_rejected(self):
        for pattern in ['*', '^', 'ab', 'abc def', 'foo\\bar', '||a.example||', 'foo|bar', 'x'*2049]:
            with self.subTest(pattern=pattern[:20]), self.assertRaises(fp.FilterPackError):
                self.rule(pattern)

    def test_data_size_encoding_and_rule_budgets(self):
        with self.assertRaises(ValueError):
            fp.compile_filters(b'x' * (fp.MAX_BYTES + 1))
        with self.assertRaises(UnicodeDecodeError):
            fp.compile_filters(b'\xff')
        with patch.object(fp, 'MAX_RULES', 1), self.assertRaises(fp.FilterPackError):
            fp.compile_filters(b'||one.example^\n||two.example^')

    def test_duplicate_comment_determinism_and_hash(self):
        data=b'[Adblock Plus 2.0]\n! Original fixture\n||tracker.example^\n||tracker.example^\n'
        a, report=fp.compile_filters(data)
        self.assertEqual(report['converted'], 1)
        self.assertEqual(report['ignored'], 3)
        self.assertEqual(len(report['source_sha256']), 64)
        self.assertEqual((a, report), fp.compile_filters(data))
        self.assertNotIn('tracker.example', json.dumps(report))

    def test_checked_fixture_reproduces_exact_rules(self):
        root=Path(__file__).parent/'fixtures/protection/dnr'
        rules, report=fp.compile_filters((root/'filters.txt').read_bytes())
        self.assertTrue(report['installable'])
        self.assertEqual(rules, json.loads((root/'rules.json').read_text()))
        self.assertNotIn('host_permissions', json.loads((root/'manifest.json').read_text()))


if __name__ == '__main__':
    unittest.main()
