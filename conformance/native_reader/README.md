# Native consumer characterization

This harness executes the public Agent System's **actual `arcana-core` library**
on retained synthetic input bytes. It prepares R1.2 by measuring the existing
consumer. It does not implement a contract reader, select a producer profile,
bind an unprotected projection or policy, or supply task authority.

The source pin is
[`6df7a605e608c68e031e5d11323b29e70058c4bf`](https://github.com/Arcanada-one/arcana-agent-system/tree/6df7a605e608c68e031e5d11323b29e70058c4bf).
Read the [dated result](../../docs/progress/NATIVE-READER-2026-12-03.md) and
[machine observations](../../docs/progress/native-reader-results-2026-12-03.json)
for the measured scope and outcomes.

## What runs

1. The Python runner checks the source revision and that tracked source is clean.
2. Cargo builds the original `contract_binding` integration-test target with
   the original lockfile and `--locked`.
3. The runner executes that upstream test binary and obtains the exact
   `arcana_core` and `serde_json` libraries from Cargo's artifact messages.
4. The same compiler links [probe.rs](probe.rs) against those libraries. The
   probe passes each fixture's original bytes to
   `serde_json::from_slice::<ContractDocument>`, then calls the upstream `verify`
   with the separately supplied expected digest.
5. The runner records native observations beside the existing Python inspector's
   report, compares only the relevant shared observations and checks the
   declared case expectations. It rechecks the source after execution.

The probe does not copy or reimplement the upstream verification algorithm.
Compiling the full crate also preserves its dependency feature resolution.
That matters here: the core's `jsonschema` dependency enables
`serde_json/float_roundtrip`. A tiny stand-alone serde_json program with different
features is not automatically evidence about this consumer.

The observed interface is the **core reader**. The file/HTTP source adapters,
readiness check, authority provider, model prompt assembly and capability
executor are outside this harness. In particular, the file loader's additional
comparison of the response's own digest is not part of core `verify`.

## Reproduce

Use a separate, clean checkout of the public source at the exact pin above,
with its original `Cargo.lock`. Keep build artifacts outside either source
checkout. The recorded run uses Rust and Cargo **1.88.0** on
`x86_64-unknown-linux-gnu`; the upstream moving `stable` selection is not an exact
compiler pin. Supply matching compiler and Cargo executable paths explicitly.

From this repository:

```bash
python3 scripts/run_native_reader.py \
  --source-checkout /path/to/arcana-agent-system \
  --build-dir /path/to/native-reader-build \
  --cargo /path/to/rust-1.88.0/bin/cargo \
  --rustc /path/to/rust-1.88.0/bin/rustc \
  --report /path/to/native-reader-results.json
```

This command builds and runs local code, downloads locked Cargo dependencies
when absent, and writes the requested build directory and report. It makes no
model call or request to a producer or task service. It does not edit the upstream
tracked source. Use Python 3.10 or later for the runner and local inspector.

The runner's success means that the retained characterization expectations
were observed. A **native refusal can be a successful test observation**.
Likewise, a successful native byte verification can expose a binding gap.
Inspect the phase-specific results rather than treating the process exit code
as contract admission.

## Corpus and expected digests

[cases.json](cases.json) identifies each raw file under `fixtures/`, its purpose,
independently supplied test digest, expected native observations and intended
comparison class, plus explicit Python statuses/refusal codes. All documents are
synthetic and derived from public source
behavior. None is a record emitted by a live producer.

The digests are fixed test oracles for the literal UTF-8 byte `x` or `y`, stored
outside each input document. The runner does not select its expectation from
the document's `digest` or recompute a convenient expectation from that
document's selected preimage. This separation is an independent channel within
a synthetic test; it does not authenticate an upstream producer's assertion.

Do not parse and reserialize fixtures before invoking the native reader.
Duplicate keys, integer tokens, negative zero, positional arrays and escaped
Unicode are part of the input being measured. The report hashes the original
bytes and retains the probe's exact output.

## Reading the comparison

| Observation | Meaning |
| --- | --- |
| Shared behavior | Native and Python outcomes agree on the tested shared fields or refusal condition |
| Stricter Python input domain | The native reader accepts a form deliberately excluded by the local inspector; the exact distinction remains in the case report |
| Projection numeric domain | Both byte checks succeed, but the native rendered projection has a different numeric type or value from Python's parsed input |
| Unexpected discrepancy | A declared observation or comparison did not hold; investigate before accepting this run |

The inspector does not claim native model-text rendering. Its successful digest
check must not be relabeled a false acceptance merely because it preserves a
larger integer domain. Conversely, a native rendering that merges distinct
input numbers must remain visible when specifying an agreed producer/reader
domain. No global parity claim follows from this finite corpus.

## Output and boundaries

The probe separates deserialization, verification, selected preimage, extracted
tool names, projection rendering and metadata accessors. Error observations
contain native refusal codes or parser category/position, without raw error text.
The default probe output redacts document-derived values. The runner explicitly
selects `--emit-synthetic-values` for this retained public corpus so that the
actual projection and policy observations can be reviewed.

The probe limits input to 1 MiB and individual disclosed values to 64 KiB. These
are harness limits, not claimed upstream limits. The retained corpus stays well
inside them. Byte verification, protected interpretation, profile compatibility,
task readiness, authority and result acceptance remain separate questions.

An accepted R1.1a result therefore leaves the actual producer/reader agreement,
its implemented binding and an authorized accepted task open. See the
[roadmap](../../ROADMAP.md) and
[agreement gates](../../docs/integration/producer-reader-agreement.md#6-evidence-gates-and-open-decisions).
