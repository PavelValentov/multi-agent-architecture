# Native consumer characterization

**Date: 3 December 2026. Base: `f653944e93699665b77e70c1d3a6767d91dfdd38`.**
**Evidence:** execution of the pinned public Rust core, retained synthetic raw
vectors, comparison with the local Python inspector and source inspection.
This is consumer component evidence. Producer/reader agreement, task authority
and an accepted integrated task remain open.

## 1. Result and roadmap effect

R1.1a is accepted as an executable native baseline alongside the previously accepted Python
diagnostics. The harness compiles the **actual upstream `arcana-core` crate**
with its original lockfile and links a small observation probe to the exact
libraries built by Cargo. It does not copy the reader module or implement a
second native verifier.

The retained [machine report](native-reader-results-2026-12-03.json),
[raw corpus and manifest](../../conformance/native_reader/cases.json),
[probe](../../conformance/native_reader/probe.rs) and
[runner](../../scripts/run_native_reader.py) make this result inspectable.
The [reproduction guide](../../conformance/native_reader/README.md) describes
the commands, comparison boundaries and expected-digest channel.

The native run confirms the previously source-observed projection/policy gap.
It also establishes two concrete compatibility issues: distinct large integer
inputs can yield identical model projection text, and the native deserializer
accepts several input forms excluded by the Python inspector. These observations
become explicit requirements for R1.2; they do not close that gate.

## 2. Exact source and build scope

The public heads were rechecked and remain:

| Component | Revision |
| --- | --- |
| Agent System | `6df7a605e608c68e031e5d11323b29e70058c4bf` |
| Knowledge Contract | `54c0a2279304f9f388aab80b309ee5df1162b330` |

Only the Agent System consumer is executed in this increment. Its tracked
source and `Cargo.lock` remain unchanged. The machine report records source,
lockfile, test, driver, inspector and raw-fixture hashes; compiler/Cargo versions;
commands; resolved dependency features; upstream test output; and the per-case
native/Python observations.

