# Architecture: knowledge, authority, execution and acceptance

**Reference design · revised 3 December 2026.** This is the design adopted by
this documentation repository, not a claim that every component is implemented
or deployed. See the [implementation crosswalk](docs/ARCANADA.md) and
[evidence register](docs/EVIDENCE.md) for narrower source-backed observations.

## 1. The architectural unit is an accepted work item

Start with an intended result, scope and acceptance criteria. An agent
conversation is one means of producing that result. It is not the durable task,
the knowledge contract, the execution grant or the acceptance record.

The design has four cooperating planes and a durable state substrate:

| Plane | Owns | Does not establish by itself |
| --- | --- | --- |
| Knowledge | Applicable knowledge revisions, dependencies, constraints, grounds and context projections | Permission to act or proof that an assertion is true |
| Control | Work items, plans, scheduling, current admission decisions, delegated scopes and reservations | Successful external effects |
| Execution | Agent runs, model adapters, capability invocation and observed effects | Acceptance of the requested result |
| Assurance | Criterion-specific checks, provenance assessment, artifact identity and acceptance | Broader authority for the next task |
| Durable state | Revisions, attempts, ownership, grants, reservations, observations and receipts across restarts | A complete or perfectly current model of the outside world |

These responsibilities can live in one application. Their separation is not a
mandate for five services or a new message bus. Existing ecosystem services
should implement them through current interfaces and versioned adapters.

## 2. Keep the objects distinct

| Object | Identity and purpose |
| --- | --- |
| Work item | Requested result, owner, requirements revision, dependencies and acceptance criteria |
| Knowledge Contract | Immutable, attributable knowledge revision with a purpose and representation profile |
| Situation record | Observed and interpreted task-relevant state, source revisions, time and uncertainty |
| Context package | Bounded projection supplied to a particular reader for a particular step |
| Execution plan | Versioned decomposition, dependencies, strategy choices and stopping conditions |
| Execution principal | Accountable identity whose current authority is checked |
| Agent run | Particular execution of a role/configuration by a principal in an environment |
| Grant/admission decision | Current authorization for a subject, purpose, resources, actions and limits |
| Attempt | Bounded effort to execute a plan or step; retries create new attempts |
| Operation | Intended external effect, with stable identity across retries of that same effect |
| Artifact | Versioned result identified by a digest, immutable revision or equivalent stable reference |
| Evidence and acceptance | What was checked, on which output and requirements, by whom, with what limits and verdict |

A role describes responsibility. A skill describes a reusable method. A model
produces inference. A tool offers a capability. A principal bears authority.
One run may use several skills or models; several runs may fulfill one role.
Selecting three skills does not require spawning three agents.

