#!/usr/bin/env python3
# Copyright 2026 Lokesh. Original contributions: all rights reserved.
"""Assess ordered patch applicability in an isolated index; never switch or modify source."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]


def git(src, *args, env=None, input=None, check=True):
    return subprocess.run(['git', *args], cwd=src, env=env, input=input,
                          capture_output=True, check=check)


def assess(src, candidate, root=ROOT):
    if not re.fullmatch(r'[a-f0-9]{40}', candidate):
        raise ValueError('Candidate must be an exact reviewed 40-character SHA')
    src = src.resolve()
    if Path(git(src, 'rev-parse', '--show-toplevel').stdout.decode().strip()).resolve() != src:
        raise ValueError('Use the exact existing Chromium source directory')
    before = git(src, 'rev-parse', 'HEAD').stdout
    branch = git(src, 'symbolic-ref', '--quiet', 'HEAD', check=False).stdout
    if git(src, 'status', '--porcelain').stdout:
        raise ValueError('Source has local changes; preserve and review them before assessing')
    resolved = git(src, 'rev-parse', '--verify', candidate + '^{commit}').stdout.decode().strip()
    if resolved != candidate:
        raise ValueError('Candidate object is not the exact reviewed commit')
    series = json.loads((root / 'patches/series.json').read_text())
    if not isinstance(series, list) or not series:
        raise ValueError('Reviewed patch series is empty or invalid')
    patches = []
    for entry in series:
        name = entry['file']
        if not isinstance(name, str) or Path(name).name != name:
            raise ValueError('Unsafe patch path')
        raw = (root / 'patches' / name).read_bytes()
        if hashlib.sha256(raw).hexdigest() != entry['sha256']:
            raise ValueError('Patch hash differs from the reviewed series: ' + name)
        patches.append((name, raw))
    report = {'candidate_commit': candidate, 'current_head': before.decode().strip(),
              'patch_count': len(patches), 'applied_patch_count': 0,
              'working_tree_changed': False, 'build_run': False,
              'conclusion': 'assessment_only_not_build_or_runtime_qualification'}
    # Every apply and write-tree uses this temporary index, never the real index.
    # Git may retain loose objects; no branch/checkout/dependency is changed.
    with tempfile.TemporaryDirectory(prefix='l-browser-candidate-index-') as temporary:
        env = dict(os.environ, GIT_INDEX_FILE=str(Path(temporary) / 'index'))
        git(src, 'read-tree', candidate, env=env)
        for name, raw in patches:
            result = git(src, 'apply', '--cached', '--binary', '--whitespace=error-all', '-',
                         input=raw, env=env, check=False)
            if result.returncode:
                report.update({'result': 'port_required', 'first_failing_patch': name,
                               'diagnostic': result.stderr.decode(errors='replace')[:4096]})
                break
            report['applied_patch_count'] += 1
        else:
            report.update({'result': 'applies_cleanly',
                           'candidate_product_tree': git(src, 'write-tree', env=env).stdout.decode().strip()})
    if (git(src, 'rev-parse', 'HEAD').stdout != before or
            git(src, 'symbolic-ref', '--quiet', 'HEAD', check=False).stdout != branch or
            git(src, 'status', '--porcelain').stdout):
        raise ValueError('Source changed during assessment; preserve work and investigate')
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--src', type=Path, default=Path.home() / 'project-l-work/chromium/src')
    parser.add_argument('--candidate', required=True)
    args = parser.parse_args()
    try:
        report = assess(args.src, args.candidate)
        print(json.dumps(report, indent=2))
        return 0 if report['result'] == 'applies_cleanly' else 2
    except (OSError, ValueError, KeyError, subprocess.SubprocessError) as error:
        print('Assessment unavailable: ' + str(error), file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
