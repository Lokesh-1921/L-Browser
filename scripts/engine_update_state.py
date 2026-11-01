#!/usr/bin/env python3
# Copyright 2026 Lokesh. Original contributions: all rights reserved.
"""Candidate-scoped recovery records; legacy state is a read-only checkpoint."""
import json
import os
from pathlib import Path
import re
import stat
import tempfile

LEGACY_STATE = '.project-l-engine-update.json'
IDENTITY_FIELDS = ('schema_version', 'candidate_commit', 'candidate_version',
                   'branch', 'output', 'prior_native_head', 'prior_native_branch',
                   'prior_lock_commit', 'gclient_sha256', 'prior_candidate')
STAGES = ('prepared', 'source_selected', 'synced_no_hooks', 'building', 'built')
MAX_BYTES = 64 * 1024


def valid_text(value, pattern):
    return isinstance(value, str) and re.fullmatch(pattern, value) is not None


def identity(state):
    if not isinstance(state, dict) or not valid_text(
            state.get('candidate_version'), r'[0-9]{1,6}(?:\.[0-9]{1,6}){3}') or not valid_text(
            state.get('candidate_commit'), r'[a-f0-9]{40}'):
        raise ValueError('Invalid candidate recovery identity; preserve state')
    return {'chromium_version': state['candidate_version'],
            'chromium_commit': state['candidate_commit']}


def validate_state(state, data):
    identity({'candidate_version': data.get('chromium_version'),
              'candidate_commit': data.get('chromium_commit')})
    expected = {'schema_version': 1, 'candidate_commit': data['chromium_commit'],
                'candidate_version': data['chromium_version'],
                'branch': 'codex/engine-baseline-' + data['chromium_version'],
                'output': 'out/UpstreamArm64-' + data['chromium_version']}
    if (not isinstance(state, dict) or type(state.get('schema_version')) is not int or
            any(state.get(k) != v for k, v in expected.items())):
        raise ValueError('Existing update state belongs to another candidate; preserve it')
    if (any(not valid_text(state.get(k), pattern) for k, pattern in
            [('prior_native_head', r'[a-f0-9]{40}'),
             ('prior_lock_commit', r'[a-f0-9]{40}'),
             ('gclient_sha256', r'[a-f0-9]{64}')]) or
            not isinstance(state.get('prior_native_branch'), str) or
            not state['prior_native_branch'] or state.get('stage') not in STAGES):
        raise ValueError('Missing recovery checkpoint')
    prior = state.get('prior_candidate')
    if prior is not None:
        if (not isinstance(prior, dict) or
                set(prior) != {'version', 'commit', 'product_record_sha256',
                               'series_sha256', 'executable_sha256'} or
                not valid_text(prior.get('version'), r'[0-9]{1,6}(?:\.[0-9]{1,6}){3}') or
                prior['version'] == data['chromium_version'] or
                not valid_text(prior.get('commit'), r'[a-f0-9]{40}') or
                any(not valid_text(prior.get(k), r'[a-f0-9]{64}') for k in
                    ('product_record_sha256', 'series_sha256', 'executable_sha256')) or
                state['prior_native_branch'] != 'codex/l-browser-port-' + prior['version']):
            raise ValueError('Invalid predecessor candidate checkpoint; preserve it')
    return state


def state_path(work, data):
    # The exact version chooses a filename; commit mismatches still refuse reuse.
    identity({'candidate_version': data.get('chromium_version'),
              'candidate_commit': data.get('chromium_commit')})
    return work / ('.project-l-engine-update-' + data['chromium_version'] + '.json')


def read_json(path):
    if path.is_symlink():
        raise ValueError('Recovery state symlink refused; preserve it')
    if not path.exists():
        return None
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, 'rb') as stream:
        if not stat.S_ISREG(os.fstat(stream.fileno()).st_mode):
            raise ValueError('Recovery state must be a regular file; preserve it')
        raw = stream.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise ValueError('Recovery state exceeds size limit; preserve it')
    value = json.loads(raw)
    if not isinstance(value, dict):
        raise ValueError('Invalid recovery state document; preserve it')
    return value


def read_state(work, data, required=True):
    current = read_json(state_path(work, data))
    if current is not None:
        validate_state(current, data)
    legacy = read_json(work / LEGACY_STATE)
    if legacy is not None:
        # Never silently ignore corrupt/unknown legacy recovery data, even when
        # looking up another candidate. An unrelated valid record stays intact.
        validate_state(legacy, identity(legacy))
        if legacy['candidate_version'] == data['chromium_version']:
            validate_state(legacy, data)
            if current is not None and any(current.get(k) != legacy.get(k) for k in IDENTITY_FIELDS):
                raise ValueError('Conflicting recovery checkpoints; preserve both records')
            if current is None:
                current = legacy
    if required and current is None:
        raise ValueError('No recovery state for this candidate; finish guarded preparation')
    return current


def write_state(work, state):
    data = identity(state)
    validate_state(state, data)
    old = read_state(work, data, required=False)
    if old is not None and any(old.get(k) != state.get(k) for k in IDENTITY_FIELDS):
        raise ValueError('Recovery checkpoint identity changed; preserve existing record')
    destination = state_path(work, data)
    raw = (json.dumps(state, indent=2) + '\n').encode()
    if len(raw) > MAX_BYTES:
        raise ValueError('Recovery state exceeds size limit; preserve existing record')
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(dir=work, prefix=destination.name + '.', delete=False) as stream:
            temporary = Path(stream.name)
            os.fchmod(stream.fileno(), 0o600)
            stream.write(raw)
            stream.flush()
            os.fsync(stream.fileno())
        # Recheck before replacement; callers hold the shared operation lock.
        if destination.is_symlink():
            raise ValueError('Recovery state symlink refused; preserve it')
        temporary.replace(destination)
        folder = os.open(work, os.O_RDONLY)
        try:
            os.fsync(folder)
        finally:
            os.close(folder)
    finally:
        if temporary is not None and temporary.exists():
            temporary.unlink()
    return destination
