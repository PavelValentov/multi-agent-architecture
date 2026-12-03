# Assess a retained read-only result

**Measured: 3 December 2026.** The
[assessor](../../scripts/assess_read_only_result.py) checks recorded native
observations and the separately retained answer against finite, independently
declared fixture criteria. It reads local files and prints redacted JSON. It
does not run the agent, change its capabilities or authenticate its reports.

This is a bounded improvement in result assessment. The native CLI's
`EffectExpectation::ReadOnly` intentionally permits an unchanged tree; it does
not restrict which tools may run. The
[native characterization](../../conformance/read_only/README.md) measures that
behavior through the original driver, permission cascade, tools and audit with
a scripted connector. This assessor evaluates those retained observations
without changing the native verdict or treating it as task acceptance.

## Actual result

All eleven native observations were assessed. The
[retained assessment](results-2026-12-03.json) records **two satisfied, eight
refused and one unmeasured** result, matching all eleven
[predeclared assessment expectations](expected-assessments.json).

| Native case | Scoped assessment | Why |
| --- | --- | --- |
| `read-only-read` | `satisfied` | Complete unchanged measurements, allowed read trace and exact retained output |
| `artefact-read` | `refused` | Different declared expectation; native completion also refuses with `NoEffect` |
| `read-only-write` | `refused` | A disallowed tool executed and changed the protected source/native tree |
| `artefact-write` | `refused` | Wrong expectation, disallowed tool and observed mutation |
| `read-only-bash-write` | `refused` | Shell execution and actual mutation, despite the native `writes` list being empty |
| `read-only-unmeasured` | `unmeasured` | Native snapshots are incomplete, although the selected file hashes and output are available |
| `artefact-unmeasured` | `refused` | The declared expectation is wrong for these criteria; its native measurement still remains explicitly unmeasured |
| `allowlist-read` | `satisfied` | Allowed read and exact retained output under the synthetic existing allowlist |
| `allowlist-write-denied` | `refused` | The tool was correctly denied, but the run did not complete or return the required result |
| `allowlist-bash-denied` | `refused` | Correct capability refusal is distinct from a completed result |
| `allowlist-edit-denied` | `refused` | Correct capability refusal is distinct from a completed result |

The three denied-tool cases establish native enforcement of the supplied
synthetic allowlist. Their result assessments are refusals because they deliver
no completed answer. A result refusal does not mean that the protective tool
denial failed.

The incomplete-measurement case uses a harness-created non-UTF-8 filename
present before both native snapshots. The actual native code marks its walks
incomplete; the harness does not assign `complete=false` or move the workspace.
The explicitly selected `README.md` remains independently measurable. The
assessor preserves the remaining uncertainty instead of converting it to an
unchanged-tree success or to `NoEffect`.

## The criteria and their origin

[criteria.json](criteria.json) is a local fixture oracle, not a universal schema
or an upstream contract. Its expected source and output values come from the
[native fixture manifest](../../conformance/read_only/cases.json), where they
were declared before native execution, and from its public synthetic seed.
They are not copied from the observed successful output. The criteria bind:

- Exact native source revision and the final fixture-manifest hash.
- The predeclared `read-only` effect expectation.
- An allowed successful tool trace containing only the named `read`/`grep`
  tools from the pinned fixture composition.
- Explicit protected-file identities, initial byte counts and SHA-256 hashes.
- The exact expected final answer's byte count and SHA-256 hash.

The fixture answer is **52 UTF-8 bytes**, SHA-256
`1579c8c57f42db95a00a52373d39817a9fcf9055d8e0561cc63c9c0ccc4addc1`.
This is an exact-content criterion for a scripted example. It does not establish
that a future research answer's claims or citations are correct.

The manifest hash in an observation is a **recorded identity**, not
authenticated provenance. Matching a local report to a local criteria file
cannot establish who supplied either file, which issuer is trusted, or whether
a real task is authorized. Those facts remain outside this diagnostic.

## What each assessment checks

| Criterion | Requirement for `satisfied` |
| --- | --- |
| Input profile | Supported report version `1` as an integer; no unsupported fields in the selected semantic observation records |
| Evidence identity | Expected source and corpus identities; a completed native characterization report and a consistent observed row |
| Declared criteria | The same read-only expectation and expected-output oracle in the criteria and observation |
| Driver completion | Both actual driver and native run verdict report completion |
| Executed tool scope | A complete, reconciled successful-tool trace containing only allowed names |
| Native measurement | Complete, internally consistent before/after tree digests with no observed tree change |
| Protected files | Complete coverage and exact independent before/after hashes and sizes for every required file |
| Retained output | Actual file bytes match the independent oracle, recorded hash/size and captured native text where supplied |

