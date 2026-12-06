# R2 attempt-bound result acceptance probe

This dependency-free reference model isolates the R2.2–R2.4 invariant that a
result is accepted only for the task's current execution attempt, current task
revision, current authority revision and unchanged execution conditions at the
same atomic effect boundary.

It also models the cross-plane failure exposed by the inspected Muneral source:
a task-status transition can commit before the additive best-effort execution
recorder runs. If that recorder fails, `Task.status` may be `cancelled` while the
execution aggregate still reports a running current attempt. A result gate that
checks only the execution aggregate can then admit a late result. The unified
guard checks both planes and refuses the same state.

## Run

With the Python standard library:

```bash
python3 -m unittest discover \
  -s examples/r2-attempt-result-acceptance \
  -p 'test_*.py' -v
```

The measured development run used:

```bash
cd examples/r2-attempt-result-acceptance
pytest -q
```

Result on 6 December 2026: **19 passed in 0.01s**.

## Covered cases

The suite covers the source-derived split-plane reproduction, the corresponding
unified refusal, valid atomic acceptance, exact idempotent replay, conflicting
result identity, cancellation before and after preflight, cancel/reopen with an
old and a new attempt, authority revocation and revision rotation, changed
arguments, recipient and contract version, expiry, principal mismatch, stale
task revision, payload substitution after preflight and unambiguous condition
binding.

## Required production invariant

At commit time, one transaction must verify and bind at least:

- task identity, result-accepting task status and current task/status revision;
- current execution attempt and its task revision or execution epoch;
- current authority identity/revision, principal and expiry/revocation state;
- canonical binding of approved arguments, recipient and contract version;
- result identity and payload digest for exact replay versus collision.

The same transaction must settle the attempt, update the task projection,
persist the immutable result/receipt and emit the outbox fact. A preflight check
is not a permit to skip revalidation at the write boundary.

## Scope limit

This is a component model, not a patch to Muneral and not a PostgreSQL or
deployed-server result. The production integration still needs owner review,
real schema migration, real service wiring and disposable-PostgreSQL race tests.
See the dated progress report for the source pin, exact integration points and
remaining falsifiers.
