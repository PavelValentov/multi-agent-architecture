# R1.4c: explicit verifier profile and committed capture canary

**Session:** 4–5 December 2026, Europe/Istanbul. Machine timestamps remain UTC;
the existing `2026-12-04` work-cycle filenames are retained.
**Architecture baseline:** `53fac577125bfa01b4ac53b2eed69aae68372e65`.
**Status:** the ten-group profile is measured and the capture-audit canary is
published and verified. Whole-change admission is refused. R1.4c remains ACTIVE;
R1.2, R1.3 and actual authorized task acceptance remain open.

## Outcome

This continues the [dependency correction and default admission diagnostic](CAPTURE-DEPENDENCY-2026-12-04.md).
The previous default receipt left 102 entities unmeasured. This cycle supplies
an executable, explicitly scoped `VerifyProfile/v1`, runs its nine Cargo
package groups and root caller group, exercises the actual process-canary
producer/consumer, and measures the unchanged admission gate again.

The existing [draft PR299](https://github.com/Arcanada-one/arcana-agent-system/pull/299)
now contains record commit
[`e09c52ba489c9a8628bc75926be536233a9528b0`](https://github.com/Arcanada-one/arcana-agent-system/commit/e09c52ba489c9a8628bc75926be536233a9528b0),
tree `8835ebaff91d7832ae23ad1985617ad1c35ce511`. Its sole parent is the measured
content commit `31b8cbe5ac1a390f503522f694f2d41180d099e7`. It adds only the
original positive `plan.json`, `source.json` and `result.json` under
`receipts/architecture/capture-audit-20261204/`. All 541 existing source entries
retain their exact Git objects and modes. The
[publication record](../../conformance/capture_profile/canary/publication.json)
records the expected-head, non-forced branch update and open, unmerged draft.

The final local receipt is conformant and bound to its range, but has
**23 verified, 93 failed and zero aggregate not-measured entities**. Producer
exit is 1; gate exit is 5 with `refuse`. There are no exemptions or disabled
checks. The [final receipt](../../conformance/capture_profile/record/car.json)
is retained in this diagnostic package, not offered as affirmative admission.

The [terminal hosted snapshot](../../conformance/capture_profile/ci-after-2026-12-04.json)
records **seven successful, one failed and one skipped check** on the record
head. The main `ci` workflow succeeds; the separate graph-admission job still
refuses with `RECEIPT_MISSING`. A canary result is not a ChangeAdmissionReceipt
for the entire change.

## The complete declared profile and its actual scope

The [reproduction package](../../conformance/capture_profile/README.md)
contains both immutable profiles, exact commands, source inventories, tool
identities, native receipts, verifier outputs and gate results. The
[source review](../integration/capture-profile-source-review.md) traces the
native profile fields and remaining obligations to pinned public code.

The nine Cargo groups run `cargo test --locked --offline --jobs 2 -p <package>`
for CLI, connectors, core, credential-broker, execution-boundary, MCP, skills,
supervisor and tools. The root group executes thirteen existing caller
commands: the 30-test source-input unittest module; four synthetic transition
batteries; version, workflow-trigger and environment checks; real release CLI
and debug broker builds; all 88 Bats cases; lifecycle rehearsal; and the existing
Bash syntax command. Each group has the native verifier's 7200-second bound.

This is the complete **declared locally available caller scope**. Eight
vendored Program selftest entry points require fixtures or files absent from
the public caller; those batteries are explicitly unmeasured. Privileged live
Linux controls, native macOS behavior and a live model connector are outside
the local run. Their source-contract or mock checks do not establish live
execution. The root fallback does not prove semantic coverage of every file
to which the verifier attributes its group result.

### Two separate measurements

Both ranges begin at Agent System main
`6df7a605e608c68e031e5d11323b29e70058c4bf`.

| Measurement | Content `31b8cbe5` | Record `e09c52ba` |
| --- | --- | --- |
| Source tree | `14ec85dfce1965eea09cad5d9f62bcd546086bcb` | `8835ebaff91d7832ae23ad1985617ad1c35ce511` |
| Full Cargo groups | 8 passed; broker failed | 8 passed; broker failed |
| Root commands | 11/13 passed | 12/13 passed |
| Python source-input tests | 30 passed | 30 passed |
| Synthetic transition batteries | All four passed | All four passed |
| Bats | 85 passed, 3 failed | All 88 passed |
| Required capture canary | Not supplied | Committed evidence verified |
| Entity verdicts | 22 verified, 1 not measured, 93 failed | 23 verified, 0 aggregate not measured, 93 failed |
| Producer / gate exits | 1 / 5 | 1 / 5 |
| Receipt schema / range binding | Conformant / bound | Conformant / bound |
| Admission | Refused | Refused |
| Preserved tracked files | 541 | 544 |

The [first summary](../../conformance/capture_profile/content/summary.json)
and [final summary](../../conformance/capture_profile/record/summary.json)
derive these values from actual native observations. The final producer runs
for 199.798 seconds and the gate for 50.369 seconds. These are observations of
different source heads and environments, not a controlled speed comparison.
Both runs preserve HEAD, tree, symbolic ref, Git index, status, tracked bytes
and modes exactly.

### Why 93 failures do not mean 93 independent bugs

The native fallback assigns the failed root-group result to **92 entities**;
the failed broker group accounts for one more. Separate static failures
overlap those entities. They are not extra independent failures to add to 93.

The final receipt still contains **31 distinct entities with a `not_measured`
observation from at least one verifier**: two JavaScript files and the 29
shell/workflow entities. Each has an aggregate `failed` verdict because a
known failure takes priority over missing evidence. Consequently, the zero
aggregate not-measured count must not be interpreted as complete verification.
The [derived per-verifier inventory](../../conformance/capture_profile/record/summary.json)
preserves these overlapping obligations separately.

## Environment failures and their measured correction

The initial default-debug Rust build exhausted the available filesystem. Its
`ENOSPC` output and incomplete report remain in the
[initial build archive](../../conformance/capture_profile/native/initial-default-debug/failure-summary.json).
A new build on unchanged source used official Rust/Cargo 1.100.1, locked
offline dependencies, two jobs, disabled incremental output and debug-symbol
levels zero. Debug assertions and overflow checks remain enabled. The
[successful build record](../../conformance/capture_profile/native/compact-debug/build.json)
does not replace the failed first attempt.

The three first-run Bats failures had a common environment cause. That exact
primary-runtime Python build lacked `fcntl.F_ADD_SEALS` and the related sealing
constants. A [bounded diagnostic](../../conformance/capture_profile/nonrust/bats-diagnostic/README.md)
reproduced all three original failures, then ran the same unchanged tests with
the system interpreter and obtained three passes. The latter interpreter
performed real memfd sealing with requested and observed seals equal to 15.
The final full profile uses `/usr/bin/python3`, resolved here to Python 3.13.5,
and passes all 88 Bats cases. This does not establish that Python 3.12 generally
fails or that Python 3.13 is universally required.

The copied record scope retained obsolete descriptive text saying Python 3.12.
The [explicit environment qualification](../../conformance/capture_profile/record-profile/environment-deviation.json)
records that discrepancy against the actual invocation. Measured scope bytes
remain unchanged; no retrospective edit makes the original declaration appear
to have said something else. All 22 preflight/root-log input comparisons in the
[preservation record](../../conformance/capture_profile/measurement-inputs-validation.json)
match the retained driver, profiles, runners, scopes, native checker and Rust
tools after execution.

The remaining native failures are the broker test
`inherited_listener_requires_exact_seqpacket_path` and the lifecycle rehearsal's
IPC bind. Both encounter `Operation not permitted`. An independent
[host capability observation](../../conformance/capture_profile/host-capabilities.json)
also fails to bind AF_UNIX stream and seqpacket sockets with `EPERM`. These
local observations remain failures. Successful hosted tests are recorded
separately and are not substituted into the local receipt.

## The capture-audit canary is now real committed evidence

The [canary package](../../conformance/capture_profile/canary/README.md)
uses unchanged public `process_observation.run()` and
`canary_evidence.consume()` implementations. An external authored driver
freezes its plan before invoking the exact existing library test
`selected_capture_is_independent_of_global_log_and_legacy_routing`.

The final positive run executes exactly one test and satisfies all eleven
predeclared assertions, including capture isolation, retained audit stability,
legacy routing behavior and the independently calculated protected-source
digest. The native consumer returns `verified`. The separate absent-test
control exits zero but receives `failed`, so process success alone cannot
produce a passing canary.

Two prior attempts remain intact: selecting the wrong binary test artifact ran
zero tests; then the correct library test passed but one expectation omitted
the source-defined `sha256:` prefix. The source-format review preserves the
same independently computed digest and justifies the narrow serialization
correction. Each attempt had a fresh frozen plan. No old failure, implementation
assertion or result was rewritten.

The committed consumer reads all three sibling documents from Git objects and
checks the allowed descendant record delta. The result remains about content
commit `31b8cbe5`; it does not predict its own containing commit. At the local
measurement, executable and source bytes were available for freshness checks.
The observation retains output digests and assertion results, not raw stdout
and stderr. It does not authenticate a production issuer or prove that no
hostile descendant escaped the fixture process group.

The actual record graph has the same **492 node IDs and 1765 edges** as the
content graph. One systemd node's source commit/tree and derived unresolved
reference identity change with the record head. Its source bytes and existing
parser refusal remain unchanged. The
[Git-object and graph comparison](../../conformance/capture_profile/canary/record-validation.json)
therefore does not claim byte-identical node metadata.

## Non-Rust obligations and concrete repairs

The [non-Rust measurements](../../conformance/capture_profile/nonrust/README.md)
use the pinned ShellCheck 0.11.0 and actionlint 1.7.12. They separate tool
availability, syntax/lint results and execution closure.

| Obligation | Measured finding | Required continuation |
| --- | --- | --- |
| Two vendored `.cjs` files | Neither belongs to a discovered type-check project | A real tracked compiler project, or qualified upstream ownership/coverage rule |
| Three shell/Bats lint failures | Two unused-variable findings and an unused argument-forwarding finding | Review and qualify the proposed source cleanup |
| Release workflow | Standalone negated pipeline does not enforce the intended forbidden-note rejection | Qualify the explicit conditional repair with positive and adverse controls |
| Graph-admission workflow | Pinned actionlint rejects four documented `job.workflow_*` properties | Update the owning checker model and qualify a separate signed-bundle refresh |
| 25 shell and four workflow entities | Dynamic execution dependencies remain unresolved | Source-bound closure evidence or an explicitly qualified upstream parser/coverage change |

The official GitHub documentation confirms the four executing-workflow
properties. Replacing them with caller `github.*` values would change semantics,
so that is not an appropriate lint repair. The signed bundle and its manifest
are unchanged. Its own refresh rule requires a separate owning-component PR.

The [four-file proposed patch](../../conformance/capture_profile/nonrust/proposed-repairs.patch)
is reviewable but **unapplied**. Its bounded controls show that the original
release guard returns zero for a forbidden synthetic note, while the proposed
guard rejects single-line and 5000-line forbidden inputs and accepts the
declared allowed controls. The existing whole-line public-advisory exception
remains an explicit limit. These probes do not claim complete release-policy
coverage or native adoption of the patch.

The [machine-readable owner handoff](../../conformance/capture_profile/nonrust/next-actions.json)
binds proposals, source identities, evidence and required acceptance. It names
all 29 closure-bearing entities without treating repeated uncertainty items as
independent bugs. A profile alone cannot repair these source/checker gaps.

## Hosted CI and delivery state

All nine checks finish on `e09c52ba`: **seven successes, one failure, one skip**.
Security audit, lint/test, Linux, macOS, changelog, network-exposure lint and the
macOS native negative control pass. Release-pending is skipped. The
[graph-admission job](https://github.com/Arcanada-one/arcana-agent-system/actions/runs/47425667436/job/145365398392)
reports zero eligible ChangeAdmissionReceipt candidates and `RECEIPT_MISSING`.
Its `AUTOMATED_AUTHOR_NOT_ELIGIBLE` entry is informational `admit`; the missing
receipt is the blocking refusal.

The [terminal snapshot](../../conformance/capture_profile/ci-after-2026-12-04.json)
retains job steps, hashes of five decoded logs and relevant checkout/command
excerpts. Actual ordinary CI checkout is synthetic merge
`006b605cbfdc8628302f618c5bcbbe68d1881c1b`, whose tree exactly equals the record
candidate tree. The graph job checks out the PR head itself. Check association
alone is not used to infer source identity.

PR299 remains an open draft. Agent System main is unchanged. This cycle does
not merge PR273, PR298 or PR299, change the security/admission rules, supply an
exemption, or claim a deployed or authorized integrated task.

## Preservation, validation and next work

Each actual profile archive contains 84 original observations: 83 exact public
copies and one clearly labelled public-derived root log. One transient-host
value is removed from that derived view; original sizes and digests are
retained, and all receipts, gate results and other original files remain exact.
The [archive validation](../../conformance/capture_profile/archive-validation.json)
checks the mappings, result consistency and preserved negative controls.

The [historical compatibility replay](capture-profile-compatibility-2026-12-04.json)
executes all six retained v1/v2 cases: four `satisfied` and two required
`refused` outcomes, with output identical to the previous observation. The
old reader implementations, profiles, source pins and corpora remain intact.
The [repository validation](capture-profile-validation-2026-12-04.json)
records the required Python, documentation, whitespace and baseline preservation
checks. The [final review](capture-profile-final-review-2026-12-04.json) is
another review within this session, not component-owner acceptance.

Continue with the bounded source repairs, genuine JavaScript project coverage,
qualified checker/closure changes through the owning bundle workflow, and a
full-profile measurement on a host supporting the required Unix sockets.
Every changed content revision requires fresh source-bound measurement. Only
an eligible receipt can then use the supported checked record-delivery path.
The [roadmap](../../ROADMAP.md) keeps effective policy, admitted readable source,
producer/reader agreement, authenticated task-run authority, evidence provenance,
delivery and recovery as separate outstanding conditions.

The [derived roadmap count](roadmap-count-capture-profile-2026-12-04.json)
remains **14 completed and 21 remaining work items out of 35**, with
**one accepted and four remaining stages out of five**. No extra preparation
item or integrated acceptance is created from this component progress.
