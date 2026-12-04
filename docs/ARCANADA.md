# Arcanada integration map

**Reviewed:** 1 December 2026. **Status:** proposed responsibility mapping with source-level observations, not certification of an end-to-end deployment. See [S02](EVIDENCE.md#s02) for Knowledge Contract and [S03](EVIDENCE.md#s03) for the inspected Agent System revision.

**Runtime follow-up, 2 December 2026:** the two primary source heads are unchanged.
The [conformance review](integration/runtime-conformance.md) traces the actual
consumer, authority composition, dispatch cancellation, effect expectations and
receipt construction. Supplementary component README observations below retain
their original pinned scope.

**Consumer execution, 3 December 2026:** the source heads remain unchanged.
The [native core result](progress/NATIVE-READER-2026-12-03.md) adds 12 upstream
binding tests and 40 synthetic raw-vector observations, including numeric and
JSON-domain differences. Its component scope does not establish an accepted
producer profile, current task authority or an integrated deployment.

**Read-only component execution, 3 December 2026:** the
[eleven-case native result](../conformance/read_only/README.md) measures actual
writes, incomplete snapshots and explicit allowlist denials under a scripted
connector. Its [finite result assessor](../examples/read-only-acceptance/README.md)
keeps native completion separate from criterion satisfaction. The prompt and
post-run receipt boundaries remain source-reviewed, and full task integration
still needs accepted producer/profile binding and current authority.

**Prompt/output proposal, 4 December 2026:** [PR299](https://github.com/Arcanada-one/arcana-agent-system/pull/299)
now publishes an [exactly measured component](../conformance/read_only_output/README.md)
with expectation-aware prompts and opt-in external capture. Seventy-three
native tests and formatting pass; one existing test is ignored. The retained
local Clippy failure concerns unchanged library code. A subsequent remote
binary line-limit diagnostic was fixed and the full bounded native corpus
remeasured; the linked result records CI and admission gates separately. The
proposal is unmerged and does not change the shipped-main or authority
observations below.

**Capture-assessment source refresh, 4 December 2026:** the
[latest public review](integration/capture-acceptance-source-review.md) confirms
unchanged Agent System main and PR299 capture source, while Knowledge Contract
has added its proposed Custodium/Code A research programme. Those planning
changes do not alter the measured runtime profile or establish adoption. The
[capture criteria example](../examples/read-only-capture/README.md) connects
existing retained runtime artifacts to independently selected finite criteria;
its local assessment does not authenticate an issuer or supply task authority.

**Capture-owned audit follow-up, 4 December 2026:** the
[new native result](progress/CAPTURE-AUDIT-2026-12-04.md) updates the draft proposal
with a private initialized audit and retained exact trace input. It records
95 passing native tests, one existing ignored test and the remaining separate
lint/admission gates. The earlier source-refresh paragraph describes its dated
observation before this follow-up; shipped main remains unchanged.

**Finite v2 reader, 4 December 2026:** the
[new local result](progress/CAPTURE-V2-2026-12-04.md) connects the five retained
capture-owned audit artifacts to independent criteria through an explicit
profile. V1 and v2 each replay as two satisfied results and one native refusal;
137 Python tests pass without a new Rust execution. The
[later CI review](integration/capture-v2-source-review.md) records five failed,
three successful and one skipped PR299 check; new test lint/module-placement
failures, dependency remediation and change admission remain distinct work.

**Test and CI repair, 4 December 2026:** the
[new component result](progress/CAPTURE-CI-2026-12-04.md) publishes the corrective
PR299 head `a884e3184173f9a516f37d5fcdf98ad83ef195f6`. Three typed empty
assertions, a test-only module relocation and the declaration of its child
marker address concrete owning-component checks. The repaired tree passes 99
native tests, one existing test remains ignored, and formatting, workspace
all-target Clippy and environment declarations pass on Rust 1.100.1. The
[current source/CI review](integration/capture-ci-source-review.md) records
remote checks separately. The finite readers keep their earlier immutable
profiles; shipped main, task authority and component adoption remain unchanged.

The reference architecture uses existing Arcanada responsibilities to connect work, knowledge, execution and evidence. A service name on a diagram does not establish that an adapter exists, that its profiles agree, or that the combined path has run successfully.

## 1. Responsibilities and evidence status

| Component | Responsibility in this reference design | Evidence inspected and its limit |
| --- | --- | --- |
| Knowledge Contract | Bind knowledge to a particular use, conditions, dependencies, representation and assessment; expose explicit admission obligations | Public edition 1.1 specifications and finite studies were inspected. They explicitly do not declare a universal full-contract wire format or deployed admission runtime. [Contract Core](https://github.com/Arcanada-one/knowledge-contract/blob/54c0a2279304f9f388aab80b309ee5df1162b330/engineering/specifications/knowledge-contract-core/SPECIFICATION.md) |
| Agent Arcana / Arcanada Agent System | Run agent turns, invoke models and enforce tool execution through an accountable runtime | Public Rust source and documentation provide concrete implementation evidence for the capability boundary and task-run admission port. Full contract-bound work execution remains blocked by the unavailable shipped authority provider. [Task-run boundary](https://github.com/Arcanada-one/arcana-agent-system/blob/6df7a605e608c68e031e5d11323b29e70058c4bf/docs/how-to/run-work-item-under-kc2-contract.md) |
| Scrutator | Retrieve and fetch candidate knowledge with source and index identity | The public README documents hybrid retrieval, exact fetch and integrity metadata. It explicitly says a trust-class hint does not authorize execution, and the fetch `stale` field does not check the live source. Source documentation was inspected; no live retrieval or freshness probe was run for this audit. [Scrutator source](https://github.com/Arcanada-one/scrutator/blob/9e9df91e7241ffb7710100de3df33fd863d49f1e/README.md) |
| Muneral | Maintain Work Items, assignments, requirements/dependencies, readiness and auditable task transitions | Public documentation identifies task and readiness as separate API questions. An absent dependency field in a task response is not an empty dependency graph. No production readiness request or task mutation was made for this audit. [Muneral source](https://github.com/Arcanada-one/muneral/blob/fee3b63ac131f5dba68e5a5100923b3fcbacc956/README.md) |
| Model Connector | Normalize provider/model invocation and return usage and execution observations | Its public README documents a unified service and provider/CLI adapters. The integration still needs the exact supported capability, configuration and response contract for the chosen adapter; this audit did not benchmark providers or revalidate the live model catalogue. [Model Connector source](https://github.com/Arcanada-one/model-connector/blob/d2d2e80430e121286fd3d7f6a517f29b63645bb1/README.md) |
| Prompt Assembly | Compile admitted knowledge and task state into a model-specific bounded context, with provenance and declared omissions | This is the proposed responsibility here. No public implementation contract or adapter was independently verified in this audit. Apply [Context Package](https://github.com/Arcanada-one/knowledge-contract/blob/54c0a2279304f9f388aab80b309ee5df1162b330/engineering/specifications/context-package/SPECIFICATION.md) obligations rather than assuming a deployed compiler conforms |
| Datarim | Structure requirements, planning, implementation, QA, compliance and reflection, with proportional workflow depth | Public documentation describes the workflow and separates JEV routing advice from permission and verification. It is evidence of the documented process, not a measurement that every consumer task followed it or succeeded. [Datarim source](https://github.com/Arcanada-one/datarim/blob/f20640ee602637bd3213ff85915a3678c8e1511e/README.md) |

“Agent Arcana” names the runtime responsibility in this mapping; the inspected concrete implementation is the `arcana-agent-system` repository. This document does not infer another deployed orchestrator from the broader name. A task tracker, retrieval service, model router and agent runtime retain different authority boundaries even when one user flow connects them.

## 2. Integration sequence

The following sequence is a **proposed composition**, not a report of a completed live run:

1. Obtain a Work Item and pin the task and requirements revisions. Ask the owning service for dependency readiness explicitly.
2. Retrieve task-relevant candidates. Retain their source revisions, observed index identity and retrieval limits.
3. Resolve a task-specific knowledge package under an explicit profile. Preserve constraints, required dependencies, applicability and unresolved obligations.
4. Compile the recipient's context within its budget. Record required content, omissions and the mapping to model-facing instructions.
5. Select a suitable worker, model and tool surface. Routing advice is constrained by demonstrated capabilities, current policy and resource limits.
6. Establish task-run authority and current effect permission for the actual actor, environment and requested operation.
7. Execute through the runtime's enforced tool boundary. Preserve attempt identity, cost, effects and ambiguous outcomes.
8. Assess the delivered output against the pinned criteria. Update the Work Item through the supported transition surface and retain the evidence.
9. Propose reusable improvements with their conditions and provenance. Assess them before promoting a shared rule or artifact.

The Knowledge Contract [delivery requirements](https://github.com/Arcanada-one/knowledge-contract/blob/54c0a2279304f9f388aab80b309ee5df1162b330/appendices/api-integration/APPENDIX.md#3-contract-delivery-requirements) require explicit request binding and distinguish knowledge delivery from execution acceptance. The current Agent System [work-item guide](https://github.com/Arcanada-one/arcana-agent-system/blob/6df7a605e608c68e031e5d11323b29e70058c4bf/docs/how-to/run-work-item-under-kc2-contract.md) separately documents digest, readiness and authority checks. A successful early step is not evidence that the later steps completed.

## 3. Observed runtime boundaries

### Implemented capability enforcement

At Agent System revision `6df7a605e608c68e031e5d11323b29e70058c4bf`, the public [capability-boundary explanation](https://github.com/Arcanada-one/arcana-agent-system/blob/6df7a605e608c68e031e5d11323b29e70058c4bf/docs/explanation/capability-execution-boundary.md) describes one owned execution boundary that combines permission evaluation, final payload validation, decision audit, tool invocation and result audit. The authorized payload is the payload executed; post-cascade hooks cannot replace it.

The documented failure behavior is concrete: an all-defer permission cascade denies, failure to persist the decision prevents the tool effect, and failure to persist the result closes the executor to subsequent attempts. This is a local enforcement design. It does not make a remote service effect and a local audit write one atomic distributed transaction. An external timeout still needs reconciliation under the operation's own repeat policy.

### Task-run authority remains unavailable

The shipped contract-bound work-item path has an explicit missing production prerequisite. Its [guide](https://github.com/Arcanada-one/arcana-agent-system/blob/6df7a605e608c68e031e5d11323b29e70058c4bf/docs/how-to/run-work-item-under-kc2-contract.md#current-authority-limitation) and [authority implementation](https://github.com/Arcanada-one/arcana-agent-system/blob/6df7a605e608c68e031e5d11323b29e70058c4bf/crates/core/src/contract_authority.rs) identify the default provider as unavailable. A valid contract-bound request therefore refuses with `CONTRACT_AUTHORITY_UNAVAILABLE` before constructing the model client.

The port checks such matters as task/project/subject binding, authenticated issuer standing, issuer independence and current authority generation. Synthetic providers can exercise those predicates. They do not supply a live grant, authenticate a real issuer, establish transitive lineage in production, or create an effect-time revocation fence. A local contract file, digest match or knowledge-reader credential cannot stand in for this missing instrument.

This is a limit of that contract-bound path, not a claim that all other Agent System commands are unusable. The source [README](https://github.com/Arcanada-one/arcana-agent-system/blob/6df7a605e608c68e031e5d11323b29e70058c4bf/README.md) documents other commands and their separate limitations. This audit did not execute them against production.

### Legacy tool fallback needs explicit treatment

The inspected [contract-binding implementation](https://github.com/Arcanada-one/arcana-agent-system/blob/6df7a605e608c68e031e5d11323b29e70058c4bf/crates/core/src/contract.rs) hashes the declared canonical preimage, then reads an optional top-level tool list. An explicit empty list allows no tools. When the list is absent, the current fallback allows `read`, `grep`, `write` and `edit`, and records the fallback's origin. The [guide](https://github.com/Arcanada-one/arcana-agent-system/blob/6df7a605e608c68e031e5d11323b29e70058c4bf/docs/how-to/run-work-item-under-kc2-contract.md#tool-restrictions) documents that distinction.

This is an observed compatibility behavior, not the desired universal rule for missing permissions. The reference architecture requires an explicit profile to establish which policy fields are mandatory and how enforcement policy and the model-facing projection bind to the verified content. Missing required semantics stay unresolved. The unavailable authority provider remains a separate gate; the fallback alone does not enable a live contract-bound task.

Previously discussed profile names or later draft payloads must not be presented as this merged implementation without their own inspected source revision. This audit does not establish an automatic conversion between an ontology profile and an execution-tool profile.

### Completion and source labels require separate interpretation

The source review also establishes that `--read-only` selects an outcome
expectation, while the work-item prompt still asks for a file. The flag does not
remove write capabilities. Incomplete effect measurement can coexist with driver
completion. The receipt's `verified_against_live_endpoint` field is derived from
the source label, despite the guide describing a different value; it does not
establish authority or accepted output. These findings and exact code references
are recorded in [task-specific acceptance](integration/runtime-conformance.md#5-the-pilot-needs-task-specific-acceptance).
The [native characterization](../conformance/read_only/README.md) now confirms
write and shell mutations despite read-only completion, unknown native
measurement despite completion, and effective mutation denial by a synthetic
read/grep allowlist. These are separate component controls; the task-run
admission path remains blocked.

The first pilot therefore requires enforced source-read boundaries, an authorized
output capture path and acceptance criteria that preserve unknown observations.
Current local cancellation checks do not supply effect-time authority revocation.
See [the dispatch review](integration/runtime-conformance.md#4-dispatch-cancellation-is-distinct-from-authority-revocation).

### Source inspection does not establish deployment

The inspected Agent System README distinguishes its released binary from newer source and documents limitations of command confinement. The KC publication likewise separates source inclusion, website publication, index admission and runtime authority. This integration map inherits those distinctions. A repository merge, successful isolated test, healthy endpoint or retrieved document establishes only its own observed scope. [Agent System status and limitations](https://github.com/Arcanada-one/arcana-agent-system/blob/6df7a605e608c68e031e5d11323b29e70058c4bf/README.md) · [Publication Interfaces](https://github.com/Arcanada-one/knowledge-contract/blob/54c0a2279304f9f388aab80b309ee5df1162b330/appendices/api-integration/APPENDIX.md).

## 4. Changes proposed for the integration

The table below records integration requirements that remain open. The separate
[task-identity guard](../conformance/task_identity/adoption/README.md) has been
published as [draft PR #298](https://github.com/Arcanada-one/arcana-agent-system/pull/298)
for owning-component review; it is unmerged and does not supply authority or
profile agreement.

The [prompt/output proposal](../conformance/read_only_output/README.md),
[draft PR299](https://github.com/Arcanada-one/arcana-agent-system/pull/299),
addresses a separate component boundary. It retains exact answers and their
receipts without replacing prior captures, while preserving native outcomes
and leaving task acceptance unassessed. The bounded v1 criteria adapter and
[explicit v2 profile](../examples/capture-owned-audit/README.md) are implemented.
Supported production intake, accepted effective task policy and
owning-component adoption remain open.

The [capture-owned audit follow-up](../conformance/capture_audit/README.md)
adds a private audit directory for each selected capture, an exact retained
`audit.jsonl` and trace derivation from those bytes. Ordinary unselected runs
keep their existing shared-log behavior. Local index v2 is explicit; receipt
and trace v1 representations are unchanged. The
[policy review](integration/capture-audit-plan.md#2-reuse-the-tool-boundary-resolve-provenance-and-data-scope)
reuses the existing allowlist mechanism while keeping admitted policy provenance
and the readable data scope as separate obligations.

| Proposed change | Evidence needed before describing the path as working |
| --- | --- |
| Publish the producer/consumer profile agreement | Exact profile identifiers and revisions; required fields; unknown-extension behavior; mappings and semantic losses |
| Bind knowledge, projection and enforcement policy to the same admitted revision | Positive case plus altered projection, altered policy and missing-required-field refusals |
| Supply the purpose-correct task-run authority adapter | Authenticated actor and issuer bindings, scope checks, revocation/current-generation evidence and a real permitted task run |
| Keep readiness separate from authority | A blocked dependency, an unknown readiness response, and a ready-but-unauthorized task each stop at the correct boundary |
| Maintain situation state across resumption | A changed task, expired source, changed actor and delayed observation invalidate the affected prior decisions |
| Reconcile effects before retry | A dispatched operation with a lost response is read back or otherwise resolved without duplicate effects |
| Bind acceptance to actual output | An exit-success run with an invalid output remains unaccepted; evidence names the actual task, requirements, attempt and output |
| Evaluate routing and coordination choices | A registered comparison with a strong simple baseline, independent acceptance, complete cost accounting and reported adverse results |

These checks belong in the owning implementations and their existing review processes. This documentation revision creates neither live credentials nor authority instruments, deploys no service and changes no task state. The goal is a verifiable integration contract and a small measured path through existing components.

## 5. Public evidence and disclosure

The mapping relies on pinned public source and clearly marked proposals. The supplementary component snapshots inspected were Scrutator `9e9df91e7241ffb7710100de3df33fd863d49f1e`, Muneral `fee3b63ac131f5dba68e5a5100923b3fcbacc956`, Model Connector `d2d2e80430e121286fd3d7f6a517f29b63645bb1`, and Datarim `f20640ee602637bd3213ff85915a3678c8e1511e`; their exact README links appear in the responsibility table.

No private deployment record is needed to read this design. Public documentation should contain the interface responsibilities, assumptions and measured limits required to assess a claim. Private operational data and inaccessible internal references cannot substitute for that evidence.

Related: [Knowledge Contract model and invariants](KNOWLEDGE-CONTRACT.md) · [Reference architecture](../ARCHITECTURE.md).
