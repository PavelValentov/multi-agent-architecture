# R2.5 and R3.3 authoritative reservation-ledger conformance and R3.1 subtask specification

This bounded offline diagnostic evaluates a structured R2.5/R3.3 reservation-ledger
conformance bundle against frozen finite criteria derived from
[section 6 of ROADMAP-CLOSURE.md](../../docs/research/ROADMAP-CLOSURE.md#6-r25-and-r3-concurrency-recipes)
and
[section 8 of ARCHITECTURE.md](../../ARCHITECTURE.md#8-enforce-resources-before-increasing-concurrency).
The companion verifier in
[assess_r25_reservations.py](../../scripts/assess_r25_reservations.py)
implements both a deterministic in-memory reference reservation ledger and an
offline finite JSON assessor over
[criteria.json](criteria.json)
and
[reference-scenarios.json](reference-scenarios.json).

## Run

Evaluate the reference in-memory scenario bundle (`satisfied`, exit code `0`,
while preserving `roadmap_promotion_authorized: false`):

```bash
python3 scripts/assess_r25_reservations.py \
  --criteria examples/r25-reservations/criteria.json \
  --observation examples/r25-reservations/reference-scenarios.json
```

Evaluate the audited Muneral `5668399a` PostgreSQL 16 component-harness record
(`satisfied`, exit code `0`, while preserving `roadmap_promotion_authorized: false`
and keeping integrated runtime and OS/DB crash recovery `not_assessed`):

```bash
python3 scripts/assess_r25_reservations.py \
  --criteria examples/r25-reservations/criteria.json \
  --observation examples/r25-reservations/muneral-5668399a-audit.json
```

The expected deterministic CLI output for the `5668399a` audit record is
retained in
[expected-5668399a-verdict.json](expected-5668399a-verdict.json)
and corresponds to the 12 disposable PostgreSQL 16 component tests recorded in
the
[18 December Cycle 8 audit](../../docs/progress/R13B-ACCEPTED-AND-R25-DEPLOYED-2026-12-18.md#r25-durable-budget-reservation-ledger-at-muneral-5668399a).

## Audited Muneral `5668399a` component limits

Although [muneral-5668399a-audit.json](muneral-5668399a-audit.json) satisfies
all five component proof classes against [criteria.json](criteria.json), four
bounded engineering limits remain open outside the component-harness verdict:

1. **No HTTP or runtime wiring yet:** `BudgetLedgerService` is a service module
   and additive PostgreSQL migration with no NestJS controller or runtime worker
   caller wired yet.
2. **No explicit `dispatched` state separating pre-dispatch vs in-flight `release()`:**
   `budget_reservations.status` uses
   `reserved | settled | released | expired | unresolved`. Pre-dispatch
   cancellation via `release()` relies on caller discipline not to invoke
   `release()` on an already-dispatched `reserved` row; in-flight ambiguity
   must transition through `markUnresolved()` or lease expiry.
3. **Uncapped confirmed overrun reconciliation:** `settle()` and the DB `CHECK`
   constraint refuse `settled_amount > reserved_amount` with zero writes, so a
   confirmed overrun above `reserved_amount` on an uncapped provider cannot yet
   be reconciled through the ledger API without a follow-up policy path.
4. **Semantic aggregate readback coverage:** the post-deploy semantic aggregate
   readback verifies execution-authority integrity (`integrityOk: true`) but
   does not yet include `budget_*` table counts or invariants.

Exit codes match `scripts/assess_r2_repair_matrix.py`:

- `0`: evidence integrity and all five reservation-ledger proof classes are `satisfied`.
- `2`: at least one proof class or integrity check is `refused` (`refused` dominates `unmeasured`).
- `3`: no refusal was found, but at least one required observation is `unmeasured` or input validation failed.

## Core ledger invariant and assessed proof classes

All ledger amounts are strict non-negative integer minor units (`usd_micros` in
the reference bundle; floats and booleans are rejected). Every account enforces:

```text
child_allocated + settled_spend + reserved_exposure + unresolved_exposure <= authorized_limit
```

| Proof class | Required obligation | Reference verdict |
| --- | --- | --- |
| `concurrent_reservation_exhaustion` | Two barrier-synchronized workers request capacity where the shared allocation funds either worker alone but cannot fund both; strictly one commits, one is refused, and zero unreserved work starts | `satisfied` |
| `lifecycle_completion_duplicate_timeout_cancel_recovery` | Completion settles actual spend and releases unused capacity; duplicate settlement is idempotent with zero extra charge; post-lock expiry enforces the hard boundary (`now >= expires_at`); post-dispatch timeout and in-flight cancellation preserve `unresolved_exposure`; snapshot recovery retains receipts and balances | `satisfied` |
| `single_counted_child_allocation` | Parent increments `child_allocated` once when creating a child budget; the child draws solely from child headroom; parent `settled_spend` does not double-count child spend; over-allocation is refused | `satisfied` |
| `conservative_unknown_charge_exposure` | Ambiguous or uncapped outcomes with `provider_cap_enforced: false` preserve full conservative `unresolved_exposure` and block premature release until explicit reconciliation settles confirmed spend | `satisfied` |
| `lost_settlement_ack_with_active_peer` | Replaying reconciliation after a lost settlement acknowledgement returns the original receipt without double-charging and without releasing or altering a second worker's active reservation | `satisfied` |

## R3.1 two-subtask, resource and dependency declaration

**Qualification:** The declaration below is a **design and reference
specification** for R3.1 applied to the roadmap's
[selected read-only scenario](../../ROADMAP.md#selected-scenario).
It is **not** live multi-worker execution, **not** runtime acceptance for R3.1,
R3.3 or R2.5, and does not change the
[roadmap counts](../../ROADMAP.md#counting-completed-and-remaining-work).

### Parent work item

- **Scenario:** Produce a cited assessment of the public Agent System
  contract-bound read path: execution prerequisites, checked byte coverage,
  effective tool policy, and where the shipped path currently stops.
- **Parent budget ceiling:** `1_000_000` `usd_micros` authorized on root account
  `acct-r31-parent`, partitioned by single-counted child allocations plus parent
  synthesis headroom.
- **Pinned read-only inputs:** Immutable source snapshot revisions recorded
  before dispatch; no task worker receives source-write capability. Evidence
  persistence belongs exclusively to the run harness sink.

### Separable subtasks and disjoint ownership

| Unit ID | Role and scope | Pinned read-only inputs | Exclusive output ownership | Single-counted budget allocation (`usd_micros`) | Prerequisite dependencies |
| --- | --- | --- | --- | --- | --- |
| `r31-subtask-a-contract-binding-and-policy` | Assess checked byte coverage, canonicalizer and projection boundaries, and effective tool allowlist versus CLI `--read-only` effect expectations | Pinned Agent System `crates/cli/src/main.rs`, `crates/cli/src/effect.rs`, `docs/ARCANADA.md`, `docs/integration/producer-reader-agreement.md` | Harness sink slot `subtask-a-binding-policy-assessment.json` fenced by attempt and execution epoch | `400_000` on `acct-r31-child-a` | Parent admission and pinned source snapshot |
| `r31-subtask-b-authority-and-stop-boundary` | Assess task-run authority provider boundary, readiness separation, and exact stop boundary in `work_item::run_async` | Pinned Agent System `crates/cli/src/work_item.rs`, `docs/research/ROADMAP-CLOSURE.md`, `docs/integration/runtime-conformance.md` | Harness sink slot `subtask-b-authority-stop-assessment.json` fenced by attempt and execution epoch | `400_000` on `acct-r31-child-b` | Parent admission and pinned source snapshot |
| `r31-join-cited-assessment` | Synthesize and verify the combined cited assessment from both accepted child artifacts | Accepted outputs of Subtask A and Subtask B under matching source snapshot revisions and parent execution epoch | Harness sink slot `combined-cited-assessment.json` owned exclusively by parent coordinator | `200_000` retained in `acct-r31-parent` headroom | `r31-subtask-a-contract-binding-and-policy` accepted AND `r31-subtask-b-authority-stop-assessment` accepted |

### Declared coordination, fencing and comparison obligations

1. **Single-counted resource accounting (R3.3):** Creating `acct-r31-child-a`
   (`400_000`) and `acct-r31-child-b` (`400_000`) increments
   `acct-r31-parent.child_allocated` to `800_000` once, leaving `200_000` parent
   headroom. Neither child may draw from parent headroom or from the peer
   child's allocation.
2. **Receiving-boundary fencing (R3.2):** Each output slot enforces monotonic
   ownership generation and pinned read-set revisions at the receiving write
   boundary; stale worker attempts are rejected without mutating accepted state.
3. **Failure, cancellation and late-result handling (R3.4):**
   - If either child fails, expires or remains unaccepted,
     `r31-join-cited-assessment` must not start or consume unaccepted or
     superseded output.
   - If the parent is cancelled, no new dispatch occurs under either child or
     join; any late child result cannot move the parent to `accepted`, while
     real in-flight exposures remain conservatively recorded as
     `unresolved_exposure` until reconciled.
4. **Single-worker comparator requirement (R3.5):** Parallel execution must be
   evaluated under
   [EVALUATION.md](../../docs/EVALUATION.md)
   against one capable worker operating on the same pinned inputs, quality
   oracle and authority boundary, counting coordination overhead, duplicated
   retrieval, review, retries and failed allocations in total cost.

## Scope limits

- This tool is an offline deterministic reference model and JSON conformance
  assessor only.
- It always emits `roadmap_promotion_authorized: false` and marks
  `live_postgresql_16_execution`, `integrated_r1_r2_r3_runtime`, and
  `os_db_crash_recovery` in `not_assessed`.
- Passing the reference bundle does not close R2.5, R3.1 or R3.3 in
  [ROADMAP.md](../../ROADMAP.md#r3--bounded-parallel-execution).
