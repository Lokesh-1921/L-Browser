#!/usr/bin/env python3
# Copyright 2026 Lokesh. Original contributions: all rights reserved.
"""Stage a reviewed engine baseline in the existing workspace, preserving the working product."""
import argparse
from contextlib import contextmanager
import fcntl
import json
import os
from pathlib import Path
import platform
import plistlib
import re
import shutil
import subprocess
import sys
import tempfile

import browser
from check_checkout_clean import workspace_git_paths
import product
from preflight import version_tuple

ROOT = Path(__file__).resolve().parents[1]
STATE = '.project-l-engine-update.json'


def candidate():
    data = json.loads((ROOT / 'config/engine-update-candidate.json').read_text())
    if (type(data.get('schema_version')) is not int or data.get('schema_version') != 1 or data.get('status') != 'assessment_only_not_active_lock' or
            (data.get('target_os'), data.get('target_cpu')) != ('mac', 'arm64') or
            not re.fullmatch(r'[0-9]{1,6}(?:\.[0-9]{1,6}){3}', data.get('chromium_version', '')) or
            not re.fullmatch(r'[a-f0-9]{40}', data.get('chromium_commit', '')) or
            not re.fullmatch(r'[0-9]{1,3}(?:\.[0-9]{1,3}){1,2}', data.get('official_sdk', ''))):
        raise ValueError('Invalid reviewed candidate')
    return data


def write_state(work, state):
    with tempfile.NamedTemporaryFile(mode='w', dir=work, prefix=STATE + '.', delete=False) as stream:
        temporary = Path(stream.name)
        json.dump(state, stream, indent=2); stream.write('\n')
        stream.flush(); os.fsync(stream.fileno())
    temporary.replace(work / STATE)


@contextmanager
def operation_lock(work, wait=False):
    path = work / '.project-l-engine-update.lock'
    with path.open('a') as stream:
        os.chmod(path, 0o600)
        try:
            if wait:
                print('Waiting for the guarded sync to finish before checking build readiness.', flush=True)
            fcntl.flock(stream, fcntl.LOCK_EX | (0 if wait else fcntl.LOCK_NB))
        except BlockingIOError:
            raise ValueError('Engine update is already running; inspect its log instead') from None
        yield


def validate_state(state, data):
    expected = {'schema_version': 1, 'candidate_commit': data['chromium_commit'],
                'candidate_version': data['chromium_version'],
                'branch': 'codex/engine-baseline-' + data['chromium_version'],
                'output': 'out/UpstreamArm64-' + data['chromium_version']}
    if (not isinstance(state, dict) or type(state.get('schema_version')) is not int or
            any(state.get(k) != v for k, v in expected.items())):
        raise ValueError('Existing update state belongs to another candidate; preserve it')
    if (not re.fullmatch(r'[a-f0-9]{40}', state.get('prior_native_head', '')) or
            not isinstance(state.get('prior_native_branch'), str) or
            not state.get('prior_native_branch') or
            not re.fullmatch(r'[a-f0-9]{40}', state.get('prior_lock_commit', '')) or
            not re.fullmatch(r'[a-f0-9]{64}', state.get('gclient_sha256', '')) or
            state.get('stage') not in ('prepared', 'source_selected', 'synced_no_hooks', 'building', 'built')):
        raise ValueError('Missing recovery checkpoint')
    return state


def selected_source(work, state, allow_revision_changes=False):
    src = work / 'chromium/src'
    head = browser.run(['git', 'rev-parse', 'HEAD'], src, capture=True).strip()
    branch = browser.run(['git', 'branch', '--show-current'], src, capture=True).strip()
    if head != state['candidate_commit'] or branch != state['branch']:
        raise ValueError('Source is not the recorded clean candidate branch; preserve and inspect')
    status = ['git', 'status', '--porcelain']
    if allow_revision_changes:
        if browser.run(['git', 'diff', '--cached', '--name-only'], src, capture=True).strip():
            raise ValueError('Candidate index contains staged changes; preserve them')
        status.append('--ignore-submodules=all')
    if browser.run(status, src, capture=True).strip():
        raise ValueError('Candidate source contains local changes; preserve them')
    if browser.sha256_file(work / 'chromium/.gclient') != state['gclient_sha256']:
        raise ValueError('gclient configuration changed; preserve and inspect')
    return src


def clean_dependencies(work, src, env, allow_revision_changes=False):
    # Pinned gclient recurse can fetch GCS packages even with --scm=git.
    # Inventory existing repositories directly before allowing any sync mutation.
    command = ['python3', str(ROOT / 'scripts/check_checkout_clean.py')]
    if allow_revision_changes:
        command.append('--allow-dependency-revision-changes')
    for checkout in workspace_git_paths(work / 'chromium'):
        browser.run(command, checkout, env)


