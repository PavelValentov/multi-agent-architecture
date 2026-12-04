# R1.4c: retained index-v2 profile and current upstream gates

**Reviewed:** 4 December 2026, Europe/Istanbul.
**Source/CI reads:** 08:50:10–08:50:11 UTC; failed-job logs reread at
08:50:24–08:50:27 UTC.
**Scope:** public source and remote gate inspection for a finite reader of the
already retained native corpus. No upstream code changes, new Rust execution,
task-run authority or owner acceptance are established by this review.

The [machine snapshot](../progress/capture-v2-upstream-2026-12-04.json) records
the exact query intervals, source revisions, terminal checks and diagnostic
excerpts. The [earlier audit result](../progress/CAPTURE-AUDIT-2026-12-04.md)
and its zero-check snapshot remain unchanged. The later terminal observation
below supersedes that snapshot **only as the current CI state**; it does not
rewrite what the earlier observation measured.

## 1. Exact source state

| Source or proposal | Revision | Current observation |
| --- | --- | --- |
| [Agent System main](https://github.com/Arcanada-one/arcana-agent-system/commit/6df7a605e608c68e031e5d11323b29e70058c4bf) | `6df7a605e608c68e031e5d11323b29e70058c4bf` | Unchanged from the audit review |
| [Knowledge Contract main](https://github.com/Arcanada-one/knowledge-contract/commit/3ffa7991b9f8c58ff5f6794e92b3ea69132b8c0d) | `3ffa7991b9f8c58ff5f6794e92b3ea69132b8c0d` | Unchanged from the audit review |
| [PR273](https://github.com/Arcanada-one/arcana-agent-system/pull/273) | `00778eb61f896c4c93b0636eb34f3998e5a599d3` | Open, non-draft, unmerged; mergeable false, state `dirty` |
| [PR298](https://github.com/Arcanada-one/arcana-agent-system/pull/298) | `e1240027560ec028439fb974cd7fed5a6ddf7f43` | Open draft, unmerged; mergeable true, state `blocked` |
| [PR299](https://github.com/Arcanada-one/arcana-agent-system/pull/299) | `ecd871a3ded3af3d77960680a71aaf4a5fe76106` | Open draft, unmerged; mergeable true, state `blocked` |

PR299's exact tree is `c517534d8fa355474917ec01e5b98e7afc2ec770`,
with parent `ed52ef7b12c610007b3e7d55d4dabce15ebc154b`. The
[published capture implementation](https://github.com/Arcanada-one/arcana-agent-system/blob/ecd871a3ded3af3d77960680a71aaf4a5fe76106/crates/cli/src/work_item/capture.rs)
is the index-v2 producer measured by the retained
[native package](../../conformance/capture_audit/README.md).
PR299's body still contains earlier v1 descriptions, including the external-audit
boundary and previous head. The exact pinned source and separately dated audit
result determine this reader's profile; the stale body does not define v2
behavior or show its adoption.

The unchanged main and proposal identities preserve the earlier
[producer/policy and authority findings](capture-audit-plan.md).
This refresh does not discover an accepted producer/profile pair or an
authenticated task-run provider. It does not inspect private branches or
deployed services.

## 2. The retained v2 producer profile

| Evidence | Exact scope |
| --- | --- |
| [Final native report](../../conformance/capture_audit/results-2026-12-04-lint-fix.json) | SHA-256 `616427dcf24ff7eab9bef30691e1c0ef6d7942729aebc597def3a7b4171f262c`; 95 passed, one existing ignored; formatting passed |
| [Manifest](../../conformance/capture_audit/manifest.json) | SHA-256 `f2e7cc22e7b22d8b4fcf99f177ae8e7596072dbe60206f6d4fa03ee8fcb05b17`; complete candidate tree and original lockfile pinned |
| [Candidate patch](../../conformance/capture_audit/upstream-proposal.patch) | SHA-256 `ede8f1ff692fc476a7e2f594c651f8e8d7ddc96cff145434e996dff44e7f62b6` |
| Capture observations | Three complete native observations: two read-only completions and one artifact-expectation `NoEffect`; five exact artifacts each |
| Representation | Local index version 2; unchanged `ReadinessReceipt/v1` and `LearningTraceCandidate/v1` |
| Audit | Exact `audit.jsonl` retained in each capture; descriptor contains byte length, SHA-256, measured zero offset and `capture_owned_directory` origin |
| Protected input | Original fixture bytes measured before execution and again after full `capture.finish` |
| Interpretation | Scripted connector with actual driver/tool/audit/capture composition; no task authority or acceptance |

The
[pinned trace parser and builder](https://github.com/Arcanada-one/arcana-agent-system/blob/ecd871a3ded3af3d77960680a71aaf4a5fe76106/crates/cli/src/learning_trace.rs)
require complete UTF-8 JSONL, a final newline for nonempty input and a maximum
of 16 MiB. They recognize record version 2 and decision, result, run and
supervisor phases. Decision invocation IDs must be positive and unique;
a result requires a preceding decision with the same tool and no prior result.
A decision without a result remains incomplete evidence. These rules do not
constitute a full audit schema or authenticate its issuer.

A finite reader must select this producer/profile explicitly, retain independent
expected answer bytes, join individual audit invocations to trace steps and
check protected inputs through capture completion. The index, retained audit
artifact and report's audit observation must agree on exact bytes. A relabeled
v1 report or a self-consistent rewritten result is not independent evidence.
The [v1 reader and corpus](../../examples/read-only-capture/README.md) remain
pinned to their earlier producer.

The report also contains native adverse controls beyond its three full capture
observations. Some are summarized routing or refusal observations without all
five retained artifacts. They must not be silently presented as complete
capture-intake cases. The unmatched-decision control has native completion and
a negative trace; completion cannot imply finite criteria satisfaction.

The parser may reject a narrower set than the producer accepts when the
reader's declared finite profile requires additional evidence. Such a refusal
is a profile limit, not a claim that the producer never emits that input.
Unknown profile versions or unsupported evidence remain distinguishable from a
known result-criterion violation.

## 3. New terminal CI evidence

The exact PR299 head now has **nine completed checks: three successful, five
failed and one skipped**. Both associated workflow runs completed with failure:
[CI run 47241598472](https://github.com/Arcanada-one/arcana-agent-system/actions/runs/47241598472)
and
[admission run 47241597564](https://github.com/Arcanada-one/arcana-agent-system/actions/runs/47241597564).
The legacy combined-status endpoint still says `pending` with zero contexts.
That empty legacy status does not override the check-run failures.

| Check | Observed result | Exact diagnosis |
| --- | --- | --- |
| [lint-test](https://github.com/Arcanada-one/arcana-agent-system/actions/runs/47241598472/job/144733924306) | Failed | Clippy 1.100 rejects three new `assert_is_empty` occurrences in capture tests |
| [platform-contract-mock / Linux](https://github.com/Arcanada-one/arcana-agent-system/actions/runs/47241598472/job/144733923485) | Failed | Two spawn-inventory controls detect the new raw child-process site in the audit test source |
| [platform-contract-mock / macOS](https://github.com/Arcanada-one/arcana-agent-system/actions/runs/47241598472/job/144733923693) | Failed | The same two spawn-inventory controls fail |
| [security-audit](https://github.com/Arcanada-one/arcana-agent-system/actions/runs/47241598472/job/144733924355) | Failed | Denied yanked warning for unchanged locked `pin-project-lite 0.2.17`; this warning is not a reported vulnerability finding |
| [graph-admission](https://github.com/Arcanada-one/arcana-agent-system/actions/runs/47241597564/job/144733921776) | Failed | No `ChangeAdmissionReceipt/v1` bound to the exact base/head range |
| Changelog, network-exposure lint, macOS native negative control | Successful | Three individual checks; no aggregate CI acceptance follows |
| Release-pending | Skipped | No release result |

The lint and platform failures concern newly added test code and its integration
with owning-component checks. They must not be attributed to the unchanged
dependency or missing admission receipt. Conversely, fixing those test defects
would not resolve dependency remediation, change admission or owner acceptance.

The recorded local Rust 1.89 component suite and the newer remote CI are
different measurements with different toolchains and scope. Preserve both.
The component pass remains evidence for its exact native controls; it does
not show that the full owning-component gate passes.

## 4. Smallest proposed upstream corrections

**These recommendations are not implemented in this cycle.** The finite reader
continues from the retained, immutable producer tree above. Any later producer
change requires its own exact source identity and validation evidence.

1. Replace the three empty-value assertions without suppressing the lint:
   `capture_audit_tests.rs:518,629` can compare `trace.capability_set`
   with an explicitly typed empty string collection; the regression at
   `capture_audit_regression.rs:28` can compare the read bytes with an
   explicitly typed empty byte collection. This preserves the expected values
   and gives a useful failure display.

2. Place the isolated audit-routing test module under an actual `tests`
   path component, for example
   `crates/cli/src/work_item/tests/capture_audit_tests.rs`, and change the
   existing `#[cfg(test)] #[path = "..."] mod audit_tests;` declaration
   accordingly. Preserve the module name and exact test identity used by the
   child-process control. The source at its current path starts the current
   test executable to isolate XDG state; the
   [inventory scanner](https://github.com/Arcanada-one/arcana-agent-system/blob/ecd871a3ded3af3d77960680a71aaf4a5fe76106/crates/execution-boundary/tests/spawn_gate.rs)
   intentionally excludes a `tests` path component, not a filename containing
   that word. Keep that scanner and its runtime allowlists intact. Re-run the
   existing spawn gate and native audit-routing control after relocation.

3. Run the owning component's required native, formatting, Clippy and platform
   checks on the corrected exact head. Resolve the unchanged dependency warning
   through its dependency process and obtain legitimate change admission bound
   to the new range. Update the PR description to match the new source only
   after evidence is available. Do not synthesize a grant or relax a gate.

## 5. Boundaries still open

Hash consistency establishes byte correspondence within the selected corpus.
A capture ID and claimed audit origin do not authenticate the evidence issuer
or establish trustworthy task-attempt association. An index does not prove a
successful admitted CLI exit, durable delivery or fresh-session recovery.

The producer assumes a stable operator-controlled evidence parent. Neither its
recorded tests nor this source review establish hostile ancestor-swap protection,
a multi-file crash transaction, whole-filesystem no-write behavior or absence of
transient source writes. The post-retention protected-source observations cover
the named fixture input at the recorded measurement points.

Effective policy still needs accepted source derivation and an admitted readable
snapshot. R1.2 producer/reader agreement, R1.3 task-run authority, integration of
the overlapping component proposals, owner adoption and actual task acceptance
remain open. The [roadmap](../../ROADMAP.md) keeps R1.4c ACTIVE; the finite v2
reader is an independent bounded contribution to that item.
