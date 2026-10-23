# Copyright 2026 Lokesh. Original contributions: all rights reserved.
"""Strict experimental network-filter subset. No list download or installation."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys

MAX_BYTES = 4 * 1024 * 1024
MAX_LINES = 100_000
MAX_RULES = 30_000
TYPES = {'script': 'script', 'image': 'image', 'stylesheet': 'stylesheet',
         'font': 'font', 'media': 'media', 'object': 'object',
         'subdocument': 'sub_frame', 'xmlhttprequest': 'xmlhttprequest',
         'ping': 'ping', 'websocket': 'websocket', 'other': 'other'}
DOMAIN = re.compile(r'(?=.{1,253}$)(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)*[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\Z')


class FilterPackError(ValueError):
    def __init__(self, report):
        super().__init__('Filter pack rejected; inspect unsupported-line report. No partial ruleset may be installed.')
        self.report = report


def network_rule(line):
    if line.startswith('!#'):
        raise ValueError('unsupported-preprocessing-directive')
    if '#' in line:
        raise ValueError('cosmetic-or-executable-filter')
    allow = line.startswith('@@')
    body = line[2:] if allow else line
    pattern, separator, raw_options = body.partition('$')
    if pattern.startswith('/') and pattern.endswith('/'):
        raise ValueError('regular-expression-filter')
    if (not pattern or len(pattern) > 2048 or not pattern.isascii() or
            any(c.isspace() or ord(c) < 32 for c in pattern) or '\\' in pattern or
            len(re.sub(r'[|^*]', '', pattern)) < 3):
        raise ValueError('invalid-or-unbounded-pattern')
    inside = pattern[2:] if pattern.startswith('||') else pattern[1:] if pattern.startswith('|') else pattern
    if pattern.startswith('||*') or '|' in inside.rstrip('|') or inside.endswith('||'):
        raise ValueError('unsupported-anchor')
    condition = {'urlFilter': pattern}
    included, excluded, seen = set(), set(), set()
    options = raw_options.split(',') if separator else []
    for option in options:
        if not option or option in seen:
            raise ValueError('empty-or-duplicate-option')
        seen.add(option)
        negative = option.startswith('~')
        name = option[1:] if negative else option
        if name in TYPES:
            (excluded if negative else included).add(TYPES[name])
        elif name == 'third-party':
            condition['domainType'] = 'firstParty' if negative else 'thirdParty'
        elif option == 'match-case':
            condition['isUrlFilterCaseSensitive'] = True
        elif option.startswith('domain='):
            if 'domain-scope' in seen:
                raise ValueError('duplicate-domain-scope')
            seen.add('domain-scope')
            hosts = option[7:].split('|')
            if len(hosts) > 100 or not all(DOMAIN.fullmatch(h.removeprefix('~')) for h in hosts):
                raise ValueError('invalid-domain-scope')
            yes = sorted({h for h in hosts if not h.startswith('~')})
            no = sorted({h[1:] for h in hosts if h.startswith('~')})
            if set(yes) & set(no):
                raise ValueError('contradictory-domain-scope')
            if yes:
                condition['initiatorDomains'] = yes
            if no:
                condition['excludedInitiatorDomains'] = no
        else:
            # Never broaden by dropping unsupported restrictions or exceptions.
            raise ValueError('unsupported-option')
    if 'third-party' in seen and '~third-party' in seen:
        raise ValueError('contradictory-party-scope')
    if included:
        actual = sorted(included - excluded)
        if not actual:
            raise ValueError('empty-resource-scope')
        condition['resourceTypes'] = actual
    else:
        condition['excludedResourceTypes'] = ['main_frame', *sorted(excluded)]
    return {'priority': 2 if allow else 1,
            'action': {'type': 'allow' if allow else 'block'},
            'condition': condition}


def compile_filters(data):
    if not isinstance(data, bytes) or len(data) > MAX_BYTES:
        raise ValueError('Filter input must be UTF-8 bytes, at most 4 MiB.')
    text = data.decode('utf-8', errors='strict')
    # splitlines() recognizes extra control/Unicode separators. Reject those
    # before splitting so one unsupported rule cannot become two valid rules.
    if any((ord(c) < 32 and c not in '\t\r\n') or c in '\x7f\x85\u2028\u2029'
           for c in text):
        raise ValueError('Unsupported control character or line separator.')
    lines = text.splitlines()
    if len(lines) > MAX_LINES:
        raise ValueError('Too many filter lines.')
    rules, unsupported, seen = [], [], set()
    ignored = 0
    for number, raw in enumerate(lines, 1):
        line = raw.strip()
        if not line or (line.startswith('!') and not line.startswith('!#')) or re.fullmatch(r'\[Adblock Plus [0-9.]+\]', line):
            ignored += 1
            continue
        if line in seen:
            ignored += 1
            continue
        seen.add(line)
        try:
            if len(rules) >= MAX_RULES:
                raise ValueError('rule-budget-exceeded')
            rule = network_rule(line)
            rules.append({'id': len(rules) + 1, **rule})
        except ValueError as error:
            unsupported.append({'line': number, 'reason': str(error)})
    report = {'version': 1, 'source_sha256': hashlib.sha256(data).hexdigest(),
              'lines': len(lines), 'converted': len(rules), 'ignored': ignored,
              'unsupported': unsupported, 'installable': not unsupported}
    if unsupported:
        raise FilterPackError(report)
    return rules, report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input', type=Path)
    args = parser.parse_args()
    try:
        # Bound the read itself: a stat-before-read check races file growth.
        with args.input.open('rb') as stream:
            data = stream.read(MAX_BYTES + 1)
        rules, report = compile_filters(data)
    except FilterPackError as error:
        print(json.dumps({'report': error.report}, indent=2))
        return 2
    except (OSError, ValueError) as error:
        print(json.dumps({'error': str(error), 'installable': False}), file=sys.stderr)
        return 1
    print(json.dumps({'report': report, 'rules': rules}, indent=2))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
