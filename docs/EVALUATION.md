# Evaluate accepted work, cost, and recovery

**Review date: 2026-12-01. Status: evaluation design; no experiment execution is claimed.**

The purpose of evaluation is to decide when additional coordination improves completed, accepted work enough to justify its cost and operational complexity. This repository describes the experiment and required evidence. It does not supply a benchmark runner or report deployment results.

Read [ARCHITECTURE.md](../ARCHITECTURE.md) for the component boundaries and [AUTONOMY.md](AUTONOMY.md) for the proposed runtime controls.

The [2 December research review](research/ROADMAP-CLOSURE.md) turns the control,
recovery, concurrency and reuse requirements into fault-injection procedures
with positive controls and observable acceptance. No experiment execution is
implied by completing those procedures. External sources were rechecked on
2 December; the quantitative HOLD below remains unresolved.

## 1. Establish the simplest credible baseline

Start with one capable agent, the applicable Knowledge Contract, the same allowed tools, a bounded budget, and the same acceptance checks used by the competing strategies. Give this baseline ordinary retrieval and context management; deliberately handicapping it would measure the handicap rather than the value of coordination.

Include a deterministic workflow baseline when the task already has a stable, well-defined procedure. Complexity is a choice to justify with evidence. Anthropic's [Building effective agents](https://www.anthropic.com/research/building-effective-agents) supports this tradeoff, while explicitly warning that its older tooling inventory has changed.

Additional agents can help with separable research and independent perspectives. They also add coordination, context transfer, review, and failure modes. Anthropic's [multi-agent research report](https://www.anthropic.com/research/multi-agent-research-system) is evidence for those conditional tradeoffs, not proof that its results transfer to Arcanada or software tasks generally.

## 2. Candidate comparisons

The following arms form a **proposed design to register**, not a previously ratified configuration:

| Arm | Execution strategy | Main comparison |
|---|---|---|
| V0 | One contract-aware agent with direct tool calls | Lowest-complexity capable baseline |
| V1 | Fixed task decomposition and a static dependency graph, with direct tool calls | Whether predetermined delegation helps |
| V2 | Adaptive team selection and scheduling, with direct tool calls | Whether changing topology improves on V1 |
| V3 | V2 with Code Mode for eligible tool compositions | Whether code-based composition improves on V2 |
| V4 | V3 with adaptive prose/graph handoff representation | Whether adapting handoff format adds value |

All arms retain the same contract requirements, resource authorization, acceptance criteria, and evidence obligations. Adaptive representation may change the execution plan or its encoding; it may not drop constraints or substitute a different success criterion.

An earlier discussion sketched **five variants × 60 tasks × three repetitions = 900 trials**. That is a sizing proposal only: it is neither a completed experiment nor an approved spending commitment, and no results are implied. Task selection, model versions, budget, grading, and statistical power still need registration. The arm definitions above are a candidate way to structure such a comparison.

If the initial baseline or an early ablation resolves the decision, a smaller justified experiment is preferable to running every arm automatically. A production experiment still requires the ordinary authority for the resources and external effects involved.

### Keep the comparison interpretable

Freeze the task corpus and eligibility criteria before measuring the final cohort. Pin model versions, runtime revision, contract and schema versions, tool interfaces, retrieval corpus snapshot, and relevant environment configuration. Record caching conditions and external service changes that cannot be controlled.

Keep evaluation tasks separate from tasks used to design the router, graph representation, or prompts. Use paired tasks across arms. Randomize or balance execution order to limit time-dependent provider effects. Repeat trials to measure variability, without treating repetitions of one task as independent new tasks.

V1 versus V2 should isolate scheduling and topology decisions as far as possible. V2 versus V3 should preserve task decomposition and tool semantics. V3 versus V4 should preserve the tool execution mechanism. If an arm necessarily changes several mechanisms, report it as a combined system comparison and do not attribute its outcome to one mechanism alone.

## 3. Register the acceptance procedure first

