# R2 PostgreSQL adverse characterization — 6 December 2026

## Result

The R2.4 cancellation gap is now reproduced against **real PostgreSQL 16**
through the production Muneral task-status and result-authority services.

Four adverse characterizations passed on an isolated GitHub-hosted runner:

```text
PASS test/r2-cross-plane-cancelled-result.postgres.spec.ts
  R2.4 cross-plane cancellation — PostgreSQL adverse characterization
    ✓ commits a late result after cancelling in_progress work when the recorder fails
    ✓ commits a late result after cancelling todo work when the recorder fails
    ✓ commits a late result after cancelling review work when the recorder fails
    ✓ commits a late result after cancelling blocked work when the recorder fails

Test Suites: 1 passed, 1 total
Tests:       4 passed, 4 total
Time:        7.727 s
```

This is an **adverse current-behaviour confirmation**, not a repair and not an
accepted architectural outcome. R2.4 remains open.

## Immutable inputs

- Muneral base inspected earlier:
  [`facb6b89f3a8fda7560aff8af42b077d777d90ea`](https://github.com/Arcanada-one/muneral/commit/facb6b89f3a8fda7560aff8af42b077d777d90ea).
- Test-only Muneral draft:
  [PR #491](https://github.com/Arcanada-one/muneral/pull/491).
- Exact tested Muneral head:
  [`d2808e6a85ddb4e7b26416cb49b6e47602aae08b`](https://github.com/Arcanada-one/muneral/commit/d2808e6a85ddb4e7b26416cb49b6e47602aae08b).
- Independent verifier:
  [multi-agent-architecture PR #3](https://github.com/PavelValentov/multi-agent-architecture/pull/3).
- Successful hosted run:
  [GitHub Actions run 47601901734](https://github.com/PavelValentov/multi-agent-architecture/actions/runs/47601901734),
  job `145931782463`.
- Machine-readable record:
  [`r2-postgres-adverse-characterization-2026-12-06.json`](r2-postgres-adverse-characterization-2026-12-06.json).

The verifier checks out the exact Muneral commit, not a moving branch.
Third-party Actions are pinned by immutable SHA and the workflow token has only
`contents: read`.

## Production seams exercised

The test does not reimplement the two central service methods. It exercises:

1. `TasksService.updateStatus` for the task projection transition and activity
   write;
2. `ExecutionAuthorityService` for issuance and start of the real attempt;
3. `ResultAuthorityService.commitOwnedResult` for result acceptance and the
   atomic attempt/result/reference/receipt/outbox write set;
4. Prisma relations and the complete Muneral migration sequence on a disposable
   PostgreSQL database.

Only the execution-recorder outcome is controlled: after the task transaction
commits cancellation, the injected recorder returns `failed`. This models the
production service's documented post-commit, best-effort boundary without
replacing either the task-status writer or result-authority writer.

## Reproduced sequence

For every case the test performs the following sequence:

1. Insert a real task and issue/start its execution attempt through
   `ExecutionAuthorityService`.
2. Establish the pre-existing task/attempt/card result binding required by
   `ResultAuthorityService`.
3. Where applicable, use `TasksService.updateStatus` to move the task projection
   from `in_progress` to `todo`, `review` or `blocked`. The execution attempt
   remains running, matching the current recorder lifecycle.
4. Use `TasksService.updateStatus` again to commit `cancelled`.
5. Make the post-commit recorder return a controlled `failed` outcome.
6. Confirm the split state:
   - `Task.status = cancelled`;
   - `TaskExecutionState.currentAttemptId` still names the original attempt;
   - the original attempt remains `running`.
7. Submit a late owned-result mutation through the production
   `ResultAuthorityService`.
8. Confirm the current adverse outcome:
   - the result is accepted;
   - the old attempt becomes `succeeded`;
   - current attempt is cleared;
   - one result node and one committed-result reference exist;
   - one execution transition and one outbox event are added;
   - the authoritative task row nevertheless remains `cancelled`.

## Covered work classes

| Task projection before cancellation | R2.4 class | Result on current code |
| --- | --- | --- |
| `in_progress` | running work | Late result committed |
| `todo` | queued projection while attempt is running | Late result committed |
| `review` | paused/review projection | Late result committed |
| `blocked` | paused/blocked projection | Late result committed |

The result shows that cancellation semantics cannot be certified solely from the
execution aggregate. The task plane and attempt plane must be reconciled at the
same result-acceptance boundary.

## Verification environment

```text
Runner:       GitHub-hosted Ubuntu 26.04.1
PostgreSQL:   16.16, service image postgres:16
Node:         26.13.0
pnpm:         11.5.2
Prisma:       7.10.1
Muneral head: d2808e6a85ddb4e7b26416cb49b6e47602aae08b
```

The command was:

```bash
pnpm --filter @muneral/api exec node scripts/run-jest-isolated.mjs \
  --min-test-files 1 \
  --runTestsByPath test/r2-cross-plane-cancelled-result.postgres.spec.ts
```

The disposable harness created its own database, applied the complete migration
set, dropped that database after the test and reported that no shared or
production database was touched.

The install emitted Prisma's existing Node-support warning because Prisma 7.10.1
names Node 20.19+, 22.12+ and 24+ while the repository CI pin is Node 26.13.0.
Client generation and the target test completed successfully. That warning is a
separate compatibility observation; it did not determine the R2.4 result.

## Initial verifier defect and correction

The verifier's first run failed before test execution because `setup-node` was
asked to initialize a pnpm cache before Corepack had exposed `pnpm` in `PATH`.
PostgreSQL was already healthy and the exact Muneral commit had been checked out.
The workflow order was corrected using Muneral's existing CI pattern:

1. enable the package-manager shim;
2. run `setup-node` with pnpm cache enabled;
3. install the frozen lockfile.

The corrected run completed every step successfully. The initial workflow error
is not counted as a Muneral test failure.

## Required fixed outcome

The owner candidate must invert all four adverse assertions. For each case,
result acceptance after cancellation must produce:

- a typed task/attempt binding or stale-epoch refusal;
- `Task.status = cancelled` unchanged;
- the old attempt cancelled or permanently superseded;
- zero new result nodes;
- zero new committed-result references or receipts;
- zero new completion transitions;
- zero new outbox completion facts.

The check must occur inside the result commit transaction. A preflight read or a
post-commit recorder cannot establish this guarantee.

## Remaining R2.2–R2.4 acceptance work

The four cases close the previous uncertainty about whether the split-plane
problem can be reproduced on actual PostgreSQL. They do **not** complete the
roadmap item. The owner integration still has to demonstrate:

1. atomic winner selection between cancellation and result commitment;
2. a real task/status revision or execution epoch shared by all relevant writers;
3. cancellation and result rejection after process restart;
4. cancel → reopen with a new epoch/attempt and permanent rejection of the old attempt;
5. invalidation after changes to arguments, recipient, target or contract version;
6. revocation/expiry rechecked at the result write boundary;
7. exact idempotent replay without duplicate task, result, transition or outbox effects;
8. collision refusal when an idempotency/result identity is reused with changed content.

The draft PR #491 deliberately preserves the adverse expectation as a red/green
handoff. It must not be merged unchanged as accepted behaviour. The assigned
Muneral owner should carry or reproduce the scenarios on the repair branch and
change them to assert the fixed outcome.

## Roadmap effect

R2.4 has stronger evidence but remains open. This run changes the evidence class
from a component model to an integrated PostgreSQL adverse observation for the
named service boundary. It does not provide a passing repair, deployment or
stage acceptance.

**Work-item count: 14 done, 21 remaining, 35 total.**
**Stage count: 1 done, 4 remaining, 5 total stages.**
