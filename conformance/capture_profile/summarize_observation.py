#!/usr/bin/env python3
"""Derive a bounded report from an already archived native observation.

This does not execute tests, rewrite a receipt, assign new native verdicts, or
infer semantic coverage from a full-suite fallback group. It refuses missing
root command markers and inconsistent source-preservation observations.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import re


def read(path):
    return json.loads(path.read_text())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def summarize(archive):
    car = read(archive / 'car.json')
    gate = read(archive / 'gate.json')
    measurement = read(archive / 'measurement.json')
    before = read(archive / 'source-before.json')
    after = read(archive / 'source-after.json')
    index = read(archive / 'artifact-index.json')
    assert before == after and measurement['source_unchanged']
    phases = {row['phase']: row for row in measurement['commands']}
    counts = Counter(row['verdict'] for row in car['verdicts'])
    counts = {key: counts[key] for key in ('verified', 'not_measured', 'failed')}
    verdicts = {row['entity']: row['verdict'] for row in car['verdicts']}
    assert len(verdicts) == len(car['verdicts'])

    root_entry = next(row for row in index['entries'] if row['original_relative_path'] ==
                      'verify-work/verifier-out/v-global-fallback-test-root.txt')
    root_ref = root_entry.get('retained_path') or root_entry['public_derived_ref']
    root = (archive / root_ref).read_text()
    starts = dict(re.findall(r'^ROOT_SUITE_BEGIN ([^:]+): (.+)$', root, re.M))
    ends = re.findall(r'^ROOT_SUITE_END ([^:]+): exit=(-?\d+) seconds=([0-9.]+)$', root, re.M)
    commands = [{'id': name, 'command': starts[name], 'exit_code': int(code),
                 'duration_seconds': float(duration)} for name, code, duration in ends]
    assert len(starts) == len(ends) == len({row['id'] for row in commands})
    by_command = {row['id']: row for row in commands}
    native_command_summary = next(json.loads(line) for line in root.splitlines()
                                  if line.startswith('{"command_exit_codes":'))
    assert native_command_summary['command_exit_codes'] == {
        row['id']: row['exit_code'] for row in commands}
    tap = re.findall(r'^(ok|not ok) (\d+) (.*)$', root, re.M)
    plans = re.findall(r'^1\.\.(\d+)$', root, re.M)
    assert len(plans) == 1 and len(tap) == int(plans[0])
    assert sorted(int(row[1]) for row in tap) == list(range(1, len(tap) + 1))
    skipped = sum(bool(re.search(r'#\s*skip\b', row[2], re.I)) for row in tap)
    python_counts = re.findall(r'^Ran (\d+) tests in [0-9.]+s$', root, re.M)
    assert len(python_counts) == 1

    groups = []
    kind_counts = defaultdict(Counter)
    kind_unknown = defaultdict(set)
    unknown_entities = set()
    failed_verifiers = []
    for verifier in car['verifiers']:
        ev = verifier.get('entity_verdicts', {})
        kind = verifier.get('kind', 'unspecified')
        kind_counts[kind].update(ev.values())
        for entity, verdict in ev.items():
            if verdict == 'not_measured':
                kind_unknown[kind].add(entity)
                unknown_entities.add(entity)
        if verifier['id'].startswith('v-global-fallback-test-'):
            groups.append({key: verifier[key] for key in
                           ('id', 'command', 'exit_code', 'duration_s', 'summary',
                            'timeout_seconds', 'entities', 'entity_verdicts')})
        if 'failed' in ev.values():
            failed_verifiers.append({'id': verifier['id'], 'kind': kind,
                                     'exit_code': verifier.get('exit_code'),
                                     'failed_entities': sorted(k for k, v in ev.items() if v == 'failed')})
    root_group = next(row for row in groups if row['id'] == 'v-global-fallback-test-root')
    broker_group = next(row for row in groups if row['id'] ==
                        'v-global-fallback-test-crates-credential-broker')
    rust_groups = [row for row in groups if row is not root_group]
    failed = {key for key, value in verdicts.items() if value == 'failed'}
    fallback_failed = {entity for row in groups for entity, value in
                       row['entity_verdicts'].items() if value == 'failed'}
    canaries = [{key: row[key] for key in ('id', 'summary', 'entity_verdicts') if key in row}
                for row in car['verifiers'] if row.get('kind') == 'canary']
    receipts = gate['receipts']
    assert len(receipts) == 1
    receipt = receipts[0]
    assert all(receipt['entity_counts'][key] == value for key, value in counts.items())
    return {
        'schema': 'MeasuredCaptureProfileSummary/v1',
        'evidence_class': 'Derived summary of retained native observations; no new test or admission decision.',
        'source': {'base': measurement['base'], 'head': measurement['head'], 'tree': before['tree'],
                   'tracked_files': len(before['tracked_files']),
                   'source_bytes_modes_head_index_unchanged': True,
                   'preservation': measurement['source_comparison']},
        'native_producer': {'receipt': 'car.json', 'receipt_sha256': sha(archive / 'car.json'),
                            'receipt_id': car['receipt_id'], 'exit_code': phases['verify']['exit_code'],
                            'admission': car['admission']['verdict'], 'entity_counts': counts,
                            'exemptions': car['exemptions'],
                            'duration_seconds': phases['verify']['duration_seconds']},
        'native_gate': {'result': 'gate.json', 'result_sha256': sha(archive / 'gate.json'),
                       'exit_code': phases['gate']['exit_code'], 'verdict': gate['verdict'],
                       'receipt_schema_verdict': receipt['schema_verdict'],
                       'receipt_bound': receipt['bound'], 'reason_codes': gate['reason_codes'],
                       'disabled_checks': gate['disabled_checks'],
                       'duration_seconds': phases['gate']['duration_seconds']},
        'full_suite_groups': {'total': len(groups), 'rust_groups': len(rust_groups),
                              'rust_verified': sum(row['exit_code'] == 0 for row in rust_groups),
                              'rust_failed': sum(row['exit_code'] != 0 for row in rust_groups),
                              'root_exit_code': root_group['exit_code'], 'groups': groups},
        'root_suite': {'output_ref': root_ref, 'output_classification': root_entry['retention'],
                       'original_output_sha256': root_entry['sha256'],
                       'declared_command_count': len(commands),
                       'successful_commands': sum(row['exit_code'] == 0 for row in commands),
                       'failed_commands': sum(row['exit_code'] != 0 for row in commands),
                       'commands': commands, 'native_command_summary': native_command_summary,
                       'python_source_input_contract_tests': {'run': int(python_counts[0]),
                          'command_exit_code': by_command['source-input-contract-unittest']['exit_code']},
                       'bats': {'planned': int(plans[0]), 'observed': len(tap),
                                'passed': sum(row[0] == 'ok' for row in tap) - skipped,
                                'failed': sum(row[0] == 'not ok' for row in tap), 'skipped': skipped,
                                'failed_rows': [{'number': int(n), 'name': name} for status, n, name in tap
                                                if status == 'not ok']},
                       'lifecycle_failure_excerpts': [line for line in root.splitlines()
                                                     if 'bind IPC socket: Operation not permitted' in line]},
        'failure_attribution': {'failed_entity_count': len(failed),
                                 'root_full_suite_entities': len(root_group['entities']),
                                 'broker_full_suite_entities': len(broker_group['entities']),
                                 'fallback_failed_union_equals_final_failed_entity_set': fallback_failed == failed,
                                 'failed_verifiers': failed_verifiers,
                                 'qualification': 'Group verdict attribution is not a count of independent bugs or semantic file coverage.'},
        'per_verifier_obligations': {
            'by_kind': {kind: {'entity_observations': dict(counter),
                              'unique_not_measured_entities': sorted(kind_unknown[kind])}
                        for kind, counter in kind_counts.items()},
            'unique_not_measured_entities': sorted(unknown_entities),
            'qualification': 'Observations overlap. Final failed dominates not_measured; zero aggregate not_measured does not close these obligations.'},
        'canary_observations': canaries,
        'archive': {'index': 'artifact-index.json', 'original_files': index['original_file_count'],
                    'raw_exact': index['raw_files_retained'],
                    'withheld_originals': index['originals_withheld_from_public_copy'],
                    'public_derived_views': len(index['public_derived_views']),
                    'classification': 'The one transient-host-filtered root log is a named derived view, not the original process stream. Original digests remain unchanged.'},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--archive', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    result = summarize(args.archive.resolve(strict=True))
    with args.out.open('x') as stream:
        stream.write(json.dumps(result, indent=2, ensure_ascii=False) + '\n')
    print(json.dumps({'entity_counts': result['native_producer']['entity_counts'],
                      'gate': result['native_gate']['verdict'],
                      'bats': result['root_suite']['bats'],
                      'unique_unknown_entities': len(result['per_verifier_obligations']['unique_not_measured_entities'])}))


if __name__ == '__main__':
    main()
