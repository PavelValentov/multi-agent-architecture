# Cycle 7 audit: R1.4c direct-main landing and offline R2.5/R3/R4 conformance — 10 December 2026

## Result and scope

This cycle records four bounded advances following the
[Cycle 6 R1 main landing and R2 repair matrix audit](R1-LANDED-AND-R2-MATRIX-SATISFIED-2026-12-10.md):

1. **R1.4c — Agent System direct-main landing:** `Arcanada-one/arcana-agent-system`
   `main` advanced one commit from `4754e7ec` to
   [91c75142](https://github.com/Arcanada-one/arcana-agent-system/commit/91c751428476ea66d99cab27d853bc17cae490f9)
   with tree `ae3e9d6eb8f6a565d872d9f97d00f3157843b0cc`, reconciling 14 files
   from draft [PR #299](https://github.com/Arcanada-one/arcana-agent-system/pull/299)
   for read-only output capture, capture-owned audit regressions and CLI
   documentation. Push
   [CI run 48577302357](https://github.com/Arcanada-one/arcana-agent-system/actions/runs/48577302357)
   passed all **7 of 7 runnable jobs** (`lint-test` reported 332 native tests
   passing and 1 ignored, `changelog` skipped on `push`), and PR #299 was closed
   unmerged at `2026-12-10T15:38:25Z` with recorded source disposition. The
   separate four-file non-Rust capture-audit, workflow-context, JavaScript
   compiler coverage and host Unix-socket obligations remain open outside this
   Rust CLI landing.
2. **Remaining R1 blockers precisely bounded:**
   - **R1.2b / R1.2c — BLOCKED:** the unmerged upstream producer pin referenced
     by earlier candidate reviews is obsolete; publishable canonical
     producer-generated vectors, the protected `body.tools.allow` policy
     mapping and reconciliation of strict-reader candidate
     [PR #273](https://github.com/Arcanada-one/arcana-agent-system/pull/273)
     onto `main` remain open.
   - **R1.3b — BLOCKED:** shipping `work_item::run_async` retains
     `UnavailableContractAuthority` over the landed `first-A` seam; a published
     authenticated task-run authority verification interface with concrete
     generation, lineage and revocation producer semantics remains open.
3. **R2.5 / R3.1 / R3.3 — PostgreSQL 16 reservation-ledger architecture and offline conformance verifier:**
   Alongside the signed-off PostgreSQL 16 reservation-ledger design target on
   top of Muneral `dfd4a7ef`, this repository adds the stdlib-only offline
   verifier
   [assess_r25_reservations.py](../../scripts/assess_r25_reservations.py)
   and the
   [R2.5/R3.3 reference bundle and R3.1 two-subtask specification](../../examples/r25-reservations/README.md).
   The verifier enforces the strict integer minor-unit invariant
   `child_allocated + settled_spend + reserved_exposure + unresolved_exposure <= authorized_limit`,
   passes **5/5 proof classes** on its reference bundle and **17/17 unit tests**
   in [test_r25_reservations.py](../../tests/test_r25_reservations.py), and
   always emits `roadmap_promotion_authorized: false`.
4. **R4 — Offline Scrutator-first reuse and fallback decision evaluator:**
   This repository adds the stdlib-only offline evaluator
   [assess_r4_reuse.py](../../scripts/assess_r4_reuse.py)
   and the
   [R4 reuse-decision reference corpus](../../examples/r4-reuse-decision/README.md),
   covering retrieval-failure separation from `cache_miss` / `absence`,
   per-candidate eligibility gates with `cached_candidate_supplies_authority: false`,
   scoped uniqueness, and fallback cause reporting. It passes **13/13 reference
   cases** and **13/13 unit tests** in
   [test_r4_reuse.py](../../tests/test_r4_reuse.py) while keeping
   `roadmap_promotion_authorized: false`.

No roadmap item or stage is promoted to `ACCEPTED`. All historical adverse
observations, acceptance qualifications and roadmap counts remain unchanged.

## R1.4c: direct-main landing at 91c75142 and remaining R1 gates

Relative to `4754e7ece48644bdd532f130dea05bf12921f6cd`, Agent System `main`
advanced one 14-file commit in
[compare 4754e7ec...91c75142](https://github.com/Arcanada-one/arcana-agent-system/compare/4754e7ece48644bdd532f130dea05bf12921f6cd...91c751428476ea66d99cab27d853bc17cae490f9)
at `2026-12-10T15:12:12Z`:

- **Commit:** `91c751428476ea66d99cab27d853bc17cae490f9` —
  `feat(cli): reconcile R1.4c read-only output capture onto main (PR #299)`
- **Tree:** `ae3e9d6eb8f6a565d872d9f97d00f3157843b0cc`
- **Changed files (14):** `.env.example`, `CHANGELOG.md`,
  `crates/cli/src/cli.rs`, `crates/cli/src/learning_trace.rs`,
  `crates/cli/src/main.rs`, `crates/cli/src/run.rs`,
  `crates/cli/src/work_item.rs`, `crates/cli/src/work_item/capture.rs`,
  `crates/cli/src/work_item/capture_audit_regression.rs`,
  `crates/cli/src/work_item/capture_integration_tests.rs`,
  `crates/cli/src/work_item/tests/capture_audit_tests.rs`,
  `crates/cli/tests/read_only_output.rs`,
  `docs/how-to/run-one-task-unattended.md`,
  `docs/how-to/run-work-item-under-kc2-contract.md`.
- **Native test outcome:** 332 native tests passing, 1 ignored.
- **PR #299 disposition:** closed unmerged at `2026-12-10T15:38:25Z` with
  recorded source disposition pointing to `91c751428476ea66d99cab27d853bc17cae490f9`.

Job results for push
[CI run 48577302357](https://github.com/Arcanada-one/arcana-agent-system/actions/runs/48577302357)
on exact head `91c751428476ea66d99cab27d853bc17cae490f9`
(`2026-12-10T15:12:17Z` to `2026-12-10T15:37:45Z`, `completed / success`):

| Job | Job ID | Conclusion |
| --- | --- | --- |
| `lint-test` | `149273078990` | `success` |
| `security-audit / security-audit (rust_cargo)` | `149273167983` | `success` |
| `network-exposure-lint / network-exposure-lint` | `149273148161` | `success` |
| `platform-contract-mock / linux` | `149273203825` | `success` |
| `platform-contract-mock / macos` | `149273076542` | `success` |
| `platform-native-negative-controls / macos-xpc-sandbox` | `149273079958` | `success` |
| `release-pending` | `149273080577` | `success` |
| `changelog` | `149273156604` | `skipped` |

Remaining open obligations for R1:

- **R1.4c non-Rust capture-audit closure:** the four-file non-Rust source
  repair, JavaScript compiler coverage, shell and workflow-context closure,
  signed-bundle intake and Unix-socket host execution recorded in
  [next-actions.json](../../conformance/capture_profile/nonrust/next-actions.json)
  remain separate from the Rust CLI landing.
- **R1.2b / R1.2c — BLOCKED:** awaits canonical producer schema and
  producer-generated vectors replacing the obsolete unmerged upstream producer
  pin, protected `body.tools.allow` policy derivation and strict-reader
  reconciliation of PR #273 onto `main`.
- **R1.3b — BLOCKED:** awaits a published authenticated task-run authority
  verification interface with generation, lineage and revocation producer
  semantics replacing `UnavailableContractAuthority` in shipping
  `work_item::run_async`.
- **R1.4 — BLOCKED:** awaits R1.2b/R1.2c, R1.3b and effective task-policy
  closure for integrated positive and adverse execution of the selected
  read-only scenario.

## R2.5 and R3: reservation-ledger conformance and R3.1 reference specification

Muneral `main` remains at verified commit
[dfd4a7ef](https://github.com/Arcanada-one/muneral/commit/dfd4a7effe5870cae7ade6249669d45ce71551fd)
with all nine R2 component repair matrix boundaries satisfied. For R2.5 and
R3.3, the architecture specifies an authoritative PostgreSQL 16 reservation
ledger enforcing integer minor-unit capacity invariants across concurrent
workers, child allocations, ambiguous or uncapped charges and lost settlement
acknowledgements.

To make those invariants machine-checkable prior to live PostgreSQL 16
integration, this cycle adds:

- [scripts/assess_r25_reservations.py](../../scripts/assess_r25_reservations.py):
  stdlib-only deterministic in-memory `ReservationLedger` plus CLI conformance
  verifier over `--criteria` and `--observation` with strict JSON, duplicate-key,
  nonfinite-value, symlink and strict integer-type validation, `refused > unmeasured > satisfied`
  aggregation and exit codes `0`, `2` and `3`.
- [examples/r25-reservations/README.md](../../examples/r25-reservations/README.md),
  [criteria.json](../../examples/r25-reservations/criteria.json) and
  [reference-scenarios.json](../../examples/r25-reservations/reference-scenarios.json):
  reference bundle covering all five R2.5/R3.3 proof classes plus a concrete
  **R3.1 two-subtask, resource and dependency declaration** for the roadmap's
  [selected read-only scenario](../../ROADMAP.md#selected-scenario).
- [tests/test_r25_reservations.py](../../tests/test_r25_reservations.py):
  **17 discriminating unit tests** covering all five scenarios and negative
  controls for over-allocation, unreserved work, double-counted child spend,
  premature release of unresolved charges, duplicate settlement and lost-ack
  double-charge, peer reservation alteration and CLI/schema hardening.

Scope limits: running the verifier on the reference bundle returns `satisfied`
with exit code `0`, `proof_classes_satisfied: 5`, `roadmap_promotion_authorized: false`,
and `not_assessed: ["live_postgresql_16_execution", "integrated_r1_r2_r3_runtime", "os_db_crash_recovery"]`.
The R3.1 declaration is explicitly qualified as a design and reference
specification, not live multi-worker acceptance.

## R4: Scrutator-first reuse-eligibility and fallback decision evaluator

To make the decision procedure in
[ROADMAP-CLOSURE.md section 7](../research/ROADMAP-CLOSURE.md#7-r4-reuse-and-fallback-decision-procedure)
machine-checkable prior to live Scrutator integration and comparative trials,
this cycle adds:

- [scripts/assess_r4_reuse.py](../../scripts/assess_r4_reuse.py):
  stdlib-only offline batch evaluator over `--criteria` and `--cases` enforcing
  retrieval-status inspection first so `retrieval_error` and `unavailable`
  always classify as `retrieval_failure` and never as `cache_miss` or `absence`,
  per-candidate eligibility gates including
  `cached_candidate_supplies_authority: false`, and scoped uniqueness
  distinguishing unique reuse from `ambiguity` and explicit fallback causes.
- [examples/r4-reuse-decision/README.md](../../examples/r4-reuse-decision/README.md),
  [criteria.json](../../examples/r4-reuse-decision/criteria.json) and
  [reference-cases.json](../../examples/r4-reuse-decision/reference-cases.json):
  13-case reference corpus exercising unique reuse, distractor filtering,
  absence, ambiguity, stale source and dependency revisions, missing evidence,
  effect overflow, I/O and task mismatches, cached-authority rejection,
  `retrieval_error` and `unavailable`.
- [tests/test_r4_reuse.py](../../tests/test_r4_reuse.py):
  **13 discriminating unit tests** covering all decision branches, negative
  controls and CLI/schema/symlink hardening.

Scope limits: running the evaluator on the reference corpus returns `satisfied`
with exit code `0`, `cases_total: 13`, `correct_reuse_count: 2`,
`false_eligibility_refusals: 8`, `retrieval_failure_count: 2`,
`cache_miss_count: 1`, `retrieval_failure_misclassified_as_cache_miss: 0`,
`cached_candidate_supplies_authority: false`, `roadmap_promotion_authorized: false`,
and `not_assessed: ["live_scrutator_retrieval", "comparative_900_trial_workload", "production_adoption"]`.

## Validation and roadmap count

The accompanying machine records capture the exact
[Cycle 7 source state](r14c-cycle7-source-state-2026-12-10.json),
[validation receipt](r14c-cycle7-validation-2026-12-10.json) and
[derived roadmap count](roadmap-count-cycle7-2026-12-10.json). No product code
was modified or executed locally by this reviewer.

**Work items: 14 done, 21 remaining, 35 total.**
**Stages: 1 done, 4 remaining, 5 total.**
No status or acceptance criterion changed.