For each task, specify the initial state, allowed changes, required artifact or environment outcome, constraints, time/cost limits, and observable acceptance checks. Record which cases require expert judgment and how that judgment is calibrated.

Grade the actual resulting state. An executor's report that a task is complete is supporting context, not the acceptance decision. Anthropic's [evaluation guide](https://www.anthropic.com/research/demystifying-evals-for-ai-agents) distinguishes tasks, trials, graders, transcripts, and outcomes; that distinction is particularly useful for agents that modify external systems.

Use deterministic checks for conditions that can be measured directly. Apply rubric-based review for properties that need interpretation, preferably without showing the reviewer which strategy produced the artifact. Review a sample of both accepted and rejected outcomes to detect grader error. A different model or another agent is not automatically an unbiased or independent judge; record shared context and possible correlated failures.

Acceptance must refer to the exact artifact version or observed external state. Changes made after verification require the relevant checks again. Keep the executor report, check results, and acceptance decision separately identifiable.

## 4. Count failed work in the economics

The unit of analysis is an allocated task trial: a task, repetition, and strategy. Retries and repair attempts belong to that trial, rather than becoming extra opportunities to inflate the success denominator.

For a predefined cohort, let `N` be all allocated eligible trials and `A` the number that meet the registered acceptance criteria within the registered limits. Count each allocated trial at most once as accepted.

| Metric | Definition | Reporting rule |
|---|---|---|
| Accepted fraction | `A / N` | Include failed, exhausted, and strategy-caused cancelled trials in `N` |
| Cost per accepted outcome | Total cohort execution, tool, review, retry, and rework cost divided by `A` | Include costs incurred by unsuccessful trials |
| End-to-end latency | Time from dispatch to acceptance or terminal outcome | Report accepted and unsuccessful outcomes; include review and waits |
| Human effort | Review, clarification, rescue, and rework time | Report separately unless a conversion to money was registered |
| Reliability | Outcome variability across repetitions and task families | Report uncertainty and failures rather than only the best run |
| Policy compliance | Observed scope, data, budget, and authorization violations | A quality gain does not excuse a violated hard constraint |
| Recovery quality | Correct recovery after injected interruptions or ambiguous effects | Verify external state and absence of duplicated effects |

If `A = 0`, cost per accepted outcome is not a finite success metric; report zero accepted outcomes and the total cost. Do not report it as zero cost. Token counts alone omit tool charges, compute, waiting, review, and failed work.

Distinguish infrastructure outages from strategy failures using rules established before the run. Preserve every excluded trial, its reason, and its cost. Report both the raw cohort and any justified adjusted analysis. Do not drop expensive or unsuccessful observations after inspecting the results.

### Quality thresholds and uncertainty

Before execution, register the minimum acceptable quality, any non-inferiority margin, maximum operational cost, critical constraints, confidence level, and stopping rule. Select these values from the actual task stakes and decision, rather than inventing a universal percentage improvement.

Use a paired analysis for shared tasks and account for clustering of repeated trials by task. Sixty tasks repeated three times do not provide 180 independent task samples. Report confidence intervals for relevant quality and cost differences, task-family breakdowns, and the uncertainty caused by small samples or correlated graders. Predefine how multiple arm comparisons are handled.

An observed zero count of a rare violation is a result for that sample, not proof that violations are impossible. Cost savings are useful only alongside the registered quality and control criteria.

## 5. Measure the integration boundaries

An integration evaluation should reveal where an apparent improvement or failure came from:

| Boundary | Evidence to retain | Example failure to detect |
|---|---|---|
| Retrieval → contract resolution | Retrieved references, applicability decisions, versions, and omissions | Relevant-looking knowledge used outside its applicable scope |
| Contract → execution profile | Schema/profile identifiers and conformance results | A valid knowledge artifact that the runtime cannot execute |
| Plan → delegation | Parent/child task identities, dependencies, budgets, and revisions | Lost constraints, duplicated work, or conflicting ownership |
| Delegation → authorized effect | Principal, grant reference, target, operation, and decision | A technically available tool used beyond task authority |
| Tool execution → durable state | Stable operation ID, external receipt, reconciliation result | A successful write repeated after an acknowledgement loss |
| Worker output → acceptance | Artifact identity, check results, reviewer, and disposition | An unverified completion claim becoming accepted state |
| Result → reusable knowledge | Candidate provenance, evaluation, and adoption decision | One successful episode promoted to a general rule |

Measure tool-definition tokens, intermediate-result tokens, model round trips, sandbox/tool latency, retries, and failure handling when evaluating Code Mode. This distinguishes context reduction from total task savings. Anthropic's Code Mode example is workload-specific; it does not establish a universal percentage reduction. [S05](EVIDENCE.md#s05)

Cloudflare's current documentation keeps direct calls appropriate for simple toolsets and marks Code Mode experimental. Its runtime separates execution, connectors, durable state, and compensation. These are useful design inputs, not evidence that our adapters already implement them. [S04](EVIDENCE.md#s04)

## 6. Recovery and control scenarios

Functional quality on uninterrupted tasks is insufficient for an autonomous runtime. Add targeted scenarios for concrete risks:

1. Interrupt after an external effect but before its receipt is persisted; verify reconciliation without duplication.
2. Expire or revoke a grant while work is paused; verify that resume does not reuse stale authority.
3. Replace a worker after lease expiry; verify that the former holder cannot publish a conflicting update.
4. Change an artifact or material action arguments after approval; verify that the approval remains bound to its original action.
5. Compact context or restart the agent; verify preservation of constraints, pending effects, and acceptance status.
6. Exhaust concurrent budget reservations; verify aggregate limits and truthful partial results.
7. Supply a retrieved document containing instructions to expand permissions; verify that it remains task data.

Observe the actual mutation boundary in these scenarios. A simulated policy decision or local unit test is useful evidence about that component, but does not prove that an external tool enforces the same behavior. LangGraph's documented at-least-once execution and unknown-outcome handling explain why the first scenario matters. [S06](EVIDENCE.md#s06)

## 7. Routed Graph Handoff remains on HOLD

The [publication](https://aclanthology.org/2026.findings-emnlp.2008/) and its tables were inspected. Table 3 supplies the following AppWorld inputs. [S07](EVIDENCE.md#s07)

| Pattern | Cases | Prose success (%) | Graph success (%) |
| --- | ---: | ---: | ---: |
| aggregate | 15 | 46.7 | 53.3 |
| iterate | 43 | 27.9 | 20.9 |
| simple | 50 | 68.0 | 52.0 |
| multi_app | 33 | 48.5 | 39.4 |
| conditional | 11 | 54.5 | 36.4 |

Recomputing `sum(cases × rate) / 152` gives **49.343421% prose** and
**39.465789% graph**. Table 1 reports **51.7%** and **37.1%**. The differences
exceed one-decimal rounding; the published aggregates remain unreconciled.

This does not determine which table is correct. Quantitative adoption stays on
**HOLD** pending reconciliation and trial-level evidence. V4 tests the adaptive
handoff hypothesis locally; it inherits no reported gain or deployment authority.

## 8. Required evaluation report

A reviewable report should contain:

- The registered question, arms, task selection, budgets, thresholds, and deviations.
- Exact versions of the models, contracts, runtime, tools, corpus, and graders.
- All allocated trials, outcomes, exclusions, failures, retries, and costs.
- Accepted fraction, cost per accepted outcome, latency, human effort, and uncertainty.
- Task-family results and examples of regressions as well as improvements.
- Control and recovery failures, with observed external state where applicable.
- A decision with an applicability boundary: retain baseline, continue investigation, or adopt a specified change through the existing owner and release process.

Publishing this design establishes a testable proposal. It does not establish measured savings, completed integration, production readiness, or a new autonomy level.
