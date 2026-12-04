# Read-only criteria over retained native captures

This example connects the existing PR299 capture files to the finite criteria
for R1.4c. It reads exact output, receipt, trace and index bytes, a separately
retained audit log, and the protected-source observations in the published
native corpus. It performs a local deterministic assessment; it does not
authenticate a producer, admit a task or establish owner acceptance.

The files in `retained/` and `audit/` are exact copies of bytes already recorded
by the [native capture experiment](../../conformance/read_only_output/README.md).
This example does not rerun the Rust runtime. The actual experiment used a
scripted model connector with the real driver, tools, audit, receipt, trace and
capture components. See [cases.json](cases.json) for their original identities,
hashes and expected outcomes.

## Source and selection

The measured source has baseline commit
`6df7a605e608c68e031e5d11323b29e70058c4bf`, proposed tree
`8531535495dcda0cd430c118ee318395d2fe5445` and manifest SHA-256
`545a20a31749556d07117ff41191636f0fc4e7388e144dc62aa8e4e821cb9e11`.
The same complete tree was published as PR299 head
`ed52ef7b12c610007b3e7d55d4dabce15ebc154b`. The baseline commit alone does not
identify the patched runtime. The reader supports this explicitly checked
profile; it is not a general receipt-schema implementation.

Two observations deliberately share the same case label, task ID, timestamp
and legacy trace ID. Their receipt bytes are also identical, while their
answers, traces and indexes differ. Selection therefore uses the unique local
capture ID together with the exact index bytes and native-report linkage.
Neither a task ID nor a receipt digest selects one of these runs by itself.

The archive directory names `first`, `second` and `artefact-negative` are local
labels. Original temporary paths inside the retained documents remain metadata.
The diagnostic never follows those paths. It reads only the four fixed capture
filenames under the explicitly supplied directory and the separately selected
audit input. A protected-file identity is a label, not an instruction to open
a path in the current workspace.

## Independent fixture criteria

