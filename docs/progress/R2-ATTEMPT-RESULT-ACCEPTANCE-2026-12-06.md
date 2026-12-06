# R2 attempt-bound result acceptance — 6 December 2026

## Result

This cycle advanced R2.2–R2.4 with a source-pinned component investigation and
a reproducible state-machine probe. It found that the previously identified
status-transition race is part of a wider two-plane consistency gap: Muneral's
real task status and its execution-authority aggregate are updated through
separate commit boundaries.

A dependency-free reference model and 19 adverse/positive tests are published at
[`examples/r2-attempt-result-acceptance`](../../examples/r2-attempt-result-acceptance/README.md).
The measured command was:

```text
$ cd examples/r2-attempt-result-acceptance
$ pytest -q
...................                                                      [100%]
19 passed in 0.01s
```

This is component evidence. It does not close R2.4 and does not claim a
PostgreSQL or deployed-server reproduction.

## Source pin and inspected seams

The inspected Muneral revision is
[`facb6b89f3a8fda7560aff8af42b077d777d90ea`](https://github.com/Arcanada-one/muneral/commit/facb6b89f3a8fda7560aff8af42b077d777d90ea).
The relevant production seams are:

- [`TasksService.updateStatus`](https://github.com/Arcanada-one/muneral/blob/facb6b89f3a8fda7560aff8af42b077d777d90ea/apps/api/src/tasks/tasks.service.ts): reads the task and validates the transition before the write transaction, then performs an unconditional update by task id. The execution recorder is invoked after the task transaction commits.
- [`TaskExecutionRecorderService`](https://github.com/Arcanada-one/muneral/blob/facb6b89f3a8fda7560aff8af42b077d777d90ea/apps/api/src/execution-authority/task-execution-recorder.service.ts): explicitly additive and best-effort. Recording failure never fails the task-status transition. Its current execution aggregate also has no reopen command; a task that re-enters `in_progress` after a terminal episode becomes `not_measured` for that episode.
- [`ResultAuthorityService`](https://github.com/Arcanada-one/muneral/blob/facb6b89f3a8fda7560aff8af42b077d777d90ea/apps/api/src/result-authority/result-authority.service.ts): already provides a strong atomic result seam. It validates a pre-existing task/attempt/card binding, checks the current running attempt, applies aggregate-version control and commits the node, execution transition, committed reference, receipt and outbox fact in one transaction.
- [`Task` schema](https://github.com/Arcanada-one/muneral/blob/facb6b89f3a8fda7560aff8af42b077d777d90ea/apps/api/prisma/schema.prisma): `revision` is documented as the optimistic revision for the migration CAS path; existing writers leave it at zero. The normal status writer does not increment it.
- [`UpdateTaskStatusDto`](https://github.com/Arcanada-one/muneral/blob/facb6b89f3a8fda7560aff8af42b077d777d90ea/apps/api/src/tasks/dto/update-task-status.dto.ts): carries only the target status, so a caller cannot currently state an expected status/revision precondition.
- [`result-authority.postgres.spec.ts`](https://github.com/Arcanada-one/muneral/blob/facb6b89f3a8fda7560aff8af42b077d777d90ea/apps/api/test/result-authority.postgres.spec.ts): provides the correct disposable-PostgreSQL harness and tests the production result service, but does not establish atomic agreement with the separate `Task.status` writer.

The existing result-authority implementation should be extended, not replaced.
Its attempt identity, principal binding, deterministic receipt, idempotency and
aggregate-version protections already cover much of the required protocol.

## Newly isolated failure class

The inspected source admits this source-level sequence if the best-effort
recorder fails or is interrupted after the task transaction:

1. `Task.status` is `in_progress`; the execution aggregate has a current running attempt.
2. Cancellation commits `Task.status = cancelled` and returns successfully.
3. The post-commit execution recorder fails, so the execution aggregate can still expose the old attempt as current and running.
4. A late result arrives for that attempt.
5. An acceptance path that validates only the execution aggregate can accept it even though the task row is already cancelled.

The probe deliberately models this split-plane state and confirms that an
attempt-only gate returns true. The same state is refused when task status and
attempt state are checked at one effect boundary.

This is not evidence that the sequence has occurred on a deployed server. It is
a source-derived falsifier that must be exercised against the real PostgreSQL
transaction paths before acceptance.

## Required invariant

A result may be accepted only when all of the following are current in one
transaction at the write boundary:

1. task identity and a result-accepting task status;
2. task/status revision or execution epoch;
3. active attempt identity bound to that revision/epoch;
4. current authority identity and revision, unexpired and not revoked;
5. principal identity;
6. canonical approved arguments, target/recipient and contract version;
7. result identity and payload digest, distinguishing exact replay from collision.

The transaction must then settle the attempt, update the task projection,
persist the immutable result/reference/receipt and emit the outbox fact. A
preflight result is evidence of an earlier observation, not a reusable grant;
all mutable bindings must be checked again at commit.

## Probe coverage

The 19 tests cover:

- reproduction of the split-plane late-result gap;
- refusal of the same state by the unified guard;
- valid atomic acceptance and task revision advance;
- exact idempotent replay without a second transition;
- conflicting reuse of a result id;
- cancellation between preflight and commit;
- direct late result after cancellation;
- cancellation, reopen and rejection of the old attempt;
- successful completion only by the new attempt;
- authority revocation between preflight and commit;
- authority revision rotation;
- changes to arguments, recipient and contract version;
- authority expiry and principal mismatch;
- stale task revision;
- payload substitution after preflight;
- unambiguous condition binding.

## Minimum Muneral integration package

### 1. Choose a real cross-writer revision

The present `Task.revision` cannot be treated as a universal status revision
without changing its documented semantics and every relevant writer. The owner
should choose one of two explicit designs:

- promote `Task.revision` to a universal optimistic revision, migrate and update every task/status/condition writer; or
- add a dedicated `statusRevision` or `executionEpoch` that is advanced by every status, requirements, target, approved-arguments and reopen mutation relevant to execution.

The attempt and its result binding must retain the exact revision/epoch under
which the attempt was issued.

### 2. Make status and execution transitions atomic

Replace the current read-before-transaction plus unconditional `task.update`
with a conditional write at the transaction boundary, matching task id,
expected source status and expected revision/epoch. Require exactly one row to
change and increment the revision in the same statement.

For execution-relevant transitions, execute the corresponding
authority transition in the same database transaction. Recording may remain
best-effort only for explicitly non-authoritative legacy observability; it
cannot be the correctness boundary for cancellation or result acceptance.

### 3. Bind result authority to the task plane

Inside the existing `ResultAuthorityService` transaction, verify the current
`Task.status` and revision/epoch against the attempt's stored binding before any
result mutation. Settle the attempt, task projection, committed result,
reference, receipt and outbox as one atomic write set. Concurrent cancellation
and result acceptance must have one winner; the loser must return a typed stale
or binding refusal with zero partial writes.

### 4. Add explicit reopen semantics

A reopened task must create a new execution epoch and a new attempt. The old
attempt must never become current again, including after restart. The current
`not_measured` fallback is honest observability, but it is not execution
correctness for R2.4.

### 5. Add explicit API preconditions

The status mutation contract needs an expected status/revision or an equivalent
server-issued transition token, plus an idempotency identity. A body containing
only the target status cannot distinguish a fresh transition from a delayed
one. Exact retries should return the already committed outcome; changed retries
must be rejected.

## Required PostgreSQL falsifiers

Use the existing disposable-PostgreSQL harness and production services. At
minimum, add tests that prove:

1. cancellation and result commitment racing on the same attempt cannot both commit;
2. a committed cancellation followed by recorder failure still blocks result acceptance;
3. cancellation followed by reopen rejects the old attempt and accepts only the new epoch/attempt;
4. changed arguments, recipient, contract or execution revision invalidate the old attempt;
5. authority revocation between preflight and commit is rechecked at the write boundary;
6. exact replay returns the original receipt without duplicate task, transition, result or outbox effects;
7. a colliding result/idempotency identity with changed content is rejected;
8. restart does not restore a cancelled, expired or superseded attempt.

Run the existing result-authority PostgreSQL suite as a regression prerequisite,
then run these cross-plane tests against the production `TasksService`,
execution-authority and result-authority implementations together.

## Delivery and blockers

The earlier reproducible status-CAS package was sent to Arcana-SWE in collective
message `#12039`; coordination was requested from DEUS-Arcana in `#12040`.
Neither thread had a reply at the time of this cycle.

The available GitHub identity can write this architecture repository but has
read-only access to `Arcanada-one/muneral`. Therefore this cycle publishes the
probe and owner-ready integration plan here rather than claiming an upstream
patch or merge. A Muneral owner must perform the TypeScript/schema integration
and run the real PostgreSQL suite.

## Roadmap effect

R2.4 remains open. The component probe adds practical evidence and narrows the
owner work package, but it does not satisfy the required integrated-runtime
observation. R2.2 and R2.3 likewise gain adverse model coverage, not accepted
runtime completion.

**Work-item count: 14 done, 21 remaining, 35 total.**
**Stage count: 1 done, 4 remaining, 5 total stages.**
