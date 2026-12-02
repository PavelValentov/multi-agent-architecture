# Knowledge Contract in the reference architecture

**Reviewed:** 1 December 2026. **Status:** reference design informed by pinned public sources; no new Knowledge Contract protocol or runtime release is declared here. Source inventory: [S02](EVIDENCE.md#s02).

Knowledge Contract connects the knowledge offered to an agent with a particular use, its conditions, sources, dependencies and assessment. It makes those obligations inspectable across planning, execution and review. Its content does not itself grant authority to act. The current upstream [Contract Core](https://github.com/Arcanada-one/knowledge-contract/blob/54c0a2279304f9f388aab80b309ee5df1162b330/engineering/specifications/knowledge-contract-core/SPECIFICATION.md) states these boundaries explicitly.

The [2 December research decisions](research/ROADMAP-CLOSURE.md#2-keep-knowledge-issuance-and-current-decisions-distinct)
clarify creation/issuance evidence, current admission, gaps, quarantine and
governed evolution using the same public source pin. The
[representation agreement](integration/producer-reader-agreement.md) keeps full
object validation, digest preimage, projection and effective policy separate.

## 1. Keep the design layers distinct

An artifact taxonomy, a contract's logical structure and a runtime representation answer different questions. Counting their elements does not establish compatibility.

| Layer | What it identifies | Treatment in this repository |
| --- | --- | --- |
| Historical seven-kind Variant A | A frozen artifact taxonomy retained in prior operator discussions | Preserve the historical design constraint; do not add or redefine primitives through this rewrite |
| Current Contract Core | Nine logical groups of obligations for a particular use | Use the upstream edition 1.1 requirements as the conceptual reference |
| Professional artifacts | Roles, reusable methods, assessed abilities, blueprints, constraints and work | Keep their different meanings and explicit relationships |
| Representation profile | A named serialization, required extensions, reader and version | Require an explicit compatibility decision; never infer it from a document title |
| Runtime control records | Current decisions, attempts, effects and acceptance evidence | Bind them to the contract and task revisions without making them new knowledge primitives |

**Historical provenance limit.** The seven-kind Variant A constraint comes from retained project discussion. The exact public schema and immutable source that originally froze it were not recovered in this audit. This document therefore does not reconstruct a normative enumeration or claim that it is the current upstream ontology. A future mapping needs that original revision, explicit field meanings and loss reporting. The current upstream [compatibility record](https://github.com/Arcanada-one/knowledge-contract/blob/54c0a2279304f9f388aab80b309ee5df1162b330/appendices/source-map/APPENDIX.md#4-protocol-compatibility) separately preserves bounded historical profiles; it does not establish this missing mapping.

### The nine current core groups

The following is a paraphrased architectural crosswalk to [Contract Core §2](https://github.com/Arcanada-one/knowledge-contract/blob/54c0a2279304f9f388aab80b309ee5df1162b330/engineering/specifications/knowledge-contract-core/SPECIFICATION.md#2-core-model). These groups organize obligations; they do not replace an artifact taxonomy.

| Group | Information that must survive a handoff |
| --- | --- |
| Identity | The object, its immutable revision, definition version and representation profile |
| Purpose | The intended use, task and requirements revision, recipient and required profiles |
| Content | Addressable knowledge units, their meaning, sources and protected conditions |
| Scope | Where and when the knowledge applies, including unknown or withheld values |
| Grounds | The source revisions, locators, derivations and evidence behind relevant claims |
| Dependencies | Required relationships distinguished from optional reading links |
| Obligations | Preconditions, invariants, preservation duties, coverage and acceptance obligations |
| Projection | The delivered representation, included material, omissions and declared losses |
| Observations | What was assessed, on which revision, by whom, when, how and with what limits |

Upstream publication edition **1.1** is a document edition. It is not a stable universal wire format, an automatic migration from an earlier contract, or evidence of a deployed admission runtime. Upstream requires conformance claims to name the actual profile, version, reader and assessed scope. Its [schema inventory](https://github.com/Arcanada-one/knowledge-contract/blob/54c0a2279304f9f388aab80b309ee5df1162b330/schemas/README.md) and [source history](https://github.com/Arcanada-one/knowledge-contract/blob/54c0a2279304f9f388aab80b309ee5df1162b330/appendices/source-map/APPENDIX.md#4-protocol-compatibility) describe bounded profiles separately.

## 2. Roles, skills, competencies and executors

The reference design uses the following distinctions, consistent with the public [Artifact Registry](https://github.com/Arcanada-one/knowledge-contract/blob/54c0a2279304f9f388aab80b309ee5df1162b330/engineering/specifications/artifact-registry/SPECIFICATION.md#4-constraints-and-professional-artifacts):

- A **role** assigns responsibility and interfaces.
- A **skill** describes a reusable method, its inputs, steps, constraints and checks.
- A **competency definition** specifies what ability would count under stated conditions. A competency assessment binds evidence to an executor and those conditions.
- A **blueprint** describes a solution structure, dependencies and choices.
- A **constraint** bounds a permissible interpretation or action.
- A **Work Item** identifies the goal, requirements, assignments, attempts and acceptance criteria.
- An **agent or worker** is an execution principal. Its identity and actual environment must be bound to the attempt.

Profession and competency profiles remain higher-order descriptions that can combine several roles, skills and blueprints. This is a composition layer in this reference design, not a proposal to extend the frozen historical primitive set. The relationships can be many-to-many: one worker may satisfy several roles, and several workers may supply evidence for the same competency requirement. A task-specific contract selects what that particular use requires.

A file describing a method proves neither the worker's competence nor its permission. Provider-specific executable agent configuration also remains separate from a readable role definition; upstream explicitly requires an adapter between them. [Artifact Registry §§4–6](https://github.com/Arcanada-one/knowledge-contract/blob/54c0a2279304f9f388aab80b309ee5df1162b330/engineering/specifications/artifact-registry/SPECIFICATION.md).

## 3. Resolve knowledge before compiling a model context

The following sequence is **our proposed composition** of the upstream obligations. It is not a claim that one deployed resolver currently implements every step.

1. **Bind the request.** Identify the task and requirements revision, intended use, recipient, constraints, temporal scope, supported profiles and resource allowance.
2. **Retrieve candidates.** Record the source and index snapshots, selection method and search scope. Ranking supplies candidates; it does not establish truth, applicability or completeness.
3. **Assess applicability.** Preserve conditions, exceptions, conflicts and unknowns. A source's instruction remains attributed source content until an authorized adoption decision makes it applicable policy.
4. **Resolve required dependencies.** Compute the mandatory closure for this use. Distinguish a dependency from an optional navigation link, and report missing or inaccessible required material.
5. **Check profile compatibility.** Establish that the recipient can interpret all mandatory semantics. Unknown constraint-bearing extensions block the affected use; preserving their bytes is insufficient.
6. **Compile the projection.** Select a model-facing representation within the actual context budget. Preserve protected conditions, identities, uncertainty and required relationships; record omissions and transformations.
7. **Record the decision and delivery.** Bind the result to the exact revisions, recipient, checks and trust boundary. A manifest describing intended delivery is separate from observed delivery.
8. **Bind and assess execution separately.** Before effects, establish current authority and capability for the concrete actor and environment. After execution, bind outputs, effects and criterion-specific evidence to the actual attempt.

These stages follow the responsibilities in [Contract Core](https://github.com/Arcanada-one/knowledge-contract/blob/54c0a2279304f9f388aab80b309ee5df1162b330/engineering/specifications/knowledge-contract-core/SPECIFICATION.md), [Context Package](https://github.com/Arcanada-one/knowledge-contract/blob/54c0a2279304f9f388aab80b309ee5df1162b330/engineering/specifications/context-package/SPECIFICATION.md) and [Publication Interfaces](https://github.com/Arcanada-one/knowledge-contract/blob/54c0a2279304f9f388aab80b309ee5df1162b330/appendices/api-integration/APPENDIX.md). This repository adds no endpoint, wire schema or global registry for them.

### Invariants across adapters

| Invariant | Consequence for an implementation |
| --- | --- |
| Unknown is distinct from known empty | Missing dependencies, authority or source observations cannot become an empty successful result |
| Required semantics survive projection | A shorter prompt cannot discard a condition needed to justify the action or conclusion |
| Constraints compose explicitly | Load order or a later prompt cannot silently override an applicable restriction |
| Revisions identify the same subject | Evidence for another task, output, executor or requirements revision cannot satisfy this attempt |
| Policy and projection match verified content | The model-facing knowledge and enforcement policy must be bound to the admitted revision under the declared profile |
| Resource limits cover the whole invocation | Count instructions, relevant history, knowledge, tool descriptions/results, output allowance and margin |
| Uncertain effects remain unresolved | Reconcile a timeout after dispatch before repeating an operation whose effect may already have occurred |
| Compatibility has direction and scope | A newer reader accepting an older record does not prove that the older reader can safely rewrite the newer one |

The policy/projection binding is an integration obligation of this reference design. The other distinctions are explicit in [Contract Core §§3–7](https://github.com/Arcanada-one/knowledge-contract/blob/54c0a2279304f9f388aab80b309ee5df1162b330/engineering/specifications/knowledge-contract-core/SPECIFICATION.md), [Context Package §§3–7](https://github.com/Arcanada-one/knowledge-contract/blob/54c0a2279304f9f388aab80b309ee5df1162b330/engineering/specifications/context-package/SPECIFICATION.md) and [Knowledge Operations §§4–6](https://github.com/Arcanada-one/knowledge-contract/blob/54c0a2279304f9f388aab80b309ee5df1162b330/engineering/specifications/contract-family/SPECIFICATION.md).

## 4. Separate the decisions

| Decision | Question answered | What it does not establish |
| --- | --- | --- |
| Retrieval | Which candidates were found in the declared search scope? | Factual truth, complete coverage or permission |
| Applicability | Do the knowledge and conditions fit this use? | An executor's competence or current grant |
| Knowledge admission | Are mandatory obligations satisfied for this recipient and use? | Every later action remains authorized |
| Work readiness | Are this task's dependencies satisfied? | Authority to execute the task |
| Runtime permission | May this actor perform this effect now in this environment? | That the effect will succeed or its output will be accepted |
| Acceptance | Do observed outputs and effects satisfy the pinned criteria? | A retroactive excuse for prohibited actions |

The current public runtime demonstrates why these boundaries matter: contract integrity and task readiness are checked separately from task-run authority. The shipped authority provider remains unavailable at the inspected revision. [Arcanada mapping and implementation limits](ARCANADA.md#3-observed-runtime-boundaries) gives the precise source scope.

## 5. Immutable content and changing decisions

A contract revision records what the knowledge package said. Its current admissibility can change when a source is superseded, a dependency expires, the task changes, a capability assessment becomes inapplicable or a grant is revoked. Those changes require new observations and decisions; they do not rewrite the original contract or its historical evidence. [Contract Core §§2 and 5–6](https://github.com/Arcanada-one/knowledge-contract/blob/54c0a2279304f9f388aab80b309ee5df1162b330/engineering/specifications/knowledge-contract-core/SPECIFICATION.md).

For a long-running or resumed agent, this reference design therefore keeps persistent situation state outside the current prompt. Observations retain their source, revision, observation time and relevant dependencies. A changed premise invalidates dependent interpretations and triggers only the needed refresh. The next model context is a bounded projection of that state. Authorization remains a separate current input. The upstream [Agent Situation](https://github.com/Arcanada-one/knowledge-contract/blob/54c0a2279304f9f388aab80b309ee5df1162b330/papers/agent-situation/PAPER.md) proposes this lifecycle as a research draft; it is not evidence that every agent already maintains it correctly.

Changes learned from execution become proposals with provenance and assessed scope. They are not automatically promoted into universally applicable rules. Reuse must retain the original evidence's conditions and recheck the dependencies and current authority relevant to the new use.

## 6. What the research establishes

The public [Contract Checks study](https://github.com/Arcanada-one/knowledge-contract/blob/54c0a2279304f9f388aab80b309ee5df1162b330/engineering/studies/contract-profile-conformance/STUDY.md) reports matched outcomes on 35 author and 26 separate-control cases. It also discloses accepted false trusted inputs and a **9/9 versus 9/9 tie** with a strong direct checker. The comparator knew the cases, and the complete historical implementation and runners are not recovered. These results support bounded structural and relational checks; they do not establish general task superiority, authenticated authority or a complete historical rerun.

The [Context Controls study](https://github.com/Arcanada-one/knowledge-contract/blob/54c0a2279304f9f388aab80b309ee5df1162b330/engineering/studies/agent-situation-controls/STUDY.md) reports 21/21 authored control outcomes and detection of three deliberately disabled guards after correction. It preserves a delayed-derivation defect missed by an earlier passing suite and a separate harness inventory defect. The model made zero LLM, network or external-effect calls. Improved agent success, lower token cost and production utility remain unmeasured there.

The resulting engineering direction is to preserve these distinctions in a small, testable integration and compare it with a strong direct implementation. Adding contract structure is justified by inspectable obligations and interoperability needs; its practical benefit still needs a measured task-level evaluation.
