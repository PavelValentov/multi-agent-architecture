# Cycle 6 audit: R1 main landing and R2 repair matrix satisfied — 10 December 2026

## Result and scope

This cycle verifies two concrete upstream advances recorded after the
[9 December R2 deployment and R1 PR302 audit](R2-DEPLOYED-AND-R1-PR302-2026-12-09.md):

1. **R1 — Agent System:** `Arcanada-one/arcana-agent-system` `main` advanced
   five commits from `0f4efbff` to
   [4754e7ec](https://github.com/Arcanada-one/arcana-agent-system/commit/4754e7ece48644bdd532f130dea05bf12921f6cd),
   landing the R1.3a task-row identity guard (`07eaa9cf`), release-notes guard
   (`79089530`), `serde 1.0.230` lockfile fix (`2e970392`), and the KCLIVE-11
   `first-A` admission-to-session transfer seam (`5a2510b5`, test-helper split
   `4754e7ec`). Both [PR #298](https://github.com/Arcanada-one/arcana-agent-system/pull/298)
   (with recorded source disposition) and
   [PR #302](https://github.com/Arcanada-one/arcana-agent-system/pull/302)
   (with temporary branch deleted after direct-main branch-protection alignment)
   are closed. Push [CI run 48446201492](https://github.com/Arcanada-one/arcana-agent-system/actions/runs/48446201492)
   passed all **7 of 7 runnable jobs** including both `macos-15` suites,
   `security-audit (rust_cargo)` and `cargo publish --workspace --dry-run`.
   Shipping `work_item::run_async` still retains `UnavailableContractAuthority`,
   so R1.2b, R1.2c, R1.3b, R1.4c and R1.4 remain open.
2. **R2 — Muneral:** `Arcanada-one/muneral` `main` advanced one commit from
   `7346b30d` to
   [dfd4a7ef](https://github.com/Arcanada-one/muneral/commit/dfd4a7effe5870cae7ade6249669d45ce71551fd),
   closing all four prior acceptance gaps in source and disposable PostgreSQL 16
   proofs. [CI & Deploy run 48407781905](https://github.com/Arcanada-one/muneral/actions/runs/48407781905)
   completed `success` (133 passed Jest suites, 0 failed, 1 optional canary
   suite skipped; 2,115 passed tests), and live `/health` serves version `0.4.6`
   at exact SHA `dfd4a7effe5870cae7ade6249669d45ce71551fd`. The offline
   [R2 repair acceptance-matrix assessor](../../examples/r2-repair-acceptance/README.md)
   returns **`satisfied` (exit code `0`, 9/9 boundaries, 0 open gaps)** against
   the audited fixture and source-state cross-check, while keeping
   `roadmap_promotion_authorized: false`.

No roadmap item or stage is promoted to `ACCEPTED`. All historical adverse
evidence, acceptance qualifications and roadmap counts remain unchanged.

## R1: direct-main landing, green CI and remaining gates

Relative to the prior pinned head `0f4efbff2ad6829fb81e482dc055a6602226060e`,
Agent System `main` advanced five commits in
[compare 0f4efbff...4754e7ec](https://github.com/Arcanada-one/arcana-agent-system/compare/0f4efbff2ad6829fb81e482dc055a6602226060e...4754e7ece48644bdd532f130dea05bf12921f6cd):

| Commit | Timestamp (UTC) | Scope |
| --- | --- | --- |
| [07eaa9cf](https://github.com/Arcanada-one/arcana-agent-system/commit/07eaa9cf32c056093b1b91c44d77c67abf51daf1) | 2026-12-09T15:08:53Z | Reconciled PR #298 R1.3a task-row identity guard in `crates/cli/src/work_item.rs`, regression tests in `crates/cli/tests/run_work_item.rs` and `CHANGELOG.md`. |
| [79089530](https://github.com/Arcanada-one/arcana-agent-system/commit/790895304288a1d3341592ef0b9b73886a860556) | 2026-12-09T15:08:53Z | Release workflow guard failing closed on internal tracking identifiers in `.github/workflows/release.yml`. |
| [2e970392](https://github.com/Arcanada-one/arcana-agent-system/commit/2e970392e779ff5924c9f02043c91728682f1c5f) | 2026-12-09T21:07:55Z | Updated yanked `serde`, `serde_core` and `serde_derive` lockfile entries from `1.0.229` to `1.0.230`, clearing the prior `security-audit (rust_cargo)` failure. |
| [5a2510b5](https://github.com/Arcanada-one/arcana-agent-system/commit/5a2510b505b772675d7924199f61dee77592e4d2) | 2026-12-09T23:09:29Z | KCLIVE-11 `first-A` admission-to-session transfer seam: `VerifiedAuthoritySnapshot` on `AdmittedContract`, `CapabilityExecutor::new_with_admission`, `run::execute_admitted` and fixture-backed positive plus eight refusal controls. |
| [4754e7ec](https://github.com/Arcanada-one/arcana-agent-system/commit/4754e7ece48644bdd532f130dea05bf12921f6cd) | 2026-12-10T01:10:52Z | Test-only split of `first_a_tests` helpers in `crates/cli/src/work_item.rs` satisfying `clippy::too_many_lines` with zero production edits. |

Raw job results for push
[CI run 48446201492](https://github.com/Arcanada-one/arcana-agent-system/actions/runs/48446201492)
on exact head `4754e7ece48644bdd532f130dea05bf12921f6cd`
(`2026-12-10T01:10:57Z–01:20:00Z`, `completed / success`):

| Job | Job ID | Conclusion | Observation |
| --- | --- | --- | --- |
| `lint-test` | `148810364135` | `success` | `cargo fmt`, `cargo clippy`, `cargo test`, `cargo publish --workspace --dry-run` (all 9 workspace crates at `0.2.0`) and internal dependency cycle check all passed. |
| `security-audit / security-audit (rust_cargo)` | `148810364845` | `success` | Cleared after `serde 1.0.230` lockfile update. |
| `network-exposure-lint / network-exposure-lint` | `148810364829` | `success` | Passed. |
| `platform-contract-mock / linux` | `148810364815` | `success` | Passed. |
| `platform-contract-mock / macos` | `148810364570` | `success` | Passed on `macos-15`. |
| `platform-native-negative-controls / macos-xpc-sandbox` | `148810366578` | `success` | Passed on `macos-15` including launchd cleanup. |
| `release-pending` | `148810364522` | `success` | Passed. |
| `changelog` | `148810366394` | `skipped` | Expected PR-only job on `push`. |

PR dispositions and remaining R1 gates:

- **PR #298:** closed unmerged at `2026-12-09T21:07:58Z` with recorded source
  disposition citing the landed main commits (`07eaa9cf`, `79089530`,
  `2e970392`); R1.3a is landed upstream on `main`.
- **PR #302:** closed unmerged at `2026-12-09T20:44:43Z` with temporary branch
  `agent-brain/c635-r1-reviewed-batch` deleted after direct-main
  branch-protection alignment.
- **R1.3b — BLOCKED:** `first-A` establishes the internal `AdmittedContract` to
  `VerifiedAuthoritySnapshot` to `CapabilityExecutor` seam under a test-only
  fixture provider, while shipping `work_item::run_async` still uses
  `UnavailableContractAuthority`. A live authenticated authority provider is
  still required.
- **R1.2b / R1.2c — BLOCKED:** [PR #273](https://github.com/Arcanada-one/arcana-agent-system/pull/273)
  remains open and unmerged; publishable producer-generated canonical vectors,
  the protected `body.tools.allow` policy mapping and reconciliation onto `main`
  remain open.
- **R1.4c — ACTIVE / BLOCKED for execution:** draft
  [PR #299](https://github.com/Arcanada-one/arcana-agent-system/pull/299)
  remains open and unmerged; reconciling read-only prompt alignment, exact
  output capture and effective read-only tool allowlist onto `main` remains
  open.
- **R1.4 — BLOCKED:** awaits R1.2b/R1.2c, R1.3b and R1.4c for end-to-end
  execution of the selected read-only scenario.

## R2: all four prior gaps closed and matrix satisfied at dfd4a7ef

Relative to `7346b30dce125442d7075608e4cf0e5a3d8747dd`, Muneral `main` advanced
one three-file commit (`+242 / -24` lines) in
[compare 7346b30d...dfd4a7ef](https://github.com/Arcanada-one/muneral/compare/7346b30dce125442d7075608e4cf0e5a3d8747dd...dfd4a7effe5870cae7ade6249669d45ce71551fd).
Every one of the four bounded gaps audited on 9 December is independently
verified closed in source and PostgreSQL 16 proof code:

| Prior gap ID | Source / proof location at `dfd4a7ef` | Audited closure |
| --- | --- | --- |
| `r2-gap-post-lock-expiry` | `apps/api/src/result-authority/result-authority.service.ts` lines 333–375; `apps/api/test/result-authority-r2-epoch.postgres.spec.ts` lines 654–716 | `clock.now()` and `binding.expiresAt` (`now >= expiresAt`) now execute strictly **after** `SELECT id, status, execution_epoch FROM public.tasks WHERE id = ... FOR UPDATE`, and the same post-lock timestamp feeds revocation and write timestamps. Case `5c` holds `FOR UPDATE` from a separate transaction while `commitOwnedResult` starts before expiry, polls `pg_locks WHERE NOT granted`, advances the declared clock across `18:05:00Z`, releases the lock, and proves `ResultBindingError('binding.expiresAt')` with zero new completion effects. |
| `r2-gap-revocation-reopen-test` | `apps/api/test/result-authority-r2-epoch.postgres.spec.ts` lines 590–652 | Case `5b` executes `revokeAuthority`, verifies stale-attempt refusal with zero effects, reopens via `todo` to `in_progress`, confirms `reopenedTask.executionEpoch > rev.revokedEpoch` and a fresh `running` attempt bound to the post-revocation epoch, creates a fresh binding, and proves a positive non-replayed `commitOwnedResult`. |
| `r2-gap-reconstruction-revocation-expiry` | `apps/api/test/result-authority-r2-epoch.postgres.spec.ts` lines 764–818 | Case `7` seeds separate cancelled, revoked and expired running tasks and runs two full cycles of fresh `PrismaClient` plus service reconstruction and disconnect, verifying `ResultBindingError` and zero new completion effects across all three invalidation modes without claiming OS or database crash recovery. |
| `r2-gap-unconditional-update-status` | `apps/api/src/tasks/tasks.service.ts` lines 1086–1125; `apps/api/test/result-authority-r2-epoch.postgres.spec.ts` lines 399–432 and 731–738 | When `expectedExecutionEpoch` is omitted and `dto.status === 'cancelled'`, `TasksService.updateStatus` now locks `public.tasks` `FOR UPDATE`, queries `taskCommittedResultRef.findFirst` under `ReadCommitted`, and throws `ConflictException` with code `RESULT_ALREADY_COMMITTED` if a committed result exists. Case `2d` proves refusal with unchanged status `in_progress`, `executionEpoch = epoch + 1` and zero effect deltas; case `6` confirms exact replay still succeeds after post-commit revocation and terminal `review` to `done` transitions. |

Two non-blocking residual observations are noted transparently without opening
a matrix gap: case `2d` is sequential post-commit rather than a
`Promise.allSettled` race (mutual exclusion is provided by the shared
`public.tasks FOR UPDATE` lock under `ReadCommitted`), and `isValidTransition`
at `tasks.service.ts` line 1055 remains checked before the transaction rather
than re-validated on the locked row (general concurrency hardening outside the
R2 result-authority invariant).

Raw logs for
[CI & Deploy run 48407781905](https://github.com/Arcanada-one/muneral/actions/runs/48407781905)
on exact head `dfd4a7effe5870cae7ade6249669d45ce71551fd`
(`2026-12-09T21:19:24Z–21:24:23Z`, `completed / success`, 8 succeeded jobs, 3
expected skips: `graph-admission-setup`, `graph-admission`,
`notify-deploy-failure`) were audited directly:

- **`lint-and-test` — job `148674839171`:** **133 Jest suites passed, 0 failed,
  1 skipped** (`mun-artifacts-web-canary.measure.spec.ts`; **2,115 passed tests,
  1 skipped**). Selected suites:
  - `test/result-authority.postgres.spec.ts`: **19 / 19 PASS**
  - `test/result-authority-r2-epoch.postgres.spec.ts`: **17 / 17 PASS**
  - `test/mutation-evidence.spec.ts`: **34 / 34 PASS**
  - `test/result-authority.contract.spec.ts`: **71 / 71 PASS**
  - `test/result-authority.migration.spec.ts`: **33 / 33 PASS**
  - `test/task-execution-recorder.service.spec.ts`: **13 / 13 PASS**
- **`deploy` — job `148677469164`:**
  - Broker checkout synced exact commit `dfd4a7effe5870cae7ade6249669d45ce71551fd`.
  - Prisma reported `20 migrations found in prisma/migrations` and
    `No pending migrations to apply.` (`20261209173000_add_execution_epoch_authority`
    already applied in the prior deployment).
  - Deploy health check at `2026-12-09T21:24:15.2121545Z` reported
    `{"status":"ok","version":"0.4.6","build":{"sha":"dfd4a7effe5870cae7ade6249669d45ce71551fd","source":"MUNERAL_BUILD_SHA"}}`.
  - Post-deploy canary reported `77` verified, `2` `not_measured` and `0` failed
    (`CANARY_RC: 3`, warning only).
  - Read-only semantic aggregate readback (`MUNERAL_AGGREGATE_READBACK_V1`,
    `2026-12-09T21:24:17.207Z`) reported `integrityOk: true` with `0` integrity
    failures across `2,487` execution states/attempts and `6,402`
    transitions/outbox/delivered leases.
- **Independent live health check:** direct read-only `/health` verification
  confirmed the deployed service returns `status: "ok"`, `version: "0.4.6"` and
  exact `build.sha: "dfd4a7effe5870cae7ade6249669d45ce71551fd"`.
- **Offline matrix assessment:** running `scripts/assess_r2_repair_matrix.py`
  on [muneral-dfd4a7ef-audit.json](../../examples/r2-repair-acceptance/muneral-dfd4a7ef-audit.json)
  with [r1-r2-cycle6-source-state-2026-12-10.json](r1-r2-cycle6-source-state-2026-12-10.json)
  exits `0` with `status: "satisfied"`, **9/9 boundaries satisfied**, **0 open
  gaps**, `integrated_r1_r2_task_path: "not_assessed"`,
  `os_db_crash_recovery: "not_assessed"`, `production_acceptance: "not_assessed"`
  and `roadmap_promotion_authorized: false`.

## R2 and R3 concrete engineering readiness

Mapping the current upstream state against
[the R2–R3 runtime recipes](../research/ROADMAP-CLOSURE.md#5-r2-recovery-and-revocation-recipes):

| Deliverable | Readiness | Concrete next engineering work |
| --- | --- | --- |
| R2.1 | READY for component harness; BLOCKED by R1 for integrated task path | Build interrupt-at-boundary tests (after intent persistence, after effect before receipt, after receipt before acceptance) with transcript-less restart and lease revalidation without restoring historical leases. |
| R2.2 | Component Muneral boundary SATISFIED; BLOCKED by R1 for roadmap acceptance | Wire integrated R1+R2 path plus pre-effect receiving-adapter rejection on mid-flight principal, grant-generation, policy, revocation, expiry and unknown mandatory clock-bound changes. |
| R2.3 | Component Muneral boundary SATISFIED; BLOCKED by R1 for roadmap acceptance | Wire integrated R1+R2 path plus adapter-side pre-effect verification of material target, arguments and contract revisions. |
| R2.4 | Component Muneral boundary SATISFIED; BLOCKED by R1 for roadmap acceptance | Wire integrated R1+R2 queued, running and paused cancellation stopping new dispatch while still persisting in-flight effect observations without restarting or accepting the task. |
| R2.5 | **READY** for independent component implementation | Implement authoritative concurrent reservation ledger enforcing `settled spend + outstanding reserved exposure <= authorized allocation`, 2-worker barrier exhaustion proof on PostgreSQL, single-counted child allocation, conservative unknown-charge exposure and idempotent lost-settlement-ack reconciliation. |
| R2.6 | BLOCKED on pilot target selection | Select a separately scoped mutation pilot against a concrete receiver with a known outcome-lookup method and prove query-before-retry reconciliation without duplicate effects or invented receipts. |
| R3.1 | **READY** (design/spec) | Declare two separable subtasks, explicit output ownership, shared resources and dependencies. |
| R3.2 | Component Muneral write fencing SATISFIED; BLOCKED on multi-worker adapter integration | Prove remote receiving-store fencing across competing workers covering full material read-set epochs and current policy. |
| R3.3 | BLOCKED by R2.5 | Reuse the R2.5 authoritative reservation ledger for shared multi-worker allocation and settlement. |
| R3.4 | BLOCKED by R1, R2.4 and R3.1 | Exercise prerequisite failure, parent cancellation and late child results across dependent subtasks. |
| R3.5 | BLOCKED by R1 and R3.1–R3.4 | Measure accepted quality, latency and full cost (including coordination, duplicated retrieval, review, retries and failed allocations) against a single-worker baseline. |

## Validation and roadmap count

The accompanying machine records capture the exact
[Cycle 6 source state](r1-r2-cycle6-source-state-2026-12-10.json),
[validation receipt](r1-r2-cycle6-validation-2026-12-10.json) and
[derived roadmap count](roadmap-count-cycle6-2026-12-10.json). No product code
was modified or executed locally by this reviewer.

**Work items: 14 done, 21 remaining, 35 total.**
**Stages: 1 done, 4 remaining, 5 total.**
No status or acceptance criterion changed.
