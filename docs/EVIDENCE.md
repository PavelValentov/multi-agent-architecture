# Evidence register

**Updated: 5 December 2026.** Individual source checks are dated below. This register separates source observations from
the design proposed in this repository. External pages may change; GitHub links
use immutable commits where available. Reading code or documentation is not a
claim that its tests were rerun or its deployment was inspected.

## Evidence language

| Label | Meaning here |
| --- | --- |
| Observed source | The named source at the given revision was inspected |
| Reported result | A source reports a measurement; this audit did not reproduce the experiment |
| Recomputed | A limited calculation was independently repeated from published inputs |
| Reference design | A requirement or decision adopted for this repository's architecture |
| Proposed / experiment | Work not implemented or an experiment not performed here |
| Historical | An earlier description retained for provenance, not current authority |
| HOLD | A claim cannot currently support adoption or quantitative conclusions |

Use these meanings in prose; a label is not a replacement for the claim's scope.

## S01

**Source:** [April repository baseline](https://github.com/PavelValentov/multi-agent-architecture/tree/ad47edbc18b82d9a64ec4771b18ba31713619ac2).
**Revision:** `ad47edbc18b82d9a64ec4771b18ba31713619ac2`, 6 April 2026.
**Status:** historical source, inspected. **Checked:** 2026-12-01.

All seven tracked files and the 16-commit history were inspected. The baseline
contains an architectural study and evolution proposals, not a runnable
orchestration implementation. Its authors reported source verification, but the
public tree supplies no underlying reproducible source snapshot or evidence
record for those implementation claims.

This source supports the history and correction table in the
[review](REVIEW-2026-12-01.md). It does not prove the present behavior of a
particular vendor runtime. [Historical file index](archive/2026-04/README.md).

## S02

**Source:** [Knowledge Contract](https://github.com/Arcanada-one/knowledge-contract/tree/54c0a2279304f9f388aab80b309ee5df1162b330).
**Revision:** `54c0a2279304f9f388aab80b309ee5df1162b330`, main snapshot dated 20 November 2026.
**Status:** observed public specifications and reported finite studies.
**Checked:** 2026-12-02.

Primary documents inspected:

- [Contract Core, edition 1.1](https://github.com/Arcanada-one/knowledge-contract/blob/54c0a2279304f9f388aab80b309ee5df1162b330/engineering/specifications/knowledge-contract-core/SPECIFICATION.md).
- [Context Package](https://github.com/Arcanada-one/knowledge-contract/blob/54c0a2279304f9f388aab80b309ee5df1162b330/engineering/specifications/context-package/SPECIFICATION.md).
- [Knowledge Operations](https://github.com/Arcanada-one/knowledge-contract/blob/54c0a2279304f9f388aab80b309ee5df1162b330/engineering/specifications/contract-family/SPECIFICATION.md).
- [Artifact Registry](https://github.com/Arcanada-one/knowledge-contract/blob/54c0a2279304f9f388aab80b309ee5df1162b330/engineering/specifications/artifact-registry/SPECIFICATION.md).
- [Knowledge Evolution](https://github.com/Arcanada-one/knowledge-contract/blob/54c0a2279304f9f388aab80b309ee5df1162b330/engineering/specifications/knowledge-evolution/SPECIFICATION.md).
- [Status Model](https://github.com/Arcanada-one/knowledge-contract/blob/54c0a2279304f9f388aab80b309ee5df1162b330/engineering/specifications/status-model/SPECIFICATION.md).
- [Reuse Policy](https://github.com/Arcanada-one/knowledge-contract/blob/54c0a2279304f9f388aab80b309ee5df1162b330/engineering/specifications/reuse-policy/SPECIFICATION.md).
- [Cache Validity](https://github.com/Arcanada-one/knowledge-contract/blob/54c0a2279304f9f388aab80b309ee5df1162b330/engineering/specifications/cache-identity-and-invalidation/SPECIFICATION.md).
- [Publication and API interfaces](https://github.com/Arcanada-one/knowledge-contract/blob/54c0a2279304f9f388aab80b309ee5df1162b330/appendices/api-integration/APPENDIX.md).
- [Compatibility record](https://github.com/Arcanada-one/knowledge-contract/blob/54c0a2279304f9f388aab80b309ee5df1162b330/appendices/source-map/APPENDIX.md#4-protocol-compatibility).
- [Agent Situation research draft](https://github.com/Arcanada-one/knowledge-contract/blob/54c0a2279304f9f388aab80b309ee5df1162b330/papers/agent-situation/PAPER.md).
- [Contract Checks study](https://github.com/Arcanada-one/knowledge-contract/blob/54c0a2279304f9f388aab80b309ee5df1162b330/engineering/studies/contract-profile-conformance/STUDY.md).
- [Context Controls study](https://github.com/Arcanada-one/knowledge-contract/blob/54c0a2279304f9f388aab80b309ee5df1162b330/engineering/studies/agent-situation-controls/STUDY.md).
- [Admission-observation diagnostic reader](https://github.com/Arcanada-one/knowledge-contract/blob/54c0a2279304f9f388aab80b309ee5df1162b330/tools/check_kc_admission_observation.py).
- [Synthetic admission-observation fixture generator](https://github.com/Arcanada-one/knowledge-contract/blob/54c0a2279304f9f388aab80b309ee5df1162b330/tools/kc_admission_observation_fixture.py).

**Supports:** nine logical contract groups; explicit profiles and readers;
preserved conditions, dependencies and uncertainty; separation of immutable
knowledge content, current admission and execution acceptance. Situation/context
work supplies a research basis for provenance and invalidation of derived state.

**Limits:** edition 1.1 does not declare a universal full-contract wire format or
a deployed runtime. The finite studies preserve adverse cases and a strong
comparator tie. They do not establish authenticated production authority,
general performance superiority or cost savings. The historical seven-kind
Variant A source was not recovered in the inspected public snapshot; its
preservation is a historical design constraint, not a new upstream schema claim.

**R1.2 source follow-up:** the diagnostic reader specifies separate canonical
body/manifest halves, strict object JSON without floats, exact sorted compact
ASCII serialization, and body-then-manifest hashing. This is evidence of that
diagnostic format, not independently verified producer behavior or a universal
canonicalization rule. The [agreement draft](integration/producer-reader-agreement.md)
records the representation mapping and producer evidence still needed.

**2 December follow-up:** the public head is unchanged. Additional evolution,
status, reuse and invalidation specifications support the
[research decisions and acceptance recipes](research/ROADMAP-CLOSURE.md).
Those recipes are reference-design preparation, not completed experiments.

**3 December freshness check:** the public default-branch head is still the
same revision. The [existing Agent System candidate](integration/pr273-review.md)
adds evidence about one proposed named reader; it does not change this Core
specification or establish a universal contract representation.

**4 December source refresh:** Knowledge Contract main has advanced to
[`3ffa7991b9f8c58ff5f6794e92b3ea69132b8c0d`](https://github.com/Arcanada-one/knowledge-contract/commit/3ffa7991b9f8c58ff5f6794e92b3ea69132b8c0d).
The [fresh review](integration/capture-acceptance-source-review.md) records the
two planning/editorial changes and preserves the earlier specification and
native-test pins. The new
[Custodium/Code A programme](https://github.com/Arcanada-one/knowledge-contract/blob/3ffa7991b9f8c58ff5f6794e92b3ea69132b8c0d/roadmap/custodium-code-a/PROGRAMME.md)
requires independent expected outcomes, current permissions, complete-chain
accounting and explicit unknown telemetry. Its five hypotheses, six outputs
and approximate 5% LLM-participation target are proposed work; target achievement,
independent validation, production benefit and complete integration remain
`NOT_MEASURED`. It supplies no new accepted producer/profile or task-run grant
for this repository's selected scenario.

## S03

**Source:** [Arcanada Agent System](https://github.com/Arcanada-one/arcana-agent-system/tree/6df7a605e608c68e031e5d11323b29e70058c4bf).
**Revision:** `6df7a605e608c68e031e5d11323b29e70058c4bf`, 28 November 2026.
**Status:** observed public code, documentation and scoped native consumer execution.
**Checked:** 2026-12-03.

- [Capability execution boundary](https://github.com/Arcanada-one/arcana-agent-system/blob/6df7a605e608c68e031e5d11323b29e70058c4bf/docs/explanation/capability-execution-boundary.md).
- [Contract-bound work-item guide](https://github.com/Arcanada-one/arcana-agent-system/blob/6df7a605e608c68e031e5d11323b29e70058c4bf/docs/how-to/run-work-item-under-kc2-contract.md).
- [Authority provider](https://github.com/Arcanada-one/arcana-agent-system/blob/6df7a605e608c68e031e5d11323b29e70058c4bf/crates/core/src/contract_authority.rs).
- [Contract binding and tool-list behavior](https://github.com/Arcanada-one/arcana-agent-system/blob/6df7a605e608c68e031e5d11323b29e70058c4bf/crates/core/src/contract.rs).

**Supports:** a concrete fused boundary for permission, final payload validation,
audit and dispatch; distinct digest, readiness and authority checks; explicit
refusal when the shipped task-run authority provider is unavailable. The optional
top-level tool list has a documented legacy fallback, which needs explicit
profile treatment rather than being adopted as a universal default.

**Limits:** the initial source inspection did not rerun runtime tests. The dated
3 December follow-ups below distinguish core execution from synthetic CLI checks.
No production deployment was verified. Synthetic authority checks do not supply live grants or
an effect-time revocation fence. The contract-bound task path's refusal says
nothing by itself about unrelated commands.

**R1.1 source follow-up:** the selected canonical preimage, model projection and
top-level tool policy are consumed separately by the core reader. The
[inspection guide](integration/contract-binding.md) documents the resulting
binding gap and additional file-loader declaration check. The
[local component result](progress/R1.1-2026-12-01.md) reproduces the bounded
interpretation on synthetic inputs; it does not establish native execution or
an admitted task.

**2 December follow-up:** the public head is unchanged. The
[runtime conformance review](integration/runtime-conformance.md) traces the
actual authority composition, local cancellation, read-only effect expectation,
incomplete outcome measurement and receipt source-label discrepancy. Native
Rust conformance and live task acceptance remain unmeasured.

**3 December follow-up:** the public head is unchanged. The actual core's
`contract_binding` integration suite passes 12 tests under Rust/Cargo 1.88.0 with
the original lockfile. A probe linked to that build executes 40 retained raw
synthetic vectors: 29 byte-verification successes, three verification refusals
and eight parser refusals, all matching the recorded expectations. The
[native result](progress/NATIVE-READER-2026-12-03.md) and
[machine report](progress/native-reader-results-2026-12-03.json) retain dependency
features, exact inputs and observed numeric/JSON-domain differences. This is
consumer component evidence, not full CLI execution, accepted producer/reader
conformance, current authority or an integrated task.

**3 December CLI follow-up:** the actual unchanged `arcana run --work-item`
binary was built under Rust/Cargo 1.89.0. The [three synthetic HTTP cases](../conformance/task_identity/README.md)
show that a successful response with a different task `id` reaches readiness
for the requested task and then `CONTRACT_AUTHORITY_UNAVAILABLE`, just like
the matching control. HTTP 403 instead refuses as `WORK_ITEM_UNREADABLE`
before readiness. The report preserves the adverse identity observation;
all cases refused and no accepted task or receipt was produced.

The [separate Rust 1.88 build failure](../conformance/task_identity/build-failure-rust-1.88-2026-12-03.json)
records three `E0658` errors from locked `rustyline 18.0.1` file-locking calls.
The upstream workspace declares Rust 1.88. This is a measured full-CLI minimum
version discrepancy; it does not invalidate the earlier core-only success.
The [locally patched CLI result](../conformance/task_identity/results-guard-2026-12-03.json)
uses the same three controls. The foreign row now refuses as
`WORK_ITEM_IDENTITY_MISMATCH` before readiness; matching and HTTP 403 controls
keep their prior outcomes. The [follow-up](progress/CANDIDATE-AND-IDENTITY-2026-12-03.md)
records the exact six-line adoption patch, rebuilt binary and guarded restoration.
No upstream release or authority integration is claimed.

**Identity adoption follow-up:** [draft PR #298](https://github.com/Arcanada-one/arcana-agent-system/pull/298)
contains the same guard, a native regression and a changelog entry. The
[adoption run](../conformance/task_identity/adoption/README.md) reproduces the
failure without the guard, then passes 18 native tests with one existing ignored
test and a formatting pass. Targeted Clippy fails on two duplicated attributes
in unchanged dependency modules; the report preserves that failed gate. Remote
commit `e1240027560ec028439fb974cd7fed5a6ddf7f43` has the exact tested tree. A
draft proposal does not change the shipped-main findings above.

**3 December read-only follow-up:** the unchanged main component now has
[eleven native characterization cases](../conformance/read_only/README.md) and
seven passing original `run_effect` tests. Actual write and confined-shell write
cases complete under `ReadOnly` while changing protected source bytes. A real
non-UTF-8 filename produces incomplete native snapshots and completion under
both effect expectations. A synthetic read/grep binding blocks write, bash and
edit before execution. Scripted model inputs, exact retained output, tool/audit
observations and independent protected-file hashes are recorded. The
[finite assessor](../examples/read-only-acceptance/README.md) applies separate
criteria to that component evidence; authority, preventive enforcement,
semantic correctness and actual task acceptance are not certified by it.
The [integration review](integration/read-only-acceptance.md) also records the
bounded inventory of open public proposals and remaining prompt/retention work.

**4 December prompt/output proposal:** [draft PR299](https://github.com/Arcanada-one/arcana-agent-system/pull/299)
publishes follow-up commit `ed52ef7b12c610007b3e7d55d4dabce15ebc154b`, tree
`8531535495dcda0cd430c118ee318395d2fe5445`, against the same original main.
The [native package](../conformance/read_only_output/README.md) measures both
prompt branches, exact answer/receipt/trace retention, separate captures,
required persistence failures and unchanged authority refusal. Its final
73 native tests pass, one existing test is ignored, and formatting passes.
The first-tree local Clippy report fails on two naming diagnostics in unchanged
`usage.rs`; that library failure did not verify the binary target. The
[initial remote CI](../conformance/read_only_output/ci-2026-12-04-initial.json)
found a new `main` line-limit warning. A private Demo helper fixes it; the final
native report remeasures the updated tree. Initial dependency/admission CI
failures, the failed CLI option-combination control and intermediate lint
results remain recorded separately. Three actual runtime compositions use a scripted connector;
they do not establish live authority, accepted policy provenance or task
acceptance. [Follow-up publication evidence](../conformance/read_only_output/publication-2026-12-04-followup.json)
confirms the measured tree is the unmerged draft's tree.
The [follow-up CI snapshot](../conformance/read_only_output/ci-2026-12-04-followup.json)
confirms successful formatting, Clippy and Cargo test steps on that head;
the final governance/platform verification was still running. Dependency
and change-admission failures remain distinct from the successful code checks.
The [terminal observation](../conformance/read_only_output/ci-2026-12-04-terminal.json)
then confirms six successful checks including complete `lint-test`, one skipped
and two dependency/admission failures. Both snapshots retain their actual scope.

**4 December capture/criteria follow-up:** the
[local capture reader](../examples/read-only-capture/README.md) now assesses the
actual retained index, answer, receipt, trace and audit files with the native
post-retention protected-source observation. The
[three-case CLI report](../examples/read-only-capture/results-2026-12-04.json)
records two satisfied read-only assessments and one required refusal for the
native artifact-expectation `NoEffect` control. Expected output and protected
bytes derive from the pinned test's pre-execution constants. No Rust execution
was repeated, and the earlier native evidence is unchanged. Capture identity,
individual audit events and byte integrity are checked; issuer authentication,
production intake, effective-policy acceptance, actual CLI delivery and task
acceptance remain outside this bounded result. See the
[dated integration result](progress/CAPTURE-ACCEPTANCE-2026-12-04.md).

**4 December capture-owned audit follow-up:** the
[component result](progress/CAPTURE-AUDIT-2026-12-04.md) publishes PR299 commit
[`ecd871a3ded3af3d77960680a71aaf4a5fe76106`](https://github.com/Arcanada-one/arcana-agent-system/commit/ecd871a3ded3af3d77960680a71aaf4a5fe76106),
complete tree `c517534d8fa355474917ec01e5b98e7afc2ec770`. The
[native package](../conformance/capture_audit/README.md) records the named
preparation regression failing on the earlier capture, then **95 passing tests**,
one existing ignored test and formatting passing on the exact published tree.
It isolates the selected run's audit, retains exact bytes and derives the
unchanged trace v1 representation from them; the local index advances to v2.
The ordinary shared-log path and the old pinned index-v1 reader remain separate.

This is a component producer extension using a scripted test connector. It
rejects duplicate, orphan, reordered and cross-tool result associations while
preserving unmatched decisions as incomplete observations. Negative native or
trace evidence is not upgraded. These checks do not authenticate provenance,
validate an arbitrary production audit schema, establish an admitted CLI task
or extend the old finite reader's supported profile. Failed native/lint attempts
and three preparation index-byte guard refusals remain recorded; the final
preparation and every native restoration are checked against their own exact
source/index baseline. No owner acceptance or merge is inferred.

**4 December explicit-v2 reader follow-up:** the
[finite v2 result](progress/CAPTURE-V2-2026-12-04.md) assesses the five exact
artifacts in the already retained audit corpus against independent fixture
criteria. The separate v2 and v1 replays each yield two satisfied results and
one required native `NoEffect` refusal; all 137 Python tests pass. No new native
execution or upstream code change occurred. Source profiles remain explicit;
shared parsing and refusal handling were hardened. Unsupported/missing evidence
remains distinct from known violations. Production intake, authority, policy
provenance and acceptance are still unassessed.

The [later exact-head CI review](integration/capture-v2-source-review.md) records
three successful, five failed and one skipped PR299 check. New test lint and
spawn-inventory failures are separate from the unchanged dependency warning and
missing admission receipt. The historical local pass and earlier zero-check
snapshot retain their actual scopes; neither overrides these later failures.

**4 December test/CI repair follow-up:** the
[corrective result](progress/CAPTURE-CI-2026-12-04.md) publishes PR299 commit
[`a884e3184173f9a516f37d5fcdf98ad83ef195f6`](https://github.com/Arcanada-one/arcana-agent-system/commit/a884e3184173f9a516f37d5fcdf98ad83ef195f6),
complete tree `cff79dfd274df8247d07e7fab95c3aa7f3ada0ab`. Its
[new native package](../conformance/capture_ci/README.md) records 95 component
tests plus four spawn-inventory tests passing on Rust 1.100.1, one existing
ignored test, formatting, workspace all-target Clippy and environment checks.
The initial missing environment declaration is retained as an actual failed
check; both native phases restore their original source bytes, modes and index.

The change is limited to test assertions, test-module placement and the
declaration of an existing test-child marker. It does not relax the scanner,
runtime allowlists, denied warnings, dependency policy or change admission.
The [current CI review](integration/capture-ci-source-review.md) qualifies
remote results and actual checkout identity separately. The old v1/v2 profiles,
scripts, corpora and native reports are unchanged; all 137 Python tests and six
historical-corpus replay cases pass. This does not qualify the new captures for
the old finite reader or establish an authenticated accepted task.

**4–5 December verifier/canary follow-up:** the
[explicit profile result](progress/CAPTURE-PROFILE-2026-12-04.md) measures ten
declared caller suite groups at content commit `31b8cbe5` and the new record
commit `e09c52ba489c9a8628bc75926be536233a9528b0`. The latter adds only three
native canary records and preserves all prior source entries. Its audit canary
is verified from committed evidence; the absent-test control remains failed
despite process exit zero. Prior wrong-artifact and expectation-format attempts
are retained.

The [final actual profile](../conformance/capture_profile/record/summary.json)
has eight passing Cargo groups, all 88 Bats cases passing, and broker/lifecycle
failures at the local Unix-socket permission boundary. The receipt is conformant
and bound but refused: 23 verified, 93 failed, zero aggregate not-measured and
no exemptions. The root failure is attributed to 92 entities; this is not
92 independent bugs. Thirty-one distinct entities retain an intermediate
not-measured verifier observation despite their final failed verdicts. The
[source/checker review](integration/capture-profile-source-review.md) identifies
real JavaScript project coverage and shell/workflow closure gaps, pinned checker
limitations and an unapplied four-file repair. The original failed build and
three Python-build-dependent Bats failures remain visible; the corrected
interpreter and frozen scope-description mismatch are explicitly recorded.

The [new terminal hosted snapshot](../conformance/capture_profile/ci-after-2026-12-04.json)
records successful aggregate `ci` on the exact record tree, seven passing
checks, one graph-admission failure and one skipped check. `RECEIPT_MISSING`
remains the hosted admission refusal; the local failed receipt is not submitted
as affirmative evidence. Shipped main, historical finite profiles, authority,
actual task acceptance and production intake are unchanged. This is native
component execution and source review, not a deployed observation or owner
acceptance. The [six historical replays](progress/capture-profile-compatibility-2026-12-04.json)
retain four satisfied and two required refused outcomes with unchanged bytes.

Supplementary public README snapshots support the component responsibility map:
[Scrutator](https://github.com/Arcanada-one/scrutator/blob/9e9df91e7241ffb7710100de3df33fd863d49f1e/README.md),
[Muneral](https://github.com/Arcanada-one/muneral/blob/fee3b63ac131f5dba68e5a5100923b3fcbacc956/README.md),
[Model Connector](https://github.com/Arcanada-one/model-connector/blob/d2d2e80430e121286fd3d7f6a517f29b63645bb1/README.md),
and [Datarim](https://github.com/Arcanada-one/datarim/blob/f20640ee602637bd3213ff85915a3678c8e1511e/README.md).
No live probe of their composed integration was performed. See [ARCANADA.md](ARCANADA.md).

## S04

**Source:** Cloudflare, [Code Mode](https://developers.cloudflare.com/agents/tools/codemode/)
and [How Code Mode works](https://developers.cloudflare.com/agents/tools/codemode/how-it-works/).
**Revision:** live documentation; the latter reports an update on 12 October 2026.
**Status:** observed documentation. **Checked:** 2026-12-02.

**Supports:** separation of executor, capability connectors and durable runtime;
composition and selective tool discovery. **Limits:** the feature is marked
experimental. Compensation depends on connector support and is not transaction
isolation or universal rollback. These are external design examples, not an
Arcanada implementation claim.

## S05

**Source:** Anthropic, [Code execution with MCP](https://www.anthropic.com/research/code-execution-with-mcp),
4 November 2025. **Status:** observed engineering article.
**Checked:** 2026-12-02.

**Supports:** selective tool loading, code composition and filtering intermediate
results before they enter model context. **Limits:** example token reductions
do not establish end-to-end savings for this architecture. Execution isolation,
resource limits and monitoring still need implementation. No vendor percentage
is adopted here as an Arcanada result or target.

## S06

**Source:** LangGraph, [Fault tolerance](https://docs.langchain.com/oss/python/langgraph/fault-tolerance)
and [Persistence](https://docs.langchain.com/oss/python/langgraph/persistence).
**Revision:** live documentation. **Status:** observed documentation.
**Checked:** 2026-12-02.

**Supports:** retries can repeat external effects; checkpointing does not make
those effects exactly once; stable operation identities and provider-supported
idempotency matter; missing acknowledgement requires outcome reconciliation.
**Limits:** this is documentation for one framework. The reference design adopts
the failure distinctions, not a dependency on LangGraph or a claim that all
adapters provide the same guarantees.

## S07

**Source:** Banerjee and Chadha, [Routed Graph Handoff](https://aclanthology.org/2026.findings-emnlp.2008/),
Findings of EMNLP 2026; [paper PDF](https://aclanthology.org/2026.findings-emnlp.2008.pdf).
**Status:** observed paper; limited arithmetic recomputation; quantitative claims
on **HOLD**. **Checked:** 2026-12-02.

The [evaluation plan](EVALUATION.md#7-routed-graph-handoff-remains-on-hold) records
an unreconciled table discrepancy with inputs and arithmetic. This is not an
experimental reproduction. The adaptive-handoff hypothesis remains testable;
its reported quantitative gains are not adopted here.

**2 December recheck:** the primary publication and Table 1/Table 3 were
reopened, including the PDF pages, and the weighted arithmetic was repeated.
The discrepancy remains unresolved; this check supplies no trial-level
replication and does not remove HOLD.

## S08

**Source:** Anthropic, [Building effective agents](https://www.anthropic.com/research/building-effective-agents),
19 December 2024. **Status:** observed engineering article.
**Checked:** 2026-12-02.

**Supports:** the distinction between predefined workflows and dynamically
directed agents, and testing simpler designs before adding complexity.
**Limits:** the page itself notes that tooling has changed. Its tool list is not
used as a current product comparison or a proof that one topology always wins.

## S09

**Source:** Anthropic, [How we built our multi-agent research system](https://www.anthropic.com/research/multi-agent-research-system),
13 June 2025. **Status:** observed engineering report.
**Checked:** 2026-12-02.

**Supports:** task separability, context needs and coordination overhead affect
the value of multiple agents. **Limits:** the report concerns the authors' own
system. Its token comparisons are not a controlled Arcanada multi-agent versus
single-agent result and are not used as a cost multiplier here.

## S10

**Source:** Anthropic, [Demystifying evals for AI agents](https://www.anthropic.com/research/demystifying-evals-for-ai-agents),
9 January 2026. **Status:** observed methodology article.
**Checked:** 2026-12-02.

**Supports:** separate tasks, trials, graders, trajectories and environment
outcomes; assess resulting state and repeated trials. **Limits:** it does not
validate this repository's proposed experiment, establish a universally reliable
LLM judge or mandate a particular sample size.

## S11

**Source:** [MCP authorization specification](https://modelcontextprotocol.io/specification/2025-11-25/basic/authorization).
**Revision:** 2025-11-25. **Status:** observed specification.
**Checked:** 2026-12-02.

**Supports:** transport authorization has its own resource/token boundaries.
**Limits:** the cited flow covers HTTP transports; it is not the same flow for
stdio and is not a complete task-level authority model. Tool discovery, valid
credentials and semantic task authorization remain different questions.

## S12

**Source:** [Agent System PR273](https://github.com/Arcanada-one/arcana-agent-system/pull/273),
[exact candidate](https://github.com/Arcanada-one/arcana-agent-system/tree/00778eb61f896c4c93b0636eb34f3998e5a599d3).
**Revision:** `00778eb61f896c4c93b0636eb34f3998e5a599d3`.
**Status:** observed public candidate and review records; native component checks
executed with the original lockfile. **Checked:** 2026-12-03.

**Supports:** an existing `arcanada-kc2-tools/v1` reader binds projection and
`body.tools.allow` to checked canonical content, protects profile routing,
checks pinned schema bytes and explicitly refuses unsupported integers. The
[native result](../conformance/pr273_candidate/README.md) records **125 passing
core tests and seven passing CLI tests**. The separate 40-input legacy replay
has 27 changed observations and 13 unchanged ones; every changed case now
refuses at `CONTRACT_POLICY_UNBOUND`. These are exact-build observations,
not proof that every legacy mutation reached its intended strict check.

The strict corpus comparison has 113 paired entries: 109 equal outcomes and
four named differences. Six further entries have no applicable producer result;
one pin case is handled separately. The 29 canonical files produce seven
acceptances, nine canonical refusals, nine capability refusals and four
explicit whole-object exclusions. Counts describe the retained test's domain,
not complete producer/reader parity.

**Limits:** the producer was not independently run; retained producer outcomes
remain attributed upstream synthetic evidence. The compiled normative pin is
unmerged; a nonempty source-revision list does not prove semantic source
eligibility. The candidate is eight commits behind current main and the PR was
open/unmerged with a merge conflict reported at review. Its graph receipt is
`paused_safe` with 33 `not_measured` entries and no exemptions. That stored
receipt was read and counted, not rerun. Live source-route tests, a real task-run
authority provider and an accepted task remain unmeasured. The
[source and review assessment](integration/pr273-review.md) records exact
ancestry, receipt scope, comparison differences and owning-component actions.

## Updating a claim

Update the exact source revision and the claim it supports. State whether the
new evidence is source inspection, a rerun, an integration result or a deployment
observation. Preserve contrary results and unresolved scope. Do not upgrade a
whole component to “working” because one API call or one test passed.