def require_idle(work):
    src = work / 'chromium/src'
    # Refuse a known concurrent sync/fetch/build rather than fight its locks.
    for name in ('index.lock', 'shallow.lock'):
        path = Path(browser.run(['git', 'rev-parse', '--git-path', name], src, capture=True).strip())
        if (path if path.is_absolute() else src / path).exists():
            raise ValueError('Source Git operation is active or has an unresolved lock; preserve and inspect')
    processes = subprocess.check_output(['ps', '-axo', 'command='], text=True)
    if any(re.search(r'(?:/|\s)(?:autoninja(?:\.py)?|siso)\s|gclient(?:\.py)?\s+(?:sync|runhooks)', line)
           for line in processes.splitlines()):
        raise ValueError('Build/sync/hooks are already active; monitor them instead')


def check_candidate_sdk(report, data):
    sdk = report['xcode']['sdk_version']
    if sdk['exit'] or version_tuple(sdk['stdout']) < version_tuple(data['official_sdk']):
        raise ValueError('Selected SDK is below the candidate build policy; compatibility still requires a real build')


def require_downloads(approved):
    if not approved:
        raise ValueError('Use --allow-downloads only after reviewing storage/network/build budgets in docs/UPDATES.md')


def sync(work, data, approved):
    require_downloads(approved)
    report = browser.guard(work, 'build')
    if shutil.disk_usage(work).free < 120 * 1024**3:
        raise ValueError('Update planning policy needs120GiB free for another output/dependencies/headroom')
    check_candidate_sdk(report, data)
    pins, env = browser.lock(), browser.environment(work)
    browser.validate_tools(work, pins, env)
    browser.workspace_state(work, pins)
    marker = work / STATE
    src = work / 'chromium/src'
    if not marker.exists():
        # This validates every existing product tree and pin before switching.
        product.validate_downstream(work, pins, product.product_config(), env)
        clean_dependencies(work, src, env)
        resolved = browser.run(['git', 'rev-parse', '--verify',
                                'refs/tags/' + data['chromium_version'] + '^{commit}'], src, capture=True).strip()
        if resolved != data['chromium_commit']:
            raise ValueError('Fetched official tag does not match reviewed candidate')
        branch = 'codex/engine-baseline-' + data['chromium_version']
        if subprocess.run(['git', 'show-ref', '--verify', '--quiet', 'refs/heads/' + branch], cwd=src).returncode == 0:
            raise ValueError('Candidate branch already exists without owned state; preserve it')
        state = {'schema_version': 1, 'candidate_commit': data['chromium_commit'],
                 'candidate_version': data['chromium_version'], 'branch': branch,
                 'output': 'out/UpstreamArm64-' + data['chromium_version'],
                 'prior_native_head': browser.run(['git', 'rev-parse', 'HEAD'], src, capture=True).strip(),
                 'prior_native_branch': browser.run(['git', 'branch', '--show-current'], src, capture=True).strip(),
                 'prior_lock_commit': pins['chromium_commit'],
                 'gclient_sha256': browser.sha256_file(work / 'chromium/.gclient'),
                 'stage': 'prepared', 'created_utc': browser.now()}
        if not state['prior_native_branch']:
            raise ValueError('Retain a named working product branch before integration')
        if (src / state['output']).exists():
            raise ValueError('Candidate output already exists without owned update state; preserve it')
        # Record recovery before changing checkout; never rewrite the active marker.
        write_state(work, state)
    else:
        state = validate_state(json.loads(marker.read_text()), data)
        if state['prior_lock_commit'] != pins['chromium_commit']:
            raise ValueError('Active lock advanced since this update was prepared; preserve state')
    if state['stage'] == 'prepared':
        head = browser.run(['git', 'rev-parse', 'HEAD'], src, capture=True).strip()
        if head == state['prior_native_head']:
            if browser.run(['git', 'status', '--porcelain'], src, capture=True).strip():
                raise ValueError('Working source changed after checkpoint; preserve it')
            browser.run(['git', 'switch', '-c', state['branch'], state['candidate_commit']], src)
        selected_source(work, state, allow_revision_changes=True)  # Also recovers a switch completed before an interruption.
        state['stage'] = 'source_selected'; write_state(work, state)
    src = selected_source(work, state, allow_revision_changes=True)
    clean_dependencies(work, src, env, allow_revision_changes=True)
    browser.run(['gclient', 'sync', '--nohooks', '--no-history', '--revision',
                 'src@' + state['candidate_commit']], work / 'chromium', env)
    selected_source(work, state)
    clean_dependencies(work, src, env)
    state.update(stage='synced_no_hooks', updated_utc=browser.now()); write_state(work, state)
    print('Candidate dependencies synced. Active lock and working product output remain unchanged; no browser built.')


