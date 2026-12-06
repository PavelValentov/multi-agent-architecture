# R2 cancellation restart-persistence characterization — 6 December 2026

## Result

The R2.4 cancellation split survives complete reconstruction of the process-local
database client and authority services. The defect is therefore durable in
PostgreSQL state, not merely retained in an old service object's memory.

The independent hosted verifier ran six adverse scenarios from exact Muneral
commit `0db2a488d95c42ead8d4ddffbfb8b2329e0af945`:

```text
PASS test/r2-cross-plane-cancelled-result.postgres.spec.ts
Tests: 4 passed, 4 total
Time: 7.504 s

PASS test/r2-cross-plane-reopen-old-attempt.postgres.spec.ts
Tests: 1 passed, 1 total
Time: 6.193 s

PASS test/r2-cross-plane-restart-late-result.postgres.spec.ts
Tests: 1 passed, 1 total
Time: 6.414 s
```

The combined result is **3/3 suites and 6/6 adverse scenarios passing**. This is
current-behaviour evidence, not the owner repair and not R2.4 acceptance.

## Immutable inputs

- Muneral base:
  [`facb6b89f3a8fda7560aff8af42b077d777d90ea`](https://github.com/Arcanada-one/muneral/commit/facb6b89f3a8fda7560aff8af42b077d777d90ea).
- Test-only Muneral draft:
  [PR #491](https://github.com/Arcanada-one/muneral/pull/491).
- Exact tested Muneral head:
  [`0db2a488d95c42ead8d4ddffbfb8b2329e0af945`](https://github.com/Arcanada-one/muneral/commit/0db2a488d95c42ead8d4ddffbfb8b2329e0af945).
- Independent verifier:
  [multi-agent-architecture PR #7](https://github.com/PavelValentov/multi-agent-architecture/pull/7).
- Successful hosted run:
  [GitHub Actions run 47605045888](https://github.com/PavelValentov/multi-agent-architecture/actions/runs/47605045888),
  job `145941638574`.
- Earlier cancellation report:
  [R2-POSTGRES-ADVERSE-CHARACTERIZATION-2026-12-06.md](R2-POSTGRES-ADVERSE-CHARACTERIZATION-2026-12-06.md).
- Earlier cancel → reopen report:
  [R2-REOPEN-OLD-ATTEMPT-2026-12-06.md](R2-REOPEN-OLD-ATTEMPT-2026-12-06.md).
- Machine-readable record:
  [r2-restart-late-result-2026-12-06.json](r2-restart-late-result-2026-12-06.json).

The verifier checks out the exact Muneral commit rather than a moving branch.
Its workflow token has only `contents: read`, it receives no project secrets and
all third-party Actions are pinned by full commit SHA.

## Production seams exercised

The restart scenario uses the production implementations of:

1. `TasksService.updateStatus` for the cancellation transaction;
2. `ExecutionAuthorityService.executeCommand` for the original attempt issuance
   and start, and again after restart for result transition validation;
3. `ResultAuthorityService.commitOwnedResult` after restart;
4. Prisma clients backed by the same disposable PostgreSQL database;
5. the complete Muneral migration sequence and database constraints.

Only the post-commit cancellation recorder response is controlled to return
`failed`. No result-authority or execution-authority transition is reimplemented.

## Reproduced restart sequence

1. Insert a real task in `in_progress`.
2. Issue and start its attempt through `ExecutionAuthorityService`.
3. Store the result binding for that attempt.
4. Commit `Task.status = cancelled` through `TasksService.updateStatus`.
5. Return a controlled failure from the post-commit cancellation recorder.
6. Confirm before restart:
   - task status is `cancelled`;
   - `currentAttemptId` still names the original attempt;
   - the original attempt remains `running`.
7. Record the current transition and outbox counts.
8. Disconnect the original Prisma client and discard every process-local
   `TasksService`, `ExecutionAuthorityService` and `ResultAuthorityService`
   instance.
9. Construct a new Prisma client, new `ExecutionAuthorityService` and new
   `ResultAuthorityService` against the same PostgreSQL database.
10. Confirm after reconstruction and before result submission:
    - task status is still `cancelled`;
    - the original attempt is still current;
    - the original attempt is still `running`.
11. Submit the pre-cancellation result through the newly constructed production
    result authority.
12. Confirm the adverse outcome:
    - the result is accepted;
    - the original attempt becomes `succeeded`;
    - `currentAttemptId` is cleared;
    - one result node and one committed-result reference are written;
    - one completion transition and one completion outbox fact are added;
    - the task nevertheless remains `cancelled`.

This establishes that the stale authority is encoded in durable rows. Restarting
the API process does not reconcile the task projection with the execution
aggregate and does not make cancellation authoritative for result acceptance.

## Verification environment

```text
Runner:       GitHub-hosted Ubuntu 26.04.1
PostgreSQL:   16.16, service image postgres:16
Node:         26.13.0
pnpm:         11.5.2
Prisma:       7.10.1
Muneral head: 0db2a488d95c42ead8d4ddffbfb8b2329e0af945
```

The exact command was:

```bash
pnpm --filter @muneral/api exec node scripts/run-jest-isolated.mjs \
  --min-test-files 3 \
  --runTestsByPath \
  test/r2-cross-plane-cancelled-result.postgres.spec.ts \
  test/r2-cross-plane-reopen-old-attempt.postgres.spec.ts \
  test/r2-cross-plane-restart-late-result.postgres.spec.ts
```

Three task-owned databases were created. Each received the complete migration
sequence and was dropped after its suite. The harness reported that no shared or
production database was touched.

The run emitted the repository's existing warnings:

- Prisma 7.10.1 lists Node 20.19+, 22.12+ and 24+ while the repository CI pin is
  Node 26.13.0;
- `ts-jest` emitted TS151002 warnings about hybrid modules and
  `isolatedModules`.

Neither warning prevented client generation or any of the three target suites.

## Required fixed outcome

The owner candidate must invert the restart scenario:

- cancellation or supersession is committed in the authoritative transaction,
  not left to a post-commit best-effort recorder;
- reconstructing every service from PostgreSQL restores the cancellation or
  supersession decision;
- the original attempt is not current and cannot remain executable;
- the old binding cannot authorize a result after restart;
- submitting the old result returns a typed stale-epoch or task/attempt-binding
  refusal;
- the task and current valid attempt remain unchanged;
- zero result nodes, committed-result references, receipts, completion
  transitions or completion outbox facts are added;
- repeated restarts preserve the same refusal.

The check must occur in the same transaction that would commit the result. An
in-memory guard, preflight read or eventual recorder cannot establish this
property.

## Remaining R2.4 acceptance evidence

The independent adverse package now covers four cancellation projections,
cancel → reopen and one complete process restart. The owner integration still
must demonstrate:

1. atomic winner selection between cancellation and result commitment;
2. all six adverse tests inverted to typed, zero-effect refusal;
3. a task/status revision or execution epoch shared by every relevant writer;
4. changed requirements, contract, target, recipient or approved arguments
   invalidate the old attempt;
5. revocation and expiry are rechecked at result commit;
6. exact retry is side-effect-free;
7. conflicting result or idempotency identity is refused;
8. the fixed result survives repeated process restarts and independent review.

## Roadmap effect

The evidence class has advanced from a same-process split-plane observation to a
durable restart-persistence observation. It still does not provide the repair,
deployment or stage acceptance.

**Work-item count: 14 done, 21 remaining, 35 total.**
**Stage count: 1 done, 4 remaining, 5 total stages.**
