# Runtime conformance and task acceptance

**Source review: 2 December 2026; native consumer follow-up: 3 December 2026.**
**Status:** consumer component behavior measured; producer/reader conformance
and live task acceptance remain open.

This document records the completed public-consumer source review and remaining
integration requirements behind R1.2–R1.4 and R2. It complements the
[producer/reader agreement](producer-reader-agreement.md),
[current reader inspection](contract-binding.md), and [roadmap](../../ROADMAP.md).
The requirements below belong to this reference design. They do not change an
upstream protocol or constitute acceptance by its owners.

## 1. Exact inspected revisions

Both repositories were public and their `main` heads were rechecked on
2 December 2026:

| Component | Commit | What was inspected |
| --- | --- | --- |
| Agent System | `6df7a605e608c68e031e5d11323b29e70058c4bf` | Contract types, HTTP/file readers, tool policy, work-item admission, capability execution, outcome measurement, receipts and selected tests |
| Knowledge Contract | `54c0a2279304f9f388aab80b309ee5df1162b330` | The diagnostic canonical-half reader used by the existing agreement draft |

The existing [evidence register](../EVIDENCE.md#s03) remains the broader source
inventory. All implementation statements here concern these pinned sources.
Source inspection did not execute their Rust tests, contact a live producer,
authenticate a task-run grant or observe a deployment.
The [3 December follow-up](../progress/NATIVE-READER-2026-12-03.md) adds native
core execution at the same source pin; its scope is recorded in section 7.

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
read-only access in tool/resource policy. The checker must verify cited revision
and exact claims, retained output identity, source integrity, scope compliance,
and the owner's result criteria. Do not add an incidental file just to make a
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

| Gate | Minimum change or artifact | Acceptance observation |
| --- | --- | --- |
| R1.2 agreement | Confirm producer/reader/profile, canonicalizer and input domain, protected policy source, projection transformation and compatibility behavior | Producer-generated retained vectors with independently supplied expected digests; owner compatibility decision |
| R1.2 reader | Bind model projection and effective policy to verified content; reject conflicting mirrors and unsupported mandatory constraints | Projection-only and policy-only mutations reach their intended check and refuse; positive vectors preserve semantics |
| R1.2 native parity | Both native implementations process the same exact vector set | Defined behavior for integers, negative zero, floats, Unicode/surrogates, duplicate keys, framing, base64, extension and fallback cases |
| R1.3 authority | Trusted adapter plus authenticated subject/trust configuration in the CLI composition root | Real scoped positive evidence and negative scope/issuer/lineage/generation cases, without relying on payload claims |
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
