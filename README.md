# Multi-Agent Architecture

**A reference architecture for work guided by knowledge, bounded by authority,
and completed with evidence.**

Revised **5 December 2026**, informed by the public Knowledge Contract and
Arcanada Agent System sources. This repository contains an architectural design,
an evaluation plan and bounded diagnostic tooling. It is not an orchestration
framework or a deployment claim.

## Active roadmap

Follow [ROADMAP.md](ROADMAP.md) for ordered work, evidence and the next executable
step. The reference design, contract diagnostics and R0–R4 research/acceptance
procedures are recorded. The current integrated stage is R1: actual
producer/reader agreement, current task-run authority and an accepted task remain
open. Completing a diagnostic or a test design does not close those gates.

The [roadmap counting rule](ROADMAP.md#counting-completed-and-remaining-work)
currently records **14 completed and 21 remaining work items**, with **one of
five stages accepted**. `python3 scripts/check_roadmap.py` derives these counts
from the declarations; an active component proposal leaves its integration gate
open.

Start with the [measured profile and committed canary result](docs/progress/CAPTURE-PROFILE-2026-12-04.md),
the [current verifier/source review](docs/integration/capture-profile-source-review.md),
the [dependency and admission result](docs/progress/CAPTURE-DEPENDENCY-2026-12-04.md),
the [earlier dependency/admission review](docs/integration/capture-dependency-source-review.md),
the [test and CI repair result](docs/progress/CAPTURE-CI-2026-12-04.md),
the [earlier test/CI source review](docs/integration/capture-ci-source-review.md),
the [explicit capture-v2 reader result](docs/progress/CAPTURE-V2-2026-12-04.md),
the [earlier terminal CI review](docs/integration/capture-v2-source-review.md),
the [capture-owned audit result](docs/progress/CAPTURE-AUDIT-2026-12-04.md),
the [audit and effective-policy review](docs/integration/capture-audit-plan.md),
the [retained-capture criteria result](docs/progress/CAPTURE-ACCEPTANCE-2026-12-04.md),
the [fresh source/admission review](docs/integration/capture-acceptance-source-review.md),
the [prompt/output implementation and native result](docs/progress/READ-ONLY-OUTPUT-2026-12-04.md),
the [prompt/output scope and proposal review](docs/integration/read-only-output-plan.md),
the [read-only acceptance and adoption follow-up](docs/progress/READ-ONLY-ACCEPTANCE-2026-12-03.md),
the [candidate and task-identity follow-up](docs/progress/CANDIDATE-AND-IDENTITY-2026-12-03.md),
the [native consumer baseline](docs/progress/NATIVE-READER-2026-12-03.md),
the [2 December research review](docs/progress/RESEARCH-2026-12-02.md),
[research decisions](docs/research/ROADMAP-CLOSURE.md) and
[runtime conformance review](docs/integration/runtime-conformance.md).
They identify concrete source-level gaps, required component changes and
observable acceptance cases. The earlier [R1.1](docs/progress/R1.1-2026-12-01.md)
and [R1.2b](docs/progress/R1.2b-2026-12-02.md) reports retain their dated scope.

## What changed

The April 2026 edition studied one agent runtime and proposed improvements to
its loops, tools, concurrency and memory. Those remain useful implementation
topics, but they do not answer the larger questions: which knowledge applies,
who may act, how work survives interruption, and what proves the result.

The current design starts with a work item and separates four responsibilities:

| Responsibility | Question |
| --- | --- |
| Knowledge | What knowledge, constraints, dependencies and evidence apply to this task? |
| Control | Who may decide and act, on which resources, within which limits? |
| Execution | How will the plan run, recover and account for external effects? |
| Assurance | Does the exact delivered result satisfy the accepted criteria? |

Durable state connects them. An agent transcript or compacted memory does not
replace that state. The April study is preserved through
[commit-pinned historical links](docs/archive/2026-04/README.md), and the
[review record](docs/REVIEW-2026-12-01.md) explains the corrections.

## Core decisions

- **Knowledge Contract is distinct from a prompt and an execution grant.**
  Applicability, profile compatibility, task readiness, authority and acceptance
  are separately checked.
- **A team is a strategy, not a prerequisite.** Choose a deterministic procedure,
  one agent, a fixed workflow or a changing team according to the task and evidence.
- **Agent identity, role, model and capability are different things.** Selecting
  a skill or discovering a tool does not authorize its use.
- **Autonomy means bounded decision rights.** Existing delegation allows work to
  continue without repeated confirmation; broader scope needs legitimate authority.
- **External effects need durable accounting.** Denied actions stay denied;
  unknown outcomes require reconciliation rather than blind retries.
- **Acceptance concerns the result.** Completion messages, passing schemas and
  a second model's agreement are insufficient on their own.
- **Optimization follows a measured baseline.** Code Mode, adaptive handoffs,
  model routing and more agents must justify their complete cost and failure modes.

## Read the design

| Document | Purpose |
| --- | --- |
| [ROADMAP.md](ROADMAP.md) | Current work, dependencies and completion evidence |
| [ARCHITECTURE.md](ARCHITECTURE.md) | Responsibilities, identities, dispatch boundary, recovery, resources and acceptance |
| [DIAGRAMS.md](DIAGRAMS.md) | Five focused diagrams of the current reference design |
| [Knowledge Contract](docs/KNOWLEDGE-CONTRACT.md) | Current Core, profiles, context assembly, compatibility and preserved historical constraints |
| [Arcanada integration](docs/ARCANADA.md) | Existing component responsibilities and source-verified implementation limits |
| [Contract binding inspection](docs/integration/contract-binding.md) | Executable byte-integrity inspection and its policy/projection limits |
| [Native consumer characterization](conformance/native_reader/README.md) | Actual pinned Rust reader, retained raw vectors and measured differences from the Python inspector |
| [Existing strict-reader candidate](docs/integration/pr273-review.md) | PR273's implementation, native checks, declared comparison differences and remaining owner gates |
| [Task identity conformance](conformance/task_identity/README.md) | Actual CLI observations for requested versus returned task identity, with a reviewable repair patch |
| [Read-only native characterization](conformance/read_only/README.md) | Actual runtime, scripted connector, mutation and incomplete-snapshot controls, existing allowlist enforcement |
| [Read-only result assessment](examples/read-only-acceptance/README.md) | Deterministic finite criteria over exact output, observed tools and protected-source evidence |
| [Read-only integration requirements](docs/integration/read-only-acceptance.md) | Prompt, effective capabilities, measurement scope and evidence-sink boundaries |
| [Prompt/output component scope](docs/integration/read-only-output-plan.md) | Fresh proposal overlap, exact per-capture retention, unchanged receipt schemas and remaining admission gates |
| [Native prompt/output proposal](conformance/read_only_output/README.md) | Published PR299, exact tested tree, 73 passing native tests, retained failures and open admission gates |
| [Capture-owned audit proposal](conformance/capture_audit/README.md) | Selected-run audit isolation, exact retained bytes, explicit local index v2 and native regression evidence |
| [Retained-capture criteria](examples/read-only-capture/README.md) | Direct assessment of the pinned v1 corpus against independent fixture criteria |
| [Capture-owned audit criteria](examples/capture-owned-audit/README.md) | Explicit v2 profile, fixed retained audit, per-invocation joins and separate v1 compatibility replay |
| [Earlier capture source and CI](docs/integration/capture-v2-source-review.md) | Exact retained v2 source and the terminal failures that motivated the next repair |
| [Capture test and CI repair](conformance/capture_ci/README.md) | Exact corrected tree, Rust 1.100.1 native controls, preserved gate failures and unchanged finite reader profiles |
| [Capture repair source and CI](docs/integration/capture-ci-source-review.md) | Published correction, actual Actions checkout identity and remaining component admission work |
| [Capture dependency correction](conformance/capture_ci/DEPENDENCY-2026-12-04.md) | Single-package Cargo resolution, exact new tree and 99 native test passes |
| [Actual change-admission diagnostic](conformance/capture_admission/README.md) | Source-bound draft receipts, preserved ancestry failure and measured missing verification obligations |
| [Current dependency/admission review](docs/integration/capture-dependency-source-review.md) | Primary replacement sources, hosted checks and supported receipt-record binding |
| [Measured verifier profile and canary](conformance/capture_profile/README.md) | Ten actual declared groups, committed audit canary, preserved profile refusals and exact reproduction |
| [Current profile/source review](docs/integration/capture-profile-source-review.md) | Source/checker and environment causes, remaining type/closure obligations and bounded owner handoff |
| [Capture source/admission refresh](docs/integration/capture-acceptance-source-review.md) | Unchanged runtime proposals, current admission gaps and the newer proposed Custodium research programme |
| [Producer/reader agreement draft](docs/integration/producer-reader-agreement.md) | Concrete R1.2 design, public evidence and remaining acceptance gates |
| [Runtime conformance](docs/integration/runtime-conformance.md) | Actual consumer, authority, read-only, receipt and effect-measurement gaps; owning-component work |
| [Research decisions](docs/research/ROADMAP-CLOSURE.md) | R0–R4 decisions, fault-injection recipes, reuse controls and remaining empirical questions |
| [Autonomy](docs/AUTONOMY.md) | Delegation, lifetime, revocation, recovery and the authored L5–L7 taxonomy |
| [Evaluation](docs/EVALUATION.md) | Comparators, acceptance, full-cost accounting, adverse cases and research holds |
| [EVOLUTION.md](EVOLUTION.md) | Retained decisions, necessary corrections and implementation gates |
| [EVOLUTION-DIAGRAM.md](EVOLUTION-DIAGRAM.md) | Adoption, reconciliation and learning diagrams |
| [Evidence register](docs/EVIDENCE.md) | Public source revisions, what each supports and what it does not establish |
| [Review record](docs/REVIEW-2026-12-01.md) | Repository audit, design decisions and unresolved evidence |

## What has actually been established

The following describes inspected public sources, not a production audit:

| Evidence | Established scope | Important limit |
| --- | --- | --- |
| Knowledge Contract Core, edition 1.1 | Nine logical groups, profile requirements, provenance and admission obligations | No universal full-contract wire format or deployed runtime is implied |
| Arcanada Agent System, inspected source revision | A fused capability boundary and explicit task-readiness/authority checks | The shipped contract-bound task-run authority provider is unavailable at this revision |
| Existing Agent System PR273 | A concrete strict-profile implementation with pinned native evidence | An unmerged candidate with unresolved source/policy acceptance and admission gates |
| Knowledge Contract research studies | Finite controls and recorded limitations, including adverse results | They do not establish general agent-performance or monetary gains |
| This repository | An updated reference design, a source-pinned inspector and component tests | No end-to-end ecosystem experiment or deployment was performed here |

Sources and exact revisions: [S02](docs/EVIDENCE.md#s02),
[S03](docs/EVIDENCE.md#s03), [S12](docs/EVIDENCE.md#s12). Component readiness should be updated only when new
evidence supports the specific path being claimed.

The historical seven-kind Variant A ontology is not silently replaced by the
Core's nine logical groups. They describe different dimensions, and a migration
requires its own source and compatibility record.

## How to use this repository

1. Read the architecture and decide which responsibilities your system already owns.
2. Identify actual knowledge profiles, authority providers, effect adapters and
   result checks. Mark missing pieces explicitly.
3. Implement a bounded path and exercise interruption, revocation, duplicate
   delivery, stale evidence and unknown external effects.
4. Compare more elaborate strategies against a simpler baseline on accepted
   outcomes, total cost and latency.

See the [evaluation plan](docs/EVALUATION.md). Numerical savings from outside
papers or vendor examples are not targets or achievements of this repository.

## Run the diagnostic

The read-only inspector shows which bytes the pinned Agent System core checks
and whether the model projection or tool policy is bound by that inspection:

```bash
python3 scripts/inspect_kc2_binding.py \
  --document examples/contract-inspection/original.json \
  --expected-digest sha256:0c7cc56f09ff4d676794ede59bd76829ad75bf394969deb4f2cbe5604a88192c
```

Exit 0 means the supplied expected digest matches the selected preimage. It does
not mean profile compatibility, task readiness or execution permission. The
[paired synthetic examples](examples/contract-inspection/README.md) demonstrate
why matching bytes alone do not establish projection or policy binding.

## Repository checks

Run with Python 3.10 or later, without third-party dependencies:

```bash
python3 scripts/check_docs.py
python3 scripts/check_roadmap.py
python3 -m unittest discover -s tests -v
git diff --check
```

The checker verifies local Markdown links and heading anchors, source-reference
links, balanced fences and basic Mermaid-block hygiene. It does not execute the
architecture, prove external source freshness or replace Mermaid rendering.
These unit tests exercise the local Python diagnostics, finite result assessor
and native-runner guard behavior. A separate
[native harness](conformance/native_reader/README.md) builds and executes the
pinned Rust core with its original lockfile, then compares retained synthetic
inputs with the inspector. The [candidate harness](conformance/pr273_candidate/README.md)
and [task-identity harness](conformance/task_identity/README.md) exercise separately
pinned component paths and retain their exact scope. The
[read-only native probe](conformance/read_only/README.md) uses the real runtime
with a scripted model connector, and the
[result assessor](examples/read-only-acceptance/README.md) evaluates its retained
evidence against separately declared finite criteria. The
[capture assessor](examples/read-only-capture/README.md) applies those criteria
to the published index-v1 corpus pinned to PR299 head
`ed52ef7b12c610007b3e7d55d4dabce15ebc154b` and its retained native observations.
It distinguishes captures sharing a task and trace ID, reconciles individual
audit invocations and keeps missing evidence unmeasured. The
[capture-owned audit extension](conformance/capture_audit/README.md) produces local
index v2. The [explicit v2 reader profile](examples/capture-owned-audit/README.md)
checks its five retained files under separate source pins and preserves the v1
default. The full Python suite has 137 passing tests; six retained-capture CLI
assessments preserve the expected positive and negative outcomes across both
profiles. These commands do not rerun Rust or accept a live Arcanada task.
Current upstream CI failures remain recorded separately. No CI runner or
production service is provisioned by these changes.

## Contributing and licensing

Read [AGENTS.md](AGENTS.md) before editing. Distinguish observations from proposed
requirements, cite public sources with revisions, preserve negative evidence and
avoid copying private operational material into this public repository.

This repository currently has no explicit redistribution license. The previous
educational-purpose paragraph was not a license grant. This revision does not
assign new licensing terms or inherit the licenses of cited projects.
