# Finite criteria for capture-owned audit v2

This example assesses the exact five-file captures already recorded by the
[native audit experiment](../../conformance/capture_audit/README.md). It adds an
explicit reader profile to [the capture assessor](../../scripts/assess_read_only_capture.py).
The [older v1 corpus](../read-only-capture/README.md), its source pins and its
default CLI remain supported. The reader does not infer a profile from an index
or silently reinterpret one version as another.

This is a local deterministic assessment of retained component evidence.
No Rust runtime is executed by these commands. Provenance authentication,
production intake, task authority and actual task acceptance remain unassessed.

## Exact profile and independent criteria

| Input | Selected identity |
| --- | --- |
| Reader profile | `published-pr299-capture-owned-audit-v2` |
| Native source baseline | `6df7a605e608c68e031e5d11323b29e70058c4bf` |
| Published PR299 proposal | `ecd871a3ded3af3d77960680a71aaf4a5fe76106` |
| Complete candidate tree | `c517534d8fa355474917ec01e5b98e7afc2ec770` |
| Native manifest SHA-256 | `f2e7cc22e7b22d8b4fcf99f177ae8e7596072dbe60206f6d4fa03ee8fcb05b17` |
| Retained native report SHA-256 | `616427dcf24ff7eab9bef30691e1c0ef6d7942729aebc597def3a7b4171f262c` |
| Capture representation | Local index 2, receipt 1, trace 1, audit records 2 |

[cases.json](cases.json) records the three capture IDs, all fifteen artifact
identities, source constants and expected outcomes. Files in `retained/` are
exact UTF-8 byte copies from the final native report. Original temporary paths
remain metadata; the reader never opens those recorded paths.

