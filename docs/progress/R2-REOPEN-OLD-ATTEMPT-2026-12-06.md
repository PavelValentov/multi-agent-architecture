# R2 cancel → reopen old-attempt characterization — 6 December 2026

## Result

The R2.4 epoch/reopen gap is now reproduced against **real PostgreSQL 16**
through the production Muneral task-status, execution-recorder, execution-authority
and result-authority services.

The independent hosted verifier ran the four previously retained cancellation
projections and the new cancel → reopen scenario from exact Muneral commit
`286228679600ff662ee911c0d3df075a6529fbed`.

```text
PASS test/r2-cross-plane-cancelled-result.postgres.spec.ts
Tests: 4 passed, 4 total
Time: 6.252 s

PASS test/r2-cross-plane-reopen-old-attempt.postgres.spec.ts
Tests: 1 passed, 1 total
Time: 5.02 s
```

Both discovered test files passed: **2/2 suites and 5/5 adverse scenarios**.
This confirms current unsafe behaviour; it is not the owner repair and does not
accept or close R2.4.

## Immutable inputs

- Muneral base: `facb6b89f3a8fda7560aff8af42b077d777d90ea`.
- Test-only Muneral draft: [PR #491](https://github.com/Arcanada-one/muneral/pull/491).
- Exact tested Muneral head:
  [`286228679600ff662ee911c0d3df075a6529fbed`](https://github.com/Arcanada-one/muneral/commit/286228679600ff662ee911c0d3df075a6529fbed).
- Independent verifier: [architecture PR #5](https://github.com/PavelValentov/multi-agent-architecture/pull/5).
- Successful hosted run:
  [GitHub Actions run 47603949928](https://github.com/PavelValentov/multi-agent-architecture/actions/runs/47603949928),
  job `145938218064`.
- Earlier four-case report:
  [R2-POSTGRES-ADVERSE-CHARACTERIZATION-2026-12-06.md](R2-POSTGRES-ADVERSE-CHARACTERIZATION-2026-12-06.md).
- Machine record:
  [r2-reopen-old-attempt-2026-12-06.json](r2-reopen-old-attempt-2026-12-06.json).

The verifier checked out an immutable commit, used a `contents: read` token,
contained no project secrets and pinned third-party Actions by full commit SHA.

## Production seams exercised

The new scenario uses the real implementations of:

1. `TasksService.updateStatus` for cancellation and both reopen transitions;
2. `TaskExecutionRecorderService.onStatusTransition` for the production handling
   of `todo` and re-entry to `in_progress`;
3. `ExecutionAuthorityService` for the original attempt issuance and start;
4. `ResultAuthorityService.commitOwnedResult` for late result acceptance;
5. Prisma relations and the complete Muneral migration sequence on a disposable
   PostgreSQL database.

Only the recorder response for the cancellation transition is controlled to
return `failed` after the task transaction commits. All later recorder behaviour
is production behaviour.

## Reproduced sequence

1. Insert a task in `in_progress`.
2. Issue and start its original attempt through `ExecutionAuthorityService`.
3. Store the result binding for that original attempt.
4. Call the production task-status writer to move the task to `cancelled`.
5. Return a controlled failure from the post-commit cancellation recorder.
6. Reopen through the production status map:
   `cancelled → todo → in_progress`.
7. For `todo`, the production recorder performs no execution-authority action.
8. On re-entry to `in_progress`, the production recorder finds the original
   attempt still `running` and returns `attempt already running`; it does not
   issue a new attempt.
9. Confirm before result acceptance:
   - task status is `in_progress`;
   - `currentAttemptId` is still the pre-cancellation attempt;
   - that attempt is still `running`;
   - the task has exactly one execution attempt;
   - all three task status transitions were durably logged.
10. Submit a result bound to the pre-cancellation attempt.
11. Confirm the current adverse outcome:
    - the old result is accepted;
    - the pre-cancellation attempt becomes `succeeded`;
    - `currentAttemptId` is cleared;
    - a result node and committed-result reference are written;
    - a completion transition and completion outbox fact are written;
    - the task row remains `in_progress` in the reopened episode.

The newly opened task episode therefore has no independent execution identity.
A result authorized before cancellation can complete work after reopen.

## Verification environment

```text
Runner:       GitHub-hosted Ubuntu 26.04.1
PostgreSQL:   16.16, service image postgres:16
Node:         26.13.0
pnpm:         11.5.2
Prisma:       7.10.1
Muneral head: 286228679600ff662ee911c0d3df075a6529fbed
```

The exact command was:

```bash
pnpm --filter @muneral/api exec node scripts/run-jest-isolated.mjs \
  --min-test-files 2 \
  --runTestsByPath \
  test/r2-cross-plane-cancelled-result.postgres.spec.ts \
  test/r2-cross-plane-reopen-old-attempt.postgres.spec.ts
```

Each file created its own disposable database, applied all Muneral migrations
and dropped the database afterwards. The harness explicitly reported that no
shared or production database was touched.

The install emitted the repository's existing Prisma warning: Prisma 7.10.1
lists Node 20.19+, 22.12+ and 24+ as supported while the repository CI pin is
Node 26.13.0. Client generation and both target suites completed successfully;
this compatibility warning did not determine the R2.4 result.

## Required fixed outcome

The owner candidate must invert the new scenario:

- cancellation closes or permanently supersedes the original attempt inside the
  authoritative transition boundary;
- reopen increments a task/status revision or creates a new execution epoch;
- reopen creates and starts a distinct attempt;
- the old binding cannot authorize a result for the new epoch;
- submission of the old result returns a typed stale-epoch or task/attempt-binding
  refusal;
- task status and the new attempt remain unchanged by the refused old result;
- zero new result nodes, committed-result references, receipts, completion
  transitions or completion outbox facts are written;
- the refusal remains true after process restart.

A new attempt ID alone is insufficient if the old result can still be accepted.
The task revision/epoch, current attempt and approved execution conditions must
all be rechecked in the same transaction that would commit the result.

## Remaining R2.4 evidence

The following owner evidence is still required:

1. atomic winner selection between cancellation and result commitment;
2. inverse assertions for all four queued/running/paused cancellation cases;
3. the fixed cancel → reopen behaviour described above;
4. restart cannot restore cancelled or superseded authority;
5. changes to requirements, contract, target, recipient or approved arguments
   invalidate the old attempt;
6. revocation and expiry are rechecked at result commit;
7. exact retry is side-effect-free;
8. conflicting reuse of result or idempotency identity is refused.

## Roadmap effect

This observation strengthens the R2.4 evidence class from cancellation-only
split-plane behaviour to an integrated cancel → reopen epoch failure. It does
not provide the repair, deployment or stage acceptance.

**Work-item count: 14 done, 21 remaining, 35 total.**
**Stage count: 1 done, 4 remaining, 5 total stages.**
