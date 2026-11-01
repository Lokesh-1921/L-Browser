#!/usr/bin/env python3
# Copyright 2026 Lokesh. Original contributions: all rights reserved.
"""Build/check an explicitly captured engine port without promoting the active pin."""
import argparse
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

import branding
import browser
import engine_update
import product

ROOT = Path(__file__).resolve().parents[1]
RECORD = 'project-l-candidate-product-build.json'


def write_record(output, data):
    destination = output / RECORD
    if destination.is_symlink():
        raise ValueError('Build record symlink refused')
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(mode='w', dir=output, prefix=RECORD + '.', delete=False) as stream:
            temporary = Path(stream.name)
            json.dump(data, stream, indent=2)
            stream.write('\n')
            stream.flush()
            os.fsync(stream.fileno())
        temporary.replace(destination)
    finally:
        if temporary and temporary.exists():
            temporary.unlink()


def reviewed_series(data, root=ROOT):
    folder = root / 'patches' / ('engine-' + data['chromium_version'])
    if folder.resolve() != folder:
        raise ValueError('Port series symlink refused')
    path = folder / 'series.json'
    if path.is_symlink():
        raise ValueError('Port series symlink refused')
    series = json.loads(path.read_text())
    if not isinstance(series, list) or not series:
        raise ValueError('Port series is empty or invalid')
    identity = branding.identity_hash(json.loads((root / 'config/product.json').read_text()))
    names = set()
    for entry in series:
        name = entry['file']
        if not isinstance(name, str) or not name or Path(name).name != name or name in names:
            raise ValueError('Unsafe or duplicate port patch path')
        names.add(name)
        patch = folder / name
        if (patch.is_symlink() or browser.sha256_file(patch) != entry['sha256'] or
                entry.get('identity_inputs_sha256') != identity or
                any(not re.fullmatch(r'[a-f0-9]{40}', entry.get(key, '')) for key in ('commit', 'tree'))):
            raise ValueError('Port patch hash, identity or history metadata differs')
    return path, series


def require_output_idle(output):
    processes = subprocess.check_output(['ps', '-axo', 'command='], text=True)
    if any(line.startswith(str(output) + os.sep) for line in processes.splitlines()):
        raise ValueError('An application/helper is using the candidate output; quit it normally before rebuilding')


def context(work, data):
    state = engine_update.read_state(work, data)
    if state['stage'] != 'built':
        raise ValueError('Complete the clean candidate build first')
    pins = browser.lock()
    if state['prior_lock_commit'] != pins['chromium_commit']:
        raise ValueError('Active pin changed; inspect the completed transition')
    # The baseline report is explicitly associated with this port, not inferred
    # from a process, an app directory or a successful source replay.
    evidence_path = ROOT / 'patches' / ('engine-' + data['chromium_version']) / 'baseline.json'
    if evidence_path.is_symlink():
        raise ValueError('Baseline evidence association symlink refused')
    evidence = json.loads(evidence_path.read_text())
    relative = evidence.get('report', '')
    if (evidence.get('schema_version') != 1 or not isinstance(relative, str) or
            len(Path(relative).parts) != 3 or Path(relative).parts[:2] != ('reports', 'verified') or
            Path(relative).suffix != '.json'):
        raise ValueError('Review the candidate baseline evidence association')
    report_path = ROOT / relative
    if report_path.resolve() != report_path:
        raise ValueError('Baseline evidence symlink refused')
    report = json.loads(report_path.read_text())
    if (report.get('baseline_basic_gate_accepted') is not True or
            any(report['build'].get(key) != value for key, value in
                [('chromium_commit', data['chromium_commit']),
                 ('chromium_version', data['chromium_version']),
                 ('architecture', 'arm64'),
                 ('depot_tools_commit', pins['depot_tools_commit'])])):
        raise ValueError('Observed clean baseline evidence differs from the candidate')
    src = work / 'chromium/src'
    path, series = reviewed_series(data)
    if browser.run(['git', 'branch', '--show-current'], src, capture=True).strip() != 'codex/l-browser-port-' + data['chromium_version']:
        raise ValueError('Select the recorded port branch without discarding local work')
    if browser.run(['git', 'status', '--porcelain'], src, capture=True).strip():
        raise ValueError('Port source has local changes; preserve and capture them first')
    product.validate_patch_history(src, {'chromium_commit': data['chromium_commit']}, series)
    if browser.sha256_file(work / 'chromium/.gclient') != state['gclient_sha256']:
        raise ValueError('gclient configuration changed')
    output = src / state['output']
    archive = src / (state['output'] + '-CleanCheckpoint')
    if output.resolve() != output or archive.resolve() != archive:
        raise ValueError('Output symlink refused')
    saved = json.loads((archive / 'project-l-baseline-preservation.json').read_text())
    if (saved.get('candidate_commit') != data['chromium_commit'] or
            saved.get('original_output') != str(output) or
            saved.get('preserved_output') != str(archive) or
            browser.sha256_file(archive / 'Chromium.app/Contents/MacOS/Chromium') != report['build']['executable_sha256'] or
            browser.sha256_file(src / 'DEPS') != report['build']['deps_sha256']):
        raise ValueError('Preserved baseline/source provenance differs')
    browser.workspace_state(work, pins)
    browser.validate_tools(work, pins, browser.environment(work))
    return src, output, path, series


