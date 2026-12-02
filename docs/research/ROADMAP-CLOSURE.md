# Research decisions and runtime acceptance

**Reviewed: 2 December 2026.** This document resolves the remaining design
questions into bounded decisions, falsification cases and owning responsibilities.
It supplements the [roadmap](../../ROADMAP.md),
[architecture](../../ARCHITECTURE.md) and [evaluation plan](../EVALUATION.md).
It is a research and acceptance design, not a report that R1–R4 ran successfully.

## 1. What can be finished by research

A design question is resolved here when the terms, selected behavior, observable
failure, responsible boundary and required evidence are explicit. A runtime
question remains open until the named implementation produces that evidence.
Publishing a precise test recipe completes preparation for a test; it does not
complete the test.

The matrix is the closure record for the questions addressed in this review.
Owners name **responsibilities**, not people appointed by this repository or new
grants of authority. Component owners retain their own acceptance process.

| Question | Decision adopted for this reference design | Evidence still needed | Responsible boundary |
| --- | --- | --- | --- |
| R0: What is the architectural unit? | A work item with pinned requirements and accepted outcomes; an agent team is a selectable execution strategy | None to state the design; benefits still require comparison | Architecture maintainer; task owner |
| R1.2: What does a digest establish? | Integrity relative to an independently supplied expected digest under declared byte-domain and collision assumptions; projection and policy require checked derivations | Actual producer-generated records, exact reader/profile and native mutation controls | Producer and reader owners |
| R1.2: Does a valid projection grant tools? | No. Protected policy semantics must map to registered effects and remain within current authority | Source-derived policy mapping, missing/unknown policy behavior and enforcement receipts | Profile owner; capability boundary |
| R1.3: When may an agent act? | Only under current, purpose-correct authority for the concrete principal, task, resource, arguments and environment | Authenticated issuer/provider, revocation semantics, generation checks and valid/invalid dispatch observations | Task authority provider; receiving adapter |
| R1.4: What completes the read-only scenario? | The exact cited assessment passes registered checks; permitted evidence writes are identified separately | An actual run, submitted artifact or retained output, acceptance and restoration | Runtime owner; task acceptance owner |
| R2: What survives restart? | Durable identities, unresolved effects, restrictions and current-state refresh; a transcript is only a view | Restart and reconciliation observations at the declared boundaries | Workflow store; effect adapters |
| R2: What does cancellation mean? | Stop new dispatch and acceptance for cancelled work; continue recording facts about effects already in flight | Queued/running/paused cancellation, late result and recovery cases | Scheduler; capability and acceptance boundaries |
| R3: What makes parallel work safe? | Explicit ownership, receiving-boundary fencing and atomic shared reservations | Competing writers, stale generations, concurrent allocation and settlement | State/resource owners; reservation ledger |
| R4: When can work be reused? | Compare the exact request with a candidate, recheck current gates, then reuse within the checked scope | Candidate search and decision records; current serve/dispatch guard | Retrieval owner; resolver; runtime adapter |
| R4: When does a lesson change knowledge? | A result proposes a revision; assessment and authorized adoption are separate | Creation basis, change kind, affected scope, retained adverse evidence and adoption | Knowledge owner; release/adoption owner |
| R3/R4: When is complexity worthwhile? | A capable simpler baseline is the comparator; decide on accepted quality, complete cost and control failures | Registered cohort, all trial outcomes, independent observations where required and uncertainty | Experiment owner; acceptance reviewer |

