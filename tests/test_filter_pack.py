# Copyright 2026 Lokesh. Original contributions: all rights reserved.
import json
import io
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

    def test_unknown_directives_reject_instead_of_merging_branches(self):
        for directive in ['!#if fixture', '!#else', '!#endif', '!#include fixture.txt', '!#future-directive']:
            data = ('! Plain metadata remains a comment\n||one.example^\n' + directive + '\n@@||two.example^').encode()
            with self.subTest(directive=directive), self.assertRaises(fp.FilterPackError) as error:
                fp.compile_filters(data)
            self.assertFalse(error.exception.report['installable'])
            self.assertEqual(error.exception.report['unsupported'], [
                {'line': 3, 'reason': 'unsupported-preprocessing-directive'}])

    def test_control_characters_cannot_split_or_rewrite_rules(self):
        for control in ['\x00', '\x0b', '\x0c', '\x1c', '\x1d', '\x1e', '\x7f', '\x85', '\u2028', '\u2029']:
            with self.subTest(control=repr(control)), self.assertRaises(ValueError):
                fp.compile_filters(('||one.example^' + control + '@@||two.example^').encode())
        rules, report = fp.compile_filters(b'! Ordinary comment\r\n\t||one.example^\t\r\n')
        self.assertTrue(report['installable'])
        self.assertEqual(len(rules), 1)

    def test_dnr_forbidden_wildcard_domain_anchor_rejected(self):
        for pattern in ['||*tracker.example^', '@@||*tracker.example^']:
            with self.subTest(pattern=pattern), self.assertRaises(fp.FilterPackError):
                self.rule(pattern)

    def test_cli_directive_failure_emits_report_without_partial_rules(self):
        output = io.StringIO()
        with patch.object(sys, 'argv', ['filter_pack.py', 'fixture.txt']), patch.object(Path, 'open', return_value=io.BytesIO(b'||one.example^\n!#if fixture\n@@||two.example^')), patch('sys.stdout', output):
            self.assertEqual(fp.main(), 2)
        result = json.loads(output.getvalue())
        self.assertNotIn('rules', result)
        self.assertFalse(result['report']['installable'])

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

    def test_cli_bounds_read_even_when_file_size_changes(self):
        class InputStream(io.BytesIO):
            def read(self, size=-1):
                self.requested = size
                return super().read(size)
        stream = InputStream(b'x' * (fp.MAX_BYTES + 4096))
        output, errors = io.StringIO(), io.StringIO()
        with patch.object(sys, 'argv', ['filter_pack.py', 'growing.txt']), patch.object(Path, 'open', return_value=stream), patch('sys.stdout', output), patch('sys.stderr', errors):
            self.assertEqual(fp.main(), 1)
        self.assertEqual(stream.requested, fp.MAX_BYTES + 1)
        self.assertEqual(output.getvalue(), '')
        self.assertFalse(json.loads(errors.getvalue())['installable'])

    def test_cli_invalid_encoding_or_io_error_never_emits_rules(self):
        for failure in [io.BytesIO(b'\xff'), OSError('fixture file unreadable')]:
            kwargs = {'side_effect': failure} if isinstance(failure, OSError) else {'return_value': failure}
            output, errors = io.StringIO(), io.StringIO()
            with self.subTest(kind=type(failure).__name__), patch.object(sys, 'argv', ['filter_pack.py', 'fixture.txt']), patch.object(Path, 'open', **kwargs), patch('sys.stdout', output), patch('sys.stderr', errors):
                self.assertEqual(fp.main(), 1)
            self.assertEqual(output.getvalue(), '')
            self.assertFalse(json.loads(errors.getvalue())['installable'])

    def test_checked_fixture_reproduces_exact_rules(self):
        root=Path(__file__).parent/'fixtures/protection/dnr'
        rules, report=fp.compile_filters((root/'filters.txt').read_bytes())
        self.assertTrue(report['installable'])
        self.assertEqual(rules, json.loads((root/'rules.json').read_text()))
        self.assertNotIn('host_permissions', json.loads((root/'manifest.json').read_text()))


if __name__ == '__main__':
    unittest.main()
