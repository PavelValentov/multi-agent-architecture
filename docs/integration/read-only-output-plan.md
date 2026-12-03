# R1.4c: prompt and retained-output component scope

**Reviewed:** 4 December 2026. **Status:** local prompt/output component measured
after CLI and lint corrections, independently reviewed, and published as a draft.
The upstream proposal remains unmerged. The checks below do not establish an admitted work item,
a live model result, or owner acceptance. The stable roadmap accounting remains
in [ROADMAP.md](../../ROADMAP.md); this page adds no independently completed item.

## Source and proposal boundary

The GitHub API and the local canonical checkout agreed on Agent System main
[`6df7a605e608c68e031e5d11323b29e70058c4bf`](https://github.com/Arcanada-one/arcana-agent-system/tree/6df7a605e608c68e031e5d11323b29e70058c4bf),
tree `73fb41af7e5ae6da1094fd854550e06741a4c799`. Before creating PR299, the fresh
public inventory contained 22 open pull requests: 13 dependency updates and nine other proposals.
All nine complete changed-file lists were inspected. None changes `run.rs` or
`effect.rs`; the existing work-item overlaps were also checked at patch level.

| Proposal | Reviewed head | Boundary relevant to R1.4c |
| --- | --- | --- |
| [#273](https://github.com/Arcanada-one/arcana-agent-system/pull/273) | `00778eb61f896c4c93b0636eb34f3998e5a599d3` | Strict-reader plumbing in the CLI and work-item path; receipt and trace additions describe reader/profile metadata. The reviewed patch does not change `task_prompt`, final-text retention, receipt filenames or their write operation. |
| [#298](https://github.com/Arcanada-one/arcana-agent-system/pull/298) | `e1240027560ec028439fb974cd7fed5a6ddf7f43` | Requested-versus-returned task identity guard before the contract path; no prompt or output-capture change. Draft, open and unmerged at review. |
| [#266](https://github.com/Arcanada-one/arcana-agent-system/pull/266), [#274](https://github.com/Arcanada-one/arcana-agent-system/pull/274), [#275](https://github.com/Arcanada-one/arcana-agent-system/pull/275), [#276](https://github.com/Arcanada-one/arcana-agent-system/pull/276), [#277](https://github.com/Arcanada-one/arcana-agent-system/pull/277), [#280](https://github.com/Arcanada-one/arcana-agent-system/pull/280), [#281](https://github.com/Arcanada-one/arcana-agent-system/pull/281) | Unchanged from the [preceding proposal inventory](read-only-acceptance.md#4-existing-proposals-checked-for-overlap) | Their full changed-file lists contain no repair of this CLI prompt/output boundary. Their core dispatch and operation identities remain separate work. |

This establishes a bounded reason to implement the component against the pinned
main. It does not assert the absence of private work or unreviewed branches.
Later integration must reconcile the shared CLI/work-item files with #273 and
#298 without treating either unmerged proposal as an accepted prerequisite.

## What can be reused, and what is not an attempt identity

The existing runtime already returns exact optional final text in
`RunSummary.out.final_text`, and its common `verdict_of` feeds reporting, the
readiness receipt and the learning trace. The component should reuse those
values and preserve their native meaning. It does not need a new dispatcher,
policy engine, semantic judge or changed legacy `ReadOnly` verdict.

The source review found these persistence limits:

| Existing mechanism | Observed implementation | Consequence for capture |
| --- | --- | --- |
| Work-item prompt | `task_prompt` has no expectation argument and always requires a written file. | Make its deliverable instruction depend on the existing effect expectation. Retain the artifact-producing branch. |
| Driver system prompt | The final instruction requests a summary of what the agent changed. | Also remove that artifact-only assumption for a read-only assessment; testing the private work-item prompt alone does not cover the driver's complete instruction. |
| Readiness receipt | `ReadinessReceipt/v1` has task, contract, worktree, effect and run fields, but no exact final answer or public attempt identifier. | Retain the existing schema; describe an output association separately instead of silently extending the v1 contract. |
| Receipt path | `receipt::write` uses `receipts/ReadinessReceipt-<task_id>.json` and `std::fs::write`. | A repeated task overwrites the previous receipt. This path cannot identify immutable per-capture evidence. The task ID is not a safe new filename component without validation. |
| Trace identity | `trace_id` is `<task_id>@<recorded_at>`, using the receipt timestamp. Filename conversion replaces many different characters with `_`. | This is a descriptive trace identity, not authenticated attempt admission or a collision-proof exclusive allocation. |
| Receipt-to-trace link | The trace records the receipt path and hashes the bytes read from that path. | A later receipt overwrite can break the older trace's digest link. Copying only an old filename does not preserve its evidence. |
| Trace write | The trace also uses `std::fs::write`; a write failure is reported without changing the run verdict. | The new capture must explicitly identify which retained files are required, and must not claim a trace exists if writing it failed. |
| Effect measurement | The after-snapshot precedes receipt and trace writes; snapshots exclude `.git`, `.arcana` and ignored files. | The native result cannot certify subsequent evidence writes or a whole-filesystem no-write guarantee. |

Sources: [`work_item::execute_admitted`, `task_prompt`, and `measured_at`](https://github.com/Arcanada-one/arcana-agent-system/blob/6df7a605e608c68e031e5d11323b29e70058c4bf/crates/cli/src/work_item.rs),
[`RunSummary`, `execute`, `driver_config`, `verdict_of`, and `report_run`](https://github.com/Arcanada-one/arcana-agent-system/blob/6df7a605e608c68e031e5d11323b29e70058c4bf/crates/cli/src/run.rs),
[`ReadinessReceipt` and `write`](https://github.com/Arcanada-one/arcana-agent-system/blob/6df7a605e608c68e031e5d11323b29e70058c4bf/crates/cli/src/receipt.rs),
[`Trace`, `build`, `write`, and `file_stamp`](https://github.com/Arcanada-one/arcana-agent-system/blob/6df7a605e608c68e031e5d11323b29e70058c4bf/crates/cli/src/learning_trace.rs),
and [`snapshot`](https://github.com/Arcanada-one/arcana-agent-system/blob/6df7a605e608c68e031e5d11323b29e70058c4bf/crates/cli/src/effect.rs).

## Minimal coherent component change

1. Pass the existing effect expectation to private work-item prompt construction.
   The read-only branch requests the assessment as the final answer and does not
   require a file mutation. Preserve contract projection, allowed-tool guidance,
   grounding and the existing artifact branch. Make the driver system prompt
   consistent with that result. Prompt wording is not a preventive capability
   boundary.
2. Add explicit opt-in work-item capture configuration. Prepare a fresh local
   capture directory outside the protected workspace before execution can start.
   Validate the resolved location, including aliases, rather than trusting a
   lexical path comparison. Existing parent directories may be shared; the actual
   capture directory must be fresh and disjoint from the workspace.
3. Retain the final answer's exact UTF-8 bytes, byte length and content digest.
   Preserve the difference between an absent final answer and a present empty
   string. Do not normalize whitespace, add a newline to the answer, or infer
   semantic correctness from nonempty text.
4. Retain the unchanged readiness-receipt schema in the fresh directory and bind
   a small local capture manifest to its exact bytes and to the exact answer.
   Its workspace metadata still names the executed workspace. If the trace is
   retained there too, build it against that same preserved receipt. A local
   `capture_id` names this saved result; it is not a principal, authority grant,
   dispatch idempotency key or authenticated attempt identity.
5. Publish the capture's completion marker only after its required files have
   been written and successfully closed or synchronized as the implementation
   promises. Refuse success on a required capture failure. Preserve native run
   completion separately from evidence-retention success and pilot acceptance.
6. Exercise this component with deterministic inputs and real local persistence.
   Keep the default unavailable authority provider and its refusal intact. The
   actual selected task still depends on R1.2 producer/profile agreement and
   R1.3 authority, followed by owner acceptance of the retained result.

An explicit capture manifest can be local implementation evidence without
claiming a new accepted ecosystem protocol. Any future producer/consumer
agreement, authenticated attempt binding or schema version change needs its own
review. Existing [finite-assessor](../../examples/read-only-acceptance/README.md)
criteria remain separate from both native completion and capture success.

## Required discriminating checks and limits

| Check | Required observation |
| --- | --- |
| Prompt branches | Read-only construction retains the assessment instruction and contract context without requiring an artifact; the artifact branch keeps its existing requirement. |
| Exact retained output | Unicode, whitespace and trailing-newline inputs round-trip byte-for-byte; the saved digest and byte count describe the saved bytes. |
| Repeated capture of one task | Two invocations keep separate directories and receipts; the first result remains unchanged and its recorded digest still verifies. |
| Output absence and failure | Absent, empty and present answers remain distinguishable; a failed required write cannot produce a committed successful capture or successful CLI completion. |
| Workspace containment | The same workspace, a descendant path and an alias resolving inside it are refused as capture targets before model execution. A valid external capture leaves declared protected inputs unchanged through retention. |
| Existing paths and partial writes | Existing target files are never truncated or replaced. A failed preparation or failure before index publication leaves no valid completion index; any required retention failure prevents successful CLI completion. |
| Receipt and trace association | Worktree metadata still refers to the executed workspace; any trace digest matches its preserved receipt; an omitted or failed trace is reported honestly. |
| Admission boundary | Missing authority continues to refuse before the first model call. Component tests use explicit synthetic inputs and do not claim actual task admission. |

A fresh directory and exclusive creation prevent ordinary accidental overwrite;
they do not by themselves establish hostile-concurrency isolation. `create_new`
on the final file can leave a partial file after an I/O error. A plain rename can
replace an existing destination. Temporary files, synchronization and a final
manifest need an explicit failure contract. Canonicalizing a directory once
also does not defeat a concurrent symlink or directory substitution; do not
claim that guarantee without descriptor-relative or equivalent protection.
Crash recovery and authenticated operation replay remain outside this component.

### Local candidate source review

The implementation candidate follows an explicit `--evidence-dir` work-item
option with an existing external parent, a newly reserved local capture
directory, fixed artifact filenames and unchanged receipt and trace schemas.
Its source-level preparation rejects a workspace-contained parent before
creating the capture. The retained answer uses `final_text.as_bytes()` without
adding the newline used for JSON files. The existing driver copies the final
connector text through `interpret` and `finish_run` without normalizing it.

The candidate checks the retained receipt bytes and digest, trace receipt path,
task and contract identities, measurement timestamp, and native completion
fields before publishing its local index. These consistency checks do not
authenticate an attempt. Its `capture_complete`, native outcome, local delivery
refusal and `task_acceptance: not_assessed` describe separate facts.

The index is published by linking a synchronized temporary file into an
exclusive final name after writing the required artifacts. A subsequent
directory-sync failure returns an error and attempts to remove the index. If
the filesystem also refuses removal, that best-effort cleanup cannot guarantee
that no index remains. The CLI must still refuse completion. This limitation is
consistent with the explicit absence of a multi-file crash-transaction claim;
it must not be rewritten as a universal no-index-on-any-error guarantee.

The retained learning trace still points to the separately managed audit log.
The capture bundle preserves the receipt, trace and answer; it is not a
self-contained archive of all execution provenance. Retaining the bundle alone
does not preserve the audit log after that log is removed or rotated. The local
component probe is designed to include the exact audit bytes, size and digest
in its recorded observation before its temporary log is removed, so its
archived evidence can state that additional retention explicitly.

No blocking source defect was found in the reviewed frozen candidate. The
reviewed `capture.rs` SHA-256 is
`95047c12128ee7cea059b804b7cc9fd4ed66e19a576a5016c010cbfe1657b827`;
the reviewed `work_item.rs` SHA-256 is
`43cf9499a02ecfd5fe0fa808f3ed692f1461ecda54515458d1f67c5a09c9783e`.
The review covered the CLI wiring, both prompt branches, required-write failure
paths, exact answer retention, receipt/trace consistency, exclusive paths and
the post-snapshot boundary. `git diff --check` also passed. These hashes identify
the initial source review, before the subsequent CLI correction and restoration
of the unchanged legacy error line. The final measured candidate is identified
by its complete tree and manifest in the final publication section below, not
by those earlier review hashes.

The candidate how-to includes the audit-retention and post-publication error
limits above. Native test results, the final candidate identity and
publication/adoption state must be reported from their recorded verification
evidence; source inspection is not a test pass.

### First native attempt: concrete CLI refusal defect

The [first retained native report](../../conformance/read_only_output/results-2026-12-04-first-attempt.json)
is **failed**, not an accepted candidate. Its SHA-256 is
`2a9786726d5fde09db9d61a19e6fcbb918a9d65c29c78bc991f467e9d214d9ea`.
Both baseline regression controls failed at their specific expected assertion
markers. Against the candidate, 72 tests passed, one failed and one existing
test was ignored. The failed test found that `--prompt` combined with
`--evidence-dir` was accepted without a work item despite the declared
`requires = "work_item"`. That result required an explicit conflict and a new
measured attempt before reporting the candidate as passing. Both phases restored the
exact baseline according to their recorded source guards.

Independent inspection of the retained bytes found no additional inconsistency
in the three capture observations. All twelve captured artifact files and all
three audit logs matched their recorded byte lengths and SHA-256 digests; the
parsed observations matched the original test output. Answer lengths were
76, 60 and 76 UTF-8 bytes. Three distinct local capture IDs preserved the same
legacy trace ID without confusing the three receipt paths. Each trace matched
its preserved receipt and four audit records: two model dispatches, one allowed
read and its successful result. The declared 27-byte protected `README.md`
retained its digest through completion of capture.

The native outcomes were `Completed`, `Completed` and `NoEffect`, while all
three evidence captures completed. This confirms the intended distinction in
those component observations; it does not cancel the CLI test failure or
establish task admission or acceptance.

### Corrected native attempt: bounded component pass

The [corrected native report](../../conformance/read_only_output/results-2026-12-04.json)
records **73 passing candidate tests, zero failures and one existing ignored
test**, plus a passing formatting check. Both baseline controls again failed at
their required assertion markers. The CLI correction adds explicit conflicts
with `--prompt` and `--prompt-stdin`; its negative cases check the corresponding
argument-conflict errors and missing-required-argument behavior. The complete
source state and index were restored to their recorded baseline after testing.

| Measured object | Exact identity |
| --- | --- |
| Corrected candidate tree | `e0cea77ee335d6d1679f55f7ed5774f269097339` |
| Manifest SHA-256 | `7c7afd6fc87820f3bc0ea43bc4019ca88776afd0eef19beca1cbee80f1210b15` |
| Proposal patch SHA-256 | `3195bd139949ab7f79060872ed38ae41f83cabcdf48bdf5b814690f8e5dc694e` |
| Measured CLI executable SHA-256 | `4afd44e07546ac7c600a94fcac0a80dd99896ef4c8ca3e8e293d670141b3f325` |
| Report SHA-256 | `968270a819bcb530ba58ddb3ecae5ae662987123927408d628e37f9764d15bf0` |
| Retained report length | 899,054 bytes |

Independent retained-byte review verified all 222 recorded command output
streams, the twelve artifact files and the three audit logs against their
byte counts and digests. The three parsed observations equal their records in
the raw native test output. Their answer lengths remain 76, 60 and 76 bytes;
receipt/index/trace links and the unchanged protected `README.md` agree through
capture completion. The three local capture IDs remain distinct while the
legacy trace ID remains shared. The negative artifact control retains
`NoEffect` and a negative learning trace despite successful evidence capture.

The first failed report remains unchanged at its recorded hash. The corrected
pass establishes the measured local component behavior and the exercised CLI
refusals. It does not establish remote CI success, merge admission, an accepted
producer/profile contract, a live task-run authority, semantic correctness of
an arbitrary assessment, or acceptance of the selected R1 task.

### Final measured tree and draft publication

Subsequent local Rust 1.89 Clippy checks measured overly long functions in the
new implementation and test helper. Private helper extraction preserved call
order and all assertions. The [first published native report](../../conformance/read_only_output/results-2026-12-04-reviewed.json)
measured tree `3690ddbbac3d0a1e784965d4a66f4083b806b8ca`: 73 passed, zero failed,
one existing ignored, formatting passed, both specific baseline assertion
failures observed, and the original source/index restored.

The [last local scoped lint report](../../conformance/read_only_output/lint-2026-12-04-final.json)
remains **failed** on that first tree, with two naming diagnostics in unchanged
`usage.rs:167,182`. The `--no-deps --lib --tests -- -D warnings` invocation
stopped at the library. Its absence of other diagnostics does not clear the
binary target or establish a full-workspace pass.

The [first published CI observation](../../conformance/read_only_output/ci-2026-12-04-initial.json)
records five successful checks, one skipped and three failed. Clippy 1.100.0
found `main` at 101/100 lines. The follow-up extracts the existing optional Demo
stdin resolution into a private helper, preserving I/O, validation, error text
and exit behavior. The separate security failure is a denied warning for the
unchanged yanked `pin-project-lite 0.2.17`; the admission failure is
`RECEIPT_MISSING`. Neither is evidence of an accepted proposal or live task.

The [current native report](../../conformance/read_only_output/results-2026-12-04-ci-fix.json)
remeasures the complete follow-up tree: **73 passed, zero failed, one existing
ignored**, formatting passed, both baseline assertion failures observed, and
exact source/index restoration. The historical native and lint records retain
their own embedded manifests and patches; none is relabeled to this new tree.

| Published and measured object | Exact identity |
| --- | --- |
| [Draft PR299](https://github.com/Arcanada-one/arcana-agent-system/pull/299) head | `ed52ef7b12c610007b3e7d55d4dabce15ebc154b` |
| Tree, verified through GitHub API | `8531535495dcda0cd430c118ee318395d2fe5445` |
| Final manifest SHA-256 | `545a20a31749556d07117ff41191636f0fc4e7388e144dc62aa8e4e821cb9e11` |
| Final patch SHA-256 | `7e756416f77a604971cfa5c9222f0d8e5939250cd36cd8273ea7230d5b656855` |
| Final native report SHA-256 | `81791427c6823094bf98482f7322baa5ee8b8fcd1a44fc8da5dcd35401601c4b` |
| Final measured CLI SHA-256 | `bc59657b08c99609ec09329264babe293638905925885f5aba91b9f5dbd81875` |

The follow-up commit's parent is first publication
`1e9f36bc4575c1489447be8dbde17dd877fe3865`; the original proposal base remains
`6df7a605e608c68e031e5d11323b29e70058c4bf`. [Follow-up publication evidence](../../conformance/read_only_output/publication-2026-12-04-followup.json)
records the complete-tree match and open, draft, unmerged state. The
[first publication record](../../conformance/read_only_output/publication-2026-12-04.json)
is retained unchanged. Cross-run audit logs are not asserted to be identical:
timestamps and read-result hashes can differ, while each trace must bind its
own observed audit values.

The [follow-up CI snapshot](../../conformance/read_only_output/ci-2026-12-04-followup.json)
records successful `cargo fmt`, `cargo clippy` and `cargo test` steps on this
new head. Five complete checks passed, one was skipped, two failed, and the
remaining `lint-test` check was still running final governance/platform
verification at the observation time. The two failed checks were confirmed
from their own logs: the yanked dependency warning and `RECEIPT_MISSING`.
Step success does not relabel the incomplete check or the whole pipeline.
The [subsequent terminal observation](../../conformance/read_only_output/ci-2026-12-04-terminal.json)
records the completed `lint-test`: six checks succeeded, one was skipped and
the two dependency/admission checks failed. The preceding snapshot remains
unchanged, and successful CI steps do not establish owner adoption.

This is component publication, not owner adoption or an accepted R1 task. The
[dated progress result](../progress/READ-ONLY-OUTPUT-2026-12-04.md) records the
remaining integration obligations and unchanged 14-done/21-remaining count.

## Existing identity proposal: fresh gate state

At the reviewed #298 head `e1240027560ec028439fb974cd7fed5a6ddf7f43`, GitHub reported
no submitted reviews, issue comments or inline review comments. The PR was draft,
open and unmerged; mergeability was true with merge state `blocked`.

| Check group | Fresh observation | Meaning |
| --- | --- | --- |
| Six checks | `lint-test`, network-exposure lint, changelog, both platform-contract mocks, and the macOS native negative control succeeded. | These remote results are scoped to their executed environment. They do not overwrite the earlier local Rust 1.89 Clippy failure recorded in the adoption evidence. |
| Release | `release-pending` skipped. | This is not a successful release measurement. |
| Security audit | Failure: one denied warning for yanked `pin-project-lite` version `0.2.17`. | The observed failure is a yanked-dependency warning; this log is not evidence that a vulnerability was reported. No dependency repair is included here. |
| Graph admission | Failure: `RECEIPT_MISSING`; zero `ChangeAdmissionReceipt/v1` candidates bound to `6df7a605e608..e1240027560e`. | The proposal is not merge-admitted. The separate `AUTOMATED_AUTHOR_NOT_ELIGIBLE` record was an `admit` observation; the receipt absence was the refusal. |

Sources: [PR #298](https://github.com/Arcanada-one/arcana-agent-system/pull/298),
[exact-head CI run](https://github.com/Arcanada-one/arcana-agent-system/actions/runs/47203873836),
[security-audit job](https://github.com/Arcanada-one/arcana-agent-system/actions/runs/47203873836/job/144602588471),
[graph-admission job](https://github.com/Arcanada-one/arcana-agent-system/actions/runs/47203873468/job/144602584101),
and the preserved [local adoption evidence](../../conformance/task_identity/adoption/README.md).

This step neither merges #298 nor repairs or bypasses its unrelated gates.
The new component proposal must report its own measured checks and remaining
integration requirements independently.
