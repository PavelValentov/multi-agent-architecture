# Producer/reader agreement for the existing contract response

**Status: DRAFT — not accepted. Created: 1 December 2026. Reviewed: 3 December 2026. Roadmap: R1.2.**

This proposal binds an existing contract response's model projection and
enforcement policy to its verified content. It defines the decisions and evidence
needed for a particular producer/reader pair. It introduces no universal
Knowledge Contract schema, declares no upstream compatibility and grants no
execution authority. See the [roadmap](../../ROADMAP.md) and the
[current reader inspection](contract-binding.md).

R1.2 design proceeds independently of **R1.3 task-run authority**. An agreed
representation can be checked without a live grant. Conversely, authority
cannot repair an ambiguous or unbound interpretation of contract content.

## 1. Public evidence and its limits

| Source | Established here | Limit |
| --- | --- | --- |
| Agent System `6df7a605e608c68e031e5d11323b29e70058c4bf` | Consumer types, byte-selection order, independent projection/tool extraction and response-shaped mock tests | This public evidence set supplies no accepted producer agreement or current deployment observation |
| Knowledge Contract `54c0a2279304f9f388aab80b309ee5df1162b330` | A diagnostic reader's precise canonical-half checks and synthetic stored-record fixtures | These do not establish a producer release or accepted task-response agreement |
| This document | A proposed binding and acceptance procedure | No owner acceptance, native conformance result or composed integration result |

