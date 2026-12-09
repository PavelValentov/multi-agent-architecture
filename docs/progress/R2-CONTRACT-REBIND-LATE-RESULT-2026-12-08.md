# R2.3 contract rebinding accepts a stale result — 8 December 2026

## Result

A seventh integrated adverse scenario is now reproduced on **real PostgreSQL 16**.
The production Muneral contract-binding service atomically changes a task from one
contract digest to another, but the attempt and result-authority binding issued
under the old contract remain usable. The old attempt can still commit a result
and become `succeeded` after the task points to the new contract.

This is a current-behaviour characterization and a red/green handoff. It is **not**
a repair, an accepted architecture outcome, or evidence that R2.3 or R2.4 is
complete.

## Immutable evidence

- Muneral draft PR: [Arcanada-one/muneral#491](https://github.com/Arcanada-one/muneral/pull/491).
- Exact tested Muneral head: [`f8a3357c6ba0e2bbd031034eab285642fb1ee81c`](https://github.com/Arcanada-one/muneral/commit/f8a3357c6ba0e2bbd031034eab285642fb1ee81c).
- New test: `apps/api/test/r2-contract-rebind-late-result.postgres.spec.ts`.
- Independent verifier PR: [PavelValentov/multi-agent-architecture#9](https://github.com/PavelValentov/multi-agent-architecture/pull/9).
- Successful hosted run: [GitHub Actions run 48149524168](https://github.com/PavelValentov/multi-agent-architecture/actions/runs/48149524168), job `147772557784`.
- Verifier source commit: `8794808b86aa7770db5c6dfed7a7708f35c05719`.

The tested Muneral branch is based on `facb6b89`. Current Muneral `main` at the
time of this report is `58861a4f1c4c8ef5a8ea97a67de19b14e2758fcd`, three commits ahead. A direct
comparison shows changes only in CI, README, an unrelated migration test, web OIDC
configuration and `tested_tree.py`; the task-contract service, result-authority
service, execution-authority schema and disposable PostgreSQL harness are unchanged.
The exact runtime result nevertheless belongs to the pinned test head named above,
not to an unexecuted moving branch.

## Hosted result

The verifier discovered four exact test files and ran seven adverse cases:

```text
run-jest-isolated: 4 test files discovered (minimum 4)

PASS test/r2-cross-plane-cancelled-result.postgres.spec.ts
Tests: 4 passed, 4 total
Time: 5.008 s

PASS test/r2-cross-plane-reopen-old-attempt.postgres.spec.ts
Tests: 1 passed, 1 total
Time: 4.095 s

PASS test/r2-cross-plane-restart-late-result.postgres.spec.ts
Tests: 1 passed, 1 total
Time: 4.058 s

PASS test/r2-contract-rebind-late-result.postgres.spec.ts
Tests: 1 passed, 1 total
Time: 3.936 s
```

Every targeted suite passed. For each suite the disposable harness created an
isolated database, applied the complete Muneral migration sequence, dropped the
database afterwards and reported that no shared or production database was
touched.

## Production seams exercised by the new R2.3 case

The new case does not replace the central application services. It uses:

1. `ExecutionAuthorityService.executeCommand` to issue and start the real attempt;
2. the persisted `TaskResultBinding` required by production result acceptance;
3. `TaskContractBindingService.bind` to perform the real compare-and-set contract
   pointer change and write its audit record;
4. `ResultAuthorityService.commitOwnedResult` to accept and commit the stale result;
5. Prisma, the complete migration sequence and real PostgreSQL constraints.

The existing contract-binding service intentionally changes only the task pointer.
It does not provide a KC2 admission decision or an in-flight effect lease. That
separation is useful, but it means an execution attempt needs its own explicit
binding to the contract revision or execution epoch under which it was issued.

## Reproduced sequence

The test performs the following operations:

1. Create a task with contract digest `OLD_CONTRACT` and status `in_progress`.
2. Issue and start an execution attempt through `ExecutionAuthorityService`.
3. Store the result binding for that attempt, card, projection and principal.
4. Call production `TaskContractBindingService.bind` with:
   - expected project id;
   - expected old contract digest;
   - new contract digest.
5. Confirm the task now points to `NEW_CONTRACT` and one contract-binding audit
   record exists.
6. Confirm the original attempt is still current and `running`.
7. Submit the old result through production `ResultAuthorityService`.
8. Confirm the current adverse result:
   - the old result is accepted;
   - the old attempt becomes `succeeded`;
   - `currentAttemptId` becomes null;
   - one result node is written;
   - one committed-result reference/receipt is written;
   - one completion transition is written;
   - one completion outbox fact is written;
   - the task continues to point to `NEW_CONTRACT`.

The result demonstrates that the present attempt/result binding does not include
the task contract digest or a task execution epoch. A valid CAS update of the task
pointer therefore does not invalidate the authority of already-running work.

## Required repaired outcome

After the owner repair, the same sequence must produce all of the following:

- a typed stale-contract, stale-binding or stale-execution-epoch refusal;
- the task remains bound to `NEW_CONTRACT`;
- the old attempt is cancelled or permanently superseded;
- zero new result nodes;
- zero new committed-result references or receipts;
- zero new completion transitions;
- zero new completion outbox facts.

The check must occur at the result write boundary. A preflight comparison or an
audit entry created after another transaction cannot establish this guarantee.
The attempt must retain a monotonic, non-reused execution epoch or equivalent
condition revision, together with the required contract binding. The result
transaction must compare that binding with current authoritative task state.
Digest equality alone cannot prevent an A → B → A change from reviving old work;
that additional acceptance criterion was reviewed on 9 December and is not one
of the seven executed scenarios.

## Relationship to R2.4

The independent verifier now retains seven adverse observations:

- four cancellation projections: `in_progress`, `todo`, `review`, `blocked`;
- cancel then reopen reuses the pre-cancellation attempt;
- full process-local reconstruction restores stale execution authority;
- contract rebinding leaves the old attempt able to commit a result.

The new case primarily advances R2.3. It also constrains the shared R2.4 repair:
a universal task/status revision or execution epoch must cover more than status
changes. Contract and other execution-relevant condition changes must advance the
same invalidation boundary or be bound independently and rechecked atomically.

## Publication and storage correction — 9 December 2026

This report originated in the retained evidence PR linked above. Its runtime
observations and exact source pins remain the 8 December record.

The earlier storage paragraph asserted successful mirrors without a verified
upload receipt. A 9 December check found both named cycle folders empty; that
assertion is withdrawn. Verified replacement delivery is recorded separately in
[the cycle delivery record](r2-cycle-delivery-2026-12-09.json).
Internal coordination identifiers have been removed from the public record.
The component owner has the exact test head, hosted run and inverse criteria.
The [current repair review](R2-REPAIR-READINESS-2026-12-09.md) retains the open gates.
No production deployment is part of this package.

## Limits and roadmap effect

- No production code was changed.
- No deployment was performed.
- The new test asserts the current unsafe behaviour; it must not be merged into
  Muneral `main` unchanged as an acceptance test.
- Concurrent cancellation/result winner selection, authority revocation/expiry,
  changed arguments/recipient/target, exact replay/collision and repeated-restart
  inverse controls remain required on the repair candidate.
- R2.3 and R2.4 remain open.

**Work-item count: 14 done, 21 remaining, 35 total.**
**Stage count: 1 done, 4 remaining, 5 total stages.**