Expected answers and protected-source bytes are independently calculated from
`FIRST`, `SECOND` and `SEED` in the
[pinned test source](https://github.com/Arcanada-one/arcana-agent-system/blob/ecd871a3ded3af3d77960680a71aaf4a5fe76106/crates/cli/src/work_item/capture_integration_tests.rs).
They are not extracted from whichever answer is being assessed. The first
answer is 76 bytes, the second 60, and the protected seed 27. The first answer's
two trailing spaces and Unicode content are preserved exactly.

[criteria-first.json](criteria-first.json) and
[criteria-second.json](criteria-second.json) retain those independent values.
The `NoEffect` control uses the first-answer oracle and the selected read-only
expectation; complete retention cannot improve its negative native outcome.

## What v2 checks

The profile requires exactly the five fixed capture files: `capture-index.json`,
`readiness-receipt.json`, `learning-trace.json`, `final-output.txt`, and
`audit.jsonl`. The CLI reads `audit.jsonl` inside the caller-selected capture
directory. An external `--audit-file` is rejected before any input is opened.
The pure API likewise requires `audit_bytes=None` for this profile and uses the
fifth artifact; supplying external bytes cannot substitute for it.

The reader checks the actual nested `candidate` report, pinned manifest, complete
source tree, runner identities and native output marker. It uses the candidate's
actual before/after restoration observations without inventing v1-only fields.
Capture selection still requires a unique local ID and the exact index bytes:
the two positive observations share their task, timestamp, trace ID and receipt
bytes, but have different answers, audit bytes and capture indexes.

The audit descriptor must name `audit.jsonl`, match its exact length and SHA-256,
declare integer offset zero and `capture_owned_directory`. The native artifact,
native audit observation and retained file must all agree. The trace's audit
path must identify the same canonical recorded parent as its receipt and the
selected capture ID. Aliases and traversal components cannot make a different
path equivalent. These are metadata checks, not filesystem path resolution.

Individual decisions and results are joined by invocation ID, decision order,
tool, outcome and input/output hashes. Trace steps, counts, effect summaries and
capability witnesses must reconcile. An observed `Allowed` tool outside a valid
declared contract allowlist is a consistency refusal. Missing or malformed
policy evidence stays unmeasured; it is not treated as a measured empty policy.
This consistency check does not authenticate policy provenance or prove that
the actual enforcement boundary is correctly deployed.

The exact audit bytes must be complete UTF-8 JSONL with LF or CRLF framing.
Blank records and a missing final LF remain unsupported. Unicode line separators
inside JSON strings do not split records or native observation markers. Duplicate
JSON members, nonfinite numbers, overflow such as `1e400`, lone surrogates and
excessive nesting cannot satisfy the profile.

Independent output and post-retention protected-file checks remain separate.
Known violations survive incomplete companion evidence. In particular, duplicate
audit IDs cannot hide positive write counts, malformed artifact metadata cannot
discard an observed protected-file mismatch, and an unreadable native report
cannot erase a wrong answer or a readable native `NoEffect` refusal.

## Reproduce

From the repository root:

```bash
python3 scripts/assess_read_only_capture.py \
  --profile published-pr299-capture-owned-audit-v2 \
  --native-report conformance/capture_audit/results-2026-12-04-lint-fix.json \
  --manifest conformance/capture_audit/manifest.json \
  --capture-dir examples/capture-owned-audit/retained/first \
  --criteria examples/capture-owned-audit/criteria-first.json
```

Use `retained/second` with `criteria-second.json` for the repeated result.
Use `retained/artefact-negative` with `criteria-first.json` for the negative
control. Do not pass `--audit-file` to the v2 profile. Old v1 invocations still
require that separate argument and keep their original profile by default.

| Outcome | CLI exit | Meaning |
| --- | ---: | --- |
| `satisfied` | 0 | Every selected finite criterion is measured and satisfied |
| `refused` | 2 | At least one known criterion violation, even if other evidence is missing |
| `unmeasured` | 3 | Required evidence is incomplete or unsupported, with no known violation |

The CLI prints reason codes, hashes and counts. It does not emit answer text,
arbitrary tool content or source paths, call a model/network, or write files.

## Measured replay and compatibility

The [recorded replay](results-2026-12-04.json) includes all three v2 captures
and a separate compatibility replay of the three original v1 captures:

| Profile | First result | Second result | Native `NoEffect` control |
| --- | --- | --- | --- |
| Explicit v2 | `satisfied`, exit 0 | `satisfied`, exit 0 | `refused`, exit 2 |
| Default v1 | `satisfied`, exit 0 | `satisfied`, exit 0 | `refused`, exit 2 |

All six commands match their expected outcomes, have empty stderr, and leave
every input byte unchanged. These are six assessments of existing evidence,
not six new native executions. The older replay and native reports remain
unchanged historical records.

[Twenty-five new regression groups](../../tests/test_capture_owned_audit.py)
exercise exact profile routing, coherent tampering, foreign audits, incomplete
invocations, parser boundaries, refusal precedence, missing-policy uncertainty
and filesystem behavior. The full repository suite passes **137 tests**.
See [the validation record](../../docs/progress/capture-v2-validation-2026-12-04.json)
and [progress report](../../docs/progress/CAPTURE-V2-2026-12-04.md).

## Limits and adoption

This finite reader deliberately supports a narrower domain than the producer:
at most **1 MiB per artifact**, **8 MiB per report**, **256 audit records/items**
where the selected collection is bounded, and **64 JSON nesting levels**.
The native producer's audit limit is 16 MiB and its phase vocabulary is broader.
Empty audit evidence, supervisor events and other unsupported record shapes
remain unmeasured under this fixture profile. No general producer-reader parity
or arbitrary production audit-schema validation is claimed.

The CLI requires `O_NOFOLLOW` and `O_NONBLOCK`, rejects nonregular/symlink
artifact inputs, and assumes a stable caller-controlled parent. It does not
defend against concurrent hostile ancestor replacement. Missing required files
and attempted-but-unreadable files have distinct findings.

Self-consistent hashes are not authenticated provenance. A coherently fabricated
evidence set is not ruled out by these joins. Task-attempt association, current
authority, accepted policy source, the admitted readable snapshot, actual CLI
delivery, crash recovery and owner adoption remain separate requirements.
Post-retention hashes cover the named fixture at the observed times; they do not
prove absence of every transient or out-of-scope write.

The [current source/CI review](../../docs/integration/capture-v2-source-review.md)
records three successful, five failed and one skipped PR299 check on the pinned
head. That current remote result coexists with the historical 95-test local
native pass. This reader does not resolve those upstream failures or claim a
new Rust run. R1.4c remains ACTIVE.
