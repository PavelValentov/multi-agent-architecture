# R2 repair deployment audit and R1 PR302 CI diagnosis — 9 December 2026

## Result and scope

This cycle verifies two concrete developments that occurred after the
[delivery-route follow-up](DELIVERY-ROUTE-2026-12-09.md):

1. **R2 (Muneral):** the owning engineer published the execution-epoch repair
   ([43c72ad4](https://github.com/Arcanada-one/muneral/commit/43c72ad42c08caee06dcc5564dc3957a952f2129))
   and a follow-up fix scoping retry idempotency keys and refreshing assembly
   mutation evidence
   ([7346b30d](https://github.com/Arcanada-one/muneral/commit/7346b30dce125442d7075608e4cf0e5a3d8747dd)).
   [CI & Deploy run 48387769667](https://github.com/Arcanada-one/muneral/actions/runs/48387769667)
   completed successfully, applied the new migration, and deployed version
   `0.4.6` serving exact SHA `7346b30dce125442d7075608e4cf0e5a3d8747dd`.
   An independent source and test-body audit against the
   [repair acceptance matrix](R2-REPAIR-READINESS-2026-12-09.md#repair-acceptance-matrix)
   identifies four remaining bounded gaps, so R2.2, R2.3 and R2.4 remain open.
2. **R1 (Agent System):** the unchanged two-commit reconciled candidate
   ([79089530](https://github.com/Arcanada-one/arcana-agent-system/commit/790895304288a1d3341592ef0b9b73886a860556))
   was published through [PR302](https://github.com/Arcanada-one/arcana-agent-system/pull/302)
   without altering branch protection on `main`.
   [CI run 48388924761](https://github.com/Arcanada-one/arcana-agent-system/actions/runs/48388924761)
   passed `lint-test`, `network-exposure-lint`, `platform-contract-mock / linux`
   and `changelog`, but failed `security-audit / security-audit (rust_cargo)` on
   three newly yanked `serde` crates (`1.0.229`) in the unchanged `Cargo.lock`,
   while both `macos-15` required jobs were cancelled with zero executed steps.

No roadmap item or stage is promoted to `ACCEPTED`. All historical adverse
evidence and acceptance qualifications are preserved.

## R2: repair landed, CI passed and deployment verified

Relative to the previously pinned CI-only baseline
`48b5be6a7f51d5503147d835a59eb19e0a8490c6`, Muneral `main` advanced by two
commits
([complete comparison](https://github.com/Arcanada-one/muneral/compare/48b5be6a7f51d5503147d835a59eb19e0a8490c6...7346b30dce125442d7075608e4cf0e5a3d8747dd)):

| Commit | Timestamp (UTC) | Scope |
| --- | --- | --- |
| [43c72ad4](https://github.com/Arcanada-one/muneral/commit/43c72ad42c08caee06dcc5564dc3957a952f2129) | 2026-12-09T17:28:42Z | 20 files: additive migration `20261209173000_add_execution_epoch_authority`, monotonic `execution_epoch` trigger, append-only `task_authority_revocations`, epoch increments across task/contract/assignee/redaction/migration writers, `ResultAuthorityService` row-lock and conditional epoch update, and 15-case PostgreSQL inverse suite. Its push run [48362151055](https://github.com/Arcanada-one/muneral/actions/runs/48362151055) passed all 34 PostgreSQL result-authority tests but failed three `mutation-evidence.spec.ts` checks; deploy was skipped. |
| [7346b30d](https://github.com/Arcanada-one/muneral/commit/7346b30dce125442d7075608e4cf0e5a3d8747dd) | 2026-12-09T19:35:34Z | 3 files: scopes `TaskExecutionRecorderService` retry idempotency keys to episode/epoch (`retry:<taskId>:e<epoch>:<attemptId>:<n>`), adds episode-scoping unit tests, and truthfully regenerates `apps/api/test/assembly/mutation-results.json` (`85/85` sites killed: 76 test, 9 compiler, 0 survived). |

Raw logs for [CI & Deploy run 48387769667](https://github.com/Arcanada-one/muneral/actions/runs/48387769667)
on exact head `7346b30dce125442d7075608e4cf0e5a3d8747dd` (`completed / success`,
8 succeeded jobs, 3 expected skips: `graph-admission-setup`, `graph-admission`,
`notify-deploy-failure`) were audited directly:

- **Test job (`lint-and-test`, job 148602989994):** 130 Jest suites passed, 0
  failed (1 optional web-canary measurement suite skipped). Selected suites:
  - `test/result-authority.postgres.spec.ts`: **19 / 19 PASS**
  - `test/result-authority-r2-epoch.postgres.spec.ts`: **15 / 15 PASS**
  - `test/mutation-evidence.spec.ts`: **34 / 34 PASS**
  - `test/result-authority.contract.spec.ts`: **71 / 71 PASS**
  - `test/result-authority.migration.spec.ts`: **33 / 33 PASS**
  - `test/task-execution-recorder.service.spec.ts`: **13 / 13 PASS**
- **Deploy job (`deploy`, job 148605735341):**
  - Synced exact commit `7346b30dce125442d7075608e4cf0e5a3d8747dd` and applied
    migration `20261209173000_add_execution_epoch_authority` cleanly.
  - Deploy health check at `2026-12-09T19:40:55.3513986Z` reported
    `{"status":"ok","version":"0.4.6","build":{"sha":"7346b30dce125442d7075608e4cf0e5a3d8747dd","source":"MUNERAL_BUILD_SHA"}}`.
  - Read-only semantic aggregate readback (`MUNERAL_AGGREGATE_READBACK_V1`)
    reported `integrityOk: true` (`0` integrity failures across 2,484 execution
    states/attempts and 6,394 transitions/outbox/delivered leases).
  - Canary exited with code `3` (`some entities not_measured`, warning only, zero
    failed entities).
- **Independent live deployed check:** a direct read-only `/health` query against
  the deployed service confirmed the same running build `0.4.6` /
  `7346b30dce125442d7075608e4cf0e5a3d8747dd`.

## Independent R2 acceptance audit and remaining gaps

Full source files (`result-authority.service.ts`, `tasks.service.ts`,
`task-execution-recorder.service.ts`) and all 681 lines of
`result-authority-r2-epoch.postgres.spec.ts` at `7346b30d` were audited against
the [repair acceptance matrix](R2-REPAIR-READINESS-2026-12-09.md#repair-acceptance-matrix):

| Matrix boundary | Observed at `7346b30d` | Remaining qualification limit |
| --- | --- | --- |
| Cancellation vs result write | Cases `2a`, `2b`, `2c` pass for both winner orderings and a concurrent `Promise.allSettled` race when `expectedExecutionEpoch` is supplied. | When `TasksService.updateStatus` is called without `expectedExecutionEpoch` (`tasks.service.ts` lines 1086–1094), it executes an unconditional `tx.task.update`, so a concurrent cancel arriving after a winning result commit (which leaves `status = in_progress`) can still overwrite task status to `cancelled`. |
| Recorder failure | Cases `1.in_progress`, `1.todo`, `1.review`, `1.blocked` refuse late results with zero new completion effects even when the best-effort recorder fails. | Covered for all four adverse cancellation projections. |
| Cancel then reopen | Case `3` cancels with failing recorder, reopens to a fresh attempt and higher epoch, refuses the old attempt with zero effects, and commits the fresh attempt. | Covered for cancel → reopen. |
| Contract and condition change + A → B → A | Case `4a` proves `CONTRACT_A → CONTRACT_B → CONTRACT_A` monotonically advances epoch (`+1`, `+2`) and refuses the stale attempt; case `4b` covers description update, metadata update and assignee removal. | Component/service PostgreSQL proof only; combined R1+R2 end-to-end task path remains open while R1 is blocked. |
| Revocation and expiry | Case `5a` proves declared-clock expiry at the exact boundary (`18:05:00Z` refused, `18:04:59Z` accepted); case `5b` proves `revokeAuthority` refuses the stale attempt with zero effects. | Two gaps remain: (1) `result-authority.service.ts` lines 328–358 sample `clock.now()` and check `expiresAt` **before** `SELECT ... FROM public.tasks WHERE id = ... FOR UPDATE`, so lock-wait across an expiry boundary is not rechecked post-lock; (2) case `5b` asserts refusal only and does not execute the fresh reopened attempt named in its title. |
| Exact retry and collision | Case `6` replays the identical receipt (`replayed: true`, zero new effects) after cancellation and returns `ResultMutationCollisionError` on altered payload. | Covered. |
| Repeated reconstruction and recovery | Case `7` runs two `PrismaClient` + service reconstruction cycles after cancellation and confirms refusal with zero effects. | Case `7` body exercises cancellation only and does not verify reconstruction after `revokeAuthority` or expiry; OS/database crash recovery remains untested. |
| Migration and all writers | Case `8` verifies DB trigger rejects epoch decrease, `task_authority_revocations` rejects `UPDATE`/`DELETE`, and idempotent status retry preserves epoch; `7346b30d` scopes retry idempotency keys to episode/epoch. | Covered within Muneral's PostgreSQL migration and service boundary. |

Because those four bounded gaps remain open and R1 is still blocked for the
integrated task path, R2.2, R2.3 and R2.4 stay open.

## R1: PR302 opened and CI blockers diagnosed

Remote Agent System `main` remains `0f4efbff2ad6829fb81e482dc055a6602226060e`,
with the existing six required status checks and `enforce_admins: true`
unchanged. No branch protection rule was weakened.

Instead, the unchanged two-commit reconciled candidate
`790895304288a1d3341592ef0b9b73886a860556` (tree
`0e0e04319372828e05cdbeaadb215efd7fd25fd7`, 4 files) was opened as
[PR302](https://github.com/Arcanada-one/arcana-agent-system/pull/302), triggering
two pull-request workflows:

| Workflow / job | Run / job ID | Result | Finding |
| --- | --- | --- | --- |
| `ci` / `lint-test` | [48388924761](https://github.com/Arcanada-one/arcana-agent-system/actions/runs/48388924761) / 148606998468 | **success** | Candidate Rust format, tests and workspace publish dry-run passed on `79089530`. |
| `ci` / `network-exposure-lint` | 48388924761 / 148606998099 | **success** | Passed. |
| `ci` / `platform-contract-mock / linux` | 48388924761 / 148607004307 | **success** | Passed. |
| `ci` / `changelog` | 48388924761 / 148606998805 | **success** | Passed. |
| `ci` / `release-pending` | 48388924761 / 148607002032 | skipped | Expected on `pull_request`. |
| `ci` / `security-audit (rust_cargo)` | 48388924761 / 148607013019 | **failure** | Required check failed with `3 denied warnings found`: `serde v1.0.229`, `serde_core v1.0.229`, and `serde_derive v1.0.229` in `Cargo.lock` are newly yanked on crates.io (`1.0.230` published `2026-12-08T22:29:31Z`). No CVE was reported; `Cargo.lock` is identical to `main`. |
| `ci` / `platform-contract-mock / macos` | 48388924761 / 148606998436 | **cancelled** | Required `macos-15` job completed as `cancelled` with zero executed steps at `19:56:47Z` (~15 min after queue). |
| `ci` / `platform-native-negative-controls / macos-xpc-sandbox` | 48388924761 / 148606998508 | **cancelled** | Required `macos-15` job completed as `cancelled` with zero executed steps at `19:56:47Z` (~15 min after queue). |
| `graph-admission` | [48388923409](https://github.com/Arcanada-one/arcana-agent-system/actions/runs/48388923409) / 148607002112 | **failure** | Refused with `AUTOMATED_AUTHOR_NOT_ELIGIBLE` and `RECEIPT_MISSING` (no `ChangeAdmissionReceipt/v1` for `0f4efbff..79089530`); not among the six required branch-protection contexts. |

The security-audit failure cannot be resolved by rerunning unchanged inputs: the
owning integrator must update the yanked `serde` lock entries (e.g., to
non-yanked `1.0.230`), obtain the required macOS checks, and reconcile the
resulting `main` commit before downstream R1/producer-reader integration
proceeds. PR302 is not merged, and R1.2b/R1.2c/R1.3b/R1.4 remain open.

## Remaining actions and verification limits

1. **R1 owning component:** update the yanked `serde`/`serde_core`/`serde_derive`
   `1.0.229` lock entries in `Arcanada-one/arcana-agent-system`, produce valid
   admission/CI evidence including the required `macos-15` checks, and complete
   integration into `main`.
2. **R2 owning component:** close the four bounded acceptance gaps in Muneral
   (recheck `expiresAt` after acquiring the task row lock, add the fresh reopen
   and positive commit to revocation case `5b`, extend reconstruction case `7`
   to cover revocation and expiry, and clarify or guard unconditional
   `updateStatus` without `expectedExecutionEpoch`).
3. **Daybreak setup:** remains incomplete because this repository is still
   absent from the connected Daybreak repository list; no scan was configured or
   executed.

The accompanying [source/CI snapshot](r2-deployed-r1-pr302-source-state-2026-12-09.json)
records exact hashes, CI job results and live health readback;
[validation](r2-deployed-r1-pr302-validation-2026-12-09.json) records the full
documentation, link, roadmap-counter and Python test-suite checks executed on
this repository. No product code was modified or executed locally by this
reviewer.

**Work items: 14 done, 21 remaining, 35 total.**
**Stages: 1 done, 4 remaining, 5 total.**
No status or acceptance criterion changed. See the
[derived counter](roadmap-count-r2-deployed-2026-12-09.json).
