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


def upstream_surface(src, base, candidate, patches):
    """Map upstream overlap only; no checkout, patch application or API inference."""
    if not isinstance(base, str) or not re.fullmatch(r'[a-f0-9]{40}', base):
        raise ValueError('Upstream base must be an exact reviewed SHA')
    if git(src, 'rev-parse', '--verify', base + '^{commit}').stdout.decode().strip() != base:
        raise ValueError('Upstream base is not the exact reviewed commit')
    paths = set()
    for _, raw in patches:
        if any(line.startswith((b'rename from ', b'copy from ')) for line in raw.splitlines()):
            raise ValueError('Rename/copy surface requires explicit path review; no incomplete map emitted')
        # Let Git decode patch paths, including spaces; never parse diff headers
        # with shell expansion. --numstat reads metadata without applying it.
        for record in git(src, 'apply', '--numstat', '-z', '-', input=raw).stdout.split(b'\0'):
            if not record:
                continue
            fields = record.split(b'\t', 2)
            if len(fields) != 3 or not fields[2]:
                raise ValueError('Unsupported patch path record; surface map unavailable')
            path = fields[2].decode('utf-8')
            if Path(path).is_absolute() or any(part in ('.', '..') for part in path.split('/')):
                raise ValueError('Unsafe patch path; surface map unavailable')
            paths.add(path)
    if not paths:
        raise ValueError('No patch file paths available; refusing an unrestricted upstream diff')
    raw = git(src, 'diff', '--name-status', '--no-renames', '-z', base, candidate,
              '--', *sorted(paths)).stdout.split(b'\0')
    fields = raw[:-1] if raw[-1] == b'' else raw
    if len(fields) % 2:
        raise ValueError('Invalid upstream diff path records')
    changed = [{'status': fields[i].decode(), 'path': fields[i+1].decode('utf-8')}
               for i in range(0, len(fields), 2)]
    return {'base_commit': base, 'downstream_path_count': len(paths),
            'upstream_changed_paths': changed,
            'meaning': 'file overlap only; not patch, API, build or runtime compatibility'}


def assess(src, candidate, root=ROOT, upstream_base=None, series_path=None):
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
    root = root.resolve()
    series_path = root / 'patches/series.json' if series_path is None else Path(series_path).absolute()
    if (series_path.resolve() != series_path or
            not series_path.is_relative_to(root / 'patches') or
            not series_path.is_file()):
        raise ValueError('Series must be a regular file inside the project patches directory, without symlinks')
    series = json.loads(series_path.read_text())
    if not isinstance(series, list) or not series:
        raise ValueError('Reviewed patch series is empty or invalid')
    patches = []
    for entry in series:
        name = entry['file']
        if not isinstance(name, str) or Path(name).name != name:
            raise ValueError('Unsafe patch path')
        path = series_path.parent / name
        if path.is_symlink():
            raise ValueError('Patch symlink refused')
        raw = path.read_bytes()
        if hashlib.sha256(raw).hexdigest() != entry['sha256']:
            raise ValueError('Patch hash differs from the reviewed series: ' + name)
        patches.append((name, raw))
    report = {'candidate_commit': candidate, 'current_head': before.decode().strip(),
              'series_file': str(series_path.relative_to(root)),
              'patch_count': len(patches), 'applied_patch_count': 0,
              'working_tree_changed': False, 'build_run': False,
              'conclusion': 'assessment_only_not_build_or_runtime_qualification'}
    if upstream_base is not None:
        report['upstream_surface'] = upstream_surface(src, upstream_base, candidate, patches)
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
    parser.add_argument('--surface', action='store_true', help='Also map upstream changes in downstream patch paths against the active pinned base')
    parser.add_argument('--series', type=Path, help='Explicit captured port series inside patches/; default keeps the active series')
    args = parser.parse_args()
    try:
        base = json.loads((ROOT / 'config/upstream.lock.json').read_text())['chromium_commit'] if args.surface else None
        report = assess(args.src, args.candidate, upstream_base=base, series_path=args.series)
        print(json.dumps(report, indent=2))
        return 0 if report['result'] == 'applies_cleanly' else 2
    except (OSError, ValueError, KeyError, subprocess.SubprocessError) as error:
        print('Assessment unavailable: ' + str(error), file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
