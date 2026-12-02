# Bounded autonomy and durable responsibility

**Review date: 2026-12-01. Status: proposed reference architecture.**

This document specifies the control boundaries an implementation should enforce. It does not claim that this repository contains a runtime or that an Arcanada deployment already satisfies these requirements. The architectural context is in [ARCHITECTURE.md](../ARCHITECTURE.md); the measurement plan is in [EVALUATION.md](EVALUATION.md).

The [2 December acceptance recipes](research/ROADMAP-CLOSURE.md#5-r2-recovery-and-revocation-recipes)
make restart, expiry, revocation, cancellation and unknown-effect requirements
observable. Their design is complete within this reference; those runtime
experiments remain unperformed. The [current dispatch review](integration/runtime-conformance.md#4-dispatch-cancellation-is-distinct-from-authority-revocation)
separates implemented local cancellation from the missing effect-time authority fence.

## 1. What autonomy means here

Autonomy is the ability to complete an authorized objective, adapt the execution strategy, and recover from ordinary failures within explicit limits. A longer unattended run, a larger agent team, or a more capable model does not by itself establish greater reliability or authority.

A Knowledge Contract describes the knowledge, applicable constraints, and success criteria for a task. The execution principal is the agent or worker responsible for acting. Runtime policy determines which concrete operations that principal may perform. Selecting a role, skill, blueprint, or tool description does not grant access to an external resource.

The separation has a public protocol analogue: the MCP authorization specification treats transport authorization, resource audiences, and upstream credentials as distinct concerns. It does not define a complete agent policy or make possession of a tool description an authorization. See the versioned [MCP authorization specification](https://modelcontextprotocol.io/specification/2025-11-25/basic/authorization).

### Control dimensions

Specify these dimensions for each class of work instead of relying on one autonomy number:

| Dimension | Required description | Example of a boundary |
|---|---|---|
| Objective | Requested outcome and acceptance criteria | Update a named repository and verify the resulting documents |
| Scope | Resources, environments, tenants, and permitted operations | A branch in one repository; a separate grant for deployment |
| Delegation | Permitted child roles, depth, and concurrency | Read-only research workers with a bounded fan-out |
| Budget | Cost, time, tool use, retries, and compute reservations | The parent reserves a share before starting a worker |
| Persistence | State that survives interruption or replacement | Contract reference, operation receipts, pending decisions |
| Review | Which outputs need which acceptance checks | Deterministic checks plus an independently recorded review |
| Revocation | Expiry, cancellation, and who can stop work | A grant is checked again after a resumed session |
| Recovery | Retry, reconciliation, and compensation behavior | A timed-out write is queried before it is repeated |

The examples illustrate possible grants. They are not defaults that authorize those operations.

## 2. Relationship to the L0-L7 terminology

Earlier Arcanada design discussions used an L0-L7 family of autonomy levels. This repository retains the following upper-level concepts as an **authored conceptual taxonomy**, not an industry standard, a certification, or a measured deployment status. Exact historical L0-L4 definitions are not reconstructed here without a versioned source.

| Concept | Intended unit of autonomy | Boundaries that remain necessary |
|---|---|---|
| L5: autonomous agent | Completes tasks and handles ordinary execution failures | Task scope, budget, tool authorization, evidence, and revocation |
| L6: orchestrator | Configures, tests, coordinates, deploys, and retires agents where delegated | Agent lifecycle permissions and deployment policy; child grants cannot exceed the delegated envelope |
| L7: ecosystem | Proposes and coordinates changes to infrastructure, research, evaluation, and organization | Human policy and accountable ownership; explicit authority for changes to governance and operating limits |

These labels describe different objects of control. They do not imply that L7 is the final possible level, that all projects should pursue it, or that moving upward automatically expands permissions. A system can have sophisticated coordination while retaining narrow deployment authority.

An orchestrator may change a team composition or select another approved execution strategy within its grant. Creating an agent, publishing its configuration, deploying it, and expanding its access are separate actions. Each requires the authority applicable to that action.

## 3. Bind the objective to an execution grant

An implementation needs a durable record binding at least the following concepts. This list describes requirements; it does not introduce another Knowledge Contract schema or wire protocol.

| Binding | What it prevents |
|---|---|
| Task identity, contract identity, version, and content digest | Silently executing a different task or a revised contract |
| Responsible principal and delegated parent | Unattributed actions and delegation without an accountable owner |
| Allowed actions, resource scope, and environment | Treating general task relevance as permission to act everywhere |
| Current policy version and authority source | An agent granting itself permissions through its own output |
| Budget reservation and expiry | Multiple workers spending the same unreserved capacity |
| Review requirements and acceptance owner | Confusing the executor's completion report with accepted work |
| Revocation state and operation receipts | Resuming cancelled work or losing the record of completed effects |

The authority source must be validated against the system's trusted policy and operator context. A document retrieved during research, a tool result, or a delegated agent's message is task data; it cannot amend that policy merely by containing instructions.

### Continue within an existing authorization

The runtime should allow already authorized work to proceed without repeatedly asking for the same permission. Routine reversible decisions can be delegated in advance. Escalation is needed when a material choice falls outside the existing scope, conflicts with a current constraint, or requires information that cannot be established from available evidence.

When explicit approval is required, bind it to a reviewable action: actor, operation, target, environment, arguments or artifact digest, relevant preconditions, expiry, and permitted replay behavior. If those bindings materially change, the old approval does not cover the changed action. A grant that already covers the action is sufficient; this requirement is not a mandatory confirmation step for every tool call.

Check authority at dispatch and again before a consequential effect if the action was queued, paused, or resumed. Cancellation and policy changes must be observable at the execution boundary. An in-flight external request may already have committed; revocation cannot retrospectively undo that effect.

## 4. Delegate scope and reserve budgets

Delegation should preserve or narrow the parent's allowed resource and action set. A child may request additional scope, but it cannot approve that request itself or acquire broader access by creating another child.

Budget accounting must include active reservations as well as completed spending. Reserve capacity atomically before dispatch, reconcile actual usage, and release unused capacity after completion or cancellation. Independent workers reading the same remaining balance and each spending it would violate the aggregate limit.

Concurrency and delegation depth are also resources. Fan-out should stop when the remaining budget cannot support execution, verification, and recovery. The orchestrator must retain enough capacity to reconcile workers and report a truthful outcome.

Changing a model or using Code Mode changes how work is performed. It does not change the authorized principal, data scope, or total budget. Code Mode's separation of executor, connectors, and durable runtime is a useful implementation reference, with experimental status retained. [S04](EVIDENCE.md#s04)

## 5. Own mutable work with a lease and fencing

For work that must have one active writer, a proposed implementation should use a durable lease containing the task or resource identity, holder, expiry, and a monotonically advancing generation or fencing token.

Lease acquisition and renewal need atomic comparison against current state. After lease loss, the old worker must be unable to commit another authoritative update. Checking the lease once at startup is insufficient: a paused worker can resume after a replacement has taken over.

Fencing works only where the mutation boundary validates the token. If an external API cannot enforce it, an adapter must serialize the effect or use a supported conditional write. A local lease alone does not prove exclusive control of an external system. Record this limitation and use reconciliation where complete enforcement is unavailable.

An expired lease permits recovery according to policy; it is not evidence that the previous worker had no effect. Inspect operation receipts and external state before replacement work proceeds.

## 6. Persist decisions and reconcile uncertain effects

The workflow ledger should distinguish at least these conditions, even if a particular implementation uses different state names:

| Condition | Required behavior |
|---|---|
| Running under a valid grant | Continue within budget and record material progress |
| Waiting for an external result or a required decision | Persist the wait, relevant action, and resume preconditions |
| Worker reports completion | Record the submitted artifact and evidence; begin acceptance checks |
| Accepted | Record the checked artifact identity and acceptance decision |
| Rejected or failed | Preserve evidence and classify whether bounded rework is permitted |
| Cancelled or expired | Stop further dispatch and reconcile operations already in flight |
| External outcome unknown | Query or reconcile the effect before assuming success or failure |

Acceptance is a result of verification, not a synonym for the worker stopping. Likewise, a missing response is not evidence that an external write failed.

LangGraph's fault-tolerance documentation explicitly describes retries as at-least-once node execution and warns that a lost acknowledgement leaves the external outcome unknown. Stable idempotency keys also depend on support by the receiving service. These failure conditions motivate the requirements below; adopting them does not require using LangGraph. [S06](EVIDENCE.md#s06)

1. Persist a stable operation identity before dispatching an external effect.
2. Where supported, pass that identity as an idempotency key or use a conditional write against an observed version.
3. Persist the external receipt, observed resource version, and checked result.
4. On interruption, query the operation or resource before retrying an ambiguous effect.
5. If safe deduplication or reconciliation is unavailable, stop that effect and surface the uncertainty instead of retrying blindly.
6. Treat compensation as a separately authorized action with its own possible failure and evidence.

Do not claim universal exactly-once execution or atomic rollback across arbitrary tools. Cloudflare describes Code Mode rollback as compensation: methods lacking a reversal remain applied, and external state can change before compensation occurs. [S04](EVIDENCE.md#s04)

## 7. Survive compaction and agent replacement

Context summaries are navigation aids. The durable record must preserve the objective, pinned contract, current grant, budget state, accepted decisions, artifacts, operation receipts, unresolved waits, lease generation, and evidence references independently of the model's context window.

A summary must not silently convert a proposed decision into an accepted one, omit an unresolved external effect, or reinterpret a refusal as permission. After compaction or replacement, the worker reloads the authoritative state, verifies current ownership and authority, and reconciles unfinished effects before continuing.

Long-term strategy memory should record the conditions under which a technique succeeded or failed. Retrieved experience remains evidence to assess for the current task. It must not override newer policy, expand access, or promote itself to an accepted contract version.

## 8. Improve the system through reviewable changes

An agent can identify recurring failures, propose changes to a prompt or skill, and construct an evaluation within its delegated scope. A proposed improvement becomes a candidate artifact with provenance, tests, and a stated applicability range.

Adoption is a separate transition. Evaluate the candidate against the prior version, preserve rollback information where reversal is supported, and use the existing owner and change-control path. The proposing agent's confidence is not a substitute for acceptance. Changes to governance or permissions cannot be smuggled into a prompt optimization.

The same principle applies at L6 and L7: the system may help improve its implementation and organization while the authority to change operating boundaries remains explicit.

## 9. Evidence needed before claiming these controls work

A conforming implementation should demonstrate, with observable results:

- Cancellation while a worker is queued, running, and paused.
- Expiry and revocation after restart or context compaction.
- Concurrent budget reservations without exceeding the aggregate allocation.
- Two workers competing for ownership, with a stale holder rejected at the mutation boundary.
- Recovery after an external write succeeds but its acknowledgement is lost.
- Rejection of replay when the approved artifact, target, or material arguments changed.
- Child delegation that cannot exceed the parent's scope.
- A result that passes through acceptance independently of its executor's completion claim.

These are proposed acceptance scenarios. A documentation review or schema check alone does not establish that a runtime passes them.