The expected values in [criteria-first.json](criteria-first.json) and
[criteria-second.json](criteria-second.json) were calculated from `FIRST`,
`SECOND` and `SEED` in the
[pinned native test source](https://github.com/Arcanada-one/arcana-agent-system/blob/ed52ef7b12c610007b3e7d55d4dabce15ebc154b/crates/cli/src/work_item/capture_integration_tests.rs).
They were not adopted from whichever answer happened to be retained. The
artifact-expectation control is assessed against the same read-only requirement
and first-answer oracle; complete capture must not improve its `NoEffect`
native outcome.

| Value fixed by the test source | Bytes | SHA-256 |
| --- | ---: | --- |
| First answer | 76 | `f183b4f23a78b43dc1e3b65edac3aff718a7a0b8357ea1115a963e34f9ef3765` |
| Repeated-run answer | 60 | `fda1bbc13164c34121d756a30c8323c9b1317867224a943d5fb7857705e11d1b` |
| Protected source seed | 27 | `73f254e2181ec22412f5ec7ce1c69534b44da61bb354214a98ce11fb4074ba6e` |

These exact-content criteria are suitable for the scripted experiment. A
future cited research assessment needs independently selected semantic and
source-use criteria; matching this fixture's bytes cannot validate arbitrary
prose.

## What the evidence can establish

The checks distinguish artifact integrity, capture selection, native outcome,
observed tools, native effects and post-retention protected sources. Exact
SHA-256 and length comparisons use original bytes, including Unicode and
trailing whitespace. Receipt, trace and index identity fields must join; raw
audit decisions and results must reconcile with the retained trace and counts.
The reader also compares the selected structured native observation with its
retained `CAPTURE_OBSERVATION` output.

The pinned native `Effect` implementation emits a null digest for an incomplete
snapshot. Its supported non-null digest and changed-flag semantics can therefore
establish the reported completeness of that particular native measurement.
This derivation is specific to the pinned source. The native snapshot occurs
before retention and does not replace the protected-source measurements explicitly
recorded after `capture.finish`.

An index can survive a final sync failure. Its presence and `capture_complete`
field alone cannot establish successful delivery. The retained native test
publishes its observation after a successful component `capture.finish` and
finishes successfully; the assessor checks that bounded report association.
It still does not establish a successful admitted work-item CLI run, a durable
multi-file transaction or recovery after a crash.

## Run the diagnostic

From the architecture repository root:

```bash
python3 scripts/assess_read_only_capture.py \
  --native-report conformance/read_only_output/results-2026-12-04-ci-fix.json \
  --manifest conformance/read_only_output/manifest.json \
  --capture-dir examples/read-only-capture/retained/first \
  --audit-file examples/read-only-capture/audit/first.jsonl \
  --criteria examples/read-only-capture/criteria-first.json
```

For the repeated capture, use `retained/second`, `audit/second.jsonl` and
`criteria-second.json`. For the native negative control, use
`retained/artefact-negative`, `audit/artefact-negative.jsonl` and
`criteria-first.json`.

Exit codes retain the existing finite-assessor convention: `0` for satisfied
scoped criteria, `2` for an observed refusal and `3` for incomplete or unsupported
evidence without a known violation. A known violation dominates uncertainty.
Missing audit evidence must not turn an observed protected-source mutation or
wrong answer into an unmeasured-only result.

Output contains reason codes, hashes and counts, without raw answers, arbitrary
tool content or source paths. The CLI performs no model/network call or source
build and writes no result file itself. The complete development and native
experiment did involve model work; this local execution property is not a
measurement of an end-to-end LLM-participation target or production savings.

The file-reading CLI requires `O_NOFOLLOW` and `O_NONBLOCK`. When either flag
is unavailable it reports unmeasured evidence before opening inputs. The pure
assessment API accepts already supplied bytes and has no platform-flag
requirement. Fixed-file safety assumes a caller-controlled stable parent;
concurrent hostile replacement of ancestor directories is outside this check.

## Recorded result

The [4 December CLI report](results-2026-12-04.json) records commands, exact raw
stdout/stderr, reader/support hashes and before/after input identities:

| Native capture | Finite assessment | CLI exit | Interpretation |
| --- | --- | ---: | --- |
| First read-only result | `satisfied` | 0 | Exact first answer, permitted observed read and unchanged selected source |
| Repeated read-only result | `satisfied` | 0 | Distinct capture and second-answer oracle, with the earlier evidence retained |
| Artifact-expectation negative control | `refused` | 2 | Native `NoEffect` and an expectation that differs from the selected read-only criteria |

All three outcomes match their independently declared expectations. Every input
remains unchanged and stderr is empty. The negative case's refusal is required
behavior. These are three local CLI assessments of recorded native captures,
not three new native runs or accepted production tasks.

[Sixteen regression groups](../../tests/test_read_only_capture.py) cover
ambiguous identities, coherent descriptor tampering, audit joins, unsupported
types and profiles, missing files and refusal precedence. Their expected
answer/source literals are independently fixed. The full architecture Python
suite passes 112 tests; the [dated validation](../../docs/progress/capture-acceptance-validation-2026-12-04.json)
retains its exact command and output separately from this three-case replay.

## Acceptance boundary

Input files and report provenance are caller-supplied and unauthenticated. A
coherently rewritten set of local evidence is not cryptographically authenticated
by agreement between its own fields. `task_acceptance`, `authority`,
`semantic_claims` and `capability_enforcement` remain `not_assessed`.

The supported audit and source profiles are deliberately bounded. Evidence
outside those profiles remains unmeasured until a reader and controls cover it.
This reader connects the retained experiment to its finite oracle; production
intake, accepted effective policy, producer/profile agreement, current task-run
authority and owning-component adoption remain separate integration work.

The [fresh source review](../../docs/integration/capture-acceptance-source-review.md)
records the unchanged runtime proposal and the newer Knowledge Contract
Custodium research programme without converting its proposed targets into
measured results.