def build(work, data):
    engine_update.require_idle(work)
    browser.guard(work, 'build')
    if shutil.disk_usage(work).free < 100 * 1024**3:
        raise ValueError('Port build policy needs100GiB free including headroom')
    src, output, manifest, series = context(work, data)
    require_output_idle(output)
    series_hash = browser.sha256_file(manifest)
    engine_update.clean_dependencies(work, src, browser.environment(work))
    args = (ROOT / 'config/gn/macos-product-dev.gn').read_text()
    (output / 'args.gn').write_text(args)
    started = browser.now()
    env = browser.environment(work)
    browser.run(['gn', 'gen', str(output.relative_to(src)), '--fail-on-unused-args'], src, env)
    browser.run(['gn', 'check', str(output.relative_to(src))], src, env)
    browser.run(['autoninja', '-C', str(output.relative_to(src)), '-j2', 'chrome'], src, env)
    _, _, current_manifest, current_series = context(work, data)
    if (browser.sha256_file(current_manifest) != series_hash or current_series != series or
            (output / 'args.gn').read_text() != args):
        raise ValueError('Port inputs changed during compilation; no success record written')
    configuration = product.product_config()
    executable = output / configuration['mac_app_name'] / 'Contents/MacOS' / configuration['display_name']
    info = plistlib.loads((executable.parents[1] / 'Info.plist').read_bytes())
    expected = {'CFBundleIdentifier': configuration['mac_development_bundle_id'],
                'CrProductDirName': configuration['mac_development_profile_directory_name'],
                'CFBundleShortVersionString': configuration['mac_short_version'],
                'CFBundleVersion': configuration['mac_bundle_version'],
                'ProjectLChromiumVersion': data['chromium_version']}
    if (any(info.get(key) != value for key, value in expected.items()) or
            browser.run(['xcrun', 'lipo', '-archs', str(executable)], src, capture=True).strip() != 'arm64'):
        raise ValueError('Candidate product identity/version/architecture differs')
    write_record(output, {'kind': 'candidate_native_product_not_promoted',
        'upstream_commit': data['chromium_commit'], 'native_head': series[-1]['commit'],
        'chromium_version': data['chromium_version'],
        'depot_tools_commit': browser.lock()['depot_tools_commit'],
        'deps_sha256': browser.sha256_file(src / 'DEPS'),
        'identity_inputs_sha256': branding.identity_hash(configuration),
        'native_tree': series[-1]['tree'], 'series_sha256': series_hash,
        'executable_sha256': browser.sha256_file(executable), 'gn_args': args,
        'started_utc': started, 'finished_utc': browser.now(), 'jobs': 2,
        'architecture': 'arm64', 'public_release': False, 'runtime_verified': False})
    print('Candidate product compiled/recorded; actual launch/regressions and pin promotion remain separate.')


def profile(work, data, test_label=None):
    if test_label is not None and (
            not isinstance(test_label, str) or not re.fullmatch(r'[a-z][a-z0-9-]{0,39}', test_label)):
        raise ValueError('Test profile label must be 1–40 lowercase letters/digits/hyphens, starting with a letter')
    name = 'engine-product-' + data['chromium_version']
    if test_label is not None:
        name += '-test-' + test_label
    path = work / 'profiles' / name
    marker = path / '.project-l-profile.json'
    expected = {'schema_version': 1, 'purpose': 'isolated-engine-product-candidate',
                'chromium_commit': data['chromium_commit'], 'chromium_version': data['chromium_version']}
    if test_label is not None:
        expected.update(purpose='isolated-engine-product-test', test_label=test_label)
    if path.resolve() != path:
        raise ValueError('Product candidate profile symlink refused')
    if path.exists():
        if not marker.is_file() or marker.is_symlink() or json.loads(marker.read_text()) != expected:
            raise ValueError('Unowned product candidate profile refused; preserve it')
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.mkdir(mode=0o700)
        with marker.open('x') as stream:
            os.fchmod(stream.fileno(), 0o600)
            json.dump(expected, stream, indent=2)
            stream.write('\n')
    path.chmod(0o700)
    return path