The relevant public sources are the consumer's
[`ContractDocument` and `verify`](https://github.com/Arcanada-one/arcana-agent-system/blob/6df7a605e608c68e031e5d11323b29e70058c4bf/crates/core/src/contract.rs),
its [connector test](https://github.com/Arcanada-one/arcana-agent-system/blob/6df7a605e608c68e031e5d11323b29e70058c4bf/crates/connectors/tests/contract_source_contract.rs#L116-L147),
and KC's [diagnostic checker](https://github.com/Arcanada-one/knowledge-contract/blob/54c0a2279304f9f388aab80b309ee5df1162b330/tools/check_kc_admission_observation.py#L412-L454).
The connector test uses a mock HTTP server. Its name does not make it a live
producer observation. The wider source inventory is in
[S02](../EVIDENCE.md#s02) and [S03](../EVIDENCE.md#s03).

## 2. Keep the two existing representations distinct

The consumer describes an HTTP response addressed by digest. The diagnostic
checker describes a stored record. Their relationship is a required agreement,
not an established identity between two schemas.

| Concern | Consumer's response shape | Diagnostic stored-record shape |
| --- | --- | --- |
| Content digest | `digest` | `digest` under `ArganaContractRecord/v1` |
| Protected bytes | Combined preimage in `canonical.bytes_b64` | Separate `canonical.body_b64` and `canonical.closure_manifest_b64` |
| Model projection | `projection`, described as `{body, closure_manifest}` | The checked halves provide structured content; a response projection is not established by the diagnostic check |
| Tool policy | Optional top-level `tools` read independently by the consumer | No verified policy-to-response mapping established by the inspected diagnostic code |
| Other metadata | Canonical rule/length and KC revision/snapshot information | Request, verdict, obligations and stored-time fields checked for observation consistency |

The first column describes accepted consumer fields, not a complete producer
schema. In particular, the consumer has fallbacks and optional fields documented
in [R1.1](contract-binding.md). The public
[stored-record fixture generator](https://github.com/Arcanada-one/knowledge-contract/blob/54c0a2279304f9f388aab80b309ee5df1162b330/tools/kc_admission_observation_fixture.py#L38-L65)
constructs synthetic examples. Its
[fixture documentation](https://github.com/Arcanada-one/knowledge-contract/blob/54c0a2279304f9f388aab80b309ee5df1162b330/schemas/fixtures/kc-admission-observation/README.md)
explicitly separates them from native observations and identifies the
digest-named stored metadata as mutable. A sampled matching hash is not an
immutable admission event.

## 3. Canonicalization candidate from existing public code

The consumer describes the digest as SHA-256 over the concatenation of canonical
body and canonical closure manifest. KC's diagnostic reader makes a narrower
rule executable: each decoded half must be a JSON object, contain no floating
point values, and exactly match compact JSON serialization with sorted keys and
ASCII escaping. It concatenates the validated halves in body-then-manifest order
without an inserted separator.
[`_canonical_half` and `_verify_argana`](https://github.com/Arcanada-one/knowledge-contract/blob/54c0a2279304f9f388aab80b309ee5df1162b330/tools/check_kc_admission_observation.py#L412-L454).

The [strict JSON loader](https://github.com/Arcanada-one/knowledge-contract/blob/54c0a2279304f9f388aab80b309ee5df1162b330/tools/check_book_package.py#L140-L167)
rejects duplicate members, nonfinite numbers and isolated Unicode surrogates.
This is a specific published procedure, **not an RFC 8785/JCS conformance claim**.
This public diagnostic evidence alone does not establish exact compatibility
with the selected response producer and native consumer.

The agreement must pin that producer's actual canonicalizer and accepted input
domain. Cross-language numeric limits remain open: a Python integer and a
number decoded by another language need not preserve the same domain or value.
Integer bounds, exponent spellings, negative zero, key ordering, Unicode escaping
and normalization behavior need explicit decisions and vectors. Substituting
another serializer because its output looks similar is insufficient.

The [3 December consumer execution](../progress/NATIVE-READER-2026-12-03.md#3-native-outcomes)
now supplies concrete adverse observations: `18446744073709551616` and
`18446744073709551617` yield the same native projection text, while the Python
checker preserves the distinct integers. The current native reader also accepts
some positional struct sequences and projection duplicates excluded by the local
inspector. The agreement must specify a lossless numeric domain and allowed
envelope shapes; passing the two implementations' byte checks is insufficient
to establish identical interpretation.

## 4. Proposed binding rules

The following requirements are **proposals for the agreed path**, not statements
of current upstream behavior.

### Identity and byte route

Pin the producer revision/build, reader revision, canonicalizer and supported
representation in the integration configuration and acceptance record. A field
inside the untrusted response cannot select arbitrary verification semantics.
Obtain the expected digest independently of the response's own digest claim.

For the legacy combined-preimage path described here, require the confirmed
canonical bytes. Missing, malformed or mismatching bytes refuse that path rather
than falling back to a weaker representation. Existing text-preimage compatibility
paths remain a separate, explicitly scoped decision. Validate the agreed rule
and length metadata where supplied; neither substitutes for hashing the bytes.

The owner agreement may instead select a different named native representation.
The hashed body/manifest concatenation and a full serialized contract need not
be the same bytes or contain the same fields. If the selected profile requires
the original full object, retain and validate that object under its pinned
reader; do not manufacture missing root fields, profile markers or issuance
evidence by rebuilding it from the two halves. Record the full-object validation
and the digest-preimage validation as distinct checks. This is a representation
requirement, not a declaration that a particular producer format is supported.

### Projection binding

The adapter must recover the body and closure manifest from the verified bytes
using the agreed encoding and boundary rules. It must then either derive the
model projection from those recovered objects or verify that the supplied
projection is exactly the agreed transformation. A conflicting envelope
projection must be refused.

For the described concatenation, parsing needs to establish exactly the two
expected objects and reject extra material or ambiguous inputs. That requirement
does not authorize guessing that arbitrary preimage bytes are JSON. If the
confirmed format cannot be interpreted, the affected use remains unsupported.
Formatting may change under a declared renderer; protected content, constraints
and mandatory relationships may not disappear as an undocumented transformation.

### Policy binding

Producer and reader owners must identify the actual protected source of tool
policy and its mapping to reader capabilities. This draft does **not** assume
that source is `body.tools`: the inspected public evidence has not established
that meaning or location.

Derive effective policy from verified content under the agreed mapping. If the
response also carries a top-level tool list, treat it as a projection to verify
against that derivation, not an independent instruction. Tool-name equality
alone cannot preserve resource restrictions or other mandatory constraints that
the target runtime cannot express. Unsupported constraint-bearing semantics
block the affected use.

The proposed treatment of policy inputs is deliberately explicit:

| Policy input under the agreed mapping | Proposed outcome |
| --- | --- |
| Missing | Policy unavailable; refuse policy-dependent execution |
| Null | No affirmative policy; refuse policy-dependent execution |
| Object without the required allowlist member | Incomplete policy; refuse |
| Explicit valid empty allowlist | No tools selected by this contract policy |
| Explicit valid nonempty allowlist | Apply only the verified mapped names and constraints; check authority separately |
| Wrong types, unknown mandatory semantics or conflicting mirrors | Refuse the affected use with an identified reason |

These rules differ from the current consumer's absent-tool fallback. Adoption
therefore requires an explicit compatibility decision and reader revision; it
must not silently reinterpret legacy documents. A contract policy remains a
constraint on execution, not an authenticated grant.

## 5. Acceptance vectors

Publishable vectors must identify their origin, exact bytes, independent expected
digest, producer/reader revisions and expected verdict. Synthetic cases remain
labeled synthetic. Include producer-generated positive vectors and adverse
mutations that reach the intended check instead of failing an unrelated parser.

| Vector family | Required distinction |
| --- | --- |
| Minimal and structured positive cases | Body and manifest decode, concatenate and project consistently |
| Body or manifest mutation | Changed protected bytes cannot retain the previous expected digest |
| Projection-only mutation | Matching canonical bytes cannot accompany a conflicting model projection |
| Policy-only mutation | A changed top-level list cannot override the verified policy |
| Missing/null/empty/malformed policy | Each produces its agreed outcome; no accidental write-capable fallback |
| Unicode and escaped keys | Ordering, escaping, normalization and duplicate decoded keys have defined outcomes |
| Numeric boundaries | Accepted integer bounds are lossless in both implementations; disallowed forms refuse |
| Framing and encoding | Extra JSON values, trailing material, invalid UTF-8/base64 and malformed halves refuse |
| Rule, length and revision mismatch | Unsupported or contradictory metadata cannot select another interpretation |
| Extensions and capability mapping | Unknown mandatory constraints and unsupported tool/resource semantics remain visible |

## 6. Evidence gates and open decisions

| Gate | Evidence required | Current status |
| --- | --- | --- |
| Source-backed draft | Exact consumer behavior and relevant diagnostic rules identified | Documented here |
| Consumer characterization | Pinned actual consumer executes retained synthetic raw inputs with recorded parser, verification and accessor observations | [R1.1a component result](../progress/NATIVE-READER-2026-12-03.md); preparation only |
| Owner agreement | Producer revision, actual canonicalizer, policy source, transformations and compatibility decisions confirmed by the responsible owners | Open |
| Native conformance | Actual producer and native consumer process the same retained vectors, including adverse cases | Not established by this draft |
| Integrated delivery | A particular task receives the agreed bytes/projection with traceable reader evidence | Not established by this draft |
| Authorized accepted task | Independent current authority plus criterion-specific evidence for the delivered result | R1.3/R1.4; separate from representation agreement |

The next required producer evidence is a publishable response/record mapping,
canonicalizer identity and domain, tool-policy definition, and reproducible
producer-generated vectors. The next reader evidence is an implementation that
binds projection and policy to the verified content under those decisions.

The local inspector and its Python tests can expose the current gap. They cannot
accept the agreement for upstream owners or replace native conformance. Missing
live authority does not prevent completing this design or its representation
tests; it does prevent treating their success as permission to run a live task.

The native consumer-only corpus does not change that boundary. Cross-component
acceptance still requires the **actual producer and reader** to process the same
retained vectors under the owner-accepted representation and protected policy
mapping. The current consumer's successful projection/policy mutation cases
document the gap to fix; they are not the desired acceptance behavior of the
future binding.
