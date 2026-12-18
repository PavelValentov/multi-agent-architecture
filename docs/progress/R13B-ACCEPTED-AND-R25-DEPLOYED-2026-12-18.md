# Cycle 8 audit: R1.3b accepted, R1.2b/R1.2c/R1.4c advances, and R2.5 deployed at Muneral 5668399a — 18 December 2026

## Result and scope

This cycle audits public repository, CI, deployment and conformance advances
across `2026-12-10` through `2026-12-18` following the
[Cycle 7 R1.4c landing and offline R2.5/R4 conformance audit](R14C-LANDED-AND-R25-R4-CONFORMANCE-2026-12-10.md):

1. **R1.3b — Promoted to `ACCEPTED` with explicit bounded residual:**
   An authenticated task-run authority verification provider is deployed live
   at Auth commit
   [b991a073](https://github.com/Arcanada-one/auth-arcana/commit/b991a07331777be81fc03357b9cbe7c465327246)
   with migration `0011_task_run_authority`, deploy run `49808533171`
   (`2026-12-16T13:31:51Z`, `success`) and live `GET /health` returning `200`
   with `status: "ok"`. Shipping Agent System wired that live HTTP provider
   into `arcana run --work-item` at
   [b3d275e7](https://github.com/Arcanada-one/arcana-agent-system/commit/b3d275e793bdb978c5947ec3eb6d7d49a5eabfef)
   through current `main`
   [a3948ef1](https://github.com/Arcanada-one/arcana-agent-system/commit/a3948ef1f637ec5098b8262cbbd33201b51a4545),
   replacing `UnavailableContractAuthority`. Push
   [CI run 50180815482](https://github.com/Arcanada-one/arcana-agent-system/actions/runs/50180815482)
   and scheduled
   [CI run 50299816141](https://github.com/Arcanada-one/arcana-agent-system/actions/runs/50299816141)
   passed 5/5 runnable jobs including `1,293` native tests (`0` failed, `7`
   ignored), MSRV `1.95` verification and `cargo publish --workspace --dry-run`.
   Live positive, mismatch and expired controls plus two authorized live runs
   persisted `VerifiedAuthoritySnapshot` metadata into Capture v3. **Bounded
   residual:** a live active revocation probe returning `403 CONTRACT_REVOKED`
   and an HTTP issuance route remain unmeasured, so aggregate **`R1.3` stays
   `BLOCKED`**.
2. **R1.2b and R1.2c — Public member-only spec and strict reader landed; both stay `BLOCKED`:**
   Knowledge Contract landed `arcanada-kc2-tools/v1` with 68 vectors at
   [b9c23893](https://github.com/Arcanada-one/knowledge-contract/commit/b9c23893b5c577ba81936a4adf4b5ac7be217357),
   and Agent System reconciled the member-only strict reader onto `main` at
   [0979d163](https://github.com/Arcanada-one/arcana-agent-system/commit/0979d1637d666009787224f24ef40607e252cd6b)
   while closing
   [PR #273](https://github.com/Arcanada-one/arcana-agent-system/pull/273)
   unmerged with recorded source disposition (`44/44` reader vectors pass; `24`
   producer vectors skipped). Both items remain `BLOCKED` pending an admitted
   live protected policy source with non-empty allowlist emission, owner-pinned
   full-body and manifest schemas, and verification against a live KC2 endpoint.
3. **R1.4c and R1.4 — Capture v3 and atomic `observation/v1` exporter landed; both remain open:**
   Agent System landed Capture v3 authority recording at
   [93051070](https://github.com/Arcanada-one/arcana-agent-system/commit/930510704117b25e6ee1ad3c8728e96450507d6d)
   and the atomic `observation/v1` exporter through
   [a3948ef1](https://github.com/Arcanada-one/arcana-agent-system/commit/a3948ef1f637ec5098b8262cbbd33201b51a4545).
   `R1.4c` remains `ACTIVE` pending an isolated read-only `--cwd` snapshot
   eliminating shared-checkout `tree_changed` noise, rendered web-view checks,
   strict policy routing, disposition of the remaining three shell/Bats and
   JavaScript/workflow non-Rust items in
   [next-actions.json](../../conformance/capture_profile/nonrust/next-actions.json),
   and macOS native CI execution. `R1.4` and Stage `R1` remain `BLOCKED`
   pending `R1.2b`/`R1.2c`, live `R1.3` revocation closure, end-to-end execution
   of the selected read-only scenario under the strict profile, and fresh-session
   recovery.
4. **R2.5 — Durable PostgreSQL 16 budget reservation ledger landed and deployed at Muneral `5668399a`; stays open on roadmap:**
   Muneral `main` landed commit
   [5668399a](https://github.com/Arcanada-one/muneral/commit/5668399a72de11b4b06ae5821e9e9652e9f424a5)
   with additive migration `20261211120000_add_budget_reservation_ledger`,
   `BudgetLedgerService` and `12/12` disposable PostgreSQL 16 proofs in
   `apps/api/test/budget-ledger.postgres.spec.ts`. Push
   [CI & Deploy run 48748121537](https://github.com/Arcanada-one/muneral/actions/runs/48748121537)
   passed `8/8` runnable jobs (`134/134` Jest suites / `2,127` passing tests,
   `34/34` mutation-evidence checks, `19/19` baseline and `17/17` R2 epoch
   PostgreSQL proofs, `12/12` R2.5 budget-ledger proofs), applied the migration,
   passed post-deploy canary and semantic aggregate readback (`integrityOk: true`),
   and serves live `/health` `0.4.6` at `5668399a`. The offline conformance
   record
   [muneral-5668399a-audit.json](../../examples/r25-reservations/muneral-5668399a-audit.json)
   evaluates `5/5` proof classes as `satisfied` with
   `roadmap_promotion_authorized: false`. `R2.5` remains open (not `ACCEPTED`)
   pending HTTP/runtime wiring, resolution of the bounded design limits below,
   restoring non-cancelled push deploys after `5668399a`, and an integrated
   multi-worker exhaustion proof.
5. **R2.1, R2.6, R3 and R4 — Remain open:**
   No integrated transcript-less restart/recovery run (`R2.1`), separately
   scoped mutating-receiver lost-ack pilot (`R2.6`), live two-worker R3
   fencing/dependency/comparative benchmark (`R3.1`–`R3.5`) or live R4
   Scrutator/Code Mode/adaptive-team evaluation (`R4.1`–`R4.5`) has been
   executed.

One work item (`R1.3b`) is promoted to `ACCEPTED` with its explicit bounded
residual. No stage and no other work item is promoted.

## R1.3b: live authenticated task-run authority provider and composition-root wiring

Two public component changes close the R1.3b integration deliverable:

- **Authority provider (`Arcanada-one/auth-arcana`):** commit
  [b991a073](https://github.com/Arcanada-one/auth-arcana/commit/b991a07331777be81fc03357b9cbe7c465327246)
  adds `POST /api/v1/task-run/authority/verify` using EdDSA
  `arcana-task-run-authority+jwt` verification, a seven-step refusal table
  aligned with Agent System refusal codes, and additive migration
  `0011_task_run_authority`. Push CI run `49806180656` passed, production
  deploy run `49808533171` (`2026-12-16T13:31:51Z`) applied migration `0011`
  and completed cutover with `11/11` post-commit health checks passing, and
  live `GET /health` returns HTTP `200` (`status: "ok"`, `version: "0.3.0"`).
- **Agent System consumer (`Arcanada-one/arcana-agent-system`):** commits
  `aa3d17f4` through
  [b3d275e7](https://github.com/Arcanada-one/arcana-agent-system/commit/b3d275e793bdb978c5947ec3eb6d7d49a5eabfef)
  and
  [a3948ef1](https://github.com/Arcanada-one/arcana-agent-system/commit/a3948ef1f637ec5098b8262cbbd33201b51a4545)
  implement `TaskRunAuthorityClient`, fixed-path `0600` non-symlink
  composition-root config loading, operator check `arcana authority-config`,
  live wiring in `arcana run --work-item` replacing
  `UnavailableContractAuthority`, and `CREDENTIALS_DIRECTORY` test isolation.
  Push
  [CI run 50180815482](https://github.com/Arcanada-one/arcana-agent-system/actions/runs/50180815482)
  and scheduled
  [CI run 50299816141](https://github.com/Arcanada-one/arcana-agent-system/actions/runs/50299816141)
  both passed `5/5` runnable jobs (`1,293` passing native tests, `0` failed,
  `7` ignored, MSRV `1.95` enforced, `cargo publish --workspace --dry-run`
  passing for all 9 crates at `0.2.0`; macOS native CI remains unmeasured).
- **Live observations and bounded residual:** live positive, mismatch and
  expired controls plus two live authorized task runs persisted non-secret
  `VerifiedAuthoritySnapshot` fields (`gen 1/1`, zero secret/instrument
  leakage) in Capture v3. Live active revocation returning `403 CONTRACT_REVOKED`
  and an HTTP issuance endpoint remain unmeasured, so aggregate `R1.3` stays
  `BLOCKED` until a live active-revocation negative control is observed.

## R1.2b, R1.2c and R1.4c: strict member-only reader, Capture v3 and remaining R1 blockers

- **R1.2b (`Arcanada-one/knowledge-contract`):** commit
  [b9c23893](https://github.com/Arcanada-one/knowledge-contract/commit/b9c23893b5c577ba81936a4adf4b5ac7be217357)
  publishes the member-only `arcanada-kc2-tools/v1` specification, schema and
  68 test vectors. Live protected policy admission remains open because the
  current producer rejects non-empty `allow` policies and full-body/manifest
  schemas lack an admitted owner revision.
- **R1.2c (`Arcanada-one/arcana-agent-system`):** commit
  [0979d163](https://github.com/Arcanada-one/arcana-agent-system/commit/0979d1637d666009787224f24ef40607e252cd6b)
  reconciles the strict `arcanada-kc2-tools/v1` reader onto `main` and closes
  [PR #273](https://github.com/Arcanada-one/arcana-agent-system/pull/273)
  unmerged with recorded source disposition (`44/44` reader vectors pass; `24`
  producer vectors skipped). Live KC2 endpoint verification and non-synthetic
  protected policy enforcement remain open, and the two live runs exercised the
  legacy `--contract-file` route rather than `--contract-profile arcanada-kc2-tools/v1`.
- **R1.4c (`Arcanada-one/arcana-agent-system`):** commits
  [93051070](https://github.com/Arcanada-one/arcana-agent-system/commit/930510704117b25e6ee1ad3c8728e96450507d6d)
  through
  [a3948ef1](https://github.com/Arcanada-one/arcana-agent-system/commit/a3948ef1f637ec5098b8262cbbd33201b51a4545)
  add Capture v3 authority fields and atomic staged `observation/v1` export
  (`run.json`, `attempt.json`, `artifact-final-output.json`, `SHA256SUMS`) with
  strict refusal-code and RFC-3339-UTC validation. Open obligations remain:
  isolated read-only `--cwd` capture snapshots to eliminate `tree_changed`,
  rendered web verification, strict policy routing, the remaining three
  shell/Bats and JavaScript/workflow non-Rust items in
  [next-actions.json](../../conformance/capture_profile/nonrust/next-actions.json),
  and macOS native CI.

## R2.5: durable budget reservation ledger at Muneral 5668399a

Relative to `dfd4a7effe5870cae7ade6249669d45ce71551fd`, Muneral `main` landed
commit
[5668399a](https://github.com/Arcanada-one/muneral/commit/5668399a72de11b4b06ae5821e9e9652e9f424a5)
on `2026-12-11T08:48:02Z` (`+2,260/-0` across 7 files):

- **Database schema and invariants:** purely additive migration
  `20261211120000_add_budget_reservation_ledger` creates `budget_allocations`,
  `budget_reservations` and append-only `budget_ledger_entries` using strict
  `BIGINT` minor units, `CHECK (child_allocated + settled_spend + reserved_exposure + unresolved_exposure <= authorized_limit)`,
  non-negative and `settled_amount <= reserved_amount` checks,
  `UNIQUE (allocation_id, idempotency_key)` and
  `UNIQUE (settlement_idempotency_key)`, `SECURITY DEFINER` immutability and
  monotonic-version triggers on `budget_allocations`, and append-only
  `UPDATE`/`DELETE`/`TRUNCATE` guards on `budget_ledger_entries`.
- **Service concurrency and clock discipline:**
  `apps/api/src/budget-ledger/budget-ledger.service.ts` locks allocations
  `FOR UPDATE` in canonical parent-before-child-before-reservation order, reads
  `SELECT clock_timestamp() AS now` in a separate SQL statement after the lock
  returns, moves lapsed leases conservatively to `unresolved`, computes
  `dispatchAllowed` only after transaction commit, and replays stored
  settlement receipts idempotently without disturbing peer reservations.
- **CI & Deploy verification:** push
  [CI & Deploy run 48748121537](https://github.com/Arcanada-one/muneral/actions/runs/48748121537)
  (`2026-12-11T08:48:10Z` to `08:55:48Z`, `458 s`, `completed / success`)
  passed all `8/8` runnable jobs (`3` skipped):
  - `lint-and-test`: `134/134` passed Jest suites (`2,127` passing tests, `0`
    failed), including `12/12` in `test/budget-ledger.postgres.spec.ts` on
    disposable PostgreSQL 16, `17/17` in
    `test/result-authority-r2-epoch.postgres.spec.ts`, `19/19` in
    `test/result-authority.postgres.spec.ts` and `34/34` in
    `test/mutation-evidence.spec.ts`.
  - `deploy`: applied `20261211120000_add_budget_reservation_ledger`, verified
    `/health` returning `{"status":"ok","version":"0.4.6","build":{"sha":"5668399a72de11b4b06ae5821e9e9652e9f424a5","source":"MUNERAL_BUILD_SHA"}}`
    (re-verified live on `2026-12-18`), passed post-deploy canary
    (`verified: 77`, `not_measured: 2`, `failed: 0`), and passed read-only
    semantic aggregate readback (`integrityFailures.total: 0`,
    `integrityOk: true`).
- **Subsequent `main` commits (`5668399a..92c672cc`):** Muneral `main` advanced
  five docs/CI-only commits through
  [92c672cc](https://github.com/Arcanada-one/muneral/commit/92c672cc7eef3f91b963f71c572b97047bc89b03)
  with zero `apps/` changes. Live `/health` still serves `5668399a` because
  the four subsequent push `CI & Deploy` runs (`49908331881`, `49966743318`,
  `50063703105`, `50086484548`) ended `cancelled` with zero executed jobs
  (`66933f6d` had no `CI & Deploy` run).
- **Offline conformance assessment and remaining limits:**
  [muneral-5668399a-audit.json](../../examples/r25-reservations/muneral-5668399a-audit.json)
  and
  [expected-5668399a-verdict.json](../../examples/r25-reservations/expected-5668399a-verdict.json)
  evaluate `5/5` proof classes as `satisfied` with exit code `0` and
  `roadmap_promotion_authorized: false`. Four bounded limits keep `R2.5` open:
  1. `BudgetLedgerService` has no HTTP controller or runtime worker caller wired.
  2. `budget_reservations.status` lacks an explicit `dispatched` state separating
     pre-dispatch `release()` from in-flight cancellation.
  3. Confirmed uncapped provider overruns above `reserved_amount` are rejected
     by both `settle()` and the DB `CHECK` constraint with no ledger
     reconciliation path yet.
  4. Semantic aggregate readback does not yet include `budget_*` counters, and
     no integrated multi-worker exhaustion or OS/DB crash recovery run exists.

## R2.1, R2.6, R3 and R4 status

- **R2.1 and R2.6:** open; no integrated transcript-less restart/recovery run
  across intent, dispatch, receipt and acceptance boundaries and no separately
  scoped mutating-receiver lost-ack reconciliation pilot have been executed.
- **R3.1–R3.5:** open; `muneral@5668399a` provides the unwired reservation
  ledger component for `R3.3`, while live two-subtask execution, receiving-boundary
  stale-writer fencing (`R3.2`), dependency-failure/parent-cancel controls
  (`R3.4`) and paired single-vs-two-worker quality/latency/cost comparison
  (`R3.5`) remain unexecuted.
- **R4.1–R4.5:** open; retrieval provenance fixes landed in Scrutator and a
  sandboxed Code Mode RFC with security review amendments progressed in design,
  but no live Scrutator-first eligibility/fallback pilot (`R4.1`–`R4.2`), live
  sandboxed Code Mode evaluation (`R4.3`), adaptive-team comparison (`R4.4`) or
  governed benchmark adoption (`R4.5`) has been executed.

## Validation and roadmap count

Machine records for this audit are retained in
[cycle8-source-state-2026-12-18.json](cycle8-source-state-2026-12-18.json),
[cycle8-validation-2026-12-18.json](cycle8-validation-2026-12-18.json) and
[roadmap-count-cycle8-2026-12-18.json](roadmap-count-cycle8-2026-12-18.json).
No upstream product code was modified or executed locally by this reviewer.

**Work items: 15 done, 20 remaining, 35 total.**
**Stages: 1 done, 4 remaining, 5 total.**
`R1.3b` is promoted to `ACCEPTED` with its explicit bounded residual; aggregate
`R1.3`, `R1.2b`, `R1.2c`, `R1.4c`, `R1.4`, Stage `R1`, and all `R2`–`R4`
runtime items remain open.
