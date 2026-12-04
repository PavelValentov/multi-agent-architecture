# Runtime conformance and task acceptance

**Source review: 2 December 2026; native consumer, candidate and CLI follow-ups: 3 December 2026.**
**Status:** bounded native consumer and CLI behavior measured; producer/reader conformance
and live task acceptance remain open.

This document records the completed public-consumer source review and remaining
integration requirements behind R1.2–R1.4 and R2. It complements the
[producer/reader agreement](producer-reader-agreement.md),
[current reader inspection](contract-binding.md), and [roadmap](../../ROADMAP.md).
The requirements below belong to this reference design. They do not change an
upstream protocol or constitute acceptance by its owners.

## 1. Exact inspected revisions

Both repositories were public and their `main` heads were rechecked on
3 December 2026:

| Component | Commit | What was inspected |
| --- | --- | --- |
| Agent System | `6df7a605e608c68e031e5d11323b29e70058c4bf` | Contract types, HTTP/file readers, tool policy, work-item admission, capability execution, outcome measurement, receipts and selected tests |
| Knowledge Contract | `54c0a2279304f9f388aab80b309ee5df1162b330` | The diagnostic canonical-half reader used by the existing agreement draft |

The existing [evidence register](../EVIDENCE.md#s03) remains the broader source
inventory. Sections 2–5 concern these pinned main sources. The later candidate
section explicitly uses the different PR273 revision. The original source
inspection did not execute Rust tests, contact a live producer,
authenticate a task-run grant or observe a deployment.
The [3 December follow-up](../progress/NATIVE-READER-2026-12-03.md) adds native
core execution at the same source pin; its scope is recorded in section 7.
Sections 8–9 add the existing candidate and actual CLI identity characterization.
Section 10 adds native effect/capability observations and finite result criteria.

## 2. What the consumer actually verifies

The public consumer has a legacy response type, `ContractDocument`, with a
required string `digest`, optional canonical metadata and tool policy, and a
general JSON `projection`. It does not select or enforce a named full-contract
profile. Its preferred byte route is `canonical.bytes_b64`; nonempty
`canonical_bytes` and then a nonempty string projection are fallbacks. A selected
invalid base64 value fails without falling through. An object projection is
never canonicalized by this reader.
[Contract types and byte selection](https://github.com/Arcanada-one/arcana-agent-system/blob/6df7a605e608c68e031e5d11323b29e70058c4bf/crates/core/src/contract.rs#L137-L172),
[preimage selection](https://github.com/Arcanada-one/arcana-agent-system/blob/6df7a605e608c68e031e5d11323b29e70058c4bf/crates/core/src/contract.rs#L434-L477).

The binding compares SHA-256 of the selected bytes to the digest supplied by the
work-item path. It then reads tool names from the response's separate top-level
`tools.allow` and formats the separate projection for the model. Neither
derivation is checked against the hashed content. The response's own `digest`
is not compared by `verify`; the file loader separately rejects a different
declared digest, while the HTTP loader deserializes the response without that
extra comparison.
[Binding construction](https://github.com/Arcanada-one/arcana-agent-system/blob/6df7a605e608c68e031e5d11323b29e70058c4bf/crates/core/src/contract.rs#L379-L431),
[HTTP loader](https://github.com/Arcanada-one/arcana-agent-system/blob/6df7a605e608c68e031e5d11323b29e70058c4bf/crates/connectors/src/contract_source.rs#L97-L137),
[file loader](https://github.com/Arcanada-one/arcana-agent-system/blob/6df7a605e608c68e031e5d11323b29e70058c4bf/crates/connectors/src/contract_source.rs#L169-L185).

The concrete consequence is narrower than a claim of unrestricted execution:
changing an unhashed projection or top-level allowlist can preserve this byte
check, but other permission layers and the unavailable task-run authority gate
still apply. The source-backed gap is **interpretation binding**, not proof that
an unauthorized live task executed.

The public KC diagnostic reader instead checks two separate canonical JSON
objects, rejects floating-point values, verifies exact sorted compact ASCII JSON
bytes, concatenates body then closure manifest, and checks the digest. It does
not establish the runtime response's projection or policy mapping.
[Diagnostic reader](https://github.com/Arcanada-one/knowledge-contract/blob/54c0a2279304f9f388aab80b309ee5df1162b330/tools/check_kc_admission_observation.py#L412-L454).
The local candidate checker demonstrates one proposed projection equivalence;
it is not a replacement for an agreed native reader.

The 3 December native component run confirms the projection-only and policy-only
mutation behavior. It also shows that distinct integers just above `u64::MAX`
can produce identical model projection text, and that valid positional arrays
can deserialize into the current serde-derived envelope structures. The agreed
number domain and permitted envelope shapes must therefore be explicit.
The [retained observations](../progress/NATIVE-READER-2026-12-03.md#3-native-outcomes)
distinguish these effects from the Python inspector's deliberately narrower
input domain.

### Tool absence is materially different from an explicit empty policy

| Current consumer input | Bound tool names | Implication |
| --- | --- | --- |
| `tools` absent or null | `read`, `grep`, `write`, `edit` | The fallback includes mutations; “no shell” does not mean read-only |
| `tools: {}` or `tools.allow: []` | Empty set | No tool passes this layer |
| Valid nonempty `tools.allow` | Deduplicated names | Names still require other permission layers; this list is not a grant |

The allowlist layer denies or defers; it never grants an action itself.
[Fallback and binding](https://github.com/Arcanada-one/arcana-agent-system/blob/6df7a605e608c68e031e5d11323b29e70058c4bf/crates/core/src/contract.rs#L409-L431),
[allowlist enforcement](https://github.com/Arcanada-one/arcana-agent-system/blob/6df7a605e608c68e031e5d11323b29e70058c4bf/crates/core/src/permission/contract.rs#L23-L60).
The agreed strict path must explicitly decide how it treats missing policy,
legacy fallbacks, unknown names, and resource constraints unsupported by a
tool-name list. Those decisions cannot be inferred from a matching hash.

## 3. Admission order and authority limitations

The actual work-item path reads the task, requires its digest, fetches and
verifies the response, reads dependency readiness, and only then calls the
authority admission port. Readiness must be for this task, internally
consistent, and positive; its connector requires HTTP 200. A ready task is
allowed to reach the authority check, not to skip it.
[Work-item ordering](https://github.com/Arcanada-one/arcana-agent-system/blob/6df7a605e608c68e031e5d11323b29e70058c4bf/crates/cli/src/work_item.rs#L86-L137),
[readiness judgment](https://github.com/Arcanada-one/arcana-agent-system/blob/6df7a605e608c68e031e5d11323b29e70058c4bf/crates/cli/src/work_item.rs#L146-L197),
[readiness shape and consistency](https://github.com/Arcanada-one/arcana-agent-system/blob/6df7a605e608c68e031e5d11323b29e70058c4bf/crates/connectors/src/muneral.rs#L68-L87),
[HTTP status handling](https://github.com/Arcanada-one/arcana-agent-system/blob/6df7a605e608c68e031e5d11323b29e70058c4bf/crates/connectors/src/muneral.rs#L175-L207).

The authority interface requires authenticated digest, task, project and subject;
configured issuer, audience and verifier pin; issuer standing and signature
verification; independence from proposer/executor lineage; and a current,
nonrevoked generation. The trusted adapter must establish these facts, including
transitive lineage. They are not accepted from contract JSON as a grant.
[Provider requirements and predicates](https://github.com/Arcanada-one/arcana-agent-system/blob/6df7a605e608c68e031e5d11323b29e70058c4bf/crates/core/src/contract_authority.rs#L16-L197).

The CLI supplies `subject_id: None`, no trust configuration and
`UnavailableContractAuthority`. That provider refuses. Consequently the default
contract-bound path does not construct its model client even when bytes and
readiness pass. The positive unit tests supply synthetic proofs through the
provider interface; they establish predicate behavior if executed, not a real
issuer or grant.
[CLI composition](https://github.com/Arcanada-one/arcana-agent-system/blob/6df7a605e608c68e031e5d11323b29e70058c4bf/crates/cli/src/work_item.rs#L118-L137),
[unavailable provider and admission token](https://github.com/Arcanada-one/arcana-agent-system/blob/6df7a605e608c68e031e5d11323b29e70058c4bf/crates/core/src/contract_authority.rs#L102-L128),
[synthetic authority tests](https://github.com/Arcanada-one/arcana-agent-system/blob/6df7a605e608c68e031e5d11323b29e70058c4bf/crates/core/tests/contract_authority.rs).

**R1.3 therefore needs an actual authenticated task-run adapter and composition
root.** A configuration string, a service credential for another purpose, a
self-declared issuer, a digest, a source label, or a test provider cannot close
this gate. The adapter must fail when the current authority state cannot be
established and retain evidence of the exact scope and generation checked.

## 4. Dispatch cancellation is distinct from authority revocation

The capability executor applies the permission cascade, forbids input replacement
by post-cascade hooks, validates the final payload, durably records the decision,
and invokes the tool with that payload. Its cancellation checks cover entry,
after hooks, after final preparation and after the durable decision append.
[Capability preparation and invocation](https://github.com/Arcanada-one/arcana-agent-system/blob/6df7a605e608c68e031e5d11323b29e70058c4bf/crates/core/src/execution.rs#L124-L278).

These checks do not reread the task authority generation. The admission module
explicitly says its token is point-in-time, with no effect-time revocation fence,
nonce consumption or reservation. The executor also states that cancellation
after local admission does not promise rollback, and remote cancellation and
restart fencing need a separate contract.
[Authority scope](https://github.com/Arcanada-one/arcana-agent-system/blob/6df7a605e608c68e031e5d11323b29e70058c4bf/crates/core/src/contract_authority.rs#L1-L9),
[local admission boundary](https://github.com/Arcanada-one/arcana-agent-system/blob/6df7a605e608c68e031e5d11323b29e70058c4bf/crates/core/src/execution.rs#L219-L247).

R2 must consequently test revocation between admission and dispatch separately
from local cancellation. Tests for cancelled preparation or audit failure do
not establish restart recovery, remote effect reconciliation, stale-owner
fencing, or once-only settlement. Preserve already admitted effects as observed
results or unresolved operations; do not relabel them as never dispatched.
The current [cancellation tests](https://github.com/Arcanada-one/arcana-agent-system/blob/6df7a605e608c68e031e5d11323b29e70058c4bf/crates/core/tests/capability_cancellation.rs#L172-L227)
include both refusal before dispatch and retention of an already admitted result.

## 5. The pilot needs task-specific acceptance

The CLI already supports `--read-only`, and passes
`EffectExpectation::ReadOnly` into a work-item run. This is an outcome
expectation: an unchanged tree does not fail the run. It is not a capability
restriction. The permission cascade is assembled independently of that flag.
[Flag mapping](https://github.com/Arcanada-one/arcana-agent-system/blob/6df7a605e608c68e031e5d11323b29e70058c4bf/crates/cli/src/main.rs#L145-L178),
[effect expectations](https://github.com/Arcanada-one/arcana-agent-system/blob/6df7a605e608c68e031e5d11323b29e70058c4bf/crates/cli/src/effect.rs#L84-L110),
[permission composition](https://github.com/Arcanada-one/arcana-agent-system/blob/6df7a605e608c68e031e5d11323b29e70058c4bf/crates/cli/src/run.rs#L645-L700).

Two source-level acceptance gaps matter for the planned read-only assessment:

1. The work-item prompt unconditionally instructs the model to write a deliverable
   and says unchanged files fail, even if the caller selected `ReadOnly`. The
   prompt needs to reflect the declared expectation and scoped evidence sink.
   [Prompt construction](https://github.com/Arcanada-one/arcana-agent-system/blob/6df7a605e608c68e031e5d11323b29e70058c4bf/crates/cli/src/work_item.rs#L347-L392).
2. An incomplete tree measurement yields `tree_changed: null` and disables the
   `NoEffect`/missing-artifact refusal. `ReadOnly` also bypasses those refusals.
   The run can therefore report driver completion without proving the required
   artifact or proving that source files were unchanged. An independent
   acceptance check must retain unknown measurement as unknown.
   [Effect refusal](https://github.com/Arcanada-one/arcana-agent-system/blob/6df7a605e608c68e031e5d11323b29e70058c4bf/crates/cli/src/effect.rs#L240-L260),
   [run verdict](https://github.com/Arcanada-one/arcana-agent-system/blob/6df7a605e608c68e031e5d11323b29e70058c4bf/crates/cli/src/run.rs#L828-L858).

For the R1 pilot, the roadmap selects protected read-only source snapshots and
the final assessment captured by the run harness into its separately permitted
evidence sink. The agent does not acquire source-write capability. Enforce source
read-only access in tool/resource policy. The acceptance path must verify cited revision
and exact claims, retained output identity, source integrity, scope compliance,
and the owner's result criteria. The local finite assessor covers identity,
recorded effect/tool observations and protected-file criteria; it does not judge
the truth of arbitrary claims or authenticate those observations. Do not add an incidental file just to make a
generic completion heuristic pass. A receipt written by the runtime is evidence
about execution and still needs assessment against the requested result.

### A source/documentation discrepancy in the receipt

The upstream guide says `verified_against_live_endpoint` remains false. The
actual receipt builder sets it to `source.label() == "argana"`. Its implementation
therefore denotes the chosen source, not authenticated authority. Do not consume
that field as an admission or acceptance verdict. The blocked default path does
not provide evidence of a live receipt being produced.
[Guide statement](https://github.com/Arcanada-one/arcana-agent-system/blob/6df7a605e608c68e031e5d11323b29e70058c4bf/docs/how-to/run-work-item-under-kc2-contract.md#L139-L141),
[receipt implementation](https://github.com/Arcanada-one/arcana-agent-system/blob/6df7a605e608c68e031e5d11323b29e70058c4bf/crates/cli/src/receipt.rs#L181-L199).

## 6. Minimum owning-component changes and evidence

The following is an implementation work package, not a claim of completed work.
Changes belong in the owning components under their own review and release rules.
The [existing PR273 implementation](pr273-review.md) supplies a concrete reader
candidate; the work package must reconcile and verify it rather than create a
second reader in this repository.

| Gate | Minimum change or artifact | Acceptance observation |
| --- | --- | --- |
| R1.2 agreement | Confirm producer/reader/profile, canonicalizer and input domain, protected policy source, projection transformation and compatibility behavior | Producer-generated retained vectors with independently supplied expected digests; owner compatibility decision |
| R1.2 reader | Integrate existing PR273 binding under the accepted source/policy mapping; resolve schema pin, current-main compatibility and review holds | Projection-only and policy-only mutations reach their intended check and refuse; positive vectors preserve semantics |
| R1.2 native parity | Both native implementations process the same exact vector set | Defined behavior for integers, negative zero, floats, Unicode/surrogates, duplicate keys, framing, base64, extension and fallback cases |
| R1.3 authority | Trusted adapter plus authenticated subject/trust configuration in the CLI composition root | Real scoped positive evidence and negative scope/issuer/lineage/generation cases, without relying on payload claims |
| R1.3 task identity | Refuse a successful task response whose `id` differs from the requested task before using its contract/project or querying readiness | Foreign identity refuses early; matching task still reaches the later authority check; HTTP 403 remains an access refusal |
| CLI build compatibility | Align the declared Rust minimum, locked dependencies and minimum-version build check | Actual locked CLI build succeeds under the declared toolchain; a core-only success does not establish CLI compatibility |
| R1.4 scenario fit | Expectation-aware prompt and criterion-specific outcome adapter | Read-only sources remain protected; output exists and is attributable; incomplete measurement cannot yield accepted evidence |
| Receipt semantics | Reconcile guide and implementation; separate source provenance, admission and result acceptance | Source label alone never upgrades an authority or acceptance verdict |
| R2 effect boundary | Current-authority check/fence plus durable operation and recovery semantics for the actual adapters | Revoke after planning; cancel during dispatch; lose acknowledgement; restart without duplicating an unresolved mutation |

For the numeric tests, a parser rejecting an envelope is different from a
canonicalizer rejecting protected content. Record the earliest actual refusal;
construct paired inputs so a test intended to exercise projection binding does
not merely trigger a length or JSON-type error first. Name the accepted integer
domain explicitly; Python's integers and a Rust JSON number are not automatically
the same representation domain.

The local candidate check also has interpreter limits. In the observed Python
3.12.16 environment, exact integer conversion is limited to 4,300 decimal digits.
A 4,301-digit integer, even in an otherwise ignored envelope member, is refused
as `INTEGER_UNSUPPORTED` before hashing. This denotes reader capability, not
malformed JSON or a normative limit of an upstream contract. The checker does
not change the interpreter limit; native conformance must establish its own
declared domain.

## 7. Native verification handoff

In the **2 December audit**, no Rust compiler or Cargo executable was available;
that review claimed no native test result. The source declares Rust 1.88 as its minimum
and supplies a workspace lockfile. Its toolchain file selects the moving
`stable` channel, not an exact compiler release. Use the component's approved
build environment and retain the resolved compiler/Cargo versions with the run;
resolve dependencies according to its rules.
[Workspace requirements](https://github.com/Arcanada-one/arcana-agent-system/blob/6df7a605e608c68e031e5d11323b29e70058c4bf/Cargo.toml#L15-L21),
[toolchain](https://github.com/Arcanada-one/arcana-agent-system/blob/6df7a605e608c68e031e5d11323b29e70058c4bf/rust-toolchain.toml),
[lockfile](https://github.com/Arcanada-one/arcana-agent-system/blob/6df7a605e608c68e031e5d11323b29e70058c4bf/Cargo.lock).

The current source has these focused regression targets. These full command
groups remain a handoff; the narrower 3 December execution is identified below:

```bash
cargo test --locked -p arcana-core --test contract_binding --test contract_allowlist_layer --test contract_authority
cargo test --locked -p arcana-core --test capability_executor_security --test capability_cancellation
cargo test --locked -p arcana-connectors --test contract_source_contract --test fetch_contract --test muneral_contract
cargo test --locked -p arcana-agent --test run_work_item --test run_work_item_authority --test run_work_item_readiness --test run_effect
```

These existing tests cover local predicates and mock connectors. Even passing
all of them would leave the producer-generated cross-language vectors, actual
authority adapter, task-specific acceptance and R2 recovery experiments to run.
Record the exact native revisions, toolchain, commands, selected fixtures,
outcomes and limitations with the result. A synthetic positive provider or mock
HTTP server must remain visibly synthetic throughout that record.

### 3 December: executed consumer baseline

The [native harness](../../conformance/native_reader/README.md) compiles the
original core's `contract_binding` integration-test target under Rust/Cargo
1.88.0 with `--locked`, executes its **12 passing tests**, and links an observation
probe to the exact core and serde_json artifacts from that build. This is the
core integration-test feature graph, not a build or execution of the full CLI.
The recorded serde_json features include `float_roundtrip`.

The probe executes the actual `ContractDocument` deserializer and `verify` on
**40 retained raw synthetic cases**. Their outcomes are 29 byte-verification
successes, three verification refusals and eight deserialization refusals.
All declared observations match. The comparison retains 30 shared cases,
seven stricter Python-domain cases and three numeric projection-domain cases;
it asserts no universal parity. See the
[dated result](../progress/NATIVE-READER-2026-12-03.md) and
[machine evidence](../progress/native-reader-results-2026-12-03.json).

No producer is executed by this harness. The other native command groups,
cross-component profile agreement, authenticated authority integration and
accepted live task are not established by this consumer baseline. R1.1a can
close within that scope while R1.2b/R1.2c and R1.3/R1.4 remain blocked.

## 8. Existing strict-reader candidate

The main-only source inspection missed an already open implementation proposal.
[PR273](pr273-review.md) at
`00778eb61f896c4c93b0636eb34f3998e5a599d3` implements a named strict reader,
schema-byte pinning, canonical projection and `body.tools.allow` binding,
profile-route protection and typed integer capability refusals. Continue the
reader work from this candidate and its existing tests.

The [native candidate run](../../conformance/pr273_candidate/README.md) uses the
original candidate tree and lockfile with Rust/Cargo 1.89.0. Its eight core
targets pass **125 tests**, and two selected CLI targets pass **seven tests**.
The corpus comparison has 113 paired outcomes, of which four are declared
differences. It compares against checked-in producer observations; no producer
is independently executed by this run. The canonical table retains four
whole-object exclusions and seven producer-accepted integers outside the native
domain. The detailed review explains every category and the separate pin case.

Replaying the baseline's 40 raw legacy inputs gives 27 changed observations and
13 unchanged ones. All changed cases now stop at `CONTRACT_POLICY_UNBOUND`,
including the old simple positive control. Their rejection does not individually
prove that a later numeric or projection-specific check was reached. The two
remaining successful legacy cases omit the tools field or set it to null and
retain the `edit`, `grep`, `read`, `write` fallback. The strict candidate tests
provide separate valid-profile positive controls and single-defect variants.
The baseline and candidate used Rust 1.88 and 1.89 respectively; this is a
comparison of pinned builds, not an isolated single-variable experiment.

The candidate is eight commits behind current main. Its compiled normative pin
is unmerged, and the upstream graph-admission receipt remains `paused_safe`
with 33 `not_measured` entries and no exemptions. Neither the producer's actual
source-to-policy derivation nor the exact producer/persistence/HTTP chain is
accepted by these component tests. Its unavailable authority provider also
remains in place. See the [review and owner actions](pr273-review.md#8-next-owning-component-actions).

## 9. Native task identity and minimum compiler version

The [task-identity harness](../../conformance/task_identity/README.md) builds
the actual unchanged CLI at the main revision and serves three synthetic
responses from a loopback HTTP server. The paired HTTP 200 task bodies differ
only in their `id`; both carry the same contract digest and project. Every case
requests task A.

| Task response | Baseline refusal | Readiness requests for A |
| --- | --- | --- |
| HTTP 200, task A | `CONTRACT_AUTHORITY_UNAVAILABLE` | 1 |
| HTTP 200, task B | `CONTRACT_AUTHORITY_UNAVAILABLE` | 1 |
| HTTP 403 | `WORK_ITEM_UNREADABLE` | 0 |

This reproduces a task-row binding gap. The caller would use the returned row's
contract/project and later receipt identity, while readiness and admission scope
use the requested task. At this pin the later unavailable-authority refusal
prevents admission; the observation supplies no accepted foreign-task execution.
All processes exit unsuccessfully, protected files stay unchanged and no receipt
is created. There is no measured model-network counter: the missing model-token
error is an indirect continuation sentinel only.

The retained [repair patch](../../conformance/task_identity/requested-task-identity.patch)
adds a comparison immediately after the task fetch. A mismatch must return
`WORK_ITEM_IDENTITY_MISMATCH` before printing the row, binding its contract or
requesting readiness. The matching and HTTP 403 controls must keep their original
behavior. The [dated follow-up](../progress/CANDIDATE-AND-IDENTITY-2026-12-03.md)
records local patch verification separately from upstream adoption and from
the still-missing authenticated authority provider. The
[patched actual-CLI report](../../conformance/task_identity/results-guard-2026-12-03.json)
passes all three controls with zero readiness requests for the foreign row.
The exact baseline was restored after verification.

The later [native adoption package](../../conformance/task_identity/adoption/README.md)
adds a regression that fails against the original implementation, then passes
with the guard alongside the existing task/readiness suites: 18 passed and one
ignored. Formatting passes; targeted Clippy fails in unchanged dependency source.
[Draft PR #298](https://github.com/Arcanada-one/arcana-agent-system/pull/298)
publishes that exact three-file tree for owning-component review. It remains
unmerged and does not alter the main-source pin used in this review.

The unchanged full CLI build fails under the declared Rust 1.88 minimum on
Linux x86-64: locked `rustyline 18.0.1` calls `File::lock`/`lock_shared`, producing
three `E0658` errors. The [failure report](../../conformance/task_identity/build-failure-rust-1.88-2026-12-03.json)
executes zero identity cases. Those standard-library APIs are documented as
available from [Rust 1.89](https://doc.rust-lang.org/std/fs/struct.File.html#method.lock).
The same unchanged CLI builds and runs the three cases under official Rust
1.89.0. A declared-minimum update or a compatible dependency choice, followed by
a minimum-version CLI build check, belongs to the owning component. The earlier
core-only Rust 1.88 success remains valid within its narrower feature graph.


## 10. Native read-only behavior and finite result criteria

The [eleven-case native probe](../../conformance/read_only/README.md) links the
unchanged main CLI library under Rust/Cargo 1.89.0 with its original lockfile.
Only the model connector is scripted; the driver, capability cascade, built-in
tools, audit path, snapshots and verdict are the actual implementation. All
eleven declared observations match, and all seven original `run_effect` tests
pass. The probe neither enters the admitted work-item path nor supplies a grant.

`ReadOnly` completes after both a direct write and a confined-shell write to the
declared protected file. The latter leaves the native `writes` list empty while
its actual tool ledger records `bash` and its tree/protected-file hashes show the
change. Both effect expectations also complete when a real non-UTF-8 fixture
filename makes both snapshots incomplete. The protected file remains present
and independently unchanged in those incomplete cases. A synthetic explicit
read/grep binding permits a read and denies write, bash and edit before execution;
that is allowlist mechanism evidence, not accepted source-to-policy derivation.

The [finite result assessor](../../examples/read-only-acceptance/README.md)
keeps these native observations separate from its own `satisfied`, `refused` and
`unmeasured` criterion verdicts. Its independent criteria identify expected
output bytes, protected baseline hashes, source/manifest pins and allowed
executed tools. It preserves unknown measurement and refuses known violations,
including changed sources even if the driver reports completion. The assessor
cannot turn a caller-supplied report into authenticated provenance, establish
preventive enforcement, accept semantic claims or grant task authority.

The [scenario review](read-only-acceptance.md) records the remaining prompt,
output-capture and evidence-sink work. In particular, the private work-item prompt
and receipt writes after the effect snapshot remain source-reviewed boundaries;
the public component probe does not execute them. Preserve the intended legacy
meaning of `ReadOnly` while integrating the selected task's explicit criteria.

## 11. Prompt/output proposal and native retention evidence

The [4 December result](../progress/READ-ONLY-OUTPUT-2026-12-04.md) advances that
boundary with [draft PR299](https://github.com/Arcanada-one/arcana-agent-system/pull/299).
The actual work-item and driver prompts now depend on effect expectation in
the proposal. An opt-in external capture retains exact final text and unchanged
receipt/trace schemas, then publishes a local index. The measured native corpus
passes 73 tests with one existing ignored test and a formatting pass. The
retained local library/tests Clippy report fails in unchanged `usage.rs` and
does not clear the binary target. Remote CI subsequently found a `main`
line-limit diagnostic; the private-helper fix and updated tree were remeasured.
The linked result preserves both CI observations and remaining admission gates.

Three actual runtime compositions verify retained output, repeat-capture
separation, receipt/trace links and the declared protected source after full
capture. The positive runtime components use a scripted connector; the actual
CLI still refuses at unavailable authority. The private persistence seam is
exercised separately with absent/blank and failure controls. These observations
close neither producer/profile agreement nor the actual admitted-task gate.

The complete measured tree is published, not merged. The bounded connection
to explicit criteria is recorded below; effective policy, production intake and
reconciliation with the reader/identity candidates remain owning-component
work. [The retained corpus](../../conformance/read_only_output/README.md)
names exact source, executable and report identities and provides reproduction
instructions.

## 12. Finite criteria over actual capture files

The [capture assessor](../../examples/read-only-capture/README.md) reads the
four fixed retained files, the explicitly selected audit bytes and the existing
native report. It does not rerun Rust. The two successful native captures share
task, timestamp and legacy trace identities, including identical receipt bytes;
selection therefore joins a unique capture ID and exact index bytes to the
native observation and its retained raw output.

Artifact hashes, native outcomes, receipt/trace context and per-invocation audit
events must agree. Native snapshot completeness is derived only under the
pinned implementation's digest/null semantics. Protected-source observations
must name the after-retention scope; a pre-retention snapshot cannot replace
them. Expected answers and protected bytes come from separately declared
pre-execution test literals. Known violations take precedence over missing or
unsupported evidence; unexecuted checks cannot be reported as satisfied.

The index remains a local correlation record. A final sync failure can leave
it present. The supported successful native test observes component capture
completion, without proving an admitted CLI exit, crash durability or trusted
issuer. The reader does not follow historical paths from the captured records.

The [dated result](../progress/CAPTURE-ACCEPTANCE-2026-12-04.md) records CLI
assessments and regression evidence separately from the earlier native tests.
This is a bounded reader of the published corpus, not arbitrary production
intake. The [source/admission refresh](capture-acceptance-source-review.md)
retains the open producer, authority, policy and adoption gates. The newer
Custodium programme informs independent evaluation and full-chain accounting;
its proposed targets supply no measured production result or authority grant.


## 13. Capture-owned audit proposal

The [4 December audit/policy review](capture-audit-plan.md) distinguishes the
previous production shared-log offset from the private initialized log used by
the old native fixture. An absent shared log gave no measured starting offset;
a present offset alone did not separate concurrent writers or reused invocation
IDs. This was a source-level risk, not evidence that an old capture was actually
contaminated. The new red control invokes the previous capture preparation and
observes the missing private audit before execution; it does not admit a task.

The [new component result](../progress/CAPTURE-AUDIT-2026-12-04.md) routes selected
captures through their own initialized audit directory. After the executor
closes its writer, the producer retains exact bounded bytes as `audit.jsonl`
and derives the trace from the same snapshot. Local index v2 binds its origin,
length and digest; receipt and trace v1 representations are unchanged.
Decision/result ordering, unique positive IDs and matching tools are checked.
An unmatched decision may retain interruption evidence, without inventing a
result or improving its capability witness. This is not a full intake schema.

The exact published tree passes 95 native tests, including 14 legacy trace
tests, with one existing ignored test and a formatting pass. The retained
[corpus](../../conformance/capture_audit/README.md) includes the baseline failure,
compile/prose failures, the successful intermediate tree and both scoped lint
observations. The final scoped Clippy failure is limited to two diagnostics in
unchanged `usage.rs`; it does not clear full workspace CI. Remote CI and owner
admission are recorded separately.

The [old finite reader](../../examples/read-only-capture/README.md) remains
pinned to its index-v1 source profile. The separately measured v2 reader is
described below.
Accepted policy provenance, the admitted readable snapshot, trusted attempt
association, authenticated task-run authority, owner adoption and actual task
acceptance remain open as declared in the [roadmap](../../ROADMAP.md).

## 14. Explicit finite v2 reader

The [v2 reader result](../progress/CAPTURE-V2-2026-12-04.md) assesses the existing
five-file native corpus with a named profile and independent answer/source
criteria. It binds the fixed retained audit to the index descriptor, original
native bytes, trace parent and capture identity, then checks individual
invocations and post-retention protected sources. It uses the actual nested
candidate report without converting it into the older report shape.

Profile selection is explicit. An external audit argument cannot replace the
v2-owned file. Missing policy evidence does not become an empty measured
allowlist; known output, source and tool violations survive malformed companion
data. The [profile documentation](../../examples/capture-owned-audit/README.md)
declares the narrower parser/resource domain and the unassessed authority,
provenance, delivery, recovery and semantic-acceptance obligations.

Both the old v1 and new v2 corpus produce two satisfied finite assessments and
one expected `NoEffect` refusal. All 137 Python tests pass. These checks do not
rerun Rust or establish upstream adoption. The
[current source/CI review](capture-v2-source-review.md) separately records the
new PR299 lint/platform failures and remaining dependency/admission failures.
Correct those owning-component issues and retain evidence for the resulting
exact producer tree before extending the reader's pins.

## 15. Test integration on the repaired producer tree

The [corrective result](../progress/CAPTURE-CI-2026-12-04.md) addresses PR299's
three new empty-assertion diagnostics and its audit test's physical placement
under the spawn scanner. The existing environment checker then exposed an
undeclared test-child marker; its measured failure and corrected declaration
are retained. The scanner, allowlists and check policies are unchanged.

The [new exact-tree measurement](../../conformance/capture_ci/README.md) uses
official Rust 1.100.1 and the original locked dependency set. The earlier 95
native capture controls and all four spawn-gate tests pass, with one existing
ignored readiness test. Formatting, workspace all-target Clippy and environment
declarations pass. Both phases restore exact main source bytes, modes and the
index. Cargo manifest warnings and an existing unresolved dynamic environment
read remain recorded; successful commands do not establish universal coverage.

The [source/CI review](capture-ci-source-review.md) records the published draft
and remote workflow outcomes separately, including actual checkout identity.
The finite v1/v2 readers remain pinned to their previously measured corpora.
A test-only repair does not justify rewriting those source pins. The fresh
native report is separate evidence, without a new finite intake profile.

Dependency remediation, legitimate exact-range change admission, producer
agreement, current task authority, effective policy and owner adoption remain
open. The caller's non-required graph-admission rollout must not be described
as verified branch-protection enforcement. Passing a component check also does
not prove authenticated provenance, task-attempt association, successful CLI
delivery or fresh-session recovery.
