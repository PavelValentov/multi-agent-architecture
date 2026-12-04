#!/usr/bin/env python3
"""Read-only exact-range graph diagnostic with a public host label."""
import argparse
import hashlib
import json
import os
import re
import stat
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--repo', type=Path, required=True)
parser.add_argument('--output', type=Path, required=True)
parser.add_argument('--base', required=True)
parser.add_argument('--head', required=True)
parser.add_argument('--host-label', required=True)
args = parser.parse_args()
REPO = args.repo.resolve()
OUT = args.output.resolve()
BASE = args.base
HEAD = args.head
HOST_LABEL = args.host_label
BUNDLE = REPO / '.github/graph-admission'
ENV = {
    'PATH': '/usr/local/bin:/usr/bin:/bin',
    'LANG': 'C.UTF-8',
    'LC_ALL': 'C.UTF-8',
    'PYTHONDONTWRITEBYTECODE': '1',
    'PYTHONNOUSERSITE': '1',
    'GIT_OPTIONAL_LOCKS': '0',
    'GIT_CONFIG_NOSYSTEM': '1',
    'GIT_CONFIG_GLOBAL': '/dev/null',
    'GIT_TERMINAL_PROMPT': '0',
    'GIT_ASKPASS': '/bin/false',
    'SSH_ASKPASS': '/bin/false',
}


def now():
    return datetime.now(timezone.utc).isoformat()


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def save(name, doc):
    (OUT / name).write_text(json.dumps(doc, ensure_ascii=False, indent=2) + '\n')