The recorded environment uses official **Rust 1.88.0**
(`6b00bc3880198600130e1cf62b8f8a93494488cc`), **Cargo 1.88.0**
(`873a06493`, 10 May 2025), and target **`x86_64-unknown-linux-gnu`**.
The compiler, Cargo and standard-library packages were checked against the
SHA-256 values in the [official 1.88.0 release manifest](https://static.rust-lang.org/dist/channel-rust-1.88.0.toml) before local installation.
The upstream moving `stable` setting is not used as an exact version claim.

Relevant locked versions are `serde_json 1.0.151`, `serde 1.0.229`,
`base64 0.22.1`, `sha2 0.11.0` and `jsonschema 0.53.0`.
The full-core dependency graph enables `serde_json/float_roundtrip` through
`jsonschema`. The probe uses that same built serde_json library; a stand-alone
program with default features would be a different build observation.

The command builds the original `contract_binding` integration-test target,
runs its binary, then compiles the observation probe with the exact emitted
`arcana_core` and `serde_json` artifacts. No upstream tracked source or manifest
is edited to insert the probe. The unrelated compiler warning about an unused
constant in the upstream connector is preserved as a build observation, not
silently described as a warning-free build.

## 3. Native outcomes

The upstream `contract_binding` suite passes **12 tests**. The added corpus has
**40 raw synthetic cases** with these native observations:

| Earliest native result | Cases | Interpretation |
| --- | ---: | --- |
| Deserialization succeeds and byte verification succeeds | 29 | The actual binding accessors can be observed; this does not mean protected interpretation or admission |
| Deserialization succeeds and verification refuses | 3 | Invalid selected base64, missing supported preimage, or mismatching external expected digest |
| Deserialization refuses | 8 | The verifier is not reached; typed metadata, malformed tools, duplicate known field, unsupported numeric value, Unicode or framing is rejected |

All 40 cases meet their recorded native expectations. A refusal is an expected
observation where the manifest says so. There is no denominator here for
architectural completion, deployment readiness or general contract validity.

The existing Python inspector completes on 22 cases and refuses 18. The paired
comparison records **30 shared cases, seven cases with a stricter Python input
domain and three numeric projection-domain cases**. It reports the individual
fields and phases rather than asserting universal native parity.

### Matching bytes still leave projection and policy unbound

The positive input carries the literal byte `x`, its separately supplied digest,
projection `x` and tool list `["read"]`. Changing only the projection to a
different synthetic sentence still verifies and changes the binding's projection.
Changing only the tool list to `["write"]` still verifies and changes the bound
tool names. The source's own digest can also differ from the independent expected
digest while core verification succeeds.

These observations execute the current implementation's separation of the
preimage from projection and policy. They do not demonstrate an unauthorized
tool call: this harness invokes no capability executor, authority provider,
producer, task service or model. The file loader's extra digest comparison is
outside the tested core interface.

Absent or null `tools` produces the recorded default set `edit`, `grep`, `read`,
`write`. An empty object or explicit empty allowlist produces an empty set.
Contradictory canonical rule/length metadata and an unknown mandatory marker
also leave the core byte check successful in their retained cases. A future
agreed profile must validate mandatory semantics separately.

### Distinct integer inputs produce the same projection text

The native reader accepts both of these projection integers:

```text
18446744073709551616
18446744073709551617
```

Both produce exactly:

```json
1.8446744073709552e+19
```

The integers differ, but the text returned by the actual binding accessor is
identical. Their raw fixture hashes differ. Their selected preimage is
deliberately the same byte `x`, so this is **a numeric interpretation/rendering
collision, not a SHA-256 collision**. The integer `-9223372036854775809` likewise
becomes a floating-point projection, rendered as `-9.223372036854776e+18`.
The tested `i64` minimum and `u64` maximum retain their integer forms.

Python preserves the large integers in these inputs. Its inspector still
reports projection binding as unestablished; it never claimed to reproduce
native prompt text. Its successful byte check is therefore not relabeled a
false native admission. The candidate projection checker's exact-integer
properties also remain distinct from the current consumer's representation.

R1.2 must select and test an accepted lossless number domain or an explicit
representation that preserves larger values. Accepting canonical bytes while
silently changing the values supplied to the model cannot establish the required
interpretation binding.

### JSON forms intentionally rejected by the Python inspector

| Retained case family | Actual native behavior | Python behavior |
| --- | --- | --- |
| Duplicate members inside a projection object, including decoded duplicate keys | Later value survives in the rendered projection | Duplicate-member refusal |
| An unknown envelope member containing `1e400` | Member is skipped; verification succeeds | Whole-document finite-number check refuses |
| Positional arrays for the document, canonical block or tools structure | Valid sequences deserialize and verify | Object-shape requirement refuses |

Four sequence cases cover `tools: []`, a positional tool allowlist, a positional
canonical block and a positional whole document. A sequence with excess elements
refuses in native deserialization, supplying a negative control. This is a
property of the tested serde-derived structs, not a proposed producer wire form.

The known top-level duplicate field is refused by native deserialization. Thus
“the native reader accepts duplicate keys” would be too broad: its typed envelope
and general JSON projection behave differently. Similarly, `1e400` in the actual
projection refuses, while the otherwise unknown member can be skipped.

The numeric token `-0` is accepted and rendered as `-0.0` in the projection, but
refused in `canonical.length`, whose native type is `Option<u64>`. A valid u64
length with a value inconsistent with the preimage is accepted because the core
does not semantically enforce that metadata. Parser acceptance and metadata
validation are separate observations.

## 4. Evidence integrity and validation

Each expected digest is a fixed oracle stored outside the input document. The
runner supplies it independently to both inspectors. Original fixture bytes
reach the native deserializer without a Python parse/reserialize step. The
report retains the raw probe output and its hash as well as structured fields.

The case manifest records intended native observations, explicit Python status
and refusal-code expectations, and the subsequently retained numeric rendering
strings. Initial source-derived predictions were checked
against the actual implementation; none required replacement of an incorrect
verdict. Separate agents reviewed the corpus, probe and runner within this
shared session. This is internal peer review, not independent owner acceptance.

Review caught a report-destination defect in the new runner before publication:
a rejected path could still reach the common report writer. The runner now
rejects protected destinations before any write. It also checks loaded input
hashes, preserves source rechecks on failure, and distinguishes recognized
parser refusals from unexplained discrepancies. Four retained
[guard regressions](../../tests/test_native_reader_runner.py) check protected
destinations, wrong source pins, contradictory expectations and expected native
refusals. They exercise the runner's decisions without claiming another native
execution.

The final repository check passes **63 Python tests**: the existing 39 core
inspector and 20 candidate tests, plus four runner guards. Documentation and
whitespace checks also pass. The [validation record](native-validation-2026-12-03.json)
retains their outputs, file hashes and the native report's identity. These counts
remain separate from the 12 upstream Rust tests and 40 raw native cases.
The original governance text in `CLAUDE.md` and all diagrams remain unchanged.
The 2 December statement that Rust was unavailable remains in its historical
report. The 3 December run is new evidence, not a rewrite of that history.

## 5. Remaining work

R1.1a is accepted for its bounded native-consumer deliverable. R1.2b still
needs a publishable producer/build declaration, producer-generated retained
vectors, the protected policy derivation, full representation and owner
compatibility decision. R1.2c needs the agreed binding implemented in its owning
components, with both actual implementations processing the same retained cases.

R1.3 still needs an authenticated task-run authority adapter and a configured
composition root. R1.4 then needs the selected read-only task, protected sources,
attributable output, acceptance evidence and recovery. R2–R4 retain their ordered
runtime and comparative criteria. This increment supplies concrete consumer
observations for those next changes; it does not turn synthetic fixtures into a
producer release or a live task grant.
