# Architecture evolution and implementation gates

**Review date: 1 December 2026. Status: proposed reference design and implementation roadmap.**

This document replaces the April roadmap with decisions appropriate to a
Knowledge Contract informed agent system. It describes work to be implemented
and evaluated in the owning components. Updating this repository does not
implement that work or certify an Arcanada deployment.

**Execution tracker:** [ROADMAP.md](ROADMAP.md) records work items, status and
completion evidence. The stages below retain their rationale and exit conditions.

The [2 December research decisions](docs/research/ROADMAP-CLOSURE.md) add
observable fault recipes, reuse controls and owning responsibilities. The
[runtime conformance review](docs/integration/runtime-conformance.md) identifies
the current component changes needed before R1 can be accepted.

The [April study](docs/archive/2026-04/README.md) remains available through its
original Git revision. Its source-specific counts, heuristics, and claims of
verification belong to that historical snapshot. The public repository did not
include the underlying implementation or a reproducible evaluation package.
See [S01](docs/EVIDENCE.md#s01) and the
[dated review](docs/REVIEW-2026-12-01.md).

## 1. Direction

The unit of progress is an accepted task result with traceable evidence. The
architecture must connect the intended result to applicable knowledge, a
feasible execution strategy, current authority, durable action records, and
acceptance checks.

This changes the April emphasis on extending a conversation runtime. The
runtime becomes an execution adapter within a larger lifecycle. Its streaming,
caching, hooks, and concurrency mechanisms remain useful where their behavior
is verified.

The current design follows three linked references:

- [Architecture](ARCHITECTURE.md): responsibilities and execution lifecycle.
- [Knowledge Contract](docs/KNOWLEDGE-CONTRACT.md): upstream vocabulary,
  applicability, profiles, and version boundaries.
- [Autonomy](docs/AUTONOMY.md): delegated decisions, operating limits,
  revocation, and escalation.

## 2. Decisions on the April proposals

The decisions below are adopted for this reference document. Each runtime
implementation still requires its own change, review, and evidence.

| April proposal | Decision | Current treatment |
|---|---|---|
| Streaming conversation and tool events | Retain | Expose progress while recording durable state transitions and action receipts separately. |
| Hierarchical budgets | Strengthen | Reserve shared capacity before concurrent dispatch; settle actual usage and retain unresolved exposure. |
| Endpoint circuit breakers and bounded retries | Retain with conditions | Classify the action and its known effects before retrying. Authorization blocks follow a separate path. |
| Four coordinator phases | Generalize | Use a dependency graph with evidence gates and bounded revision cycles. A single executor is sufficient when it can meet the task requirements. |
| Coordinator-local dependency scheduling | Extend when needed | Cross-session work requires durable ownership, version checks, and recovery. Keep simple local execution for tasks that do not need those guarantees. |
| Correlation IDs and structured handoffs | Retain | Bind messages to task, attempt, sender, artifact revision, and evidence. Reuse an existing protocol where possible. |
| In-process semaphore | Retain locally | Enforce distributed resource ownership through leases and fencing, or an equivalent serialized authority. |
| Structured transcripts and tracing | Retain | Record operational facts in a durable ledger; transcripts and summaries provide additional diagnostic context. |
| Cache-aware model routing | Replace the cost heuristic | Account for provider-specific input, cached input, cache creation, output, tool, and infrastructure costs; measure accepted outcomes. |
| Adaptive concurrency and worker scoring | Experimental | Compare with a fixed, simple baseline before adoption. Remove arbitrary sample thresholds and score weights from normative guidance. |
| Execution strategy memory | Govern | Store observations and candidate improvements with provenance; evaluate before promoting reusable knowledge. |
| Secret detection through post-tool hooks | Supplement | Apply capability restrictions, credential brokering, and data controls before external effects and before exposing returned data. Detection is additional evidence. |
| Fixed hook, tool, and transport counts | Archive | Describe required behavior in current documents; cite versioned adapter documentation for actual implementation details. |

## 3. Correctness conditions

### 3.1 Knowledge and execution authority

Knowledge Contract supplies task-relevant knowledge and requirements. A
separate authority mechanism determines whether this actor may perform this
action on this resource now. Retrieval relevance, a resolved contract, a
selected tool, and a successful schema check each establish different facts.

Integration must identify the KC version, the applicable execution profile,
and the adapter mapping. The public KC Core 1.1 logical structure and the
historical frozen Variant A artifact vocabulary describe different layers;
their group counts must not be treated as interchangeable wire schemas.
See [S02](docs/EVIDENCE.md#s02) and
[the integration guidance](docs/KNOWLEDGE-CONTRACT.md).

A denial, expired grant, or unavailable authority service must be recorded as
an authorization condition. Spawning another worker, changing its prompt, or
switching from an API to a shell command does not resolve that condition. The
system may continue independent authorized work, choose an already-authorized
alternative, or seek the specific missing decision.

Public Agent System code is evidence of particular components and interfaces;
it does not establish a working end-to-end KC, authorization, and execution
deployment. The inspected task runner defaults authority to unavailable.
An integration must supply and test the relevant authority path before
claiming authorized execution. See [S03](docs/EVIDENCE.md#s03).

### 3.2 Effects, retries, and cancellation

Before dispatch, record the action's identity, intended effect, resource,
expected revision, authority decision, and idempotency or reconciliation
strategy. These are conceptual requirements; this document does not introduce
a replacement wire protocol.

When a timeout occurs, determine whether the remote effect is known:

| Observed condition | Permitted next step |
|---|---|
| Read failed and no mutation was attempted | Retry within the authorized time, resource, and cost limits. |
| Write is confirmed not applied | Retry under the same valid intent and applicable idempotency protection. |
| Write is confirmed applied | Record its receipt and continue from the resulting state. |
| Write outcome is unknown | Reconcile through the target system, action receipt, or deduplication record before another attempt. |
| Authority denied or expired | Re-evaluate authority through the legitimate decision path; preserve the denial record. |
| Task cancelled while an action was in flight | Stop new dispatch, reconcile the in-flight action, and report the actual final state. |

An idempotency key only helps if the receiving system implements its semantics
for the relevant retention period. A durable workflow replay does not itself
make external effects exactly once. A compensation is a new action requiring
its own authorization and verification. Durable execution references explain
related replay boundaries; adapter-specific evidence is still required.
See [S06](docs/EVIDENCE.md#s06).

### 3.3 Concurrency and ownership

Local semaphores limit work within a process. Multiple processes or resumed
sessions need a shared ownership mechanism for mutable resources. A lease must
have an expiry and a fencing token or equivalent revision condition that the
write boundary actually enforces. This prevents a paused, superseded worker
from committing after a replacement starts.

Where the target cannot enforce fencing, route mutations through a controlled
broker or another serialized write path. A worktree isolates a working
directory; it does not isolate a shared database, cloud account, or deployment.

Parallelism is admitted only when dependencies, resource ownership, authority,
and reserved capacity permit it. More workers are an execution choice to
evaluate, rather than a measure of progress.

### 3.4 Budget reservation and settlement

The parent budget ledger must atomically reserve capacity for every child and
in-flight operation. Allocation reduces the parent's available balance at
reservation time. Settlement records actual usage, releases unused capacity,
and retains unresolved exposure until usage or effect is reconciled.

Use the provider's billed categories, including uncached input, cached input,
cache creation where charged, output, and relevant tool or infrastructure
charges. A cache hit does not imply a zero-cost request. Cancellation may
leave billable work in flight.

For providers without enforceable request limits or bounded billing exposure,
document the possible overshoot. A check performed after a tool finishes is
an observation threshold, not a guaranteed pre-execution spending ceiling.

### 3.5 Acceptance and learning

Execution completion produces a candidate result. Acceptance requires checks
against the task's success criteria, using the exact artifact revision and
observable effects. An objective verifier can provide independence for a
simple task; higher-risk work may require a separate reviewer or responsible
owner. Reviewer agreement without supporting evidence is insufficient.

Record failed attempts, rework, reviewer cost, and inconclusive outcomes. A
successful run can contribute an observation or a candidate knowledge update.
Promotion requires provenance, applicability review, evaluation, and approval
through the relevant knowledge lifecycle. It must not silently change agent
authority or the upstream KC artifact model.

## 4. Implementation stages

These stages express dependencies and exit conditions. They are not deployment
dates, evidence of completed integration, or permission to change other
repositories. Existing component owners and release controls remain in force.

### Stage 0 — Establish a reproducible design baseline

**Deliverables:** the revised architecture, a dated evidence ledger, a
historical source index, an explicit compatibility map, and a decision record
separating observed behavior from proposals.

**Exit condition:** each implementation or research claim is supported by an
identified source and bounded statement. Readers can tell which runtime
behaviors have not been exercised by this documentation review. Local links
and examples are internally consistent.

### Stage 1 — Demonstrate one complete authorized task

Choose one small task in an owning component, beginning with a reversible or
read-only path. Reuse its task store, resolver, authorization service, and
execution adapters where available.

**Required demonstration:**

- Resolve task-relevant knowledge with recorded versions and applicability.
- Bind the plan to current authority, resources, and reserved capacity.
- Execute with durable task, attempt, and action identity.
- Record a candidate result and independently verify its success criteria.
- Recover the result and its acceptance evidence after a fresh session.

**Exit condition:** an independent reviewer can follow the complete chain from
request to accepted result. An unavailable authority dependency blocks the
affected effect visibly. A simulated authority provider is clearly identified
as a test fixture and does not establish production integration.

### Stage 2 — Prove recovery and revocation behavior

Exercise the Stage 1 path under failures chosen for its actual effects.

| Scenario | Evidence required to pass |
|---|---|
| Worker restart after a checkpoint | Recovery uses durable state and preserves action identity. |
| Timeout after the target may have applied a write | The system reconciles the outcome before another mutation. |
| Grant revoked after planning | The next effect is blocked at the enforcement boundary. |
| Stale task or contract revision | Dispatch detects the mismatch and records the required re-evaluation. |
| Budget exhausted with work in flight | No unreserved work begins; unresolved charges remain visible. |
| Cancellation followed by a late result | The late result cannot silently reopen or accept a cancelled task. |

**Exit condition:** receipts, state transitions, and final target state support
the recovery claim. A healthy-path test alone does not satisfy this stage.

### Stage 3 — Add bounded parallel work

Introduce a second worker only for a task that benefits from independent work.
Declare dependencies and mutable resource ownership. Reuse existing messaging
and task protocols; add only missing semantics justified by the task.

**Required demonstration:** conflicting writes against the same expected
revision cannot both commit; a worker with an expired lease cannot commit
after replacement; child allocations cannot
reserve the same capacity twice; and one failed dependency cannot be reported
as an accepted complete result.

**Exit condition:** the parallel path preserves the Stage 1 and Stage 2
properties under concurrent execution, and its measured value justifies its
coordination cost.

### Stage 4 — Evaluate adaptive execution and governed learning

Compare candidate strategies within the existing evaluation program:
single-agent execution, fixed delegation, structured handoffs, adaptive
delegation, and code-based tool composition where appropriate. Register the
task set, repetition plan, costs, acceptance procedure, and stopping conditions
before drawing performance conclusions.

Code Mode can reduce repeated tool-schema and intermediate-result traffic and
allow ordinary programmatic composition. It still needs per-action authority,
runtime isolation, restricted capabilities, time and resource limits, and
observable nested tool calls. Code execution does not make permission checks
unnecessary. See [S04](docs/EVIDENCE.md#s04),
[S05](docs/EVIDENCE.md#s05), and [evaluation](docs/EVALUATION.md).

**Exit condition:** a candidate improves a declared outcome without violating
quality or authority constraints, with enough evidence to characterize
uncertainty and failure modes. Use total cost per independently accepted task
alongside success, latency, rework, and intervention measures. Retain the simple
baseline when the candidate's benefit remains unresolved.

Learning then promotes only reviewed, versioned knowledge candidates. A change
to the authority model or upstream KC requires its own explicit change process.

## 5. Conditions that remain unresolved

- **Integrated Arcanada execution:** confirm the exact deployed versions,
  profiles, authority provider, and acceptance evidence in the owning
  components. Public source inspection alone cannot close this item.
- **Adaptive routing and JEV:** treat selection and ranking as candidate
  strategies. Their confidence estimates cannot grant authority or replace
  task acceptance. See [the Arcanada mapping](docs/ARCANADA.md).
- **Routed Graph Handoff:** keep disputed quantitative claims on HOLD until
  the source inconsistency is resolved and its relevance is independently
  evaluated. No advertised cost or error reduction becomes a requirement
  through citation alone. See [S07](docs/EVIDENCE.md#s07).
- **Higher autonomy:** retain project-defined autonomy levels as a taxonomy.
  Demonstrated decision rights and recovery evidence determine the supported
  operating envelope; a level label does not expand it.

For the visual dependency and review paths, see
[EVOLUTION-DIAGRAM.md](EVOLUTION-DIAGRAM.md).
