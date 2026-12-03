# Read-only acceptance and task-identity adoption

**Evidence recorded:** 3 December 2026, UTC.
**Evidence classes:** pinned public-source review, native component execution,
local deterministic assessment and verified publication of an upstream draft.
**Integrated status:** R1 remains open at producer/reader agreement, authenticated
task-run authority and actual task acceptance. No accepted live task or deployed
runtime is asserted by this result.

This step continues the [candidate and identity follow-up](CANDIDATE-AND-IDENTITY-2026-12-03.md).
It measures the selected read-only scenario's real runtime boundaries, adds a
finite result assessor and carries the already tested identity guard into a
reviewable upstream change. The [roadmap](../../ROADMAP.md) records each bounded
deliverable separately from the integrated R1 gate.

## 1. Source and proposal state

The public Agent System main was rechecked as
`6df7a605e608c68e031e5d11323b29e70058c4bf`, tree
`73fb41af7e5ae6da1094fd854550e06741a4c799`. The architecture repository started
this step at `c3fdd975d78e33c2fd3a3c0efa922df9d6668aff`. The single upstream
checkout remains on clean `main`; native source mutations were serialized and
restored before publication.

The [proposal-overlap review](../integration/read-only-acceptance.md#4-existing-proposals-checked-for-overlap)
inspected the eight open nondependency proposals present before this step's
new draft, within an inventory of 21 open PRs. Their changed-file lists contain
no repair of the CLI's effect expectation or public run composition, and no
change to its private work-item prompt. PR273 remains the existing strict-reader
candidate. This bounded review does not exclude unseen branches or private
implementations and does not establish acceptance of that reader profile.

## 2. Native read-only characterization

The [new native harness](../../conformance/read_only/README.md) links the unchanged
CLI/core libraries from the original workspace and lockfile under official
Rust/Cargo 1.89.0. Only the model connector is scripted. The actual driver,
capability cascade, built-in tools, audit path, effect snapshots and verdict run
on disposable synthetic workspaces. The harness uses a public component seam,
without invoking or bypassing the blocked admitted-work-item path.

All **eleven** declared observations match; all **seven** original `run_effect`
tests pass. The [machine report](../../conformance/read_only/results-2026-12-03.json)
retains exact inputs, source/build identities, observed tool counts, audit events,
configured and dispatched prompts, protected-file hashes and final-output bytes.

| Control | Actual native observation | Consequence for the selected task |
| --- | --- | --- |
| Read with `ReadOnly` | `Completed`, unchanged source and retained output | Positive component control |
| Same read with `Artefact` | `NoEffect`, unchanged source | Legacy artifact expectation remains distinct |
| Write with `ReadOnly` | `Completed`, protected source changed | That expectation is not a source-write prohibition |
| Same write with `Artefact` | `Completed`, source changed | Artifact-producing positive control |
| Shell write with `ReadOnly` | `Completed`, protected source changed, `effect.writes: []` | Named mutating-tool counts alone do not account for effects |
| Real incomplete snapshots under both expectations | `Completed`, `tree_changed: null` | Driver completion does not establish complete measurement |
| Explicit read/grep allowlist, read call | `Completed`, unchanged source | Existing policy mechanism can permit the selected read |
| Same allowlist, write/bash/edit attempts | Three `PermissionDenied` results, zero executed calls | Each valid mutation call is denied before tool dispatch |

### A real unknown observation

The incomplete controls create one auxiliary filename with a non-UTF-8 byte
before both snapshots. The actual native walker marks both snapshots incomplete;
no measurement field is overwritten. The declared `README.md` stays present and
its independent before/after hashes match. This shows why a complete observation
of one selected file does not establish a complete native-tree observation.

The native snapshot excludes `.git`, `.arcana` and ignored files and hashes
symlink target strings. The harness separately records its fixture-workspace
files, including denial evidence in `.arcana`, without widening the native
measurement's scope. Before/after equality also cannot prove absence of every
transient write. These limits are explicit inputs to result assessment.

### What was actually retained

Eight cases return the same predeclared 52-byte assessment; the harness retains
those exact bytes outside the protected workspace. The three policy denials
return no final assessment. Output identity is a separate observation from
source integrity: the same text accompanies both valid reads and adverse writes.
Its hash does not certify the truth or quality of arbitrary prose.

The explicit allowlist is a synthetic legacy binding supplied to the real
component verifier. It establishes the observed policy mechanism only. An
accepted producer/profile mapping and current task authority are still required
before using that policy in the integrated task.

## 3. Separate deterministic result assessment

[scripts/assess_read_only_result.py](../../scripts/assess_read_only_result.py)
reads a retained native case, a separately declared finite criteria file and
the actual retained output file. It emits a redacted JSON assessment to stdout.
It neither mutates a task nor calls a model or service.

The criteria require the recorded source/manifest identities, read-only
expectation, completed run, reconciled executed-tool ledger limited to read/grep,
complete unchanged native measurement, complete coverage of the declared
protected files, and exact expected output bytes. Known violations yield
`refused`; otherwise missing or inconsistent required evidence yields
`unmeasured`. Only satisfaction of all these finite criteria yields `satisfied`.
A known violation is retained even if another criterion is unknown.

The [example and retained assessments](../../examples/read-only-acceptance/README.md)
show this distinction on the native corpus: **2 satisfied, 8 refused and
1 unmeasured**, matching all eleven predeclared assessment expectations.
The assessor verifies provided
records and bytes; report provenance is caller-supplied and unauthenticated.
`task_acceptance`, `authority`, `semantic_claims` and `capability_enforcement`
remain `not_assessed`. A deterministic local result cannot promote itself into
an accepted Arcanada task or a preventive access-control guarantee.

The owning runtime can reuse its existing bound read/grep allowlist once the
producer/profile binding is accepted. A second policy engine is not required
by this result. The remaining [integration work](../integration/read-only-acceptance.md#3-minimum-acceptance-controls-and-owning-component-changes)
is an expectation-aware work-item prompt, effective policy, exact output capture,
explicit evidence sink and actual owner acceptance. Private prompt construction
and post-snapshot work-item receipt/trace writes remain source-reviewed here;
the component probe did not execute that admitted path.

## 4. Identity guard proposed upstream

[Draft PR #298](https://github.com/Arcanada-one/arcana-agent-system/pull/298)
contains the same previously tested six-line identity guard, one native regression
and the required Unreleased changelog entry. It refuses a successful response
for another task as `WORK_ITEM_IDENTITY_MISMATCH` before logging the row, using
its contract or requesting readiness.

The [adoption runner](../../conformance/task_identity/adoption/README.md) first
adds only the regression to the original implementation. The real CLI reaches
its old `CONTRACT_AUTHORITY_UNAVAILABLE` continuation, so the new early-refusal
assertion fails: **0 passed, 1 failed, 6 filtered out**. This is an observed
negative control, not a hypothetical test outcome or a build failure.

With the complete proposal applied, `run_work_item` has **7 passing tests** and
`run_work_item_readiness` has **11 passing tests and one existing ignored test**.
The native test uses a valid contract and a ready response, checks exactly one
task GET in the synthetic Muneral server log and zero readiness requests, and
rejects foreign task details or workspace/receipt output. This server log is not
a global network or model-call counter.
`cargo fmt --all -- --check` passes.

Targeted Clippy with `-D warnings` **fails** at duplicated `cfg(unix)` attributes
in unchanged `execution-boundary` modules. The original
[native report](../../conformance/task_identity/adoption/results-2026-12-03.json)
keeps its failed overall status; no lint gate is waived or relabeled. The
[integrity review](../../conformance/task_identity/adoption/verification-2026-12-03.json)
confirms the diagnostics' source files match baseline and the tested/exported
file and executable hashes remained stable. Full workspace tests, security
audit/license gates and release readiness are not established by these focused
checks.

The first harness attempt also remains recorded. It stopped before builds or
tests because Git's indent heuristic serialized identical context differently.
A separately inspected recovery verified the exact owned diff and reversed only
that test patch. The corrected runner fixes the diff serialization flag; it
does not relax source-integrity checks.

### Published identity

| Field | Verified value |
| --- | --- |
| Base commit | `6df7a605e608c68e031e5d11323b29e70058c4bf` |
| Proposed commit | `e1240027560ec028439fb974cd7fed5a6ddf7f43` |
| Tested and remote tree | `348053b45d901d8469ab64d73da587b902fccb96` |
| Changed files | Exactly three: implementation, regression and changelog |
| Publication state | Open draft PR, unmerged |

The [API readback record](../../conformance/task_identity/adoption/publication-2026-12-03.json)
confirms the remote commit's parent and tested tree. The owning component's
review and CI gates remain in force. A draft publication does not change the
shipped-main authority or profile findings.

## 5. Validation and roadmap effect

The [validation record](read-only-validation-2026-12-03.json) separates native
characterization, adoption regression, local assessor tests, retained-output
checks, documentation checks and preserved historical artifacts. All **91 Python tests** pass, including **24 focused assessor regressions**.
Peer review exposed contradictory change summaries and mutating-tool summaries
that could previously satisfy the new assessor; paired controls now keep that
inconsistent evidence unmeasured. The original
native-reader, candidate and three-case task-identity evidence is unchanged.
The governance file and existing diagrams are preserved. The retained unified
patch keeps its four required empty-line context markers byte-for-byte. An
exact-path Git whitespace attribute handles those patch-data spaces; source
additions separately pass `git apply --check --whitespace=error-all`. This does
not waive the failed upstream Clippy gate.

R1.4a closes as native characterization, and R1.4b closes within the stated
finite assessor scope with the recorded checks passing. R1.3a now has an actual
upstream adoption proposal; its review, failed lint gate and merge remain open.
R1.2b/R1.2c still need accepted producer/persisted-source/transport/profile
agreement. R1.3b still needs the authenticated authority provider and composition
root. R1.4c still needs prompt, policy and result-retention integration before
an actual task can be accepted and recovered.

R2–R4 remain designed but unexecuted as integrated stages. No task authority is
fabricated to advance them. Continue the independent owning-component changes
while recording those prerequisites precisely.
