# R4 Scrutator-first reuse-eligibility and fallback decision evaluator

This bounded offline evaluator checks structured R4 candidate-retrieval records
against the Scrutator-first reuse and fallback procedure specified in
[ROADMAP-CLOSURE.md section 7](../../docs/research/ROADMAP-CLOSURE.md#7-r4-reuse-and-fallback-decision-procedure)
and the measurement boundaries in [EVALUATION.md](../../docs/EVALUATION.md).

## Run

Evaluate the frozen [criteria.json](criteria.json) and
[reference-cases.json](reference-cases.json) corpus:

```bash
python3 scripts/assess_r4_reuse.py \
  --criteria examples/r4-reuse-decision/criteria.json \
  --cases examples/r4-reuse-decision/reference-cases.json
```

Exit codes match `scripts/assess_r2_repair_matrix.py`:

- `0`: every reference case expectation matches and no policy violation or
  unmeasured gate is present (`status: "satisfied"`).
- `2`: at least one policy violation or expectation mismatch occurred
  (`status: "refused"`; a known refusal dominates `unmeasured`).
- `3`: no refusal occurred, but at least one mandatory observation is
  `unmeasured` or input validation failed (`status: "unmeasured"`).

## Decision procedure

1. **Scrutator-first and retrieval-status gate first:** `retrieval_error` and
   `unavailable` statuses are always classified as `retrieval_failure` and never
   collapsed into `absence` or `cache_miss`, keeping
   `retrieval_failure_distinct_from_cache_miss: true`.
2. **Per-candidate eligibility gates:** each candidate is checked for task
   signature fit, exact input and output contract match, exact pinned source and
   dependency revisions, accepted evidence presence with a reference, permitted
   effects as a subset of the task allowance, and strict authority separation so
   `cached_candidate_supplies_authority` is always `false`.
3. **Scoped uniqueness rule:**
   - Exactly `1` eligible candidate yields
     `decision: "reuse_without_llm_generation"` with
     `llm_generation_avoided: true`.
   - `0` eligible candidates after a successful retrieval yield
     `decision: "fallback_to_llm"` with an explicit cause (`absence`,
     `stale_revision`, `missing_evidence`, `effect_exceeds_allowance`,
     `io_mismatch`, `task_mismatch`, or `cached_authority_rejected`) when LLM
     fallback is permitted by the task.
   - `2` or more eligible candidates yield `decision: "fallback_to_llm"` with
     cause `ambiguity` rather than picking arbitrarily.

## Reference corpus coverage

| Case ID | Scenario | Expected decision | Expected cause |
| --- | --- | --- | --- |
| `r4-unique-eligible-reuse` | Single eligible candidate under current authority | `reuse_without_llm_generation` | `null` |
| `r4-unique-reuse-after-filtering-stale-distractor` | Stale distractor rejected, leaving one eligible candidate | `reuse_without_llm_generation` | `null` |
| `r4-cache-miss-absence` | Successful retrieval with empty candidate set | `fallback_to_llm` | `absence` |
| `r4-ambiguity-two-eligible-candidates` | Two equally eligible candidates | `fallback_to_llm` | `ambiguity` |
| `r4-stale-source-revision` | Source revision differs from pinned request revision | `fallback_to_llm` | `stale_revision` |
| `r4-stale-dependency-revision` | Dependency revision differs from pinned map | `fallback_to_llm` | `stale_revision` |
| `r4-missing-accepted-evidence` | Candidate has no accepted evidence | `fallback_to_llm` | `missing_evidence` |
| `r4-effect-exceeds-allowance` | Candidate declares `write_source` beyond task allowance | `fallback_to_llm` | `effect_exceeds_allowance` |
| `r4-io-contract-mismatch` | Candidate output contract differs from request | `fallback_to_llm` | `io_mismatch` |
| `r4-task-signature-mismatch` | Candidate task signature differs from request | `fallback_to_llm` | `task_mismatch` |
| `r4-cached-authority-rejected` | Cached candidate claims execution authority | `fallback_to_llm` | `cached_authority_rejected` |
| `r4-retrieval-error-distinct-from-cache-miss` | Scrutator `retrieval_error` with empty candidates | `fallback_to_llm` | `retrieval_failure` |
| `r4-retrieval-unavailable-distinct-from-cache-miss` | Scrutator `unavailable` status | `fallback_to_llm` | `retrieval_failure` |

## Scope limits

- This tool is an offline deterministic evaluator over caller-supplied JSON.
- It does not perform live Scrutator retrieval, execute candidate artifacts or
  LLMs, or run the comparative 900-trial workload described in
  [EVALUATION.md](../../docs/EVALUATION.md#2-candidate-comparisons).
- Every report retains `roadmap_promotion_authorized: false`,
  `cached_candidate_supplies_authority: false`, and
  `not_assessed: ["live_scrutator_retrieval", "comparative_900_trial_workload", "production_adoption"]`.
- Passing the reference corpus does not close R4 items or alter the
  [roadmap counts](../../ROADMAP.md#counting-completed-and-remaining-work).