def test_stderr_file(work, test_label):
    if not isinstance(test_label, str) or not re.fullmatch(r'[a-z][a-z0-9-]{0,39}', test_label):
        raise ValueError('Diagnostic capture requires a bounded synthetic-test label')
    folder = work / 'logs'
    if folder.resolve() != folder:
        raise ValueError('Diagnostic log directory symlink refused')
    folder.mkdir(exist_ok=True, mode=0o700)
    with tempfile.NamedTemporaryFile(dir=folder, prefix='engine-port-test-' + test_label + '-',
                                     suffix='.stderr.log', delete=False) as stream:
        os.fchmod(stream.fileno(), 0o600)
        return Path(stream.name)


def compiled_context(work, data):
    """Validate compiled recovery bytes without launching or modifying a profile."""
    src, output, manifest, series = context(work, data)
    configuration = product.product_config()
    app = output / configuration['mac_app_name']
    executable = app / 'Contents/MacOS' / configuration['display_name']
    record_path = output / RECORD
    if record_path.is_symlink():
        raise ValueError('Candidate product build record symlink refused')
    record = json.loads(record_path.read_text())
    if not isinstance(record, dict):
        raise ValueError('Candidate product build record is not an object')
    args = (ROOT / 'config/gn/macos-product-dev.gn').read_text()
    expected = {'kind': 'candidate_native_product_not_promoted', 'upstream_commit': data['chromium_commit'],
                'native_head': series[-1]['commit'], 'native_tree': series[-1]['tree'],
                'series_sha256': browser.sha256_file(manifest),
                'identity_inputs_sha256': branding.identity_hash(configuration),
                'executable_sha256': browser.sha256_file(executable),
                'deps_sha256': browser.sha256_file(src / 'DEPS'),
                'chromium_version': data['chromium_version'], 'gn_args': args,
                'architecture': 'arm64', 'public_release': False}
    if (any(type(record.get(k)) is not type(v) or record.get(k) != v for k, v in expected.items()) or
            (output / 'args.gn').read_text() != args or
            browser.run(['xcrun', 'lipo', '-archs', str(executable)], src, capture=True).strip() != 'arm64'):
        raise ValueError('Candidate product build record or executable differs')
    return src, output, manifest, series, record


def launch(work, data, test_label=None, capture_test_stderr=False):
    if capture_test_stderr and test_label is None:
        raise ValueError('Diagnostic capture is restricted to separately marked synthetic profiles')
    engine_update.require_idle(work)
    src, output, manifest, series, record = compiled_context(work, data)
    configuration = product.product_config()
    app = output / configuration['mac_app_name']
    processes = subprocess.check_output(['ps', '-axo', 'command='], text=True)
    suffix = '/' + configuration['mac_app_name'] + '/Contents/MacOS/' + configuration['display_name']
    if any(suffix in line for line in processes.splitlines()):
        raise ValueError('L Browser is already running; inspect its existing window/profile before testing')
    owned = profile(work, data, test_label)
    log = work / 'logs/engine-port-launch.log'
    log.parent.mkdir(exist_ok=True, mode=0o700)
    command = ['/usr/bin/open', '-n', '-a', str(app)]
    if capture_test_stderr:
        diagnostic = test_stderr_file(work, test_label)
        command += ['--stderr', str(diagnostic)]
        print('Local synthetic-profile stderr file: ' + str(diagnostic))
    command += ['--args', '--user-data-dir=' + str(owned),
                '--no-default-browser-check', 'chrome://newtab/']
    with log.open('ab') as stream:
        os.fchmod(stream.fileno(), 0o600)
        subprocess.run(command, stdout=stream, stderr=subprocess.STDOUT,
                       env=browser.environment(work), check=True)
    print('Candidate product launch requested via Launch Services with owned profile. Verify actual window/version/path and regressions; no runtime pass or active-pin change recorded.')