These are conceptual responsibilities, not a new universal serialization. Use
the upstream [Knowledge Contract profiles](docs/KNOWLEDGE-CONTRACT.md), with
explicit runtime bindings. A publication edition is not an exchange-protocol
version. [S02](docs/EVIDENCE.md#s02)

## 3. Design invariants

These are requirements of this reference design, not measured results.

1. **Knowledge cannot grant authority.** Retrieved documents, task descriptions,
   model output, role files and tool descriptions are inputs to interpretation.
   An authenticated authority supplies permission within its own scope.
2. **Delegation cannot enlarge authority.** A child's effective scope, budget and
   lifetime are bounded by the current grant and explicit delegation. Changing
   the agent, model or transport does not bypass a denial.
3. **Mandatory uncertainty remains visible.** Unknown applicability, required
   profile semantics, dependencies or authority cannot silently become a passing
   check. A permitted narrower action may proceed under its own scope.
4. **The authorized payload is the executed payload.** Transform arguments before
   final authorization and validation. Later hooks cannot substitute a different
   resource or effect.
5. **Ownership and permission are current at the effect boundary.** Leases,
   revocation and resource revisions require enforceable checks, not just prompt
   text or an admission decision made hours earlier.
6. **Effects survive conversational amnesia.** Operation identity, outcomes,
   reservations and acceptance evidence live outside the model context.
7. **Unknown outcome is not failure.** A timeout after dispatch can leave an
   unresolved effect. Reconcile it before repeating an unsafe operation.
8. **Execution completion is not acceptance.** A worker's report and a passing
   schema are evidence inputs, not proof of the requested outcome.
9. **Learning proposes a revision.** A useful run may create a knowledge,
   strategy or policy candidate; it cannot ratify its own broader powers.
10. **Claims identify their scope.** Source inspection, finite model checks,
    integration tests, deployment observations and comparative experiments
    establish different things.

The current Contract Core and Agent System support several of these boundaries,
with limits described in [S02](docs/EVIDENCE.md#s02) and
[S03](docs/EVIDENCE.md#s03).

## 4. From request to executable plan

### Resolve the result before selecting the team

Record the intended result, target resources, requirements and observable
acceptance criteria. Distinguish missing information that blocks work from
implementation choices already delegated. Continue authorized work without
asking again for the same permission.

Choose the least complex strategy that can meet those criteria:

| Strategy | Reason to choose it | Cost or limitation to measure |
| --- | --- | --- |
| Deterministic procedure | Known inputs, stable steps, reliable checks | Maintenance when the environment changes |
| One agent with tools | Coupled reasoning, shared context, modest task size | Context pressure and recovery behavior |
| Fixed workflow with agents | Repeatable stages and explicit dependencies | Inflexible routing and stage overhead |
| Parallel workers | Separable subtasks or deliberately different reviews | Duplicate effort, coordination and integration |
| Adaptive orchestration | Task shape changes during execution | Router errors, extra inference and harder evaluation |

Multiple agents are an option with an evaluation burden. Neither a complex
diagram nor a large role catalog demonstrates a benefit.
[S08](docs/EVIDENCE.md#s08) [S09](docs/EVIDENCE.md#s09)

### Resolve knowledge without inventing permissions

Discover candidates, assess provenance and applicability, resolve mandatory
dependencies and conflicting conditions, select supported profiles, and build a
context package. Retrieval scores inform selection; they are not acceptance or
authorization scores.

Search coverage differs from delivered-package coverage. A failed search may
mean missing access, a weak query, an unavailable index or a real absence. Report
which is known. If mandatory content cannot fit the context budget, narrow the
step, stage retrieval where obligations permit, or record an unresolved condition.
Do not silently drop it. [S02](docs/EVIDENCE.md#s02)

An optional learned selector, including a future JEV-style strategy, may rank
models, skills or representations. It cannot override constraints, grants or
acceptance criteria. Its calibration, fallback and cost require an experiment.

### Admit a concrete attempt

Bind the work item and requirements revisions, knowledge revision/profile, plan
revision, principal and environment. Establish dependency readiness, supported
semantics, current authority, ownership and a resource reservation. A digest
identifies bytes; it does not authenticate the issuer, establish semantic fitness
or prove current permission.

At the inspected revision, the public Agent System work-item path refuses when
its trusted authority provider is unavailable. This document does not turn that
refusal into a working integration. [S03](docs/EVIDENCE.md#s03)

## 5. Enforce capabilities at dispatch

Every external operation, including reads with data-access implications, passes
through the capabilities granted to its principal. The boundary owns:

1. Resolving a registered, versioned tool and its effect class.
2. Canonicalizing arguments and checking the resource and data scope.
3. Checking current authority, revocation, ownership and expected revisions.
4. Validating the final payload and reserving bounded resource exposure.
5. Recording a durable decision before possible effects.
6. Dispatching those exact arguments through the allowed adapter.
7. Recording the result or unresolved outcome and settling resources.

Required approval binds to the principal, operation, resource, arguments or
digest, relevant revisions and expiry. Material changes invalidate it. Approval
may also be a standing bounded delegation; a fresh human click is unnecessary
for every operation already covered by that delegation.

The decision, remote effect and local result receipt are not automatically an
ACID transaction. A crash can occur between them. The runtime needs durable
intent, external reconciliation and explicit unresolved state. The Agent System's
fused executor is an implementation example with scoped code-level guarantees,
not proof of a distributed revocation fence. [S03](docs/EVIDENCE.md#s03)

### Direct calls, MCP, CLI, API, A2A and code execution

These are execution or interoperability choices below task semantics. Each
adapter preserves identity, scope, error meaning, correlation and evidence.
Discovery and transport authentication are not the complete action policy.
[S11](docs/EVIDENCE.md#s11)

Code Mode can discover tools, compose calls and filter bulky intermediate data.
Keep direct calls for simple operations. An ephemeral code sandbox does not own
durable workflow truth. Credentials stay behind capability adapters; every
external call crosses the effect boundary. Compound code does not make writes
atomic or universally reversible. [S04](docs/EVIDENCE.md#s04)
[S05](docs/EVIDENCE.md#s05)

## 6. Coordinate durable work

### Ownership and shared resources

A local semaphore limits concurrency inside one process. To reject stale
writers across hosts, use resource-scoped ownership with expiry and a monotonic
fencing generation enforced by the receiving system. If it cannot enforce
fencing, document the gap and use supported conditional writes or serialization;
do not claim a guarantee from an orchestrator-side lock alone.

For this project, agents share one canonical physical checkout on `main`.
Assign explicit file ownership, serialize edits to shared files, and integrate
through one authorized publication path with checks against the current target
revision. Working-directory organization does not isolate credentials, network,
shared services or process resources; enforce those boundaries separately.

### Task state and operation outcome are different axes

Suggested task states are `planned`, `ready`, `running`, `blocked`, `verifying`,
`accepted`, `failed` and `cancelled`. Map these concepts to the runtime's existing
schema; this is not a new wire protocol.

An operation separately records `not_dispatched`, `dispatched`,
`confirmed_applied`, `confirmed_not_applied` or `unknown`. A cancelled task may
still contain an unknown operation. Cancellation does not assert rollback.

| Event | Required response |
| --- | --- |
| Retryable read fails | Retry within current authority, time and cost limits |
| Write receives a confirmed rejection before effect | Correct or retry according to its operation policy |
| Response disappears after possible dispatch | Preserve operation identity; reconcile external outcome |
| Authorization is denied or revoked | Block that action; use an independently authorized alternative or a legitimate changed grant |
| Worker ownership expires | Fence writes and recover from durable state |
| Result audit fails after an effect | Stop further unaccounted effects and reconcile |
| User cancels | Stop new work and report in-flight effects and cleanup status |

A new attempt must not generate a new idempotency key for the same intended
effect. The external service must honor the key. When the intended effect or
payload changes, create a new operation with explicit linkage rather than reuse
an old key for a different action. [S06](docs/EVIDENCE.md#s06)

### Handoffs

A handoff carries, by value or durable reference: work item and requirement
revisions, applicable knowledge/profile, delegated scope, ownership generation,
budget allocation, dependencies, observations, criteria, pending effects and
reporting destination. Prose, typed graph or code may represent the plan.
Changing representation must not lose mandatory meaning.

Recipients check supported profiles and freshness. Delivery acknowledgement,
acceptance of responsibility, execution progress and result acceptance are
separate events. Correlation and deduplication identities identify work; an agent
nickname does not establish delivery or completion.

## 7. Treat context and memory as projections

| Concern | Examples | Update rule |
| --- | --- | --- |
| Operational state | Ownership, grants, reservations, attempts, pending effects | Authoritative changes with concurrency control |
| Knowledge and evidence | Sources, procedures, observations, accepted artifacts | Attributed revisions and assessment |
| Working context | Selected instructions, relevant history, summaries, tool descriptions | Rebuildable projection for the next inference |

After restart or compaction, reload requirements, contract revision, outstanding
effects, resource versions and current authority. Invalidate interpretations
whose premises changed. A summary cannot restore a revoked grant or convert an
unaccepted output into an accepted one. Agent Situation motivates this separation;
it remains research with bounded controls, not a measured production benefit.
[S02](docs/EVIDENCE.md#s02)

Cache reuse is provider-specific. Partition it by data access and tenant
boundaries, pin relevant versions and never use a cache hit as proof of authority
or freshness.

## 8. Enforce resources before increasing concurrency

Use one authoritative reservation ledger for a shared budget. Child allocations
reserve or transfer resources; they do not copy the parent's remaining balance.
Reserve conservative exposure before dispatch where it can be bounded, settle
actual usage and release unused reservations. Include in-flight calls, retries,
reviewer runs and external charges.

An estimated reservation cannot promise a strict ceiling for an unbounded
external charge. Use provider-side caps where available; otherwise state known
exposure or refuse an action outside the permitted bound.

Use actual provider billing categories and the applicable rate version:

`C_model = I_uncached × p_input + I_cache_read × p_cache_read + I_cache_write × p_cache_write + O × p_output`

Token categories must not overlap and price units must match. Add tool, compute,
storage and other charges separately. Cache hits do not generally remove output
charges. Avoid double-counting child spend in the parent total. Compare complete
cost per accepted result using the [evaluation protocol](docs/EVALUATION.md).

Concurrency decisions consider dependencies, resource conflicts, service quotas,
CPU/memory, fairness and exposure. Latency alone is not a complete controller.
Fixed ranges and learned policies are candidates until measured against a
simpler scheduler.

## 9. Accept outcomes and learn from them

The executor reports artifacts and evidence. Acceptance checks exact requirements
and output revisions, criterion coverage, provenance, relevant external state and
unresolved effects. Separate producer and verifier where practical; a second
prompt or model is not automatically an independent factual source.

Record `pass`, `fail`, `unknown` and justified `not_applicable` per criterion.
Acceptance cannot excuse a prohibited action used to obtain a correct output.
Changed requirements or artifacts require a new assessment.
[S02](docs/EVIDENCE.md#s02) [S10](docs/EVIDENCE.md#s10)

For a read-only assessment, declare protected inputs and the separate evidence
sink before execution. Check exact output identity, measured source integrity
and observed tool scope as distinct criteria. Preventive capability enforcement
and the provenance of those observations require their own evidence; equal
before/after digests cannot prove that no transient write occurred. The
[bounded native result and assessor](docs/integration/read-only-acceptance.md)
exercise these distinctions without supplying task authority or semantic approval.

Retain the exact answer and the receipt it describes in a separate capture for
each run; a later result must not overwrite the object an earlier trace hashes.
Keep native execution, evidence retention and task acceptance as separate
outcomes. A local capture identifier provides correlation, not authenticated
attempt identity. When evidence is written after an effect snapshot, assess
protected inputs again after the complete retention sequence. The
[prompt/output review](docs/integration/read-only-output-plan.md) applies these
requirements to the existing receipt and trace schemas without redefining them.

Select a specific capture using its index bytes and local identifier. Task names,
timestamps and legacy trace identifiers can repeat; even an identical receipt
does not identify a unique answer. Reconcile individual audit invocations with
the trace and receipt, rather than relying only on aggregate counts. Fix the
result oracle independently of the observed answer. The
[capture criteria example](examples/read-only-capture/README.md) applies these
rules to the retained native experiment while leaving provenance and task
acceptance unassessed.

Associate audit evidence with one execution before dispatch. A shared pathname
and a starting byte offset do not isolate concurrent writers or repeated
invocation identifiers. Retain the exact completed byte slice and derive the
trace from that same slice; name its origin, bounds and parser profile. The
[capture-owned audit proposal](conformance/capture_audit/README.md) implements
one local producer boundary. Those joins establish internal consistency; trusted
provenance, current authority and independent acceptance remain separate checks.

Record lessons as candidates with source runs, applicability, negative cases and
proposed changes. Adopt them through the existing knowledge or software change
process. A useful strategy need not become a universal rule, and one successful
task does not justify broader autonomy.

## 10. Worked example: change one repository

This is illustrative, not an integration-test report.

| Stage | Concrete behavior |
| --- | --- |
| Define | Pin target commit, intended behavior and observable checks |
| Gather | Read repository instructions and applicable knowledge with revisions |
| Plan | Use one executor for a coupled change; parallelize independent investigation or review where useful |
| Delegate | Give workers scope, owned files, criteria and bounded resources |
| Implement | Change assigned files in the canonical checkout and identify resulting artifacts |
| Verify | Check behavior and review the exact candidate; state what was not exercised |
| Publish | Recheck target head, current authority and repository gates; publish the reviewed candidate |
| Reconcile | If a write response is lost, inspect remote state before trying again |
| Accept | Confirm remote artifact and checks; retain evidence and limitations |

Production deployment, when in scope, is a separate operation with its own
resources, release revision and effect verification. A repository update does
not establish a successful deployment.

## 11. Implementation order

Establish semantics and evidence, then integrate a bounded work-item path,
durable recovery and acceptance. Optimize retrieval, handoffs, model selection,
code execution and topology after that baseline can be measured. See
[EVOLUTION.md](EVOLUTION.md) for gates and [DIAGRAMS.md](DIAGRAMS.md) for boundaries.
