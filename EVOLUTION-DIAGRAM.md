# Evolution diagrams

**Review date: 1 December 2026. Status: proposed implementation and evaluation paths.**

These diagrams summarize the gates in [EVOLUTION.md](EVOLUTION.md). They show
required evidence and decision points; they do not claim that the depicted
runtime integration exists. Historical diagrams remain available in the
[April source index](docs/archive/2026-04/README.md).

## 1. Dependencies between implementation gates

Durable task identity, current authority, and acceptance evidence must be
established before optimizing coordination. Recovery and concurrency checks
address different failure modes; both feed the evaluation baseline.

```mermaid
flowchart TD
    BASE["Documented baseline"] --> TASK["One authorized task"]
    TASK --> RECOVERY["Recovery and revocation"]
    TASK --> ACCEPT["Independent acceptance"]
    RECOVERY --> PARALLEL["Bounded parallel work"]
    ACCEPT --> PARALLEL
    PARALLEL --> EVAL{"Measured benefit?"}
    EVAL -->|"Supported"| ADOPT["Adopt within tested scope"]
    EVAL -->|"Unresolved"| KEEP["Retain simple baseline"]
    ADOPT --> MONITOR["Monitor accepted outcomes"]
    KEEP --> MONITOR
    MONITOR -->|"Regression or scope change"| TASK
```

Adoption is conditional on preserved authority and quality constraints. A
faster or cheaper candidate with unacceptable results does not pass the gate.
See [evaluation](docs/EVALUATION.md).

## 2. Failure handling depends on the known effect

Failure classification must include what the target system may already have
done. A new worker inherits the unresolved effect and the current authority
boundary.

```mermaid
flowchart TD
    FAILURE["Action interrupted"] --> EFFECT{"Effect known?"}
    EFFECT -->|"Confirmed applied"| RECEIPT["Record receipt"]
    EFFECT -->|"Confirmed absent"| AUTH{"Authority valid?"}
    EFFECT -->|"Unknown"| RECONCILE["Reconcile with permitted reads"]
    RECONCILE -->|"Resolved"| EFFECT
    RECONCILE -->|"Unresolved"| HOLD["Hold affected action"]
    AUTH -->|"No or unavailable"| BLOCK["Record authorization block"]
    AUTH -->|"Yes"| RETRY{"Retry conditions met?"}
    RETRY -->|"Yes"| ATTEMPT["Retry same intent"]
    RETRY -->|"No"| HOLD
    RECEIPT --> CONTINUE["Continue from actual state"]
    BLOCK --> INDEPENDENT["Continue independent authorized work"]
    HOLD --> INDEPENDENT
```

Retry conditions include idempotency semantics, resource revision, remaining
time, valid authority, and reserved capacity. Cancellation also requires
reconciling any effect already in flight. See
[correctness conditions](EVOLUTION.md#3-correctness-conditions).

## 3. Execution completion and knowledge promotion

A producer creates a candidate result. Acceptance evaluates the result against
the original task criteria. Reusable knowledge follows a further review path
with its own applicability and version requirements.

```mermaid
flowchart TD
    RUN["Execution completes"] --> RESULT["Candidate and evidence"]
    RESULT --> CHECK{"Criteria satisfied?"}
    CHECK -->|"Yes"| ACCEPTED["Accept exact result"]
    CHECK -->|"No"| REWORK["Bounded authorized rework"]
    CHECK -->|"Evidence missing"| UNRESOLVED["Record unresolved outcome"]
    REWORK --> RESULT
    REWORK -->|"Limit reached"| UNRESOLVED
    ACCEPTED --> OBS["Record observation"]
    UNRESOLVED --> OBS
    OBS --> CANDIDATE["Knowledge candidate"]
    CANDIDATE --> REVIEW{"Applicability and evaluation pass?"}
    REVIEW -->|"Yes"| PROMOTE["Promote reviewed version"]
    REVIEW -->|"No"| RETAIN["Retain as observation"]
```

The acceptance procedure can use an objective checker, a separate reviewer, or
the responsible owner according to the task. Promotion cannot silently add
permissions, certify a deployment, or modify the upstream Knowledge Contract
model. See [Knowledge Contract](docs/KNOWLEDGE-CONTRACT.md).

## 4. What each gate establishes

| Gate | Establishes | Evidence still required beyond it |
|---|---|---|
| Documentation baseline | Clear boundaries, sources, and decisions | Runtime implementation and deployed behavior |
| Complete task | One scoped path from request to accepted result | Failure handling and other task classes |
| Recovery and revocation | Defined failure cases handled correctly | Concurrent ownership and coordination |
| Bounded parallel work | Shared ownership and budgets remain valid | Measured advantage over simpler execution |
| Evaluation | A strategy's benefit within the tested scope | Continued monitoring and validation after material changes |
| Knowledge promotion | A reviewed reusable knowledge version | Authority for each future execution |

Current source and research limitations are recorded in
[EVIDENCE.md](docs/EVIDENCE.md). The authoritative prose for these proposed
gates is [EVOLUTION.md](EVOLUTION.md).