def prepare_update(work, data, prior_data):
    """Record a new baseline transition from a validated existing product port."""
    engine_update.require_idle(work)
    if data['chromium_version'] == prior_data['chromium_version']:
        raise ValueError('Choose a different reviewed target candidate')
    report = browser.guard(work, 'build')
    if shutil.disk_usage(work).free < 120 * 1024**3:
        raise ValueError('Update planning needs120GiB free; preserve existing outputs')
    engine_update.check_candidate_sdk(report, data)
    src, output, manifest, series, record = compiled_context(work, prior_data)
    require_output_idle(output)
    state = {'schema_version': 1, 'candidate_commit': data['chromium_commit'],
             'candidate_version': data['chromium_version'],
             'branch': 'codex/engine-baseline-' + data['chromium_version'],
             'output': 'out/UpstreamArm64-' + data['chromium_version'],
             'prior_native_head': series[-1]['commit'],
             'prior_native_branch': 'codex/l-browser-port-' + prior_data['chromium_version'],
             'prior_lock_commit': browser.lock()['chromium_commit'],
             'gclient_sha256': browser.sha256_file(work / 'chromium/.gclient'),
             'stage': 'prepared', 'created_utc': browser.now(),
             'prior_candidate': {'version': prior_data['chromium_version'],
                                 'commit': prior_data['chromium_commit'],
                                 'product_record_sha256': browser.sha256_file(output / RECORD),
                                 'series_sha256': browser.sha256_file(manifest),
                                 'executable_sha256': record['executable_sha256']}}
    existing = engine_update.read_state(work, data, required=False)
    if existing is not None:
        if existing['stage'] != 'prepared' or any(
                existing.get(k) != state.get(k) for k in engine_update.recovery.IDENTITY_FIELDS):
            raise ValueError('Existing candidate transition differs or advanced; preserve it')
        print('Matching transition already prepared; no record changed.')
        return
    if (src / state['output']).exists() or (src / state['output']).is_symlink():
        raise ValueError('Unowned target output exists; preserve it')
    if subprocess.run(['git', 'show-ref', '--verify', '--quiet',
                       'refs/heads/' + state['branch']], cwd=src).returncode == 0:
        raise ValueError('Unowned target branch exists; preserve it')
    engine_update.write_state(work, state)
    print('Candidate recovery prepared from validated port. No source switch, fetch, sync, build, launch or pin promotion.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['inspect', 'build', 'launch', 'prepare-update'])
    parser.add_argument('--work', type=Path, default=Path.home() / 'project-l-work')
    parser.add_argument('--candidate-version', help='Explicit reviewed candidate version; no source or pin switch')
    parser.add_argument('--from-candidate-version', help='prepare-update only: validated predecessor port version')
    parser.add_argument('--test-profile', help='Launch only: separately marked synthetic-test profile label; never copies the existing profile')
    parser.add_argument('--capture-test-stderr', action='store_true', help='Launch only: owner-only local stderr file for a separately marked synthetic profile; never uploaded')
    args = parser.parse_args()
    try:
        if (args.from_candidate_version is not None) != (args.action == 'prepare-update'):
            raise ValueError('--from-candidate-version is required only for prepare-update')
        if args.action == 'prepare-update' and args.candidate_version is None:
            raise ValueError('prepare-update requires an explicit --candidate-version')
        if args.capture_test_stderr and (args.action != 'launch' or args.test_profile is None):
            raise ValueError('--capture-test-stderr requires launch and --test-profile')
        if args.test_profile is not None and args.action != 'launch':
            raise ValueError('--test-profile is for launch only')
        if (platform.system(), platform.machine()) != ('Darwin', 'arm64'):
            raise ValueError('Native macOS arm64 required')
        work, data = args.work.expanduser().resolve(), engine_update.candidate(args.candidate_version)
        if args.action == 'inspect':
            src, output, manifest, series = context(work, data)
            print(json.dumps({'candidate': data['chromium_version'], 'native_head': series[-1]['commit'],
                'patch_count': len(series), 'output': str(output), 'active_pin_unchanged': True,
                'build_record_present': (output / RECORD).is_file(),
                'meaning': 'source/provenance check only; inspect active process/log and actual build/runtime result'}, indent=2))
        else:
            with engine_update.operation_lock(work):
                if args.action == 'build':
                    build(work, data)
                elif args.action == 'prepare-update':
                    prepare_update(work, data, engine_update.candidate(args.from_candidate_version))
                else:
                    launch(work, data, args.test_profile, args.capture_test_stderr)
        return 0
    except (OSError, ValueError, KeyError, subprocess.SubprocessError) as error:
        print('STOP: ' + str(error) + '. Preserve source/output and inspect logs.', file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
