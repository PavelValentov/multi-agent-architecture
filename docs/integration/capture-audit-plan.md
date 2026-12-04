# R1.4c: capture-owned audit and effective-policy boundaries

**Reviewed:** 4 December 2026, Europe/Istanbul.
**Fresh source/gate observation:** 4 December 2026, 00:14:41–00:16:19 UTC.
**Status:** proposed component extension; implementation and native outcomes
for this extension are **NOT_MEASURED** in this plan. The existing
[capture assessment](../progress/CAPTURE-ACCEPTANCE-2026-12-04.md) retains its
measured scope. R1.4c remains active; this plan adds no completed roadmap item.

**Measured follow-up:** the [published component result](../progress/CAPTURE-AUDIT-2026-12-04.md)
now records the implementation, exact-tree native outcomes and retained failed
attempts. The proposed controls below preserve the plan at review time; measured
claims belong to that result. PR299 subsequently advanced to the tested audit
extension; the proposal table below remains the pre-implementation observation.

## 1. Fresh source and adoption state

| Source | Observed revision | Observed tree |
| --- | --- | --- |
| [Architecture main](https://github.com/PavelValentov/multi-agent-architecture/commit/48de37274bfcb44f7bb30c686f336e4b4d9cdd5f) | `48de37274bfcb44f7bb30c686f336e4b4d9cdd5f` | `86aeedaa03b4d43fc99a7ad9f4c9a6d71a79c7bf` |
| [Agent System main](https://github.com/Arcanada-one/arcana-agent-system/commit/6df7a605e608c68e031e5d11323b29e70058c4bf) | `6df7a605e608c68e031e5d11323b29e70058c4bf` | `73fb41af7e5ae6da1094fd854550e06741a4c799` |
| [Knowledge Contract main](https://github.com/Arcanada-one/knowledge-contract/commit/3ffa7991b9f8c58ff5f6794e92b3ea69132b8c0d) | `3ffa7991b9f8c58ff5f6794e92b3ea69132b8c0d` | `a0c7ccc28431dd599649585358cf6b7195d5df3b` |

The upstream main revisions are unchanged from the
[preceding review](capture-acceptance-source-review.md). Current proposal heads:

| Proposal | Exact head | Current gate observation |
| --- | --- | --- |
| [PR273](https://github.com/Arcanada-one/arcana-agent-system/pull/273) | `00778eb61f896c4c93b0636eb34f3998e5a599d3` | Open, non-draft, unmerged; merge conflict (`dirty`); zero formal reviews, two historical issue comments and no inline comments |
| [PR298](https://github.com/Arcanada-one/arcana-agent-system/pull/298) | `e1240027560ec028439fb974cd7fed5a6ddf7f43` | Open, draft, unmerged; `blocked`; zero reviews/comments |
| [PR299](https://github.com/Arcanada-one/arcana-agent-system/pull/299) | `ed52ef7b12c610007b3e7d55d4dabce15ebc154b` | Open, draft, unmerged; `blocked`; zero reviews/comments |

PR298 and PR299 each retain six successful checks, one skipped and two failed.
Their security-audit and graph-admission job identities are unchanged:
[PR298 CI](https://github.com/Arcanada-one/arcana-agent-system/actions/runs/47203873836),
[PR298 admission](https://github.com/Arcanada-one/arcana-agent-system/actions/runs/47203873468/job/144602584101),
[PR299 CI](https://github.com/Arcanada-one/arcana-agent-system/actions/runs/47220458838),
and [PR299 admission](https://github.com/Arcanada-one/arcana-agent-system/actions/runs/47220458175/job/144661018666).
The retained diagnostics are the yanked-dependency warning and missing receipt;
no new run resolves them. PR273's exact-head check query returns zero entries,
which establishes neither a pass nor absence of historical verification.
Its historical admission receipt retains the distinct measured head recorded
in the preceding review; it cannot be promoted to current-head admission.

PR299's description was updated at 00:10:04 UTC to link the companion finite
assessor at architecture `48de3727…`. Its source remains the immutable head
above, tree `8531535495dcda0cd430c118ee318395d2fe5445`.
The new description supplies no code change, merge or owner acceptance.

The public inventories contain 23 open Agent System proposals (13 dependency
updates and ten others) and seven Knowledge Contract proposals. None is newer
than PR299. Relevant existing candidates remain bounded:

| Existing proposal | Exact head | Reuse boundary |
| --- | --- | --- |
| [G05 PR277](https://github.com/Arcanada-one/arcana-agent-system/pull/277) | `62fc939f1ecb0906a23bdf2b7d20a0df64bc1629` | Existing effective-dispatch guard; stacked development work, with native effect-time authority unavailable |
| [Routing PR281](https://github.com/Arcanada-one/arcana-agent-system/pull/281) | `7ccc156dd558e9fcfd0d63514e35530fa9512065` | Fixture catalogue and development-only routing; no production caller or authority |
| [FI10 PR274](https://github.com/Arcanada-one/arcana-agent-system/pull/274) | `9c0198cb3a18c68aa0650ba98fd1c0704e6bf580` | Mock-only adapter; all routes disabled and runtime/effect/knowledge authorization false |
| [KC PR130](https://github.com/Arcanada-one/knowledge-contract/pull/130) | `c70aebed09c89b05909e9f7132d3f941886445d9` | Package-index receipt checker; producer/checker contract hold and real ingest acceptance remain separate |

These are existing implementation references, not accepted replacements for
this task's producer, authority, capture intake or effective data policy.
No new accepted producer/provider or adoption decision was found in this
named public scope; private branches and deployed services were not inspected.

## 2. Reuse the tool boundary; resolve provenance and data scope

The existing [contract allowlist layer](https://github.com/Arcanada-one/arcana-agent-system/blob/6df7a605e608c68e031e5d11323b29e70058c4bf/crates/core/src/permission/contract.rs)
already denies tool names outside the bound allowlist and defers admitted
names to the remaining permission layers. It can enforce a selected
`read`/`grep` list. This work needs no second policy engine.

The provenance of that list still matters. On shipped main,
[contract verification](https://github.com/Arcanada-one/arcana-agent-system/blob/6df7a605e608c68e031e5d11323b29e70058c4bf/crates/core/src/contract.rs)
hashes the selected preimage and then separately consumes envelope tools.
An absent tool declaration retains the legacy `read`, `grep`, `write`,
`edit` fallback. A matching digest or an effect expectation cannot turn that
fallback into an admitted read-only policy.

[PR273's strict reader](https://github.com/Arcanada-one/arcana-agent-system/blob/00778eb61f896c4c93b0636eb34f3998e5a599d3/crates/core/src/contract/strict.rs)
binds the protected body interpretation and checks envelope agreement.
Its guard against a nonempty allowance with an empty revision list is useful.
A nonempty list alone does not establish the listed source's eligibility,
applicability or authority to grant those tools. Producer/profile agreement
and the selected policy source remain explicit R1.2 obligations.

Tool names also do not identify the permitted data. The
[workspace composition](https://github.com/Arcanada-one/arcana-agent-system/blob/ed52ef7b12c610007b3e7d55d4dabce15ebc154b/crates/cli/src/run.rs)
roots built-in tools at the workspace; its lower-level read rules are
permissive because canonical confinement belongs to the workspace layer.
[Read](https://github.com/Arcanada-one/arcana-agent-system/blob/6df7a605e608c68e031e5d11323b29e70058c4bf/crates/tools/src/read.rs)
checks a requested path, while
[grep](https://github.com/Arcanada-one/arcana-agent-system/blob/6df7a605e608c68e031e5d11323b29e70058c4bf/crates/tools/src/grep.rs)
defaults to the workspace path and recursive traversal. Neither the pair of
tool names nor a list of measured protected files is an exact-file read grant.

For the selected public-source assessment, admit a dedicated immutable public
snapshot as the complete readable root. Record its source revision, complete
content identity, allowed data and pre/post measurements; keep credentials,
unrelated files and the evidence sink outside it. If only selected files may
be read, construct the admitted snapshot from those files or use an already
qualified exact-resource restriction. A prompt asking for selected paths does
not supply that restriction. Source immutability and current read permission
still need their own evidence; this plan does not implement either.

## 3. Why capture-owned audit is the next concrete extension

The published [PR299 work-item path](https://github.com/Arcanada-one/arcana-agent-system/blob/ed52ef7b12c610007b3e7d55d4dabce15ebc154b/crates/cli/src/work_item.rs)
prepares an optional capture after admission, then reads the offset of the
ordinary shared audit log before `run::execute` creates/opens that log.
If it is absent or unreadable, `audit_offset` returns `None`; the
[trace builder](https://github.com/Arcanada-one/arcana-agent-system/blob/ed52ef7b12c610007b3e7d55d4dabce15ebc154b/crates/cli/src/learning_trace.rs)
records an unbounded slice and reads from zero. A present offset supplies a
start, but neither an exclusive run namespace nor a sealed end boundary.

Each [capability executor](https://github.com/Arcanada-one/arcana-agent-system/blob/6df7a605e608c68e031e5d11323b29e70058c4bf/crates/core/src/execution.rs)
starts invocation IDs at one. The existing trace derives steps in decision
order and selects the first result with the matching invocation ID.
Consequently, interleaved writers or reused IDs inside a shared slice can make
that association ambiguous. This is a source-level limitation, not a measured
claim that a particular historical capture was contaminated.

The old [capture integration test](https://github.com/Arcanada-one/arcana-agent-system/blob/ed52ef7b12c610007b3e7d55d4dabce15ebc154b/crates/cli/src/work_item/capture_integration_tests.rs)
uses its own temporary audit directory, assembles the executor before reading
the offset, and retains exact audit bytes in the observation before cleanup.
That private, initialized fixture explains the bounded offset-zero evidence.
It does not demonstrate production shared-log isolation or ordinary CLI
delivery. The [old capture implementation](https://github.com/Arcanada-one/arcana-agent-system/blob/ed52ef7b12c610007b3e7d55d4dabce15ebc154b/crates/cli/src/work_item/capture.rs)
retains receipt, trace, answer and index; its trace's external audit pathname
does not preserve the referenced log.

## 4. Proposed component contract

The extension stays opt-in through selected work-item capture. Admission,
native completion, evidence retention and task acceptance remain separate.

1. After real task-run admission, prepare the fresh external capture and its
   private `audit/audit.log` using the existing audit implementation. Measure
   the initialized empty log at offset zero before model construction.
2. Route only this selected execution through that capture-owned audit
   directory. Preserve the ordinary execution path and its shared-log behavior.
   Keep the audit location under operator control and outside the source root.
3. After execution ends and its writer is dropped, retain the exact bounded
   bytes exclusively as `audit.jsonl`. The proposed limit is 16 MiB; do not
   truncate, normalize lines or reconstruct JSON to fit that limit.
4. Add a fallible `build_from_audit_bytes` path sharing the existing trace
   derivation. Build the unchanged `LearningTraceCandidate/v1` from the same
   sealed bytes, with offset zero and the retained path. Preserve the existing
   shared-log builder's semantics and `ReadinessReceipt/v1`.
5. Before final index publication, verify that the retained bytes, trace audit
   reference and derived observations agree. Reject missing, malformed or
   contradictory selected audit evidence; preserve denials and negative runs.
6. Publish local index format version 2 with an audit descriptor containing
   path, digest, byte count, offset and `capture_owned_directory` origin.
   Bind it to the actual `audit.jsonl` and require all selected artifacts.

The existing version-1 corpus, native reports and finite reader remain pinned
to their original profile. New index-2 results need an explicit reader/profile
extension and their own measured evidence; an old satisfied result cannot
certify the successor. Audit origin and a local capture ID are correlation
claims, not authenticated provenance or an attempt admission token.

Exclusive retention and final index publication must preserve the component's
declared failure behavior. A stable operator-controlled parent remains an
assumption; this proposal does not promise hostile ancestor-swap protection,
a multi-file crash transaction, successful CLI exit from an index alone, or
whole-filesystem no-write behavior. The earlier effect snapshot still precedes
retention; selected protected inputs need measurement after retention.

## 5. Required discriminating controls

All controls below are proposed until an exact candidate, commands and retained
results are recorded. Keep failed attempts and compare original source/index
state before and after native work.

| Control | Required observation |
| --- | --- |
| Old production-path defect | A control reaches the published shared-log/offset behavior; applying only new tests must discriminate the intended repair |
| Fresh selected audit | Exact empty offset zero is measured before the first model action; missing initialization prevents execution |
| Actual writer selection | The real run composition writes the selected log; a preexisting shared log remains byte-identical |
| Repeated capture and ID reuse | Two runs starting invocation IDs at one retain disjoint audits; each trace derives only its own result |
| Retained byte identity | Audit file, descriptor, trace input and recorded observation agree on exact bytes, size and digest |
| Malformed or missing audit | Invalid UTF-8/JSON, incomplete or unreadable data and missing required retention cannot publish successful selected evidence |
| Bounds and exclusive writes | Oversize input refuses without truncation; preexisting retained files and failed writes are not silently replaced |
| Trace consistency | A trace derived from different audit bytes is refused; retained per-invocation associations are independently checked |
| Negative outcome | An artifact-expectation `NoEffect` run remains negative even when every evidence file is retained |
| Output and protected inputs | Exact answer bytes and independent protected-source checks survive through full capture completion |
| Ordinary execution | Unselected execution retains the existing shared-audit and persistence behavior |
| Admission and delivery | The unavailable provider still refuses before model/capture creation; retention failure prevents successful selected delivery |
| Compatibility | v1 trace/receipt representations remain unchanged; local index v2 is explicit and old evidence remains reproducible |

## 6. Gates this component does not close

The shipped [authority composition](https://github.com/Arcanada-one/arcana-agent-system/blob/6df7a605e608c68e031e5d11323b29e70058c4bf/crates/cli/src/work_item.rs)
still supplies no authenticated subject and uses `UnavailableContractAuthority`.
A private audit directory cannot supply the missing producer/profile agreement,
policy-source acceptance, current task-run authority or admitted public root.

Production intake additionally needs a supported profile, trustworthy attempt
association, defined parser/resource limits and independent result criteria.
The selected audit extension is one prerequisite, not that complete intake
contract. PR273/PR298/PR299 reconciliation, upstream admission and owner adoption
remain required; passing local component checks cannot replace them.

The [Custodium programme](https://github.com/Arcanada-one/knowledge-contract/blob/3ffa7991b9f8c58ff5f6794e92b3ea69132b8c0d/roadmap/custodium-code-a/PROGRAMME.md)
remains proposed. Apply its current-permission, independent-oracle, retained
failure and complete-chain accounting principles; its approximate 5% LLM
participation target and production benefit remain `NOT_MEASURED`.
The [roadmap](../../ROADMAP.md) continues to count the actual integrated task,
its acceptance and recovery separately from this component proposal.
