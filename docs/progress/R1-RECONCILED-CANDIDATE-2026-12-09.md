# R1 reconciled candidate and blocked main delivery

**9 December 2026.** The owning engineer has reconciled both small R1 fixes in
the canonical Agent System checkout and reported passing focused checks. The
two resulting commit objects are retrievable from GitHub by SHA. Independent
source comparison confirms the exact intended four-file change and preservation
of the current dependency lock. **The remote main branch has not advanced:** its
six required pre-push check contexts reject the prepared candidate with GH006.

This advances the [earlier integration brief](R1-SMALL-FIXES-2026-12-09.md) from
textual applicability to an actual reconciled candidate. It does not establish
accepted remote publication, release, the missing authority provider or R1 task
acceptance. The original source and native evidence records remain unchanged.

## Independently verified source

| State | Commit | Complete tree |
| --- | --- | --- |
| Inspected remote main | `0f4efbff2ad6829fb81e482dc055a6602226060e` | `0e6a0b4c00cef76aaa5b7499ffb69ae862fc52d1` |
| Reconciled identity guard, regression and changelog | `07eaa9cf32c056093b1b91c44d77c67abf51daf1` | `ba425ec9516ac87361c5cd8bcdbe3df266d9cfe5` |
| Candidate including the release-note guard | `790895304288a1d3341592ef0b9b73886a860556` | `0e0e04319372828e05cdbeaadb215efd7fd25fd7` |

