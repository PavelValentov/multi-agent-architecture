# Implementation roadmap

**Updated: 3 December 2026.** This is the progress tracker.
[EVOLUTION.md](EVOLUTION.md) retains the design rationale and stage exit conditions.

**Current stage:** R1, blocked at the actual producer/reader and task-authority gates.
**Completed here:** the reference design, public-consumer review, hardened local
diagnostics, and concrete research/acceptance procedures through R4.
**Latest completed step:** R1.1a measures the pinned native consumer on 40
retained raw synthetic vectors, alongside 12 passing upstream binding tests.
It prepares the R1.2 agreement without replacing it.
**Next implementation:** R1.2b/R1.2c, establish an owner-accepted producer/reader
pair and enforce its projection/policy binding; R1.3 authority integration can
proceed independently. The [component work package](docs/integration/runtime-conformance.md#6-minimum-owning-component-changes-and-evidence)
names the changes and observations required.
**Design baseline:** [d95fcc8](https://github.com/PavelValentov/multi-agent-architecture/commit/d95fcc828192ca5948f21ee98f9e0d135ff80a9f).

## Status and evidence

| Status | Meaning |
| --- | --- |
| ACCEPTED | The stated deliverable meets its criteria, with linked evidence |
| ACTIVE | Work is underway on this bounded deliverable |
| READY | Its prerequisites permit work to start |
| BLOCKED | A specific prerequisite is missing; independent work may continue |
| PLANNED | Work follows earlier gates and has not started |

Evidence classes are **document review**, **source inspection**, **component
test**, **integrated runtime**, and **deployed observation**. A component check
cannot close an integrated-runtime gate. Document and test counts are not a
percentage of architectural completion.

## Ordered stages

| Stage | Deliverable | Status | Acceptance evidence |
| --- | --- | --- | --- |
| R0 | Published reference architecture and progress tracker | ACCEPTED | Baseline commit, [review](docs/REVIEW-2026-12-01.md), [sources](docs/EVIDENCE.md), this tracker; document review |
| R1 | One complete authorized read-only task through existing components | BLOCKED — public source review and consumer characterization are preparatory evidence | [2 December review](docs/progress/RESEARCH-2026-12-02.md) and [3 December native work](docs/progress/NATIVE-READER-2026-12-03.md); R1.2b/R1.3 remain open; integrated-runtime evidence is required |
| R2 | Recovery and revocation for the same task path | PLANNED — test design complete | [Fault recipes](docs/research/ROADMAP-CLOSURE.md#5-r2-recovery-and-revocation-recipes); actual restart, expiry, cancellation and stale-input observations remain required |
| R3 | Bounded parallel work with demonstrated benefit | PLANNED — test design complete | [Concurrency recipes](docs/research/ROADMAP-CLOSURE.md#6-r25-and-r3-concurrency-recipes); actual ownership, reservations, dependencies and one-worker comparison |
| R4 | Evaluated method reuse, adaptive execution and governed learning | PLANNED — decision procedure complete | [Reuse procedure](docs/research/ROADMAP-CLOSURE.md#7-r4-reuse-and-fallback-decision-procedure); comparative outcomes and adoption remain unmeasured |

## R0 — Baseline

- [x] R0.1: Rewrite the reference design and preserve exact historical links.
- [x] R0.2: Record source/implementation limits and repeatable documentation checks.
- [x] R0.3: Link this roadmap from README, evolution rationale and agent instructions.
- [x] R0.4: Complete the bounded public-source research review and turn R1–R4
  design questions into [decisions, fault recipes and owner responsibilities](docs/research/ROADMAP-CLOSURE.md).
  Acceptance is document/source review within this repository, not owner
  agreement for another component or evidence that the runtime stages ran.

Preserve the previous review's dated results. Later work gets its own evidence
record instead of rewriting the history to imply it was already completed.

## R1 — One complete authorized task

### Selected scenario

Produce a cited assessment of the public Agent System contract-bound read path:
its execution prerequisites, what the checked bytes cover, the effective tool
policy, and where the shipped path currently stops. The integrated run reads
pinned public sources and returns the assessment with recoverable evidence.
It requires no payment, deployment, outbound message or production mutation.
Durable task/evidence writes remain explicit operations of their owning services.

**Selected delivery path:** the task agent reads protected source snapshots and
returns the assessment to the run harness. The harness retains that exact output
in its explicitly permitted evidence sink. The agent receives no source-write
capability; evidence persistence is a separately attributed effect. Acceptance
checks the retained assessment, cited revisions, protected-source integrity and
permitted effects. Unknown measurement cannot satisfy those criteria.

The current CLI's `--read-only` is an effect expectation, not a write prohibition,
and its work-item prompt still asks for a file. The owning runtime must reconcile
prompt, capability policy and output capture before this scenario runs. See
[the scenario-fit review](docs/integration/runtime-conformance.md#5-the-pilot-needs-task-specific-acceptance).

The local inspector is preparation for this run. It does not replace an actual
task, authority provider or acceptance path.

| ID | Deliverable | Status | Acceptance criteria |
| --- | --- | --- | --- |
| R1.1 | Source-pinned read-only contract binding inspector | ACCEPTED | [Source inspection, 39 local tests and captured CLI reports](docs/progress/R1.1-2026-12-01.md); policy/projection limits remain visible |
| R1.1a | Native consumer characterization on retained synthetic vectors | ACCEPTED | [3 December result](docs/progress/NATIVE-READER-2026-12-03.md): 12 upstream tests and 40 raw cases against the actual pinned core; original lockfile/compiler/features, exact input/output evidence and measured Python-domain differences |
| R1.2 | Actual producer/reader agreement for content, projection and enforcement policy | BLOCKED for acceptance; design ready | Named representation and revisions; consumed inputs bound to verified content; altered inputs and unknown mandatory semantics rejected |
| R1.3 | Purpose-correct task-run authority and readiness integration | BLOCKED at inspected source; implementation requirements prepared | Authenticated provider and composition root, subject/issuer bindings and current-generation evidence; permitted and revoked/invalid attempts; readiness remains separate |
| R1.4 | Execute, accept and restore the selected task | BLOCKED by R1.2/R1.3 | Actual task/requirement/contract/principal/attempt/operation identities, tool receipts, exact accepted result and fresh-session recovery |

### R1.2 work items

| ID | Deliverable | Status | Evidence or prerequisite |
| --- | --- | --- | --- |
| R1.2a | Concrete agreement design using existing representations | ACCEPTED as a design draft | [Proposal, public source map and acceptance vectors](docs/integration/producer-reader-agreement.md); document/source review, not accepted cross-component agreement |
| R1.2b | Confirm producer/reader pair, canonicalizer, projection transformation and protected policy source | BLOCKED on accepted pair evidence; synthetic preflight verified | [Current diagnostic result](docs/progress/RESEARCH-2026-12-02.md), plus publishable producer-generated vectors, protected policy mapping and owner compatibility decision |
| R1.2c | Implement the agreed binding in the owning components and pass native conformance | BLOCKED by R1.2b | Projection/policy mutations refused or transformed as agreed; native reader and producer evidence at exact revisions. [Consumer characterization](conformance/native_reader/README.md) is preparation, not this cross-component acceptance |

The draft identifies a precise canonicalizer in a published KC diagnostic
reader. It does not assume the actual producer uses that implementation or that
its stored-record representation is identical to the HTTP response. R1.2 work
is independent of R1.3's live authority dependency; neither can substitute for
the other.

### What the next work session needs

The offline [candidate projection checker](scripts/check_candidate_projection.py)
demonstrates byte/projection equivalence and disagreement on synthetic inputs.
The [20 candidate tests](tests/test_candidate_projection.py) now run with the
39 core-inspector tests: **59 component tests pass** in the recorded environment.
These are authored regression tests with shared-session peer review, not
independent owner acceptance. See the [2 December result](docs/progress/RESEARCH-2026-12-02.md).

The [native consumer harness](conformance/native_reader/README.md) runs a separate
component check against the actual upstream Rust library. Its corpus preserves
raw number tokens, duplicate members, positional arrays and Unicode. Keep its
native observations separate from the Python unit-test count and from an actual
producer/reader conformance result. R1.2 must explicitly decide the accepted
numeric domain and envelope shapes before claiming lossless interpretation.

For R1.2b, retain a publishable producer source/build declaration and authorized
producer-generated records together with independently supplied expected digests.
Confirm the protected policy derivation, full representation and projection
mapping with the owning components. A locally emitted synthetic fixture is not
evidence of live source eligibility. A private source review cannot be copied
into this public repository or substituted for owner compatibility acceptance.

For R1.3, identify the trusted task-run authority provider and the owning
component's authenticated integration path, including generation and revocation
evidence. Existing source pins show no working default provider. Recheck that
source before resuming; a newer implementation may change the dependency.

**Known dependency:** Agent System
`6df7a605e608c68e031e5d11323b29e70058c4bf` ships an unavailable contract-bound
task-run authority provider. Knowledge Contract
`54c0a2279304f9f388aab80b309ee5df1162b330` does not define a universal full-contract
wire format. See [the integration boundaries](docs/ARCANADA.md).

Matching a hash or providing a synthetic grant does not close R1.3. Repeating a
digest and a policy in a new manifest does not close R1.2 without an established
mapping to the verified content. Continue independent preparation while blocked.

## R2 — Recovery and revocation

- [x] R2.0: Specify [fault locations, positive controls and acceptance observations](docs/research/ROADMAP-CLOSURE.md#5-r2-recovery-and-revocation-recipes); design review only.
- [ ] R2.1: Restart and recover the same task and outstanding-operation identities.
- [ ] R2.2: Expire or revoke authority after planning; reject subsequent dispatch.
- [ ] R2.3: Detect changed requirements, contract content, target or approved arguments.
- [ ] R2.4: Cancel queued, running and paused work; reject late acceptance after cancellation.
- [ ] R2.5: Exhaust concurrent reservations without starting unreserved work.
- [ ] R2.6: In a separately scoped mutation pilot, reconcile a lost acknowledgement without duplicate effects.

Report the effect classes actually exercised. Read-only recovery does not certify
mutation recovery; the first scenario must not invent payments or deployment
effects merely to satisfy a checklist.

## R3 — Bounded parallel execution

- [x] R3.0: Specify [competing reservations, stale-writer/ABA and dependency controls](docs/research/ROADMAP-CLOSURE.md#6-r25-and-r3-concurrency-recipes); design review only.
- [ ] R3.1: Choose two separable subtasks and declare resources and dependencies.
- [ ] R3.2: Reject stale ownership at the actual write boundary through fencing or conditional writes.
- [ ] R3.3: Reserve and settle a shared allocation without spending the same capacity twice.
- [ ] R3.4: Preserve dependency failure, cancellation and late-result behavior.
- [ ] R3.5: Compare accepted quality, latency and total cost with the single-worker path.

A second worker is useful only if correctness survives and the measured benefit
justifies coordination.

## R4 — Selection, reuse and adaptive execution

The planned policy starts with **Scrutator retrieval of existing tools, methods
and approved reusable code**. Check task fit, input/output requirements, source
and dependency revisions, accepted evidence and permitted effects. Reuse one
uniquely eligible candidate without LLM generation of a replacement. Otherwise
record absence, ambiguity, incompatibility, staleness or missing evidence before
LLM selection, adaptation or generation. Retrieval failure is not a cache miss.

This policy needs implementation and measurement. It is not asserted as existing
integration or made a new prerequisite for the first R1 path. A cached candidate
does not supply authority. Generated code requires review before shared reuse.

- [x] R4.0: Specify [eligibility, scoped uniqueness, invalidation and fallback controls](docs/research/ROADMAP-CLOSURE.md#7-r4-reuse-and-fallback-decision-procedure); design review only.
- [ ] R4.1: Register candidate eligibility, reuse/fallback rules and a capable baseline.
- [ ] R4.2: Measure correct reuse, false eligibility, fallback causes, generation avoided and accepted-outcome quality/cost.
- [ ] R4.3: Evaluate Code Mode for useful compositions, including nested effects and limits.
- [ ] R4.4: Evaluate adaptive teams and handoff formats after the simpler strategies.
- [ ] R4.5: Adopt reviewed improvements within tested scope; retain regressions and rollback conditions.

Use [the evaluation design](docs/EVALUATION.md). The 900-trial sketch is not an
automatic spending commitment. Disputed external quantitative claims remain on HOLD.

## Continuing work

1. Read the tracker and evidence for the current step; recheck source heads and prerequisites.
2. Select the first READY substep or an independent part of an ACTIVE step.
3. Implement and verify a bounded result; record commands, source revisions and limitations.
4. Update only the status justified by that evidence, then publish against the expected branch head.
5. Name a blocking artifact or capability precisely and continue independent authorized work.

Do not manufacture a positive grant, deployed result or completed stage to move
the tracker. This document creates no background schedule; each work session
resumes from the recorded state and applicable authorization.
