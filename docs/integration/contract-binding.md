# Inspecting the current KC2 contract reader

**Reviewed: 1 December 2026. Roadmap step: R1.1.** This is a bounded inspection
of an existing consumer's byte-integrity behavior. It does not define a new
Knowledge Contract serialization, implement task admission, or run an agent.
See the [roadmap](../../ROADMAP.md), [Knowledge Contract design](../KNOWLEDGE-CONTRACT.md)
and public source inventory [S02](../EVIDENCE.md#s02) / [S03](../EVIDENCE.md#s03).

The local [inspector](../../scripts/inspect_kc2_binding.py) reads a supplied JSON
artifact and an independently supplied expected digest. Its purpose is to make
the current reader's integrity boundary and unresolved policy/projection binding
visible before attempting a live integration. It makes no network calls, accepts
no service credentials and invokes no model or tool from the inspected document.

## 1. Reader identity and evidence scope

The supported source snapshot is **Arcanada Agent System
`6df7a605e608c68e031e5d11323b29e70058c4bf`**. The principal source is
[`crates/core/src/contract.rs`](https://github.com/Arcanada-one/arcana-agent-system/blob/6df7a605e608c68e031e5d11323b29e70058c4bf/crates/core/src/contract.rs),
especially `ContractDocument`, `projection_text`, `verify` and `preimage_of`.
The script's reader metadata identifies this finite supported revision. It does
not infer compatibility with another revision from a similar name or payload.
The optional `--reader-revision` selects a supported reader snapshot; it is not
an assertion of producer identity or authenticated provenance.

The inspector is an independently written Python implementation of a bounded
interpretation of that source. Its checks and synthetic fixtures are **not a
rerun of the native Rust implementation**. It uses a conservative JSON input
subset and its own input validation; it does not claim complete equivalence to
Serde deserialization, every malformed JSON case, or Rust's display formatting.
Current behavior must be reassessed before adding another supported revision.

**3 December native follow-up:** the separate
[consumer harness](../../conformance/native_reader/README.md) now executes the
actual pinned core. Its [40 retained cases](../progress/NATIVE-READER-2026-12-03.md)
measure numeric rendering, duplicate handling and positional struct inputs that
this inspector does not claim to reproduce. The Python diagnostic's scope and
conservative input domain are unchanged.

The public consumer describes a producer response shape, but inspecting that
consumer does not independently establish the producer's current implementation,
its deployed output or an accepted producer/reader profile agreement. The
Knowledge Contract snapshot **`54c0a2279304f9f388aab80b309ee5df1162b330`** supplies
the conceptual and bounded-profile context, not a substitute producer for this
task-contract shape. Its existing
[exchange validator](https://github.com/Arcanada-one/knowledge-contract/blob/54c0a2279304f9f388aab80b309ee5df1162b330/tools/check_contract_profile.py)
dispatches observation, dependency-change and profile-advertisement records.
Those record families do not make an arbitrary `ContractDocument` a conformant
full task contract.

## 2. What the consumer verifies

`verify(expected, document)` first requires `expected` to be `sha256:` followed
by exactly 64 lowercase hexadecimal digits. It does not trim or normalize that
value. The expected digest comes from the work item in the native path; the
document's own `digest` is not the comparison authority. The inspector therefore
requires `--expected-digest` separately from the document.
[Digest format and computation](https://github.com/Arcanada-one/arcana-agent-system/blob/6df7a605e608c68e031e5d11323b29e70058c4bf/crates/core/src/contract.rs#L49-L95),
[`verify`](https://github.com/Arcanada-one/arcana-agent-system/blob/6df7a605e608c68e031e5d11323b29e70058c4bf/crates/core/src/contract.rs#L379-L407).

The reader selects the first available nonempty preimage in this order:

| Priority | Source | Bytes hashed |
| --- | --- | --- |
| 1 | `canonical.bytes_b64` | The bytes decoded with the reader's standard base64 engine |
| 2 | `canonical_bytes` | The UTF-8 bytes of that string |
| 3 | A string-valued `projection` | The UTF-8 bytes of that string |

Missing, null or empty optional strings do not select a route. A selected,
nonempty but invalid base64 value causes refusal; the reader does not recover
by trying a lower-priority field. A selected preimage with a mismatching digest
also causes refusal. Whitespace in a nonempty string is content, not an empty
value. An object-valued projection is never serialized as a guessed preimage.
If no route supplies bytes, the document is unverifiable.
[`preimage_of`](https://github.com/Arcanada-one/arcana-agent-system/blob/6df7a605e608c68e031e5d11323b29e70058c4bf/crates/core/src/contract.rs#L434-L477).

The reader hashes the selected bytes directly. It does not reproduce a
producer's canonicalizer or validate the declared `canonical.rule` or
`canonical.length` against those bytes. These fields still have declared Rust
types when a source deserializes the document. A well-typed declaration is not
proof of its content. Revision, snapshot and pin-status metadata likewise do not
authenticate a producer or establish current admission.
[`CanonicalBlock` and `Kc2Block`](https://github.com/Arcanada-one/arcana-agent-system/blob/6df7a605e608c68e031e5d11323b29e70058c4bf/crates/core/src/contract.rs#L106-L135).

### Core verification and file transport differ

The core `verify` function uses the external expected digest, irrespective of
the document's claimed digest. The native `FileContractSource` first checks that
the document's `digest` equals the requested digest and otherwise returns
`CONTRACT_NOT_FOUND`. Both HTTP and file sources deserialize a `ContractDocument`;
invalid typed fields can fail before core verification. The local inspector
describes core byte selection and policy extraction, not the complete native
file or HTTP transport path.
[`ArganaContractClient::fetch`](https://github.com/Arcanada-one/arcana-agent-system/blob/6df7a605e608c68e031e5d11323b29e70058c4bf/crates/connectors/src/contract_source.rs#L97-L137),
[`FileContractSource::fetch`](https://github.com/Arcanada-one/arcana-agent-system/blob/6df7a605e608c68e031e5d11323b29e70058c4bf/crates/connectors/src/contract_source.rs#L169-L185).

## 3. What remains outside that integrity check

After the hash comparison succeeds, the reader obtains its tool list from the
**top-level `tools` field**, independently of the selected preimage. For the
ordinary object-shaped JSON inputs documented here:

| Input | Consumer's effective allowlist | Recorded source |
| --- | --- | --- |
| `tools` absent or `null` | `read`, `grep`, `write`, `edit` | `default-no-shell` |
| `tools: {}` or an object with no `allow` | Empty | `contract` |
| `tools: {"allow": []}` | Empty | `contract` |
| `tools: {"allow": ["read", "read", "grep"]}` | Unique names `grep`, `read` | `contract` |

`allow` is a vector of strings: null or incorrectly typed members are not a
valid instance of that field. Names are not trimmed, normalized or checked
against a tool registry in `verify`; a sorted set removes duplicates. The
reader does not extract `projection.body.tools`, infer permission from prose,
or parse its canonical bytes into an enforcement policy. The observed default
includes write-capable names and must not be described as a read-only policy.
[`ContractTools` and default](https://github.com/Arcanada-one/arcana-agent-system/blob/6df7a605e608c68e031e5d11323b29e70058c4bf/crates/core/src/contract.rs#L55-L104),
[allowlist extraction](https://github.com/Arcanada-one/arcana-agent-system/blob/6df7a605e608c68e031e5d11323b29e70058c4bf/crates/core/src/contract.rs#L409-L430).

The model-facing projection is obtained separately: missing/null becomes an
empty string, a string is preserved, and another JSON value is rendered as JSON
text. When `projection` itself supplies the selected preimage, those string
bytes are hashed. When either canonical route supplies it, `verify` does not
check that the projection corresponds to those bytes.
[`projection_text`](https://github.com/Arcanada-one/arcana-agent-system/blob/6df7a605e608c68e031e5d11323b29e70058c4bf/crates/core/src/contract.rs#L174-L186),
[binding construction](https://github.com/Arcanada-one/arcana-agent-system/blob/6df7a605e608c68e031e5d11323b29e70058c4bf/crates/core/src/contract.rs#L423-L430).

Consequently, an unchanged canonical preimage can pass the same digest check
while the envelope supplies a different projection or top-level tool list.
This is a source-derived integrity/interpretation gap to resolve under an
explicit producer/reader agreement. It is not evidence that the current shipped
task path admits such a run: its separate authority gate remains unavailable.
Even byte equality between a text projection and a canonical string would not
establish the meaning or authenticity of a tool policy.

## 4. Run the local inspection

From the repository root, with Python 3.10 or later:

```bash
python3 scripts/inspect_kc2_binding.py \
  --document /path/to/contract.json \
  --expected-digest 'sha256:<64 lowercase hexadecimal digits>'
```

Supply the actual expected digest from an independently identified work item or
test input. Copying `document.digest` as the only basis for the expected value
would test self-consistency rather than the requested artifact's identity.
An optional `--reader-revision` can explicitly name the supported full commit
above. Unsupported revisions must not be treated as compatible.

The CLI accepts a local regular file, limited to 1 MiB and 64 JSON nesting
levels. It refuses duplicate keys, non-finite numbers, invalid UTF-8 and unpaired
Unicode surrogates. These conservative input restrictions belong to this
inspector; they do not define a new KC profile or reproduce every Serde case.
The report omits contract prose and file paths, but includes effective tool
names and digest values. Review those fields before publishing a real report.

Exit **0** means the bounded integrity inspection completed with a matching
digest. It is not a ready-to-run result. Exit **2** reports a refused input or
digest mismatch. The report identifies integrity and interpretation limits; it
does not establish task readiness, authenticated authority, live delivery or
acceptance of a completed task.

`source_digest_match` separately compares the response's declared `digest` with
the supplied expectation. A failed declaration match can accompany a successful
core byte inspection; `FileContractSource` rejects that mismatch. Therefore
exit 0 must never be used as a substitute for file-loader admission.

### Synthetic example

The repository also includes [three ready-to-run fixtures](../../examples/contract-inspection/README.md)
and a [recorded component result](../progress/R1.1-2026-12-01.md).

The following creates a temporary, explicitly synthetic document and computes
the expected digest separately. It contacts no service and grants no tool
capability. The words and tool names are example data only.

```python
import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path

content = "read-only assessment"
expected = "sha256:" + hashlib.sha256(content.encode("utf-8")).hexdigest()
document = {
    "digest": expected,
    "canonical_bytes": content,
    "projection": content,
    "tools": {"allow": ["read"]},
}
with tempfile.TemporaryDirectory() as directory:
    path = Path(directory) / "synthetic-contract.json"
    path.write_text(json.dumps(document), encoding="utf-8")
    result = subprocess.run([
        sys.executable, "scripts/inspect_kc2_binding.py",
        "--document", str(path), "--expected-digest", expected,
    ], check=False)
    raise SystemExit(result.returncode)
```

The local [test suite](../../tests/test_inspect_kc2_binding.py) checks the
inspector's supported behavior and adverse inputs. Treat its outcomes as
evidence about this Python tool. Native upstream test declarations provide
separate source evidence:

| Native test | What its source asserts |
| --- | --- |
| `digest_mismatch_is_refused` | Another preimage cannot bind to the requested digest |
| `canonical_bytes_are_preferred_over_the_projection` | A different model-facing rendering can accompany verified canonical bytes |
| `an_object_projection_is_never_hashed_on_a_guess` | An object projection without supplied preimage is refused |
| `the_argana_response_shape_verifies_off_canonical_bytes_b64` | A synthetic response-shaped document selects decoded bytes |
| `an_explicit_empty_allowlist_admits_no_tools` | Explicit empty differs from the absent-tool fallback |

These tests are in pinned
[`crates/core/tests/contract_binding.rs`](https://github.com/Arcanada-one/arcana-agent-system/blob/6df7a605e608c68e031e5d11323b29e70058c4bf/crates/core/tests/contract_binding.rs).
They were inspected as source for the 1 December step. The 3 December follow-up
executes the 12-test `contract_binding` target; it does not execute
`contract_authority` or a live task.
In a matching upstream checkout with its Rust toolchain available, the bounded
native verification command is:

```bash
cargo test --locked -p arcana-core --test contract_binding --test contract_authority
```

## 5. Next acceptance gates

### R1.2: agree and verify the actual profile binding

The next integration step needs an explicit agreement for the actual producer
and reader. It must identify their revisions, the supported representation and
canonicalization rule, the source of the expected digest, the relationship of
the model projection to protected content, and the exact source and interpretation
of enforcement policy. Missing, null, empty and unsupported policy inputs need
defined behavior; the current fallback cannot become an ecosystem-wide default
by accident.

Acceptance requires a producer artifact and native consumer checks bound to
those revisions. Adverse cases must alter projection or policy without updating
the protected identity and demonstrate the agreed rejection or an explicitly
verified transformation. Compatibility decisions must expose migration losses
and unsupported mandatory semantics. This repository's inspector can reveal a
gap; it cannot supply agreement by inventing a profile name or advertising
support on another component's behalf.

### R1.3: establish task-run authority independently

The inspected native CLI binds the digest, checks task dependency readiness,
then calls `admit_then` with `UnavailableContractAuthority`. That provider
always returns `CONTRACT_AUTHORITY_UNAVAILABLE`, before the admitted continuation
constructs the model client. Passing R1.1 or agreeing R1.2 does not replace this
gate.
[`work_item::run_async`](https://github.com/Arcanada-one/arcana-agent-system/blob/6df7a605e608c68e031e5d11323b29e70058c4bf/crates/cli/src/work_item.rs#L86-L139),
[`UnavailableContractAuthority`](https://github.com/Arcanada-one/arcana-agent-system/blob/6df7a605e608c68e031e5d11323b29e70058c4bf/crates/core/src/contract_authority.rs#L90-L115).

A purpose-correct trusted adapter must authenticate the digest and
task/project/subject scope, establish issuer standing and independence, and
obtain current generation/revocation state from the relevant authority domain.
Synthetic proof objects test predicates only. The current admission port also
does not implement an effect-time revocation fence or a transferable execution
lease.
[Authority boundary and qualification](https://github.com/Arcanada-one/arcana-agent-system/blob/6df7a605e608c68e031e5d11323b29e70058c4bf/crates/core/src/contract_authority.rs#L1-L219).

Only after the required profile and authority evidence exists can **R1.4** claim
an accepted live read-only task. Recovery, parallel execution and adaptive
orchestration remain later roadmap stages; a successful local digest inspection
does not advance those stages by implication.
