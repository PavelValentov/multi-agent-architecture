# Reference architecture diagrams

**1 December 2026 · proposed composition.** The diagrams show responsibilities
and boundaries, not a deployment inventory. See [ARCHITECTURE.md](ARCHITECTURE.md)
for semantics and [implementation evidence](docs/ARCANADA.md) for current limits.
The [April diagrams](docs/archive/2026-04/README.md) remain historical.

## 1. Knowledge, control, execution and assurance

```mermaid
flowchart TD
    Task["Work item and criteria"] --> Knowledge["Knowledge and context"]
    Task --> Control["Plan and current authority"]
    Knowledge --> Control
    Control --> Execution["Enforced execution"]
    Execution --> Assurance["Evidence and acceptance"]
    Assurance --> Result["Accepted result"]
    Assurance -->|"Candidate revision"| Knowledge
    Control <--> State["Durable state"]
    Execution <--> State
    Assurance <--> State
```

The knowledge path determines applicable meaning. The control path determines
what may be done. Acceptance concerns the delivered artifact and observed effect.
State persists across model changes, agent replacement and context compaction.

## 2. Knowledge selection and admission

```mermaid
flowchart TD
    Sources["Sources and requirements"] --> Resolve["Resolve applicability and dependencies"]
    Resolve --> Supported{"Required semantics supported?"}
    Supported -->|"No or unknown"| Unresolved["Report unresolved obligation"]
    Supported -->|"Yes"| Package["Versioned context projection"]
    Package --> Admission{"Current attempt admissible?"}
    Authority["Authenticated scope and limits"] --> Admission
    Admission -->|"Yes"| Plan["Admitted execution plan"]
    Admission -->|"No or unknown"| Blocked["Block affected action"]
```

Retrieval, applicability, dependency readiness, compatible representation and
current authority are separate checks. A narrower authorized action may have its
own admission decision. No arrow from a source document grants authority.
[S02](docs/EVIDENCE.md#s02)

## 3. One boundary for the actual effect

```mermaid
flowchart TD
    Proposal["Proposed operation"] --> Canonical["Final arguments and resource"]
    Canonical --> Gate{"Authority, ownership and limits valid?"}
    Gate -->|"No or unknown"| Refusal["Record refusal"]
    Gate -->|"Yes"| Intent["Reserve and persist intent"]
    Intent --> Dispatch["Dispatch authorized payload"]
    Dispatch --> Outcome{"Outcome known?"}
    Outcome -->|"Yes"| Receipt["Record result and settle"]
    Outcome -->|"No"| Reconcile["Retain exposure and reconcile"]
```

There is no post-authorization argument rewrite. Persisting intent does not make
the remote effect and local receipt atomic. A failure before dispatch differs
from a missing acknowledgement after dispatch. [S03](docs/EVIDENCE.md#s03)
[S06](docs/EVIDENCE.md#s06)

## 4. Execution and acceptance have different states

```mermaid
stateDiagram-v2
    [*] --> Active
    state "Active work" as Active {
        [*] --> Planned
        Planned --> Ready: prerequisites established
        Ready --> Running: attempt admitted
        Running --> Blocked: current obligation unresolved
        Blocked --> Ready: obligation rechecked
        Running --> Verifying: output and evidence delivered
        Verifying --> Planned: bounded rework
    }
    Verifying --> Accepted: criteria satisfied
    Running --> Failed: confirmed unrecoverable failure
    Active --> Cancelled: stop requested in any active state
    Accepted --> [*]
    Failed --> [*]
    Cancelled --> [*]
```

These are conceptual task states, not a replacement for an existing task API.
Cancellation applies to every state inside Active work, including queued,
blocked and verifying work. A late result does not resurrect a cancelled task.
Unknown external operations remain separately tracked even when a task is
cancelled or failed. A new requirements or artifact revision needs a new
assessment; a prior acceptance does not cover changed content.

## 5. Direct tools and Code Mode share enforcement

```mermaid
flowchart TD
    Strategy{"Execution strategy"} --> Direct["Direct tool call"]
    Strategy --> Code["Code composition sandbox"]
    Code --> Capabilities["Scoped capability adapters"]
    Direct --> Boundary["Authorization and effect boundary"]
    Capabilities --> Boundary
    Boundary --> Services["External resources"]
    Boundary --> Ledger["Durable decisions and outcomes"]
    Services --> Ledger
```

The sandbox may compose and filter work; it does not gain ambient credentials or
ownership of durable workflow state. Each effect still crosses the boundary.
Code Mode can reduce context overhead in suitable workloads, but this diagram
asserts no measured savings. [S04](docs/EVIDENCE.md#s04)
[S05](docs/EVIDENCE.md#s05)

For implementation order and recovery branches, see
[EVOLUTION-DIAGRAM.md](EVOLUTION-DIAGRAM.md).