def build(work, data, approved):
    require_downloads(approved)  # Hooks may download pinned toolchain inputs.
    report = browser.guard(work, 'build')
    if shutil.disk_usage(work).free < 100 * 1024**3:
        raise ValueError('Candidate build planning policy needs100GiB free including headroom')
    check_candidate_sdk(report, data)
    state = validate_state(json.loads((work / STATE).read_text()), data)
    if state['stage'] not in ('synced_no_hooks', 'building', 'built'):
        raise ValueError('Finish the guarded candidate sync before building')
    env, pins = browser.environment(work), browser.lock()
    browser.validate_tools(work, pins, env)
    browser.workspace_state(work, pins)
    if state['prior_lock_commit'] != pins['chromium_commit']:
        raise ValueError('Active lock advanced since this update was prepared; preserve state')
    src = selected_source(work, state)
    clean_dependencies(work, src, env)
    browser.run(['gclient', 'runhooks'], src, env)
    selected_source(work, state); clean_dependencies(work, src, env)
    output = src / state['output']
    args = (ROOT / 'config/gn/macos-baseline.gn').read_text()
    if (output / 'args.gn').exists() and (output / 'args.gn').read_text() != args:
        raise ValueError('Candidate output arguments changed; preserve it')
    output.mkdir(parents=True, exist_ok=True)
    (output / 'args.gn').write_text(args)
    revisions = output / 'project-l-dependency-revisions.json'
    browser.run(['gclient', 'revinfo', '--actual', '--output-json', str(revisions)], src, env)
    state.update(stage='building', started_utc=browser.now()); write_state(work, state)
    browser.run(['gn', 'gen', state['output'], '--fail-on-unused-args'], src, env)
    browser.run(['autoninja', '-C', state['output'], '-j2', 'chrome'], src, env)
    selected_source(work, state)
    app = output / 'Chromium.app'; executable = app / 'Contents/MacOS/Chromium'
    arch = browser.run(['xcrun', 'lipo', '-archs', str(executable)], src, capture=True).strip()
    info = plistlib.loads((app / 'Contents/Info.plist').read_bytes())
    if arch != 'arm64' or info.get('CFBundleShortVersionString') != data['chromium_version']:
        raise ValueError('Candidate architecture/version differs from the reviewed inputs')
    evidence = {'kind': 'candidate_unmodified_upstream_macos_baseline',
                'chromium_commit': data['chromium_commit'], 'chromium_version': data['chromium_version'],
                'started_utc': state['started_utc'], 'finished_utc': browser.now(),
                'depot_tools_commit': pins['depot_tools_commit'], 'gn_args': args, 'jobs': 2,
                'component_build': True, 'public_release': False, 'app_path': str(app),
                'executable_sha256': browser.sha256_file(executable), 'architecture': arch,
                'deps_sha256': browser.sha256_file(src / 'DEPS'),
                'dependency_revisions_sha256': browser.sha256_file(revisions), 'xcode': report['xcode'],
                'launch_verified': False, 'browsing_verified': False, 'patches_applied': False}
    browser.write_json(output / 'project-l-candidate-build.json', evidence)
    state.update(stage='built', updated_utc=browser.now()); write_state(work, state)
    print('Clean candidate compiled. Launch/browsing and product patch port remain unverified. Active lock unchanged.')


def candidate_executable(work, data, state):
    """Read-only provenance gate; a partial app in a running output is not launchable."""
    if state['stage'] != 'built':
        raise ValueError('Candidate compilation has not completed; inspect the existing build log')
    pins = browser.lock()
    if state['prior_lock_commit'] != pins['chromium_commit']:
        raise ValueError('Active lock advanced; preserve candidate provenance and inspect')
    src = selected_source(work, state)
    output = src / state['output']
    if output.resolve() != output:
        raise ValueError('Candidate output contains a symlink; preserve and inspect')
    app = output / 'Chromium.app'
    executable = app / 'Contents/MacOS/Chromium'
    record = json.loads((output / 'project-l-candidate-build.json').read_text())
    expected = {'kind': 'candidate_unmodified_upstream_macos_baseline',
                'chromium_commit': data['chromium_commit'],
                'chromium_version': data['chromium_version'],
                'depot_tools_commit': pins['depot_tools_commit'],
                'architecture': 'arm64', 'component_build': True,
                'public_release': False, 'patches_applied': False,
                'app_path': str(app)}
    if not isinstance(record, dict) or any(type(record.get(k)) is not type(v) or record.get(k) != v for k, v in expected.items()):
        raise ValueError('Candidate build record differs from reviewed inputs')
    args = (ROOT / 'config/gn/macos-baseline.gn').read_text()
    if record.get('gn_args') != args or (output / 'args.gn').read_text() != args:
        raise ValueError('Candidate GN arguments changed; preserve and inspect')
    for path, field in [(executable, 'executable_sha256'), (src / 'DEPS', 'deps_sha256'),
                        (output / 'project-l-dependency-revisions.json', 'dependency_revisions_sha256')]:
        if browser.sha256_file(path) != record.get(field):
            raise ValueError('Candidate build provenance hash differs: ' + field)
    info = plistlib.loads((app / 'Contents/Info.plist').read_bytes())
    if (info.get('CFBundleIdentifier') != 'org.chromium.Chromium' or
            info.get('CFBundleExecutable') != 'Chromium' or
            info.get('CFBundleShortVersionString') != data['chromium_version'] or
            browser.run(['xcrun', 'lipo', '-archs', str(executable)], src, capture=True).strip() != 'arm64'):
        raise ValueError('Candidate app identity/version/architecture differs')
    return executable


