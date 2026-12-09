# R2 repair readiness and evidence publication — 9 December 2026

## Outcome and scope

The seven adverse PostgreSQL cases are retained and their report is reconciled
into main. The roadmap now includes the contract-rebinding observation for R2.3.
The legacy verifier workflow is reused byte for byte from the successful
evidence head; no new component implementation or test execution is claimed.

The current source review finds no relevant Muneral service/schema repair at
the inspected main revision. R2.3 and R2.4 remain open. The next acceptance
boundary is a published owner repair with the inverse outcomes below.

This record separates three kinds of evidence:

- **Integrated runtime, retained:** seven adverse cases executed on 8 December.
- **Source inspection, 9 December:** exact main comparison and unchanged relevant services.
- **Document review:** the repair matrix, including additional unexecuted ABA and race controls.

The machine record is
[r2-repair-readiness-2026-12-09.json](r2-repair-readiness-2026-12-09.json).
The [roadmap count](roadmap-count-r2-2026-12-09.json) is derived from the exact
updated tracker; it is not another status ledger.

## Exact inputs and retained checks

| Input | Exact revision or observation |
| --- | --- |
| Architecture publication base | [bae45dd4ae5618b5e568e43f575ab8ce6f6a26bf](https://github.com/PavelValentov/multi-agent-architecture/commit/bae45dd4ae5618b5e568e43f575ab8ce6f6a26bf) |
| Legacy evidence head | [ee85cbfa8fc617a936f77a8f5c8aa7f2989927e8](https://github.com/PavelValentov/multi-agent-architecture/commit/ee85cbfa8fc617a936f77a8f5c8aa7f2989927e8), retained from [PR9](https://github.com/PavelValentov/multi-agent-architecture/pull/9) |
| Tested Muneral head | [f8a3357c6ba0e2bbd031034eab285642fb1ee81c](https://github.com/Arcanada-one/muneral/commit/f8a3357c6ba0e2bbd031034eab285642fb1ee81c), [draft PR491](https://github.com/Arcanada-one/muneral/pull/491) |
| Test branch base | [facb6b89f3a8fda7560aff8af42b077d777d90ea](https://github.com/Arcanada-one/muneral/commit/facb6b89f3a8fda7560aff8af42b077d777d90ea) |
| Main inspected on 9 December | [3496e4a464844ae2915716c975336beeeaa4ba8f](https://github.com/Arcanada-one/muneral/commit/3496e4a464844ae2915716c975336beeeaa4ba8f) |
| Original measured run | [48149524168](https://github.com/PavelValentov/multi-agent-architecture/actions/runs/48149524168), job 147772557784; four suites, seven cases |
| Final legacy-head run | [48150512703](https://github.com/PavelValentov/multi-agent-architecture/actions/runs/48150512703), job 147776069306; completed successfully, four suites, seven cases |

Both retained job logs were read again during this cycle. Their success means
that the tests reproduced unsafe acceptance. It is not a repaired or accepted
task outcome. No runtime test was rerun on the 9 December moving main.

The [pinned comparison](https://github.com/Arcanada-one/muneral/compare/facb6b89f3a8fda7560aff8af42b077d777d90ea...3496e4a464844ae2915716c975336beeeaa4ba8f)
contains seven commits and seven changed paths: CI workflow, README, the
isolated Jest runner and its tests, a migration test, web OIDC configuration,
and tested-tree CI tooling. It changes no task/execution/result-authority
service or database schema. The runner did change; this review does not
describe the entire harness as unchanged or transfer historical runtime
results to the newer main.

## What the seven cases establish

| Cases | Observed adverse outcome | Scope limit |
| --- | --- | --- |
| Four cancellation projections | Late result accepted after cancellation when the best-effort execution recorder fails, for in_progress, todo, review and blocked | Sequential cancellation then result; not a concurrent single-winner proof |
| Cancel then reopen | Old attempt is reused and can accept its old result | No repaired new-epoch positive control |
| Reconstruct Prisma and services | Stale authority remains after disconnecting and recreating process-local client/service objects against the same PostgreSQL database | Not an OS, container or database crash, and not repeated-restart acceptance |
| Contract OLD → NEW | Production contract binding changes the pointer; the old attempt still writes the result and completion facts | No contract ABA, changed arguments, recipient or target test |

See the retained [cancellation](R2-POSTGRES-ADVERSE-CHARACTERIZATION-2026-12-06.md),
[reopen](R2-REOPEN-OLD-ATTEMPT-2026-12-06.md),
[reconstruction](R2-RESTART-LATE-RESULT-2026-12-06.md) and
[contract-binding](R2-CONTRACT-REBIND-LATE-RESULT-2026-12-08.md) records.

## Repair acceptance matrix

These are required repair observations, **not additional executed tests**.
Use the real services, complete migration sequence and isolated PostgreSQL
harness on the exact owner repair revision. Record both refusal and a valid
fresh-attempt positive control.

| Boundary | Required observation on the repair |
| --- | --- |
| Cancellation versus result write | Controlled concurrent commands bound to the same expected epoch establish one terminal winner. The loser produces a typed conflict and no partial completion writes. Exercise both winner orderings. |
| Recorder failure | Correctness follows the authoritative transaction. Failing a later best-effort recorder cannot preserve or restore stale execution permission. |
| Cancel then reopen | Reopen creates a fresh attempt and non-reused epoch. The former attempt stays invalid; the newly authorized attempt can succeed. |
| Contract and condition change | OLD → NEW invalidates in-flight acceptance. Cover approved arguments, target and recipient under their owning update paths; a contract pointer change is not proof of all those cases. |
| Contract A → B → A | An earlier attempt remains invalid after the content returns to its former digest. Bind it to a monotonic, non-reused execution epoch or equivalent condition revision; digest equality alone is insufficient. |
| Revocation and expiry | Recheck current principal, authority revision, revocation and expiry at the final write boundary with declared clock semantics. A preflight pass does not authorize a later stale commit. |
| Exact retry and collision | Same result identity and same digest return the original committed receipt with no duplicate effects, including after invalidation. Same identity with a different digest is a typed collision. Returning an existing receipt is distinct from newly accepting stale work. |
| Repeated reconstruction and recovery | Cancellation, supersession, expiry and revocation survive repeated reconstruction. Test process/database crash recovery separately if claimed; do not infer it from object recreation. |
| Migration and all writers | Cover existing rows and every execution-relevant writer. Concurrent transitions use conditional writes with typed conflicts; retry cannot advance epoch or emit completion effects twice. |

For a refused **new** late result, compare the state after invalidation and
before result submission with the state after refusal: zero new result nodes,
committed-result references/receipts, completion transitions and completion
outbox facts. Legitimate cancellation, contract-binding audit and supersession
events are not forbidden by that completion-effect invariant.

The [existing result-authority implementation](https://github.com/Arcanada-one/muneral/blob/3496e4a464844ae2915716c975336beeeaa4ba8f/apps/api/src/result-authority/result-authority.service.ts)
already has task-scoped exact replay handling. Preserve that behavior when
adding epoch validation: returning the prior receipt performs no new result
acceptance. A blanket live-epoch check before recognizing an identical committed
mutation could break recovery without improving the stale-write boundary.
[Baseline component tests](https://github.com/Arcanada-one/muneral/blob/3496e4a464844ae2915716c975336beeeaa4ba8f/apps/api/test/result-authority.postgres.spec.ts)
already cover replay and result-versus-result races; those do not establish the
cross-plane repair controls here.

This matrix refines the existing
[R2 recovery recipes](../research/ROADMAP-CLOSURE.md#5-r2-recovery-and-revocation-recipes)
and [R3 stale-writer/ABA controls](../research/ROADMAP-CLOSURE.md#6-r25-and-r3-concurrency-recipes).
It creates no new roadmap deliverable or production claim.

## Publication, mirrors and security scan setup

The earlier report asserted Drive mirrors without a retained upload receipt.
Read-back verification found its two dated cycle folders empty. That statement
is corrected in the report. The replacement immutable package contains the
reports, machine records, roadmap snapshot, exact source snapshots, retained
job logs and file digests. Verified mirror results and the archive digest are
recorded in [the delivery record](r2-cycle-delivery-2026-12-09.json).
Private account identifiers and access-controlled artifact URLs are retained
in the authorized delivery copies, not in this public report.

Daybreak setup was requested for this architecture repository. The application
opened and GitHub is connected, but the available repository list and two
target searches did not expose this repository. No scan was launched, no
workflow/run identifier was returned and no security conclusion is claimed.
Repository access must be enabled in the Daybreak GitHub connection before
target selection and scan setup can complete.

## Validation and next executable step

The publication reuses the already measured verifier workflow blob
eea9c1cdb3d79d672ed601b219fdb5aabe717bba unchanged. Its existing
pull-request/manual triggers are preserved. No new hosted run or deployment is
started by this documentation integration.

The changed text, structured JSON, relative-link destinations, fence balance
and whitespace are checked. The unchanged official roadmap counter is applied
to the candidate tracker and the exact source hash is retained. The complete
repository Python suite and native runtime matrix are NOT_MEASURED in this
cycle; no new claim depends on them.

The component owner and coordinator have been contacted in the existing repair
thread for the exact published fix commit/tree, canonical integration location,
migration compatibility and inverse-run output. A lack of a published repair
does not establish that no local implementation work exists. Continue when a
repair candidate is available; preserve the adverse branch as historical
evidence and do not adopt its unsafe-acceptance assertions unchanged in Muneral
main.

**Work-item count: 14 done, 21 remaining, 35 total.**
**Stage count: 1 done, 4 remaining, 5 total stages.**
