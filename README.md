# Multi-Agent Architecture

**A reference architecture for work guided by knowledge, bounded by authority,
and completed with evidence.**

Revised **1 December 2026**, informed by the public Knowledge Contract and
Arcanada Agent System sources. This repository contains an architectural design
and evaluation plan. It is not an orchestration framework or a deployment claim.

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
| [ARCHITECTURE.md](ARCHITECTURE.md) | Responsibilities, identities, dispatch boundary, recovery, resources and acceptance |
| [DIAGRAMS.md](DIAGRAMS.md) | Five focused diagrams of the current reference design |
| [Knowledge Contract](docs/KNOWLEDGE-CONTRACT.md) | Current Core, profiles, context assembly, compatibility and preserved historical constraints |
| [Arcanada integration](docs/ARCANADA.md) | Existing component responsibilities and source-verified implementation limits |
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
| Knowledge Contract research studies | Finite controls and recorded limitations, including adverse results | They do not establish general agent-performance or monetary gains |
| This repository | An updated reference design and documented verification procedure | No end-to-end ecosystem experiment or deployment was performed here |

Sources and exact revisions: [S02](docs/EVIDENCE.md#s02),
[S03](docs/EVIDENCE.md#s03). Component readiness should be updated only when new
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

## Documentation checks

Run with Python 3.10 or later, without third-party dependencies:

```bash
python3 scripts/check_docs.py
git diff --check
```

The checker verifies local Markdown links and heading anchors, source-reference
links, balanced fences and basic Mermaid-block hygiene. It does not execute the
architecture, prove external source freshness or replace Mermaid rendering.
No CI runner or production service is provisioned by this documentation update.

## Contributing and licensing

Read [AGENTS.md](AGENTS.md) before editing. Distinguish observations from proposed
requirements, cite public sources with revisions, preserve negative evidence and
avoid copying private operational material into this public repository.

This repository currently has no explicit redistribution license. The previous
educational-purpose paragraph was not a license grant. This revision does not
assign new licensing terms or inherit the licenses of cited projects.