def git(*argv, check=True):
    result = subprocess.run(['git', '-c', 'core.fsmonitor=false', *argv], cwd=REPO,
                            env=ENV, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if check and result.returncode:
        raise RuntimeError(f'Git read failed: {argv!r}: {result.stderr.decode(errors="replace")}')
    return result


def snapshot():
    listing = git('ls-files', '--stage', '-z').stdout
    index_rel = git('rev-parse', '--git-path', 'index').stdout.decode().strip()
    index = Path(index_rel)
    if not index.is_absolute():
        index = REPO / index
    entries = []
    for row in listing.split(b'\0'):
        if not row:
            continue
        metadata, name = row.split(b'\t', 1)
        rel = os.fsdecode(name)
        target = REPO / rel
        info = target.lstat()
        if stat.S_ISREG(info.st_mode):
            raw = target.read_bytes()
            kind = 'regular'
        elif stat.S_ISLNK(info.st_mode):
            raw = os.fsencode(os.readlink(target))
            kind = 'symlink'
        else:
            raise RuntimeError(f'Unsupported tracked filesystem object: {rel}')
        entries.append({'path': rel, 'index_entry': metadata.decode(), 'kind': kind,
                        'mode': stat.S_IMODE(info.st_mode), 'bytes': len(raw), 'sha256': sha(raw)})
    raw_entries = json.dumps(entries, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()
    index_raw = index.read_bytes()
    return {
        'captured_at_utc': now(),
        'head': git('rev-parse', '--verify', 'HEAD').stdout.decode().strip(),
        'symbolic_ref': git('symbolic-ref', '-q', 'HEAD', check=False).stdout.decode().strip(),
        'status_porcelain_z': git('status', '--porcelain=v1', '-z', '--untracked-files=all').stdout.decode(),
        'index_sha256': sha(index_raw), 'index_bytes': len(index_raw),
        'tracked_listing_sha256': sha(listing), 'tracked_entries_sha256': sha(raw_entries),
        'tracked_count': len(entries), 'tracked_entries': entries,
    }


def run_record(name, argv):
    started = now()
    tick = time.monotonic()
    with (OUT / f'{name}.stdout').open('wb') as stdout, (OUT / f'{name}.stderr').open('wb') as stderr:
        result = subprocess.run(argv, cwd=REPO, env=ENV, stdout=stdout, stderr=stderr)
    record = {'argv': argv, 'cwd': str(REPO), 'environment': ENV,
              'started_at_utc': started, 'finished_at_utc': now(),
              'elapsed_seconds': round(time.monotonic() - tick, 3), 'exit_code': result.returncode}
    for stream in ('stdout', 'stderr'):
        path = OUT / f'{name}.{stream}'
        raw = path.read_bytes()
        record[stream] = {'path': path.name, 'bytes': len(raw), 'sha256': sha(raw)}
    save(f'{name}-command.json', record)
    print(json.dumps({'phase': name, 'exit_code': result.returncode,
                      'elapsed_seconds': record['elapsed_seconds']}), flush=True)
    return record


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    before = snapshot()
    save('source-before.json', before)
    if before['head'] != BASE or before['symbolic_ref'] != 'refs/heads/main' or before['status_porcelain_z']:
        raise RuntimeError('Expected unchanged clean main checkout before diagnostic')
    tree_paths = git('ls-tree', '-r', '--name-only', HEAD).stdout.decode().splitlines()
    forbidden_auto_inputs = [p for p in tree_paths if p == '.arcana/verify.json'
                             or re.match(r'^packages/[^/]+/tsconfig\.json$', p)
                             or p.endswith('/package.json') or p == 'package.json'
                             or p.endswith('.prisma')]
    expected_tool_blobs = {
        'tools/graph/verify.py': '4709692a4e329d01f5d0a5ce0026c49823dfcdd5',
        'tools/graph/admit_change.py': '64cfc8e1b676bdbb2a036093ceedda0c6c61494b',
        'tools/graph/build_graph.py': 'db91eee1dff26ef718c214e20faa01fc3b46977c',
        'BUNDLE.json': 'a51aafc6bf8804ed56953f3ffbd1e02daa45b73f',
    }
    tools = {}
    for rel, expected in expected_tool_blobs.items():
        path = BUNDLE / rel
        raw = path.read_bytes()
        oid = hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()
        tools[rel] = {'git_blob': oid, 'sha256': sha(raw), 'matches_pinned_source': oid == expected}
    preflight = {'base': BASE, 'head': HEAD,
                 'head_tree': git('rev-parse', HEAD + '^{tree}').stdout.decode().strip(),
                 'forbidden_automatic_build_inputs': forbidden_auto_inputs,
                 'tools': tools, 'profile_supplied': False, 'selected_verifiers': [],
                 'producer_host_label': HOST_LABEL,
                 'measurement_entrypoint_sha256': sha(Path(__file__).read_bytes()),
                 'measurement_entrypoint_argv': sys.argv,
                 'credential_environment_inherited': False,
                 'explanation': 'Source inspection: different HEAD is git-archived into supplied scratch; '
                                'no automatic TypeScript/Prisma build inputs or selected/full-test profile.'}
    save('preflight.json', preflight)
    if forbidden_auto_inputs or not all(x['matches_pinned_source'] for x in tools.values()):
        raise RuntimeError('Automatic build inputs or mismatched pinned tools require further inspection')
    ancestry = git('merge-base', '--is-ancestor', BASE, HEAD, check=False)
    save('range-ancestry.json', {
        'argv': ['git', 'merge-base', '--is-ancestor', BASE, HEAD],
        'exit_code': ancestry.returncode,
        'stdout': ancestry.stdout.decode(), 'stderr': ancestry.stderr.decode(),
        'shallow_repository': git('rev-parse', '--is-shallow-repository').stdout.decode().strip(),
        'merge_base': git('merge-base', BASE, HEAD, check=False).stdout.decode().strip(),
    })
    if ancestry.returncode:
        raise RuntimeError('Exact range ancestry must be available before admission measurement')
    commands = []
    failure = None
    try:
        commands.append(run_record('verify', [sys.executable, '-B', str(BUNDLE / 'tools/graph/verify.py'),
            '--repo', str(REPO), '--diff', BASE + '..' + HEAD, '--graph', 'auto',
            '--workdir', str(OUT / 'verify-work'), '--out', str(OUT / 'car.json'),
            '--host-label', HOST_LABEL, '--json']))
        commands.append(run_record('gate', [sys.executable, '-B', str(BUNDLE / 'tools/graph/admit_change.py'),
            'gate', '--repo', str(REPO), '--repo-name', 'Arcanada-one/arcana-agent-system',
            '--range', BASE + '..' + HEAD, '--receipt', str(OUT / 'car.json'),
            '--workdir', str(OUT / 'gate-work'), '--out', str(OUT / 'gate.json'), '--json']))
    except BaseException as exc:
        failure = repr(exc)
        raise
    finally:
        after = snapshot()
        save('source-after.json', after)
        checked = ('head', 'symbolic_ref', 'status_porcelain_z', 'index_sha256', 'index_bytes',
                   'tracked_listing_sha256', 'tracked_entries_sha256', 'tracked_count')
        comparison = {key: before[key] == after[key] for key in checked}
        result = {'base': BASE, 'head': HEAD, 'commands': commands,
                  'source_unchanged': all(comparison.values()), 'source_comparison': comparison,
                  'exception': failure, 'completed_at_utc': now()}
        save('diagnostic-result.json', result)
        print(json.dumps({'source_unchanged': result['source_unchanged'], 'comparison': comparison}), flush=True)


if __name__ == '__main__':
    main()
