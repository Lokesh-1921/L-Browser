#!/usr/bin/env python3
# Copyright 2026 Lokesh. Original contributions: all rights reserved.
"""Summarize NetLog request starts without exporting URLs, headers or unapproved hosts."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re
import sys
from urllib.parse import urlsplit

MAX_BYTES = 16 * 1024 * 1024
HOST = re.compile(r'(?=.{1,253}$)(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)*[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\Z')


PUBLIC_FLOWS = {'google-suggestions'}


def is_google_suggestion_endpoint(parsed):
    # Exact public endpoints observed in the pinned desktop provider. No query
    # value, URL, header, userinfo or source ID is exported by this classifier.
    try:
        return (parsed.scheme == 'https' and parsed.hostname == 'www.google.com'
                and parsed.port in (None, 443) and parsed.username is None
                and parsed.password is None and parsed.path in {'/complete/s', '/complete/search'})
    except ValueError:
        return False


def summarize(data, allowed_hosts=(), allowed_flows=()):
    if not isinstance(data, bytes) or len(data) > MAX_BYTES:
        raise ValueError('NetLog must be bounded JSON bytes.')
    if len(allowed_hosts) > 64 or any(not isinstance(h, str) or not HOST.fullmatch(h) for h in allowed_hosts):
        raise ValueError('Use at most64 explicitly reviewed lowercase hosts.')
    if len(allowed_flows) > 8 or any(not isinstance(f, str) or f not in PUBLIC_FLOWS for f in allowed_flows):
        raise ValueError('Use only explicitly supported public flow names.')
    allowed = set(allowed_hosts)
    flows = {name: 0 for name in sorted(set(allowed_flows))}
    log = json.loads(data)
    if not isinstance(log, dict) or not isinstance(log.get('events'), list) or not isinstance(log.get('constants'), dict):
        raise ValueError('Unsupported NetLog structure.')
    types = log['constants'].get('logEventTypes', {})
    if not isinstance(types, dict) or type(types.get('URL_REQUEST_START_JOB')) is not int:
        raise ValueError('NetLog request event mapping unavailable.')
    start_type = types['URL_REQUEST_START_JOB']
    phases = log['constants'].get('logEventPhase', {})
    if not isinstance(phases, dict) or type(phases.get('PHASE_BEGIN')) is not int:
        raise ValueError('NetLog phase mapping unavailable.')
    begin = phases['PHASE_BEGIN']
    counts, schemes, sources = Counter(), Counter(), set()
    total, unlisted, unparsed = 0, 0, 0
    for event in log['events']:
        if not isinstance(event, dict):
            raise ValueError('Invalid NetLog event.')
        if event.get('type') != start_type or event.get('phase') != begin:
            continue
        total += 1
        source = event.get('source', {})
        if isinstance(source, dict) and type(source.get('id')) is int:
            sources.add(source['id'])
        params = event.get('params', {})
        url = params.get('url') if isinstance(params, dict) else None
        if not isinstance(url, str) or len(url) > 16384:
            unparsed += 1
            continue
        try:
            parsed = urlsplit(url)
            host = parsed.hostname
        except ValueError:
            unparsed += 1
            continue
        if parsed.scheme not in {'http', 'https', 'ws', 'wss'} or not host:
            unparsed += 1
            continue
        schemes[parsed.scheme] += 1
        if 'google-suggestions' in flows and is_google_suggestion_endpoint(parsed):
            flows['google-suggestions'] += 1
        if host in allowed:
            counts[host] += 1
        else:
            unlisted += 1
    result = {'schema_version': 1, 'events_total': len(log['events']),
            'request_start_events': total, 'unique_request_sources': len(sources),
            'reviewed_hosts': dict(sorted(counts.items())),
            'schemes': dict(sorted(schemes.items())),
            'unlisted_host_start_events': unlisted, 'unparsed_start_events': unparsed,
            'meaning': 'URL_REQUEST_START_JOB begin events, not proven successful requests or payload transmissions'}
    if flows:
        result['reviewed_flow_start_events'] = flows
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input', type=Path)
    parser.add_argument('--allow-host', action='append', default=[], help='Explicit reviewed lowercase hostname to include; others stay aggregate-only')
    parser.add_argument('--allow-flow', action='append', default=[], help='Explicit public endpoint class (google-suggestions); never exports query values')
    args = parser.parse_args()
    try:
        with args.input.open('rb') as stream:
            data = stream.read(MAX_BYTES + 1)
        result = summarize(data, args.allow_host, args.allow_flow)
    except (OSError, ValueError, RecursionError, TypeError):
        # Never echo parsing diagnostics: they can contain private input values.
        print('NetLog summary unavailable: unreadable, oversized or unsupported input. No raw values emitted.', file=sys.stderr)
        return 1
    print(json.dumps(result, indent=2))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
