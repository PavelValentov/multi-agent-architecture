# R2 repair acceptance-matrix assessment

This bounded offline diagnostic evaluates a structured R2 component repair audit
record against the nine boundaries declared in the
[repair acceptance matrix](../../docs/progress/R2-REPAIR-READINESS-2026-12-09.md#repair-acceptance-matrix),
and optionally cross-checks the record against a retained public source-state
snapshot such as
[the 9 December Muneral audit snapshot](../../docs/progress/r2-deployed-r1-pr302-source-state-2026-12-09.json)
or
[the 10 December Cycle 6 source-state snapshot](../../docs/progress/r1-r2-cycle6-source-state-2026-12-10.json).

## Run

Evaluate the historical Muneral `7346b30d` record (`refused`, exit code `2`)
with source-state cross-checking:

```bash
python3 scripts/assess_r2_repair_matrix.py \
  --criteria examples/r2-repair-acceptance/criteria.json \
  --observation examples/r2-repair-acceptance/muneral-7346b30d-audit.json \
  --source-state docs/progress/r2-deployed-r1-pr302-source-state-2026-12-09.json
```

Evaluate the current Muneral `dfd4a7ef` record (`satisfied`, exit code `0`,
all nine component boundaries satisfied with zero open gaps) with source-state
cross-checking:

```bash
python3 scripts/assess_r2_repair_matrix.py \
  --criteria examples/r2-repair-acceptance/criteria.json \
  --observation examples/r2-repair-acceptance/muneral-dfd4a7ef-audit.json \
  --source-state docs/progress/r1-r2-cycle6-source-state-2026-12-10.json
```

Exit codes match `scripts/assess_read_only_result.py`:

- `0`: all nine component matrix boundaries and evidence-integrity checks are `satisfied`.
- `2`: at least one boundary or integrity check is `refused` (a known refusal dominates `unmeasured`).
- `3`: no refusal was found, but at least one required observation is `unmeasured` or input validation failed.

## Assessed boundaries

| Boundary | Matrix obligation | `7346b30d` verdict | `dfd4a7ef` verdict |
| --- | --- | --- | --- |
| `cancellation_vs_result_write` | Both winner orderings, concurrent race, typed conflict, zero partial writes, and guarded status update when `expectedExecutionEpoch` is omitted | `refused` (`r2-gap-unconditional-update-status`) | `satisfied` |
| `recorder_failure` | Late result refused with zero new completion effects across all four cancellation projections | `satisfied` | `satisfied` |
| `cancel_then_reopen` | Fresh attempt and higher epoch, stale refusal with zero effects, and fresh positive commit | `satisfied` | `satisfied` |
| `contract_and_condition_change` | Contract pointer, condition/metadata and assignee updates invalidate stale acceptance | `satisfied` | `satisfied` |
| `contract_aba_monotonic` | Contract A → B → A monotonically advances epoch and keeps stale attempt invalid | `satisfied` | `satisfied` |
| `revocation_and_expiry` | Exact clock boundary, post-lock expiry recheck, revocation refusal, and fresh reopened positive commit | `refused` (`r2-gap-post-lock-expiry`, `r2-gap-revocation-reopen-test`) | `satisfied` |
| `exact_retry_and_collision` | Exact replay after invalidation returns original receipt with zero duplicate effects; altered payload yields typed collision | `satisfied` | `satisfied` |
| `repeated_reconstruction_and_recovery` | Repeated reconstruction survives cancellation, revocation and expiry without overclaiming OS/DB crash recovery | `refused` (`r2-gap-reconstruction-revocation-expiry`) | `satisfied` |
| `migration_and_all_writers` | DB monotonic epoch trigger, append-only revocations, idempotent retry epoch preservation, and episode-scoped retry keys | `satisfied` | `satisfied` |

See the
[9 December independent R2 acceptance audit](../../docs/progress/R2-DEPLOYED-AND-R1-PR302-2026-12-09.md#independent-r2-acceptance-audit-and-remaining-gaps)
for the historical `7346b30d` observation and the
[10 December Cycle 6 audit](../../docs/progress/R1-LANDED-AND-R2-MATRIX-SATISFIED-2026-12-10.md#r2-all-four-prior-gaps-closed-and-matrix-satisfied-at-dfd4a7ef)
for the line-pinned source and test review behind the `dfd4a7ef` observation.

## Scope limits

- This tool is an offline deterministic assessor over caller-supplied JSON.
- It does not execute PostgreSQL, run Muneral tests, contact live services, or
  independently authenticate evidence provenance.
- Even a `satisfied` verdict covers the component-level PostgreSQL repair matrix
  only: `integrated_r1_r2_task_path`, `os_db_crash_recovery`, and
  `production_acceptance` remain `not_assessed`, and
  `roadmap_promotion_authorized` remains `false`.
- Running this example does not close R2.2, R2.3 or R2.4 or change the
  [roadmap counts](../../ROADMAP.md#counting-completed-and-remaining-work).