Any observed violation makes the overall result `refused`, even when a
different criterion is unmeasured. With no observed violation, missing coverage,
missing hashes, incomplete native measurement or contradictory evidence leaves
the result `unmeasured`. Only all satisfied criteria produce `satisfied`.
For example, a known shell call still refuses when the tree measurement is
unknown; an unreadable output is unmeasured, while a known missing output refuses.

The tool ledger checks successful calls, attempted calls and denied calls
together. An unaccounted failed invocation can have effects, so it cannot be
silently treated as a complete read trace. Denied attempts are not mislabeled
as executed tools. The native `writes` summary is not the scope check: it lists
`write`/`edit` and deliberately omits `bash`. This profile also refuses unknown
or custom tool names; a familiar-looking name is not proof of read-only behavior.

There is no exemption for another changed file in the native measured tree:
`tree_changed=true` refuses even when the selected `README.md` stayed intact.
Conversely, `tree_changed=false` cannot override an independently observed
protected-file mutation. A false unchanged flag with different native digests
is inconsistent evidence and cannot satisfy the measurement criterion.

The scope remains finite. The native snapshot excludes repository internals,
runner scratch and ignored files; its unchanged digest is not proof of global
filesystem immutability. Explicit protected-file hashes cover the selected
source independently of those exclusions. This fixture retains its answer
and audit outside the measured working tree. A real pilot must also allocate
runner scratch and other permitted evidence writes separately from protected
source snapshots, and instrument any additional effects it needs to claim.

Every result keeps `task_acceptance`, `authority`, `semantic_claims` and
`capability_enforcement` at `not_assessed`. A satisfied observed trace does not
prove that the runtime made every forbidden operation impossible.

## Run the assessor

From the repository root, assess the retained positive control:

```bash
python3 scripts/assess_read_only_result.py \
  --native-report conformance/read_only/results-2026-12-03.json \
  --case read-only-read \
  --criteria examples/read-only-acceptance/criteria.json \
  --retained-output conformance/read_only/outputs/read-only-read.txt
```

Use `read-only-write` for a measured refusal, or `read-only-unmeasured` for
preserved uncertainty, changing both the case ID and output filename. The
retained aggregate contains the invocation and structured result for every
case. For a native case with no final output, pass its expected output pathname;
the missing artifact and native `present=false` record produce a refusal.

Exit codes are `0` for satisfied scoped criteria, `2` for observed refusal and
`3` for unmeasured/unsupported input. A refusal exit is an expected diagnostic
outcome, not a failed native build. The script offers no report-write option,
creates no output artifact, and disables import bytecode writes. Its JSON
contains hashes, counts and reason codes, without answer text, native prompt
content, arbitrary tool names or protected-file paths.

The CLI reads only explicitly supplied regular files. It uses the existing
bounded strict-JSON helpers, rejects duplicate object members and unsupported
report versions, caps reports at 8 MiB and retained output at 1 MiB, and limits
the finite record collections. It performs no network, model or source-build
operation.

## Verification and adoption boundary

[Twenty-four focused Python tests](../../tests/test_read_only_acceptance.py)
exercise paired satisfaction, refusal and uncertainty cases. These include
changed output with an unchanged claimed hash, a known violation alongside
unknown measurement, a protected mutation hidden by an unchanged native tree,
another changed native file outside the selected protected file, contradictory
digests, shell mutation with `writes=[]`, duplicate coverage, unaccounted tool
attempts, contradictory changed-file/write summaries, failed row status and
unsupported report versions. A CLI test also
checks that its input files remain unchanged.

The eleven actual native-derived assessments are a separate integration check.
Their retained artifact is **32,918 bytes**, SHA-256
`e6817ec934ea2c0aba5c21faa43c7761213c878ba6ad48cfc417e89a1fbb5a83`.
It records hashes of the assessor, tests, shared helper, criteria, oracle and
native input, with all inputs unchanged during assessment. The original native
report, its seven upstream tests and its eleven observations are preserved.

For the production pilot, reuse the existing bound read/grep allowlist and
workspace boundary once the producer/profile mapping is accepted. The native
controls already demonstrate that this composition can deny write/edit/bash;
a new policy engine is not a prerequisite. If the owning runtime also chooses
an independently imposed host read scope, its deny-or-defer layer must precede
every layer that can allow a call, reject unreviewed tools and expose the same
intersection in the catalogue. Prompt and delivery instructions must ask for
the assessment in the returned answer and identify its separate evidence sink.
These choices remain distinct from authenticated task authority and independent
semantic acceptance of that exact retained answer.
