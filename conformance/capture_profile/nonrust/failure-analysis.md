# Classification of the five native refusals

This review preserves the [unchanged-source measurement](measurement.json).
Proposed repairs below were evaluated only in memory or in isolated, public
release-note fixtures. No candidate file, signed bundle, gate requirement or
tool pin was changed. The retained
[repair probes](repair-probes.json) and [probe runner](probe_repairs.py)
separate these experiments from the actual candidate's results.

## Findings and owning-component repair

| Source and finding | Classification | Concrete repair path |
| --- | --- | --- |
| `dev-tools/smoke/arcana-smoke.sh`, SC2034 | Unused loop binding; no observed polling failure | Use the existing local `i` as the counter in a 50-iteration Bash arithmetic loop. This preserves the count and delay while removing the external `seq` dependency. |
| `dev-tools/tests/sec0030-governance-witness-capture.bats`, SC2120 | Unused optional forwarding in a test helper; no observed credential-handling failure | Remove only the outer `"$@"` forwarding in `run_capture_xtrace`, which has one current call and receives no arguments. Keep the four fixed arguments, child shift, child xtrace and all assertions. |
| `dev-tools/tests/sec0030-macos-native-contract.bats`, SC2034 | Unused `CLIENT` constant; no observed platform failure | Remove the unreferenced path assignment. All existing probe/server assertions remain. |
| `.github/workflows/graph-admission.yml`, four `job.workflow_*` errors | Pinned actionlint context-table gap | Preserve the correct job identity expressions. The owning checker/program needs a reviewed context-model update, new binary binding and bundle qualification. |
| `.github/workflows/release.yml`, SC2251 | Reproduced failure to enforce the intended release-note rejection | Replace the standalone negated pipeline with an explicit rejecting conditional. Validate clean, forbidden, recognized-advisory and large-input cases under the same patterns. |

### Three shell lint repairs

The [reviewable patch](proposed-repairs.patch) contains the three small source
cleanups and the release-note guard correction described below. The
[patch review](proposed-repairs-review.json) binds all four original/proposed
file hashes to `31b8cbe5` and records successful `git apply --check` without
applying it. It is a proposed separate owning-component repair requiring its
own native checks and CI; it does not enlarge PR299's measured content.

The three shell changes preserve the behavior of the current callers. Native
ShellCheck verifies each proposed source. The
full `shell_source.syntax` function still returns `not_measured` for each,
because its existing execution-closure uncertainty remains. No fixture
behavior or complete test-suite pass is claimed from this lint observation.

SC2120 is not explained away as a Bats projection defect. The source really
forwards optional helper arguments while the only current caller supplies none:

```bash
run_capture_xtrace
```

Removing the outer forwarding preserves that currently exercised call. It
does not assert that future argument-bearing calls would be compatible. The
inner child-shell `"$@"` after its existing `shift 4` remains intact.

### Workflow identity is a documented platform feature

The current official [GitHub job-context reference](https://docs.github.com/en/actions/reference/workflows-and-actions/contexts#job-context)
documents all four properties and distinguishes the executing reusable
workflow from its caller. They are unavailable on GitHub Enterprise Server.
The same statements are present in the
[pinned primary documentation source](https://github.com/github/docs/blob/28d27064d49fe856efee59fbaa017c0c0d4aa2ff/content/actions/reference/workflows-and-actions/contexts.md),
blob `065688ade7244858e6d766b4900c0b3d47f5090d`.

The observed actionlint 1.7.12 diagnostic lists a `job` object containing
check-run, container, services and status fields but lacks these documented
workflow fields. The [source lookup record](failure-source-review.json)
also records that the latest public release API still returned 1.7.12. This
review therefore does not promise that installing an available newer release
will fix the gap. Replacing `job.*` with `github.*` would lose the deliberate
caller/callee distinction in the admission workflow and is not an equivalent
repair. The refusal stays in force until its owning checker is qualified.

A separate, currently inactive integration issue is visible in source:
the Agent System caller invokes its vendored workflow locally, while the
StageEvidence current-evaluator branch in `admit_change.py` expects the
executing workflow repository to be the upstream program repository. The
workflow only supplies this evaluator tuple when `stage_evidence_path` is
nonempty; that input defaults to empty and the current caller does not set it.
This source mismatch is a prerequisite for adopting that optional route,
not a newly observed failure of the current PR299 receipt-missing route.

### Release-note rejection was bypassed by shell control flow

The unchanged extraction block contains:

```bash
! grep -nE '\b[A-Z]{2,8}-[0-9]{4}\b' "$notes" \
  | grep -vE '\b(RUSTSEC|GHSA|CVE)-' \
  | grep -q .
cat "$notes"
```

In a shell with `set -euo pipefail`, a false status from that negated
pipeline does not terminate the script. The following `cat` succeeds and
becomes the script's final status. The isolated probe executed the exact
extraction block using only `awk`, `grep`, `cat` and temporary synthetic
`CHANGELOG.md` data. No release, upload, signing or service action ran.

| Input | Original block exit | Proposed conditional exit |
| --- | --- | --- |
| Ordinary release notes | 0 | 0 |
| Forbidden identifier | 0; identifier printed | 1; rejected |
| Recognized public advisory | 0 | 0 |
| Public advisory and internal identifier on one line | 0 | 0 |
| 5,000 lines with forbidden identifiers | 0; identifiers printed | 1; rejected |

The proposed block in [repair-probes.json](repair-probes.json) uses an explicit
per-line Bash conditional with the same two patterns. It avoids a short-circuit
`grep -q` pipeline and its separate SIGPIPE/pipefail ambiguity. The existing
whole-line public-advisory exception is preserved; it remains a policy limit,
not a newly endorsed allowance. These bounded probes support an owning-component
repair proposal, not a new receipt for the unchanged source. This change
corrects behavior: forbidden notes that the old block printed with exit 0 are
rejected before output. It is not described as a behavior-neutral cleanup.

## Public-data and evidence review

The raw reports contain public source projections and static diagnostics only.
The sole token-shaped marker is the already-public
`github_pat_SYNTHETIC_DO_NOT_LOG` test sentinel. Two source string literals
mention a private-key header, but no key block, generated key or runtime
credential is retained. Analyzer subprocesses received a cleared environment
containing only the explicit tool path, locale and Python bytecode setting.

The original 25-shell/four-workflow measurement remains unchanged. Its source
snapshot proves exact HEAD, Git index, tracked bytes and modes before and after
measurement. Proposed in-memory repairs do not replace any adverse observation.
