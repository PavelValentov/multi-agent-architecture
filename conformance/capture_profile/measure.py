#!/usr/bin/env python3
"""Measure an explicit profile with the unchanged public producer and gate.

The command is a local diagnostic. It never rewrites a receipt, introduces an
exemption, changes source, or promotes a component observation to task authority.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import stat
import subprocess
import sys
import time


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def now():
    return datetime.now(timezone.utc).isoformat()


def write(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + '\n')


def git(repo, env, *args, check=True):
    return subprocess.run(['git', '-c', 'core.fsmonitor=false', *args], cwd=repo,
                          env=env, capture_output=True, check=check, timeout=60)


def snapshot(repo, env):
    listing = git(repo, env, 'ls-files', '--stage', '-z').stdout
    entries = []
    for row in listing.split(b'\0'):
        if not row:
            continue
        entry, name = row.split(b'\t', 1)
        rel = os.fsdecode(name)
        path = repo / rel
        info = path.lstat()
        if stat.S_ISREG(info.st_mode):
            raw = path.read_bytes()
        elif stat.S_ISLNK(info.st_mode):
            raw = os.fsencode(os.readlink(path))
        else:
            raise ValueError('unsupported tracked path: ' + rel)
        entries.append({'path': rel, 'index': entry.decode(), 'mode': stat.S_IMODE(info.st_mode),
                        'bytes': len(raw), 'sha256': digest(raw)})
    index = Path(git(repo, env, 'rev-parse', '--git-path', 'index').stdout.decode().strip())
    if not index.is_absolute():
        index = repo / index
    return {
        'head': git(repo, env, 'rev-parse', 'HEAD').stdout.decode().strip(),
        'tree': git(repo, env, 'rev-parse', 'HEAD^{tree}').stdout.decode().strip(),
        'symbolic_ref': git(repo, env, 'symbolic-ref', '-q', 'HEAD', check=False).stdout.decode().strip(),
        'status': git(repo, env, 'status', '--porcelain=v1', '-z', '--untracked-files=all').stdout.decode(),
        'index_sha256': digest(index.read_bytes()), 'listing_sha256': digest(listing),
        'tracked_files': entries,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--profile', type=Path, required=True)
    parser.add_argument('--toolchain', type=Path, required=True)
    parser.add_argument('--cargo-home', type=Path, required=True)
    parser.add_argument('--tool-bin', type=Path, action='append', default=[])
    parser.add_argument('--canary', type=Path, action='append', default=[])
    parser.add_argument('--base', default='6df7a605e608c68e031e5d11323b29e70058c4bf')
    parser.add_argument('--head', default='31b8cbe5ac1a390f503522f694f2d41180d099e7')
    parser.add_argument('--host-label', default='public-capture-profile')
    args = parser.parse_args()
    repo = args.repo.resolve(strict=True)
    output = args.output.resolve()
    if output == repo or repo in output.parents:
        raise ValueError('diagnostic output must be outside the source checkout')
    output.mkdir(parents=True, exist_ok=False)
    profile = args.profile.resolve(strict=True)
    toolchain = args.toolchain.resolve(strict=True)
    paths = [str(toolchain / 'bin'), str(Path(sys.executable).parent)]
    paths.extend(str(p.resolve(strict=True)) for p in args.tool_bin)
    paths.extend(['/usr/local/bin', '/usr/bin', '/bin'])
    env = {
        'PATH': ':'.join(paths), 'LANG': 'C.UTF-8', 'LC_ALL': 'C.UTF-8',
        'CARGO_HOME': str(args.cargo_home.resolve(strict=True)),
        'CARGO_TARGET_DIR': str(repo / 'target'), 'CARGO_BUILD_JOBS': '2',
        'CARGO_INCREMENTAL': '0', 'CARGO_PROFILE_DEV_DEBUG': '0', 'CARGO_PROFILE_TEST_DEBUG': '0',
        'CARGO_NET_OFFLINE': 'true', 'RUST_BACKTRACE': '1',
        'PYTHONDONTWRITEBYTECODE': '1', 'PYTHONNOUSERSITE': '1',
        'GIT_OPTIONAL_LOCKS': '0', 'GIT_CONFIG_NOSYSTEM': '1',
        'GIT_CONFIG_GLOBAL': '/dev/null', 'GIT_TERMINAL_PROMPT': '0',
        'GIT_ASKPASS': '/bin/false', 'SSH_ASKPASS': '/bin/false',
        'XDG_CONFIG_HOME': str(output / 'xdg-config'),
        'XDG_DATA_HOME': str(output / 'xdg-data'),
        'XDG_STATE_HOME': str(output / 'xdg-state'),
        'XDG_CACHE_HOME': str(output / 'xdg-cache'),
    }
    before = snapshot(repo, env)
    write(output / 'source-before.json', before)
    if before['head'] != args.head or before['status']:
        raise ValueError('the exact clean candidate must be checked out for Git-dependent suites')
    git(repo, env, 'merge-base', '--is-ancestor', args.base, args.head)
    bundle = repo / '.github/graph-admission'
    inputs = {}
    for label, path in [('driver', Path(__file__)), ('profile', profile),
                        ('root_suite', profile.parent / 'root_suite.py'),
                        ('bundle_manifest', bundle / 'BUNDLE.json'),
                        ('producer', bundle / 'tools/graph/verify.py'),
                        ('gate', bundle / 'tools/graph/admit_change.py'),
                        ('cargo', toolchain / 'bin/cargo'), ('rustc', toolchain / 'bin/rustc')]:
        raw = path.read_bytes()
        inputs[label] = {'path': str(path), 'bytes': len(raw), 'sha256': digest(raw)}
    write(output / 'preflight.json', {'schema': 'CaptureProfileMeasurement/v1', 'base': args.base,
          'head': args.head, 'head_tree': before['tree'], 'inputs': inputs,
          'environment': env, 'profile': json.loads(profile.read_text()),
          'canary_paths': [str(p.resolve()) for p in args.canary],
          'credential_environment_inherited': False, 'native_suites_execute_now': True,
          'statement': 'Explicit diagnostic profile; no exemption or affirmative admission supplied.'})
    commands = []
    error = None
    try:
        verify = [sys.executable, '-B', str(bundle / 'tools/graph/verify.py'), '--repo', str(repo),
                  '--diff', args.base + '..' + args.head, '--graph', 'auto', '--profile', str(profile),
                  '--workdir', str(output / 'verify-work'), '--out', str(output / 'car.json'),
                  '--host-label', args.host_label, '--json']
        for canary in args.canary:
            verify.extend(['--canary', str(canary.resolve(strict=True))])
        gate = [sys.executable, '-B', str(bundle / 'tools/graph/admit_change.py'), 'gate',
                '--repo', str(repo), '--repo-name', 'Arcanada-one/arcana-agent-system',
                '--range', args.base + '..' + args.head, '--receipt', str(output / 'car.json'),
                '--workdir', str(output / 'gate-work'), '--out', str(output / 'gate.json'), '--json']
        for name, argv in [('verify', verify), ('gate', gate)]:
            started, tick = now(), time.monotonic()
            with (output / (name + '.stdout')).open('wb') as stdout, (output / (name + '.stderr')).open('wb') as stderr:
                proc = subprocess.run(argv, cwd=repo, env=env, stdout=stdout, stderr=stderr, timeout=16000)
            command = {'phase': name, 'argv': argv, 'cwd': str(repo), 'started_at_utc': started,
                       'finished_at_utc': now(), 'duration_seconds': round(time.monotonic() - tick, 3),
                       'exit_code': proc.returncode, 'streams': {}}
            for stream in ('stdout', 'stderr'):
                path = output / (name + '.' + stream)
                raw = path.read_bytes()
                command['streams'][stream] = {'path': path.name, 'bytes': len(raw), 'sha256': digest(raw)}
            write(output / (name + '-command.json'), command)
            commands.append(command)
            print(json.dumps({k: command[k] for k in ('phase', 'exit_code', 'duration_seconds')}), flush=True)
            if name == 'verify' and not (output / 'car.json').exists():
                break
    except BaseException as exc:
        error = repr(exc)
        raise
    finally:
        after = snapshot(repo, env)
        write(output / 'source-after.json', after)
        comparison = {k: before[k] == after[k] for k in before}
        result = {'base': args.base, 'head': args.head, 'commands': commands,
                  'source_unchanged': all(comparison.values()), 'source_comparison': comparison,
                  'error': error, 'finished_at_utc': now()}
        write(output / 'measurement.json', result)
        print(json.dumps({'source_unchanged': result['source_unchanged']}), flush=True)
        if not result['source_unchanged']:
            raise RuntimeError('source state changed; retain the diagnostic and investigate')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