The [exact comparison](https://github.com/Arcanada-one/arcana-agent-system/compare/0f4efbff2ad6829fb81e482dc055a6602226060e...790895304288a1d3341592ef0b9b73886a860556)
is ahead two commits and behind zero. The first candidate commit has remote
main as its parent; the second has the first as its parent. Git object
availability and a valid descendant relationship are separate from acceptance
of an update to `refs/heads/main`.

| Changed path | Candidate blob | Independent result |
| --- | --- | --- |
| `crates/cli/src/work_item.rs` | `b5cb82917d8bbb578f04c530e71289bbeb3be381` | Exact PR298 identity guard, before returned-task output, contract binding and readiness |
| `crates/cli/tests/run_work_item.rs` | `82657adb68ff318856cd296da9ffd1c4f6e38268` | Exact PR298 foreign-task regression with the existing controls preserved |
| `CHANGELOG.md` | `735490fda34ccdcebb06571c0992135842a5ce05` | Only the intended four-line entry added to current main; the December 8 deferral note retained |
| `.github/workflows/release.yml` | `afdceb2b11863328ec1dda823b3a8ace3e3c554c` | Exact selected per-line rejection hunk from the retained repair proposal |

The [source-verification record](r1-reconciled-source-verification-2026-12-09.json)
compares complete fetched file bodies with expected proposal bytes computed in
memory. All four are byte-equal. Their Git blob identities are independently
recomputed. The current `Cargo.lock` blob
`f2996dab73d69be6280cfe569e23387d152dfd20` and `.github/workflows/ci.yml` are
unchanged. No additional product file is part of this candidate.

The reviewer did not create an alternate checkout, write product source, build
the application or execute native product tests. The retained
[identity proposal](../../conformance/task_identity/adoption/upstream-adoption.patch)
and [four-file repair proposal](../../conformance/capture_profile/nonrust/proposed-repairs.patch)
remain unchanged; only the latter's release workflow hunk belongs to this batch.

## Focused execution reported by the owning engineer

The engineer's retained record identifies the remote base, both candidate
commits/trees, canonical execution placement and these results:

| Check | Reported result |
| --- | --- |
| `cargo fmt --all -- --check` | PASS, exit 0 |
| `cargo test --locked -p arcana-agent --test run_work_item --test run_work_item_readiness` | 7 task tests and 11 readiness tests pass; one existing timeout test ignored |
| ShellCheck on the extracted release-workflow Bash | PASS, exit 0 |
| Ordinary release notes | Accepted |
| Forbidden identifier | Refused with exit 1 |
| Recognized public advisories | Preserved |
| 5,000-line input | Reported control passes |
| actionlint | NOT_MEASURED: unavailable on the execution host |

These are **owner-reported component results**, read from the retained primary
record. The reviewed record contains command/result summaries and selected
output. Full raw native logs, toolchain/build manifest and executable digests
were not independently reviewed. The exact compiled bytes and ordering of
checks relative to the two commits are therefore not independently certified.
This qualification describes the evidence reviewed; it does not add a new gate
or require rerunning unchanged native checks solely to create another report.

The earlier Clippy failure is still retained in the
[3 December adoption package](../../conformance/task_identity/adoption/README.md).
No new Clippy result was supplied, so neither a new pass nor a new failure is
inferred from that historical result. The release guard preserves the existing
whole-line advisory exception. A separate mixed-line control was not reported
in this cycle; its earlier result and policy limit remain in the
[retained failure analysis](../../conformance/capture_profile/nonrust/failure-analysis.md).

## Actual delivery blocker and check association

The engineer reports a rejected push with `GH006` and six required status checks
expected. Independent [branch metadata](https://api.github.com/repos/Arcanada-one/arcana-agent-system/branches/main)
shows protection enabled, enforcement for everyone and the six contexts below.
The [candidate check-runs endpoint](https://api.github.com/repos/Arcanada-one/arcana-agent-system/commits/790895304288a1d3341592ef0b9b73886a860556/check-runs)
and unfiltered Actions query each return zero entries. The first new commit
also has zero check runs. An empty set is not a running or successful check.

| Required context | Retained PR298 run | Retained main run | New candidate |
| --- | --- | --- | --- |
| `lint-test` | PASS | PASS | No check |
| `security-audit / security-audit (rust_cargo)` | FAIL | PASS | No check |
| `network-exposure-lint / network-exposure-lint` | PASS | PASS | No check |
| `platform-contract-mock / linux` | PASS | PASS | No check |
| `platform-contract-mock / macos` | PASS | PASS | No check |
| `platform-native-negative-controls / macos-xpc-sandbox` | PASS | PASS | No check |

The PR column refers to [run 47203873836](https://github.com/Arcanada-one/arcana-agent-system/actions/runs/47203873836),
associated with head `e1240027560ec028439fb974cd7fed5a6ddf7f43` on 3 December.
The main column refers to the [scheduled run 48133170281](https://github.com/Arcanada-one/arcana-agent-system/actions/runs/48133170281),
associated with `0f4efbff2ad6829fb81e482dc055a6602226060e` on 8 December.
Those associations and job conclusions were read from GitHub; the actual Actions
checkout/build tree was not re-audited here. Neither old run validates the new
candidate. The [machine-readable state](r1-reconciled-ci-state-2026-12-09.json)
preserves these distinct source identities and result classes.

The complete administrative protection response is unavailable to the review
connector. Additional flags reported by the repository owner are not relabeled
as an independent settings audit. No branch setting or check status was changed
by this review.

PR298 remains open. Its old head is **diverged** from the reconciled candidate:
the [comparison](https://github.com/Arcanada-one/arcana-agent-system/compare/e1240027560ec028439fb974cd7fed5a6ddf7f43...790895304288a1d3341592ef0b9b73886a860556)
is ahead four and behind one, with merge base `6df7a605`. Repointing that PR branch
to the new candidate is not a fast-forward alternative.

## Owner action and remaining boundaries

The existing administrative escalation has been continued with the exact source
comparison and the applicable owner-routing requirement. The outstanding action
is for the already-authorized configuration owner to reconcile effective rules
with the current delivery process, preserve restricted writers and no-force /
no-delete controls, and notify the canonical code integrator. A new task ledger,
duplicate implementation request or fabricated successful status is unnecessary.

After that owner action, the integrator must recheck current remote main,
preserve concurrent work, publish the verified descendant through the authorized
route and record the actual remote outcome and applicable automatic delivery or
source/package result. Close the superseded PR only after source disposition is
established. Source publication alone does not demonstrate a deployed runtime.

### R2 intake is confirmed; repair remains pending

The active owning engineer has now explicitly accepted R2 and identified a sole
integrator. Native task reconciliation, the bounded repair and inverse
PostgreSQL checks are planned for the next engineering cycle. No exact calendar
ETA, native reassignment readback, repair SHA or inverse-test output was supplied.

Muneral main is now `d9f11db5a9b47d47ef503a89471f107c91cd6aa9`. Its
[one-commit difference](https://github.com/Arcanada-one/muneral/compare/f4c56a15a052ca2a66437da969b3080a4bbd008c...d9f11db5a9b47d47ef503a89471f107c91cd6aa9)
again changes only `.github/workflows/ci.yml` and `scripts/ci/tested_tree.py`.
It supplies no R2 service/schema repair. The
[repair matrix](R2-REPAIR-READINESS-2026-12-09.md#repair-acceptance-matrix), seven
historical adverse observations, ABA requirement and repeated-recovery limits
retain their original meaning. Intake confirmation is not repair acceptance.

## Roadmap effect

The reconciled candidate strengthens the task-identity and release-note paths.
It does not implement the production task-run authority adapter, accept the
capture proposal or complete the selected authorized task. No work-item or
stage status is promoted by candidate availability, owner-reported component
tests or intake confirmation.

**Work items: 14 done, 21 remaining, 35 total.**
**Stages: 1 done, 4 remaining, 5 total.**
