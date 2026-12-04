# PR299: native shell and workflow diagnostic

This package measures the unchanged public source at
`31b8cbe5ac1a390f503522f694f2d41180d099e7` with the exact binaries required by
its vendored verifier. It supplies no exception and changes no candidate file.
It is a source-validation diagnostic, not a change-admission receipt.

## Measured outcomes

| Observation | Result |
| --- | --- |
| Pinned ShellCheck over the verifier's 25 syntax projections | 22 verified, 3 failed |
| Complete native `shell_source.syntax` verdict, including closure | 22 not measured, 3 failed |
| Bounded YAML shape validation | All four verified |
| Workflow configuration verdict after existing closure rule | All four not measured |
| Pinned actionlint and the existing workflow fitness policy | Two verified, two failed |
| Existing shell closure | All 25 retain unknown execution closure |
| Static Bats inventory | 88 tests in 13 files; no Bats test executed here |
| Source preservation | HEAD, branch/detached state, index, tracked bytes and modes identical |

[measurement.json](measurement.json) retains each exact source hash, native
proof, graph uncertainty list, tool identity, Python identity and source-state
comparison. The producer's own truncation limits are preserved. The retained
graph is the [earlier exact-head graph](../../capture_admission/dependency/verify-work/verifier-out/graph-head-31b8cbe5ac1a.json);
every target's bytes were checked against its content hash before measurement.
The unchanged Python bundle modules were independently matched to the target
Git commit before import. No caller shell, workflow or broker operation ran.

### Pinned-tool refusals

| Source | Observed native diagnostic |
| --- | --- |
| `dev-tools/smoke/arcana-smoke.sh` | ShellCheck SC2034: unused loop variable `i` |
| `dev-tools/tests/sec0030-governance-witness-capture.bats` | ShellCheck SC2120: `run_capture_xtrace` forwards arguments but has no argument-bearing call in the syntax projection |
| `dev-tools/tests/sec0030-macos-native-contract.bats` | ShellCheck SC2034: unused `CLIENT` variable |
| `.github/workflows/graph-admission.yml` | actionlint rejects four `job.workflow_*` properties as absent from its context type |
| `.github/workflows/release.yml` | actionlint's ShellCheck reports SC2251 for a standalone negated pipeline followed by another command |

These are the actual pinned tools' findings on the candidate. They are not
labelled observed hosted-runtime failures. The earlier successful ordinary CI
used a different check scope. Its success does not override these separately
required checks; a new receipt using this tool environment must preserve these
failed verdicts.

The [focused failure review](failure-analysis.md) classifies the three lint
cleanups, the documented GitHub-context/tool-model gap and the reproduced
release-note rejection defect. It includes unapplied proposals and separate
probes; the candidate and the raw results above remain unchanged.
The four-file [proposed repair patch](proposed-repairs.patch) passes the
[recorded apply check](proposed-repairs-review.json) against the exact original
candidate. It requires a separate owning-component source/CI evaluation and
does not modify the signed bundle or its checker pins.

### What tools and a profile cannot close

The unchanged source has 25 shell entities with unresolved closure. In
`verify.py`, `v_shell_behavior` checks that uncertainty before consuming valid
process evidence, and `shell_source.syntax` preserves it even if both parsers
pass. The four workflows retain respectively 9, 1, 33 and 5 uncertainty items
for `ci.yml`, `graph-admission-call.yml`, `graph-admission.yml` and `release.yml`.
Their valid YAML shapes therefore do not produce verified configuration rows.

Both vendored `.cjs` files lack an attributed compiler project. The profile's
`synthetic_tsconfig` is used only after `type_project_of` selects a project.
At this source there is neither a root `tsconfig.json` nor a graph deployable
covering these files; nested compiler-project discovery explicitly excludes
the vendored bundle. Merely supplying `--tsc` or a synthetic root profile
cannot change that selection. Adding an actual root tooling project would be
a new source change requiring its own measurement. A legitimate such project
would explicitly include the two files, enable `allowJs` and `checkJs`, use
real TypeScript and Node declarations, and prove actual compiler membership;
this diagnostic does not create or validate that project.

The observed closure gaps require owning-component source/analysis work.
They cannot be replaced by a Cargo pass, a tool installation, or a profile
claim that the obligations are absent.

## Root full-suite inventory

The exact target has one Python file matching `test_*.py`:
`.github/graph-admission/tools/graph/test_source_input_contract.py`. The 13
Bats files form the existing `bats dev-tools/tests` suite. Four additional
documented synthetic suites are present under `dev-tools/aup-transition`:

```bash
python3 -B dev-tools/aup-transition/fault_drill/fault_drill.py --selftest
python3 -B dev-tools/aup-transition/cutover/drill.py --selftest
python3 -B dev-tools/aup-transition/rebuild/rebuild.py --selftest
python3 -B dev-tools/aup-transition/data_gate/consume_data_gate.py --selftest
```

The coordinator's `--selftest` delegates to the cutover drill and is not a
second independent suite. The bundle also contains upstream `--selftest`
entry points whose fixture trees are not vendored in this source: there are
no files under `.github/graph-admission/**/fixtures/`. Their absent scope must
remain explicit when qualifying a root full-suite command. This inventory
does not assert that any suite ran, that any suite covers every root entity,
or that the missing upstream batteries passed.

## Reproduction

Download the official assets named in [release-assets.json](release-assets.json),
verify their archive hashes, extract only the binaries into a private directory,
and verify the pinned executable hashes:

| Binary | Version | Required SHA-256 |
| --- | --- | --- |
| ShellCheck | 0.11.0 | `4da528ddb3a4d1b7b24a59d4e16eb2f5fd960f4bd9a3708a15baddbdf1d5a55b` |
| actionlint | 1.7.12 | `c872d6db8c6bf83a8eaa704fc93999f027d55dffbc63b8a6abdccb47df5f4cd4` |

With the source repository and exact target commit available, run from the
architecture repository:

```bash
python3 -B conformance/capture_profile/nonrust/measure.py \
  --repo /absolute/path/to/arcana-agent-system \
  --tools-bin /absolute/path/to/pinned-tools/bin \
  --graph conformance/capture_admission/dependency/verify-work/verifier-out/graph-head-31b8cbe5ac1a.json \
  --out /absolute/path/to/new/nonrust-measurement.json
```

The first harness attempt stopped before running any verifier because its
snapshot assumed a symbolic branch. The corrected runner also records detached
HEAD. That preparatory failure is retained in
[initial-runner-result.json](initial-runner-result.json).
