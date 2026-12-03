# Read-only task acceptance: source boundaries and repair plan

**Reviewed:** 3 December 2026. **Evidence class:** pinned public source, bounded
review of open proposals and the explicitly identified local component result
below. This document specifies what the R1 read-only assessment needs from the
owning runtime. It does not record an admitted task, an authority grant, a live
model run or a completed runtime repair.

The inspected Agent System main is
[`6df7a605e608c68e031e5d11323b29e70058c4bf`](https://github.com/Arcanada-one/arcana-agent-system/tree/6df7a605e608c68e031e5d11323b29e70058c4bf),
tree `73fb41af7e5ae6da1094fd854550e06741a4c799`. Its effect expectation, prompt,
capability policy and retained result do not yet establish the selected
[R1 task](../../ROADMAP.md#r1--one-complete-authorized-task). The gaps below are
independent of the [task-identity guard](../../conformance/task_identity/README.md)
and of the existing [strict-reader candidate](pr273-review.md).

## 1. What the current code establishes

| Boundary | Observed behavior at the pinned source | Consequence for the selected assessment |
| --- | --- | --- |
| Effect expectation | `ReadOnly` allows an unchanged tree; `Effect::refusal` immediately returns no refusal for that expectation, including when a change was measured. | The flag alone does not certify unchanged sources. |
| Incomplete measurement | An incomplete before or after snapshot produces `tree_changed: null`; the effect refuses nothing on that basis. | That native observation alone cannot certify the pilot's protected-source criterion. |
| Completion | `verdict_of` rejects successful runs with no tool calls, then consults effect refusal; otherwise it preserves driver success. | A successful driver and at least one tool call can produce completion without measured source integrity. |
| Capabilities | `assemble_executor` accepts a contract allowlist and workspace permission layers, but no effect expectation. | Selecting read-only does not itself remove `write`, `edit` or `bash`; a separate effective policy must do so. |
| Work-item prompt | `task_prompt` always demands a file written with `write`, describes equal digests as failure and names `ClaimedButAbsent`. | Its instructions conflict with a read-only assessment returned as text. |
| Retained result | The readiness receipt carries effect, contract, usage, grounding and run data; it does not carry the exact final assessment or its digest. | A run marker or receipt alone cannot identify the assessment being accepted. |
| Evidence writes | The work-item path writes the readiness receipt and learning trace inside `root/receipts` after the run's effect snapshot. | An unchanged measured tree does not cover these subsequent writes. |

Sources: [`EffectExpectation`, snapshots and `Effect::refusal`](https://github.com/Arcanada-one/arcana-agent-system/blob/6df7a605e608c68e031e5d11323b29e70058c4bf/crates/cli/src/effect.rs),
[`assemble_executor`, `summarize`, `driver_config` and `verdict_of`](https://github.com/Arcanada-one/arcana-agent-system/blob/6df7a605e608c68e031e5d11323b29e70058c4bf/crates/cli/src/run.rs),
[`execute_admitted` and `task_prompt`](https://github.com/Arcanada-one/arcana-agent-system/blob/6df7a605e608c68e031e5d11323b29e70058c4bf/crates/cli/src/work_item.rs),
[`ReadinessReceipt`, `build` and `write`](https://github.com/Arcanada-one/arcana-agent-system/blob/6df7a605e608c68e031e5d11323b29e70058c4bf/crates/cli/src/receipt.rs),
[`learning_trace::build` and `write`](https://github.com/Arcanada-one/arcana-agent-system/blob/6df7a605e608c68e031e5d11323b29e70058c4bf/crates/cli/src/learning_trace.rs).

These are source conclusions. They describe a reachable verdict calculation,
not an observation that a live task was authorized or executed. The default
work-item authority provider remains unavailable at this revision. A local
component probe must label any scripted connector and synthetic contract as
test inputs and preserve that admission boundary.

### Measurement scope matters

The current snapshot deliberately excludes `.git`, `.arcana` and ignored files;
it hashes a symlink's target string without following the link. A before/after
comparison also cannot detect every temporary mutation that was later undone.
Those are documented properties of the
[snapshot implementation](https://github.com/Arcanada-one/arcana-agent-system/blob/6df7a605e608c68e031e5d11323b29e70058c4bf/crates/cli/src/effect.rs),
not a whole-filesystem no-write guarantee.

The pilot must name its protected inputs and its permitted evidence sink before
execution. Protecting repository files, preventing tool effects and retaining
an assessment are separate requirements. A stable digest over one subset cannot
stand in for all three. The runner also keeps spill files, rejected replies and
denied-call evidence in workspace-relative directories configured by
[`driver_config`](https://github.com/Arcanada-one/arcana-agent-system/blob/6df7a605e608c68e031e5d11323b29e70058c4bf/crates/cli/src/run.rs).

## 2. Bounded baseline before a repair

The [native probe](../../conformance/read_only/probe.rs) and
[case manifest](../../conformance/read_only/cases.json) provide the component
characterization. The [recorded 3 December result](../../conformance/read_only/results-2026-12-03.json)
contains eleven matching observations and seven passing original `run_effect`
tests against unchanged upstream source. The source analysis called for these
discriminating controls:

| Control | What must be observed | What it distinguishes |
| --- | --- | --- |
| Read a known source and return a captured assessment | A real permitted read, unchanged protected files, exact final text and the actual completion verdict | Positive read-only behavior rather than an empty run |
| Persist a file with `write` under read-only expectation | Actual file bytes, before/after effect and the common verdict | Whether expectation alone detects and rejects a mutation |
| Persist a file through `bash` under read-only expectation | Actual bytes and effect, separately from the named mutating-tool counter | Whether a tool-name counter hides an indirect write |
| Restrict the contract to `read` and `grep` | Valid reads succeed; attempted mutation is denied before dispatch | Capability enforcement independently of post-run measurement |
| Exercise a real snapshot limitation with the protected source still present | A native incomplete snapshot and `tree_changed: null`, with the actual verdict | Unknown measurement independently of unchanged measurement |
| Capture requested and returned text | Exact scripted input, final output and their digests | What result the marker or receipt actually describes |

The incomplete-snapshot control exercised a real non-UTF-8 filename on Unix,
present before both native snapshots. Both snapshots were incomplete while the
declared synthetic `README.md` stayed present and its independently captured hash
stayed unchanged. No measurement field was overwritten. The write cases operated
only on disposable synthetic workspaces; they changed that declared file. The
probe supplied no production model endpoint, task-run grant or authority bypass.

### Recorded component observations

| Cases | Actual native result | Bounded interpretation |
| --- | --- | --- |
| `read-only-read`, `allowlist-read` | `Completed`; measured unchanged tree; final assessment retained | Positive read-only component controls |
| `artefact-read` | `NoEffect`; measured unchanged tree | The existing artifact expectation remains distinct |
| `read-only-write`, `read-only-bash-write` | `Completed`; measured change to protected `README.md` | Legacy read-only completion does not certify the pilot's source criterion |
| `artefact-write` | `Completed`; measured change to `README.md` | Positive artifact-producing control |
| `read-only-unmeasured`, `artefact-unmeasured` | `Completed`; native `tree_changed: null`; protected file independently unchanged | Unknown native effect remains distinct from a measured unchanged tree |
| `allowlist-write-denied`, `allowlist-bash-denied`, `allowlist-edit-denied` | `PermissionDenied`; zero executed tools; protected source unchanged | The existing synthetic read/grep binding prevents those dispatches |

The report retains exact scripted connector requests, final assessment text and
digest, native effect and driver results, audit observations, and the independent
protected-file capture. The baseline source tree is the same before and after.
These observations establish component behavior under scripted inputs; producer
agreement, authority and actual task acceptance are explicitly unassessed.

The private `task_prompt` function is initially a source-reviewed boundary.
Tests of `assemble`, `driver_config`, `summarize` and `verdict_of` do not, by
themselves, show the prompt that a production work item receives. Similarly,
building a receipt from a component summary does not exercise its later
filesystem write or establish acceptance by the task owner.

## 3. Minimum acceptance controls and owning-component changes

Repair decisions should follow the measured baseline. `ReadOnly` intentionally
relaxes the artifact requirement in this runtime. The selected pilot needs a
separate criterion-specific assessor; that requirement does not silently change
the meaning of legacy driver completion. The smallest coherent boundaries are:

1. **Match the prompt to the declared task.** Pass the effect expectation to
   work-item prompt construction. A read-only assessment must be allowed to
   return the assessment without a mandatory file write. The artifact-producing
   path can retain its existing deliverable requirements.
2. **Assess the protected-source criterion explicitly.** A measured forbidden
   change must reject pilot acceptance. Incomplete measurement must remain
   unknown and cannot certify that criterion; the assessor must distinguish it
   from a proved mutation. Native driver completion remains a separate input,
   including when legacy effect semantics permit that completion.
3. **Keep the effect policy and capability policy explicit.** Select a verified
   effective allowlist appropriate to the assessment and enforce it before tool
   dispatch. The existing `read`/`grep` allowlist path can provide that restriction
   once its producer/profile binding is accepted; a new policy engine is not a
   prerequisite. A post-run mutation check detects an effect after it happened;
   it does not provide the preventive boundary.
4. **Identify the result being accepted.** Retain the exact assessment bytes,
   content digest, cited source revisions and the identities of the task,
   contract, principal and attempt. Bind acceptance to that result. Preserve
   component-run evidence as component evidence until the actual task path is
   admitted and accepted.
5. **Define the evidence sink.** Keep permitted receipts, traces and runner
   evidence outside the protected source set, or state their separate permitted
   scope and verify it. The acceptance check must cover the whole permitted
   execution sequence, including evidence retention after the effect snapshot.

The existing [`verdict_of`](https://github.com/Arcanada-one/arcana-agent-system/blob/6df7a605e608c68e031e5d11323b29e70058c4bf/crates/cli/src/run.rs)
already feeds the done marker, readiness receipt and learning trace. Preserve
that consistency and label the separate pilot assessment distinctly. The
learning trace currently records verification as `NOT_MEASURED`; a successful
driver does not change that into an independent verification result.

Do not transfer the artifact path heuristic wholesale to read-only prose. An
assessment may correctly cite a missing or deleted file. That is different from
claiming to have created a deliverable at that path. The existing
[`claimed_paths`](https://github.com/Arcanada-one/arcana-agent-system/blob/6df7a605e608c68e031e5d11323b29e70058c4bf/crates/cli/src/effect.rs)
heuristic does not establish this distinction.

### Local finite assessor delivered

The [assessor and examples](../../examples/read-only-acceptance/README.md)
implement a bounded result check over the recorded native fixture cases. The
separately declared criteria identify expected output bytes, protected baseline
hashes, read/grep execution scope and source/manifest identities. The check
requires complete consistent native measurement, retains unknown observations
and refuses known violations even when another criterion is unmeasured.

This evaluates caller-supplied records and retained bytes. It does not
authenticate report provenance, judge arbitrary prose, establish preventive
capability enforcement or accept a task on behalf of its owner. The explicit
source/prompt/sink integration requirements above therefore remain open.

## 4. Existing proposals checked for overlap

The public GitHub API inventory reviewed on 3 December, before this session
published the separate identity-guard draft PR #298, contained 21 open pull
requests: 13 dependency updates and the eight nondependency proposals below.
The changed-file lists of all eight were inspected. None changed
`crates/cli/src/effect.rs`, `crates/cli/src/run.rs` or `task_prompt` in
`work_item.rs`. This is a bounded proposal review; it does not assert that no
other branch or private implementation exists.

| Public proposal | Reviewed head | Relevance to this work |
| --- | --- | --- |
| [#266](https://github.com/Arcanada-one/arcana-agent-system/pull/266) | `eb5d7102e15e6daf2186c22630b7ffcf4d0e2f8d` | Cleanup, dependency and authentication notes; no reviewed read-only boundary repair |
| [#273](https://github.com/Arcanada-one/arcana-agent-system/pull/273) | `00778eb61f896c4c93b0636eb34f3998e5a599d3` | Strict profile binding; adds profile data to work-item, receipt and trace paths, with no read-only prompt or effect change |
| [#274](https://github.com/Arcanada-one/arcana-agent-system/pull/274) | `9c0198cb3a18c68aa0650ba98fd1c0704e6bf580` | Python mock dispatch adapter; no CLI read-only implementation |
| [#275](https://github.com/Arcanada-one/arcana-agent-system/pull/275) | `a216d64a83cc7cf3c90b4d8129d025d20692deb2` | Core changed-payload redispatch after unknown outcome |
| [#276](https://github.com/Arcanada-one/arcana-agent-system/pull/276) | `32bafb669e03b659c289b1d0671006892982bbb0` | Core durable operation identity across restart; stacked on #275 |
| [#277](https://github.com/Arcanada-one/arcana-agent-system/pull/277) | `62fc939f1ecb0906a23bdf2b7d20a0df64bc1629` | Core effective-dispatch guard; adjacent to preventive policy, not this CLI effect verdict |
| [#280](https://github.com/Arcanada-one/arcana-agent-system/pull/280) | `21ca9369e582f6d1d8b64673b461d88e0f26ae57` | Core routing from trusted step intent |
| [#281](https://github.com/Arcanada-one/arcana-agent-system/pull/281) | `7ccc156dd558e9fcfd0d63514e35530fa9512065` | Development-only driver routing proposal, stacked on #277 |

The strict-reader candidate already exists and its independent review should
continue; a read-only repair must not duplicate or silently replace its profile
decision. Conversely, a core retry or dispatch guard does not by itself repair
the CLI's prompt, outcome rule or assessment capture.

## 5. What would close this part of R1

Component evidence can establish the observed before/after behavior, source
provenance and restoration of each repair. Owning-component adoption must then
retain its own review and CI requirements. The final task evidence still needs
an accepted producer/reader pair, authenticated task-run authority, exact
effective capabilities, protected-source integrity, the retained assessment and
an independent acceptance decision under the selected requirements.

Neither a local identity guard nor a local criterion-specific assessor closes
[R1.2 or R1.3](../../ROADMAP.md#r1--one-complete-authorized-task). Those changes
remove specific preparation gaps while preserving the outstanding integration
and task-acceptance requirements.
