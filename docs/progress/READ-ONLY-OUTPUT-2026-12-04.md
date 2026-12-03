# R1.4c: expectation-aware prompts and retained results

**Date:** 4 December 2026, Europe/Istanbul. Machine observations preserve their
original UTC timestamps. **Status:** measured component proposal, published as
an unmerged draft; the complete R1.4c integration remains active.

## Outcome

[Agent System draft PR #299](https://github.com/Arcanada-one/arcana-agent-system/pull/299)
contains the tested prompt and exact-output change. Commit
[`ed52ef7b12c610007b3e7d55d4dabce15ebc154b`](https://github.com/Arcanada-one/arcana-agent-system/commit/ed52ef7b12c610007b3e7d55d4dabce15ebc154b)
has tree `8531535495dcda0cd430c118ee318395d2fe5445`, exactly matching the measured
candidate. Its parent is the first published head
`1e9f36bc4575c1489447be8dbde17dd877fe3865`; the proposal remains based on
unchanged main `6df7a605e608c68e031e5d11323b29e70058c4bf`.

The [native package](../../conformance/read_only_output/README.md) retains the
patch, manifest, final and adverse reports, exact synthetic result artifacts
and publication verification. The [fresh source/proposal review](../integration/read-only-output-plan.md)
records why this work complements the existing reader and identity proposals.

## Concrete changes

1. Both the work-item brief and driver prompt now respect the existing effect
   expectation. A read-only assessment is delivered as the final answer;
   artifact work retains its file-delivery instructions.
2. Work-item-only `--evidence-dir` prepares a new directory outside the
   canonical workspace, after authority admission and before model construction.
   Literal-prompt and stdin-prompt modes explicitly conflict with the option.
3. Exact final-answer UTF-8 bytes, the unchanged readiness receipt and learning
   trace are retained together. The trace hashes the actual saved receipt.
   A local index is published last with byte counts, digests, source-workspace
   metadata and the original native outcome.
4. Native completion, successful evidence retention and task acceptance remain
   separate. Missing, empty and whitespace-only answers have distinct recorded
   states. Required capture failures and missing/blank results from completed
   read-only runs produce typed nonzero delivery refusals.
5. Repeated captures do not replace earlier receipts or answers. Generated
   local directory IDs and fixed filenames avoid deriving output paths from
   task text. Existing receipt schemas and legacy trace identity are preserved.

The actual implementation is in the published
[work-item path](https://github.com/Arcanada-one/arcana-agent-system/blob/ed52ef7b12c610007b3e7d55d4dabce15ebc154b/crates/cli/src/work_item.rs),
[capture module](https://github.com/Arcanada-one/arcana-agent-system/blob/ed52ef7b12c610007b3e7d55d4dabce15ebc154b/crates/cli/src/work_item/capture.rs),
[driver prompt](https://github.com/Arcanada-one/arcana-agent-system/blob/ed52ef7b12c610007b3e7d55d4dabce15ebc154b/crates/cli/src/run.rs)
and [how-to](https://github.com/Arcanada-one/arcana-agent-system/blob/ed52ef7b12c610007b3e7d55d4dabce15ebc154b/docs/how-to/run-work-item-under-kc2-contract.md).

## Measured verification

| Evidence | Result | Scope |
| --- | --- | --- |
| Baseline controls | Two named assertion failures | Original implementation plus the new external test file; an unrelated failed command cannot satisfy the control |
| Final native candidate | **73 passed, zero failed, one existing ignored** | New prompt/capture tests plus original effect, work-item, readiness, documentation and output targets |
| Formatting | Passed | Final exact proposal tree |
| Actual runtime captures | Three retained compositions | Scripted connector; actual driver, read tool, cascade, audit, receipt, trace and capture |
| Authority refusal | Observed in actual CLI | Local mock task/readiness; no model credential and no capture creation |
| Local Rust 1.89 library/tests Clippy | **Failed on the first published tree** | Two `similar_names` diagnostics in unchanged `usage.rs:167,182`; the library failure did not clear the binary target |
| First published remote CI | **Five successful, one skipped, three failed** | Own `main` line-limit warning, unchanged yanked dependency, and missing admission receipt; preserved separately |
| Terminal follow-up remote CI | **Six successful checks, one skipped, two failed** | Complete `lint-test` passed, including formatting, Clippy, Cargo tests and final governance/platform verification; dependency/admission failures remain |
| Source restoration | Passed after every recorded phase | Original main, tracked bytes, added-file absence and index bytes restored |
| Architecture Python suite | **96 passed** | Existing diagnostics and five new roadmap-accounting controls; separate from Rust checks |

The [final native report](../../conformance/read_only_output/results-2026-12-04-ci-fix.json)
has SHA-256 `81791427c6823094bf98482f7322baa5ee8b8fcd1a44fc8da5dcd35401601c4b`.
The [last local lint report on the first published tree](../../conformance/read_only_output/lint-2026-12-04-final.json)
preserves its failed exit and SHA-256
`7d15bc01120dab609b67a763b942bf88f6397acda2f8e34bd2fe7db1ccb57df0`.

The three captured answers are exactly 76, 60 and 76 UTF-8 bytes. Two read-only
runs complete; the same read under artifact expectation remains `NoEffect`.
All three captures retain their own evidence. Their different capture IDs
coexist with the deliberately identical existing trace ID. Independent review
verified all twelve retained artifact files, three raw audit logs, receipt and
trace links, and the declared 27-byte protected source after complete capture.
These are synthetic component observations, not an assessment accepted by a
task owner.

## Adverse results that changed the implementation

The [first native attempt](../../conformance/read_only_output/results-2026-12-04-first-attempt.json)
failed because Clap could accept `--prompt` with `--evidence-dir` while excusing
the missing required work item. The final option declares direct conflicts,
and the regression checks the error kind for literal prompt, stdin prompt and
missing task input. The original failed report remains unchanged.

Scoped Clippy subsequently measured two new functions above its line limit.
Private helper extraction removed those warnings without changing reporting
order, retained bytes or public APIs. An intermediate test helper still exceeded
the limit; its unchanged request construction was extracted and measured again.
All intermediate native and lint reports remain in the corpus with their own
embedded source identities. The two preexisting date-helper naming diagnostics
remain visible as a failed local lint result.

The [first published CI observation](../../conformance/read_only_output/ci-2026-12-04-initial.json)
then found `main` at 101/100 lines under Clippy 1.100.0. The local library failure
had not verified this binary target. The follow-up extracts the existing Demo
stdin resolution into a private helper, preserving when stdin is read, prompt
validation, the error message and exit code. The complete native suite and
formatting were rerun on the new tree before publishing the follow-up commit.
The first publication and CI records remain intact.

The first-head security check separately failed on a denied warning for yanked
`pin-project-lite 0.2.17` in the unchanged lockfile; this is not a reported
vulnerability finding. Graph admission failed with `RECEIPT_MISSING`. A draft
publication does not supply the required receipt or authorize a merge.

The [follow-up CI snapshot](../../conformance/read_only_output/ci-2026-12-04-followup.json),
observed at 22:53:44 UTC on 3 December, confirms successful `cargo fmt`,
`cargo clippy` and `cargo test` steps for the new head. Five complete checks
succeeded, one was skipped and two failed. The remaining `lint-test` check was
still running its final governance/platform verification; its overall success
was not inferred from the completed code checks. The yanked-dependency and
missing-receipt failures were confirmed from the updated head's own logs.

The [terminal observation](../../conformance/read_only_output/ci-2026-12-04-terminal.json)
at 22:56:36 UTC then confirms **six successful checks, one skipped and two
failed**. `lint-test` completed successfully, including its final verification.
The dependency/admission failures remain. The earlier in-progress snapshot and
its first architecture publication are preserved unchanged.

The [architecture validation record](read-only-output-validation-2026-12-04.json)
for publication `a34c85e9a0232b3f19c78058cf9b4233d281810b` records documentation
checks, the observed Python-suite result, preserved
historical files, final roadmap counts and artifact hashes. These repository
checks remain separate from the upstream runtime and CI observations.

## Integration and ownership limits

The fresh review inspected all nine nondependency proposals among 22 open PRs
before this new draft was created. PR273 adds strict-reader plumbing and
metadata; PR298 adds the requested-versus-returned task identity guard. Neither
implements this prompt/output change. Shared CLI/work-item files still require
reconciliation during owning-component adoption. The current proposal does not
silently include either candidate.

The external capture parent must remain operator-controlled. Exclusive file
creation and final index publication are bounded local retention mechanisms,
not protection against hostile concurrent ancestor replacement or a multi-file
crash transaction. A post-publication directory-sync and cleanup failure may
leave an index while the command refuses. The production bundle also references
an external audit log that must be retained separately for later re-derivation.

The native effect snapshot precedes capture. Its exclusions and `ReadOnly`
semantics are unchanged. The selected task still needs an accepted effective
policy, protected-input measurements after the full sequence, authenticated
evidence provenance and criterion-specific assessment. Nonblank text and a
digest do not establish semantic correctness or authority.

## Roadmap impact and next step

The [counter](../../scripts/check_roadmap.py) reads the roadmap as the single
source of status declarations. The [dated count](roadmap-count-2026-12-04.json)
retains each ID, status qualification and the roadmap's hash. Five focused
tests check the independent integration gates, duplicate IDs, status parsing
and excluded aggregates. Agent instructions now require reporting these counts
at the end of each work session.

**Completed: 14 work items. Remaining: 21. Total: 35.**
**Completed stages: 1. Remaining stages: 4. Total: 5.**

R1.4c is **ACTIVE**, because a tested draft covers prompt/output components
while the effective task policy, criterion integration, owner adoption and
actual accepted task remain outstanding. R1.2 producer/profile agreement and
R1.3 authenticated authority remain blocked. No additional completed item was
created for preparing this proposal.

Continue R1.4c by connecting the retained output and post-retention protected
observations to the selected finite criteria, while keeping provenance and
unmeasured inputs explicit. In parallel, follow the owning component's review
and CI for PR299, PR298 and PR273. Actual task execution follows the producer
and authority gates; R2 recovery cannot be inferred from local capture IDs.