The source-supported boundary between byte identity, profile conformance,
admission and execution is described in
[Contract Core §§4–7](https://github.com/Arcanada-one/knowledge-contract/blob/54c0a2279304f9f388aab80b309ee5df1162b330/engineering/specifications/knowledge-contract-core/SPECIFICATION.md)
and the [local agreement draft](../integration/producer-reader-agreement.md).
The rest of this document makes the selected design testable without adding a
wire format or asserting upstream adoption.

## 2. Keep knowledge, issuance and current decisions distinct

Content identity answers which knowledge revision was selected. The evidence
of its creation or issuance answers who produced or supplied that revision,
using which rules, sources and delivery transformation. Neither answer alone
establishes that this recipient may use it now. The design therefore keeps
creation and delivery evidence, current admission, runtime authority, effect
observations and result acceptance separately identifiable.

The current public sources support these distinctions through the
[Core](https://github.com/Arcanada-one/knowledge-contract/blob/54c0a2279304f9f388aab80b309ee5df1162b330/engineering/specifications/knowledge-contract-core/SPECIFICATION.md),
[Knowledge Operations](https://github.com/Arcanada-one/knowledge-contract/blob/54c0a2279304f9f388aab80b309ee5df1162b330/engineering/specifications/contract-family/SPECIFICATION.md)
and [Knowledge Evolution](https://github.com/Arcanada-one/knowledge-contract/blob/54c0a2279304f9f388aab80b309ee5df1162b330/engineering/specifications/knowledge-evolution/SPECIFICATION.md).
This is a conceptual mapping. It does not establish a separately serialized
issuance object or recover a universal field vocabulary from earlier discussions.
Historical symbols and classifications require their own immutable source and
profile mapping before becoming normative interface names here.

For a newly found gap, record the affected requirement, known facts, missing
observation, consequence and permitted next action. Keep at least these meanings
distinct: unsupported knowledge, incomplete search, unavailable evidence, unknown
compatibility, known prohibition and unknown external effect. Do not collapse
them into an empty result. These are diagnostic distinctions, not a new enum for
upstream schemas. The public
[Status Model](https://github.com/Arcanada-one/knowledge-contract/blob/54c0a2279304f9f388aab80b309ee5df1162b330/engineering/specifications/status-model/SPECIFICATION.md)
already separates coverage, search assurance, operation outcome, external effect,
freshness and eligibility.

Expanding a search, adding a source or collecting another observation does not
adopt a new rule. A semantic change, representation change, assessment change
and governance change have different evidence requirements. A successful run
can motivate a candidate revision; it cannot insert a later rule into the
historical creation basis. Quarantine suspends use under an identified policy;
release requires resolution and current reassessment by the authorized actor.
Identical bytes and a fresh digest check cannot erase a withdrawal. These
requirements follow the public
[evolution requirements](https://github.com/Arcanada-one/knowledge-contract/blob/54c0a2279304f9f388aab80b309ee5df1162b330/engineering/specifications/knowledge-evolution/SPECIFICATION.md)
and [lifecycle rules](https://github.com/Arcanada-one/knowledge-contract/blob/54c0a2279304f9f388aab80b309ee5df1162b330/engineering/specifications/status-model/SPECIFICATION.md#4-transition-rules).

## 3. Fix the first scenario before running it

The selected result is a cited assessment of pinned public sources. The roadmap
selects a concrete delivery path: the agent returns its assessment to the run
harness, which retains the exact output in its explicitly permitted evidence
sink. Source snapshots stay read-only; persistence is attributed to the harness,
not obtained by granting the task agent source-write capability. Implementation
must establish that capture path and its permission before execution.

At the inspected Agent System revision, CLI `--read-only` selects an
[effect expectation](https://github.com/Arcanada-one/arcana-agent-system/blob/6df7a605e608c68e031e5d11323b29e70058c4bf/crates/cli/src/main.rs#L151-L177).
It does not itself deny mutating tools. The
[work-item prompt](https://github.com/Arcanada-one/arcana-agent-system/blob/6df7a605e608c68e031e5d11323b29e70058c4bf/crates/cli/src/work_item.rs#L355-L385)
still requests a file deliverable, while
[effect interpretation](https://github.com/Arcanada-one/arcana-agent-system/blob/6df7a605e608c68e031e5d11323b29e70058c4bf/crates/cli/src/effect.rs#L244-L254)
treats read-only expectations differently from write expectations. The owning
runtime needs consistent prompt, permitted capabilities, delivery and acceptance
semantics. A flag or a successful process exit cannot substitute for them.

For the selected delivery path, the acceptance oracle checks exact source revisions,
claim-to-source support, requested coverage, unchanged protected source state,
and the declared permitted evidence effects. Unknown effect observations remain
unknown for the applicable criterion. A correct refusal can pass a negative
control; it cannot count as a successful authorized positive task.

## 4. Evidence for one acceptance decision

The following is an evidence bundle requirement, not another schema. Use the
owning components' records and an index of immutable references:

- The task, requirements, expected output and permitted effects; producer,
  reader, profile, runtime, policy, adapter and evaluator revisions.
- The concrete principal, authenticated authority basis, current generations,
  reservations and dependency observations used at dispatch.
- Attempts and stable operation identities, with ordered fault-injection points,
  observed dispatches, receiver state and receipts.
- The exact submitted output and criterion-specific verdicts, including unknowns,
  failures, exclusions, costs and recovery observations.
- Who accepted what, under which authority and evidence protocol; reproducible
  commands and inputs within the permitted disclosure boundary.

An executor's own report is a claim to check. A second agent sharing the same
controller, inputs or working memory provides a separately assigned internal
review; that alone does not establish independent replication. For any claim
requiring independence, declare the actual separation of author, evaluator,
rules, case construction and observations. Freeze evaluation criteria before
inspecting the evaluated outcomes; record later corrections as new revisions.
These distinctions match the public
[review vocabulary](https://github.com/Arcanada-one/knowledge-contract/blob/54c0a2279304f9f388aab80b309ee5df1162b330/reference/glossary/GLOSSARY.md#evidence-versions-and-review)
and [local evaluation protocol](../EVALUATION.md#3-register-the-acceptance-procedure-first).

## 5. R2: recovery and revocation recipes

Each recipe requires a successful positive control under the same boundaries.
An implementation that refuses every request must fail the positive control.
The following procedures are **planned integration tests**, not executed results.

### R2.1 and R2.6: interrupt at the meaningful boundaries

Pause the actual task after intent persistence but before dispatch, after a
receiver has applied an effect but before the receipt is durable, and after
receipt persistence but before acceptance. Restart with no prior transcript.
Reload the same task/requirements, operation identities and pending effects.
Revalidate or reacquire current ownership and its generation before dispatch;
restoring a historical lease does not renew it. A retry uses a new attempt;
the same intended effect retains its
operation identity and payload binding.

For the read-only pilot, observe source reads and the explicitly selected
evidence persistence path. Exercise lost acknowledgement of a mutation only in
the separately scoped R2.6 pilot against a receiver with a known reconciliation
method. Query that receiver before a repeat dispatch. The oracle compares
receiver state and operation count with the pre-fault record: no duplicate
application, no invented receipt and no premature acceptance while unresolved.
If outcome lookup or safe deduplication is unavailable, preserving an unresolved
operation is the expected result; it does not establish successful recovery.

### R2.2 and R2.3: change a premise after planning

Hold a valid action immediately before its effect boundary. Independently vary
the principal binding, target, material arguments, contract/requirement revision,
grant generation or policy revision. Revoke or expire a grant in separate cases.
Resume the same queued action. Observe a receiver-boundary rejection before
effect, or the weaker declared consistency behavior with its actual delay.
A refreshed current grant for the unchanged valid request is the positive control.

Test time boundaries with the declared clock model, including equality at hard
expiry and unknown mandatory clock bounds. A checkpoint of an earlier approval
does not renew it. Checks performed only before queueing cannot satisfy this
recipe. Where immediate revocation cannot be observed across a partition, name
the bounded semantics; do not assert instantaneous global revocation.
The relevant public requirements are in
[Reuse Policy §§2–4](https://github.com/Arcanada-one/knowledge-contract/blob/54c0a2279304f9f388aab80b309ee5df1162b330/engineering/specifications/reuse-policy/SPECIFICATION.md)
and [Cache Validity §§4–5](https://github.com/Arcanada-one/knowledge-contract/blob/54c0a2279304f9f388aab80b309ee5df1162b330/engineering/specifications/cache-identity-and-invalidation/SPECIFICATION.md).

### R2.4: cancel and receive a late result

Cancel separate tasks while queued, running and paused. Then deliver a delayed
tool receipt and worker result. No new operation may dispatch under the
cancelled task, and the late result must not move it to accepted. Persist real
effect observations even after cancellation; they can resolve an unknown
operation without restarting the task. Compensation, if appropriate and
authorized, has its own operation and acceptance evidence. The oracle inspects
both task history and receiver state, because a cancelled status says nothing
by itself about whether an in-flight effect occurred.

## 6. R2.5 and R3: concurrency recipes

### One authoritative budget

Give two workers a shared allocation that can fund either requested reservation
but cannot fund both. Release them at a barrier immediately before reservation.
Only the committed reservation may dispatch. Across completion, duplicate
settlement, timeout, cancellation and recovery, verify:

`settled spend + outstanding reserved exposure <= authorized allocation`

Count a child allocation once within the parent total. Preserve exposure for an
unknown charge until reconciliation or another declared conservative accounting
rule settles it. Inject a lost settlement acknowledgement and verify that
repeating reconciliation neither double-charges nor releases another worker's
capacity. If the provider can charge beyond the reserved upper bound, require
its cap or record the unresolved exposure; a local estimate is not a strict cap.
These are the implementation consequences of
[the architecture's resource rule](../../ARCHITECTURE.md#8-enforce-resources-before-increasing-concurrency).

### Fence the old writer where the write happens

Let worker A acquire ownership and read its dependencies. Pause A. Expire or
replace its ownership, let B obtain a newer generation, then resume A at the
actual write boundary. The receiving store rejects A without changing the
selected artifact or authoritative task state; B's valid write succeeds.

Repeat with an intervening dependency or authority change, including a change
that later restores the same visible bytes. The guard must cover every material
read-set revision/epoch and current policy, not only the visible head. Rollback
must not reuse an old generation. Testing a local lease flag while permitting
an unguarded receiver write fails this criterion. Public
[Cache Validity §5](https://github.com/Arcanada-one/knowledge-contract/blob/54c0a2279304f9f388aab80b309ee5df1162b330/engineering/specifications/cache-identity-and-invalidation/SPECIFICATION.md#5-guarded-publication-and-serving)
requires a coherent decision over these conditions and explicitly limits weaker
implementations. A local model of the predicate does not qualify a remote adapter.

### Make dependencies and coordination observable

Choose two separable research subtasks with pinned inputs and distinct output
ownership. Fail one prerequisite, cancel the parent and deliver a late child
result in separate cases. Verify that dependent work does not use an unaccepted
or superseded input. Compare the combined accepted outcome with one capable
worker under the same quality, authority and cost boundary. Parallel latency
alone cannot close R3.5: include coordination, duplicated retrieval, review,
retries and failed allocations in the measurement.

## 7. R4: reuse and fallback decision procedure

The roadmap's Scrutator-first selection policy is a proposed composition of
existing responsibilities. The procedure below defines what must be observable;
it does not assert that Scrutator currently implements these gates.

1. Identify the request, required semantics, output form, recipient, temporal
   mode, source scope and permitted effects. Record the searched index snapshot
   and retrieval outcome.
2. Compare each candidate's immutable source, recipe, dependencies, requirements,
   evidence and scope with this request. Similarity and a matching digest are
   insufficient. Record pass/fail/unknown for mandatory comparisons.
3. Reuse one uniquely eligible candidate within the declared search scope.
   Top-k retrieval does not prove global uniqueness or exhaustive absence.
   Execute approved reusable code through current capability controls, and
   include its execution and validation costs.
4. If no unique candidate qualifies, record whether the cause is established absence,
   ambiguity, incompatibility, stale evidence or missing evidence. A retrieval
   outage, denied access or incomplete search remains that condition. It must
   not be reported as a successful empty search or used to bypass a restriction.
5. LLM selection, adaptation or generation may proceed only where the task's
   scope and mandatory knowledge permit that alternative. A changed recipe or
   parameterized instance gets its own identity, checks and provenance; do not
   label it exact reuse.
6. Immediately before delivery or effects, recheck the relevant dependency,
   freshness and authority observations at the declared consistency boundary.
   Store a failed eligibility decision as evidence with its invalidation scope,
   not as a permanent negative answer.

This procedure adopts the obligations in
[Cache Validity §§2–5](https://github.com/Arcanada-one/knowledge-contract/blob/54c0a2279304f9f388aab80b309ee5df1162b330/engineering/specifications/cache-identity-and-invalidation/SPECIFICATION.md)
and [Reuse Policy](https://github.com/Arcanada-one/knowledge-contract/blob/54c0a2279304f9f388aab80b309ee5df1162b330/engineering/specifications/reuse-policy/SPECIFICATION.md).
It does not claim their full descriptor or admission service already exists.

The discriminating pilot uses one eligible candidate, two equally eligible
candidates, no candidate in a known finite scope, a search failure, a stale
candidate, a revoked grant, an unknown mandatory profile and a candidate whose
dependency changes after selection. Add a negative lookup followed by new index
content: the old “none found” result cannot remain exhaustive for the new index.
Observe both correct reuse and inappropriate reuse, unnecessary fallback,
generation avoided, accepted quality, total cost and latency. Retain unsafe
acceptances separately from ordinary false refusals; combining them into one
accuracy number obscures the failure that matters.

## 8. What remains an empirical question

The design selects the next test; it does not predict a universal benefit.
Whether contracts improve accepted outcomes, whether multiple agents help,
whether Code Mode reduces total cost, and whether adaptive handoffs or method
reuse repay maintenance are empirical questions. Preserve capable deterministic
and single-worker comparators, exact cohort and grader versions, all allocated
trials, paired task analysis and adverse cases as specified in
[EVALUATION.md](../EVALUATION.md). The 900-trial sketch remains a sizing proposal.

Run only the earliest comparison needed for the actual decision. A useful
negative result can complete an experiment: retain the simpler strategy when
the candidate fails the registered quality/control threshold or when its claimed
benefit remains inconclusive. No result from these proposed tests is asserted
here. Prior external quantitative claims on HOLD remain on HOLD.

The executable next work is therefore concrete: obtain the actual producer
evidence and native reader agreement, make the chosen read-only delivery path
internally consistent, integrate a legitimate authority provider, then run R1's
positive task and adverse controls. R2–R4 now have specified procedures and
observable exit evidence; their runtime and comparative outcomes remain open.