def candidate_profile(work, data):
    profile = work / 'profiles' / ('engine-baseline-' + data['chromium_version'])
    if profile.resolve() != profile:
        raise ValueError('Candidate profile symlink refused; preserve existing data')
    marker = profile / '.project-l-profile.json'
    identity = {'schema_version': 1, 'purpose': 'isolated-engine-candidate-baseline',
                'chromium_commit': data['chromium_commit'], 'chromium_version': data['chromium_version']}
    if profile.exists():
        if not marker.is_file() or marker.is_symlink() or json.loads(marker.read_text()) != identity:
            raise ValueError('Refusing an unowned or different candidate profile; preserve it')
    else:
        profile.parent.mkdir(parents=True, exist_ok=True)
        profile.mkdir(mode=0o700)
        with marker.open('x') as stream:
            os.fchmod(stream.fileno(), 0o600)
            json.dump(identity, stream, indent=2); stream.write('\n')
    profile.chmod(0o700)
    return profile


def launch(work, data):
    state = validate_state(json.loads((work / STATE).read_text()), data)
    executable = candidate_executable(work, data, state)
    processes = subprocess.check_output(['ps', '-axo', 'command='], text=True)
    if any(line == str(executable) or line.startswith(str(executable) + ' ') for line in processes.splitlines()):
        raise ValueError('Candidate Chromium is already running; inspect its existing window')
    profile = candidate_profile(work, data)
    logs = work / 'logs'; logs.mkdir(exist_ok=True, mode=0o700)
    command = [str(executable), '--user-data-dir=' + str(profile),
               '--no-default-browser-check', 'https://example.com']
    with (logs / 'engine-candidate-launch.log').open('ab') as stream:
        os.fchmod(stream.fileno(), 0o600)
        process = subprocess.Popen(command, stdout=stream, stderr=subprocess.STDOUT,
                                   env=browser.environment(work), start_new_session=True)
    output = executable.parents[3]
    with tempfile.NamedTemporaryFile(mode='w', dir=output, prefix='project-l-candidate-launch.', delete=False) as stream:
        temporary = Path(stream.name)
        json.dump({'requested_utc': browser.now(), 'pid': process.pid,
                   'chromium_commit': data['chromium_commit'], 'command': command,
                   'window_verified': False, 'browsing_verified': False}, stream, indent=2)
        stream.write('\n'); stream.flush(); os.fsync(stream.fileno())
    temporary.replace(output / 'project-l-candidate-launch-request.json')
    print('Candidate launch requested with a separate owned profile. Inspect actual HTTPS rendering, chrome://version, private windows and security diagnostics; a process is not acceptance. Active lock unchanged.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['inspect', 'sync', 'build', 'launch'])
    parser.add_argument('--work', type=Path, default=Path.home() / 'project-l-work')
    parser.add_argument('--allow-downloads', action='store_true')
    parser.add_argument('--wait-for-sync', action='store_true',
                        help='Build only: wait for the current guarded sync lock, then revalidate state; never bypass a failed sync')
    args = parser.parse_args()
    try:
        if (platform.system(), platform.machine()) != ('Darwin', 'arm64'):
            raise ValueError('Candidate baseline requires native macOS arm64')
        if args.wait_for_sync and args.action != 'build':
            raise ValueError('--wait-for-sync applies only to the dependent baseline build')
        work, data = args.work.expanduser().resolve(), candidate()
        if args.action == 'inspect':
            print(json.dumps({'candidate': data, 'state': json.loads((work / STATE).read_text()) if (work / STATE).exists() else None}, indent=2))
        else:
            with operation_lock(work, wait=args.wait_for_sync):
                require_idle(work)
                if args.action == 'launch':
                    launch(work, data)
                else:
                    (sync if args.action == 'sync' else build)(work, data, args.allow_downloads)
        return 0
    except (OSError, ValueError, KeyError, subprocess.SubprocessError) as error:
        print('STOP: ' + str(error) + '. Preserve source/output and inspect the update state/log before resuming.', file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
