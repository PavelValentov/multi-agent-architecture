# PR273 native candidate review

**Date: 3 December 2026.** This directory records a bounded review of the public
Agent System's existing strict-reader candidate. It adds a review runner and
retained observations, not another contract reader.

The source review and acceptance limits are in
[the PR273 integration review](../../docs/integration/pr273-review.md).
The previously measured main behavior remains in
[the baseline characterization](../native_reader/README.md).

## Execution status

**The bounded candidate review passed: 125 core tests and seven CLI tests.**
The [machine result](results-2026-12-03.json) retains every invoked target, command
result, source check, artifact hash, fixture table and raw-case observation.
All ten selected suites had zero failed, ignored, measured or filtered tests.
The two ignored live integration suites were not selected or executed.

| Original upstream target | Passed |
| --- | ---: |
| `contract_binding` | 19 |
| `contract_bignum_routes` | 4 |
| `contract_profile_route` | 7 |
| `contract_strict_binding` | 6 |
| `contract_strict_canonical_fixtures` | 4 |
| `contract_strict_parity` | 2 |
| `contract_strict_pin` | 10 |
| `contract_strict_profile` | 73 |
| **Core subtotal** | **125** |
| `run_work_item_profile_route` | 3 |
| `run_work_item_refusal_evidence` | 4 |
| **CLI subtotal** | **7** |

The CLI cases use loopback mocks and synthetic keys. Omitting the profile flag
refused the profile contract before readiness; the explicit profile and actual
legacy control reached the existing unavailable-authority gate. The refusal
cases checked projection substitution, tool widening and corrupt bytes before
readiness, with no work-directory effects. They do not establish a positive
authorized task.

The run restored the canonical source to clean `main` at the exact baseline.
The input hashes remained unchanged throughout the measurement. The result is
353,988 bytes, SHA-256
`2640d43acc38668a46fb78b40cb113b0de0a9278dee5ee534a084ff86f7ec047`.

### Fixture coverage and retained differences

The original canonical test bound all 29 files to their index hashes and
recomputed their contract digests. Its actual outcome table was:

| Canonical outcome | Cases | Interpretation |
| --- | ---: | --- |
| `ACCEPT` | 7 | Applicable bytes accepted by the candidate strict reader |
| `CONTRACT_CANONICAL_INVALID` | 9 | Applicable canonical negatives refused |
| `CONTRACT_READER_UNSUPPORTED` | 9 | Numeric capability refusals; seven of these were accepted in the producer-side index |
| `N/A` | 4 | Whole-object defects outside the transported halves; the clean halves were checked as controls |

The shared comparison corpus contained 120 cases. One pin case was checked by
the separate pin suite, leaving 119 measured table entries. Six entries had no
producer-side outcome; **113 were compared, 109 agreed and four retained their
declared differences**. The differences were `POS-hint-absent`,
`R1-hint-kind-wrong`, `O-bad-digest-and-invalid` and
`M11-bignum-in-open-bounds`; their meanings and applicability limits are explained
in the [source review](../../docs/integration/pr273-review.md#4-existing-corpora-and-the-meaning-of-a-passing-test).
The green comparison suite confirms these exact named exceptions, not universal
parity. The stored producer fixture collection contains 15 records; no producer
implementation was rerun in this review.

### Comparison with the retained 40-case baseline

The old 40 raw inputs and independently supplied digests were replayed unchanged.
The previous source expectations and result file remain intact.

| Native observation | Retained main baseline | Candidate |
| --- | ---: | ---: |
| Verified | 29 | 2 |
| Verification refused | 3 | 30 |
| Deserialization refused | 8 | 8 |

**Twenty-seven selected observations changed; thirteen remained the same.**
All 27 changes were previously verified inputs now refused with
`CONTRACT_POLICY_UNBOUND`. This includes the old `plain-positive` control as
well as its projection and policy mutations. The earlier opaque control's
envelope policy is itself insufficient for the candidate's binding rules, so
these refusals do not isolate which mutation check would run on a valid
candidate control. The original candidate binding suites supply those controls.

The old numeric cases likewise stopped at that binding refusal. Their replay
does not by itself prove that the numeric scanner was reached. Numeric-domain
evidence comes from the dedicated original bignum-route and canonical-fixture
tests, including exact edge values and typed refusals beyond the declared
domain. The only legacy vectors still verified were `tools-absent` and
`tools-null`, both retaining the legacy default allowlist `edit`, `grep`, `read`
and `write`. That reader output is not a task authority grant. The other
unchanged observations comprised three verification refusals and eight
deserialization refusals.

The comparison covers deserialization status, verification status/code,
preimage route, allowlist source and value, rendered projection, and source
digest agreement. Parser diagnostic positions remain in the observations but
are not behavior-change criteria. It calls the legacy-compatible `verify`
entrypoint, not the strict-profile entrypoint.

The retained baseline used Rust/Cargo 1.88.0; this candidate run used 1.89.0.
Both linked `serde_json` 1.0.151 with `default`, `float_roundtrip` and `std`,
without `arbitrary_precision`. Each build used its own pinned source and
original lockfile. This is therefore a comparison of two recorded builds, not
a controlled experiment changing source code alone.

## Exact source and measurement boundaries

| Identity | Pinned value |
| --- | --- |
| Public upstream repository | [Agent System](https://github.com/Arcanada-one/arcana-agent-system) |
| Candidate | [PR273](https://github.com/Arcanada-one/arcana-agent-system/pull/273), commit `00778eb61f896c4c93b0636eb34f3998e5a599d3` |
| Retained main baseline | `6df7a605e608c68e031e5d11323b29e70058c4bf` |
| Common ancestor | `ed52641bf7979bab48a6468350b147234f55f2f9` |
| Candidate divergence | 17 commits ahead and eight behind the retained main |
| Candidate source tree | `360899bb120a404b3e2a20ff4b8dbb19843a6411` |
| Baseline source tree restored after review | `73fb41af7e5ae6da1094fd854550e06741a4c799` |
| Candidate `Cargo.lock` SHA-256 | `98f5114e72cfff274381e4631d6d8584cf88f56092a8be043b249b19332b833d` |
| Measured compiler | Rust 1.89.0, `x86_64-unknown-linux-gnu`, LLVM 20.1.7 |

The runner builds the candidate's exact source tree and original locked
dependencies. It does not combine the candidate with the later main changes.
It preserves the canonical checkout's branch and `HEAD`, temporarily replacing
only its index and tracked working files with the candidate tree. Equality of
`git write-tree` to the candidate commit's tree, together with a worktree equal
to the index, establishes the tested source identity. A `git rev-parse HEAD`
or a CLI version stamp alone would describe the retained baseline plus local
changes and is not the candidate identity.
The actual CLI build stamp was `6df7a60-dirty`, with `ARCANA_GIT_DIRTY=true`;
the report preserves it separately from the verified candidate tree.

The test scopes remain separate:

| Measurement | What it observes | Limit |
| --- | --- | --- |
| Eight original core suites | Candidate binding, strict profile, routing, numeric domain, schemas and fixture outcomes | Component behavior at one exact candidate revision |
| Original canonical fixture suite | 29 indexed byte files and their applicable reader outcomes | Four whole-object defects have no channel into the two-half reader; seven producer-accepted integers exceed its declared domain |
| Original shared comparison suite | Native outcomes compared with a retained producer-side map of 120 cases | One separate pin case, six producer `N/A` cases and four explicitly declared differences |
| Replayed baseline corpus | The same 40 raw JSON inputs used by the earlier native baseline | Calls `verify`, the legacy-compatible entrypoint; strict behavior is covered by the original strict suites |
| Optional CLI suites | Profile routing and refusal evidence through local composition | Local fixtures and synthetic services; no positive live task or authority claim |

The 15 stored producer fixture records include recorded refusals. Their filename
does not make all of them positive. No producer emitter or ignored integration
test is executed. The selected CLI scenarios target loopback mock endpoints and
stop at binding or authority refusal. Their model boundary is supported by
control-flow assertions and a missing-token sentinel, not by a measured model
endpoint request counter. The original producer outcomes remain attributed to
the checked-in upstream observations.

## Reproduction

First coordinate exclusive use of the existing canonical upstream checkout and
its build directory. The flag below records that coordination; it does not
provide a process lock or fence unrelated writers. The checkout must already
contain both Git commits, be on `main` at the exact baseline, and have a clean
index and worktree with no nonignored untracked files.

Use explicit compiler and Cargo paths from one installed Rust toolchain. Supply
an external build directory, outside both repositories. The report destination
must be a `results-*.json` file directly in this directory. For example, from the
architecture repository:

```bash
python3 conformance/pr273_candidate/run.py \
  --source-checkout ../arcana-agent-system \
  --build-dir ../native-build/cargo-target \
  --cargo ../native-build/rust-1.89.0/bin/cargo \
  --rustc ../native-build/rust-1.89.0/bin/rustc \
  --report conformance/pr273_candidate/results-2026-12-03.json \
  --exclusive-source \
  --include-cli-tests
```

The runner builds the original test targets with `cargo test --locked --no-run`
and runs each emitted test binary serially. It removes the two generated fixture
tables before their suites run, then retains their actual new contents and
hashes. It links the existing
[raw-byte probe](../native_reader/probe.rs) against the candidate's actual
`arcana_core` and matching `serde_json` build artifacts. The generated probe
source differs only in its reported revision label; that label is not used as a
substitute for source and artifact identity checks.

The report records source trees, lockfile and input hashes, compiler versions,
Cargo features, artifact hashes, bounded command outputs, the fixture tables
and each raw-case observation. Local paths in retained logs are normalized;
hashes of original process bytes and normalized text are distinguished.
Ambient compiler flags, compiler wrappers, `RUSTC_BOOTSTRAP` and the CLI revision
stamp and optional evidence-directory overrides are removed and recorded.
Baseline expectations and the earlier
baseline report are never overwritten.

After execution, the runner restores the baseline index and tracked files only
if the source still matches the exact materialized candidate snapshot. It then
verifies the baseline tree, `main`, `HEAD`, index and working files. Unexpected
source changes cause restoration to refuse and preserve the state for review.
The caller must keep the checkout exclusive until this restoration finishes.
A local subprocess supervisor terminates and reaps the child process group on
an exception or interruption before restoration can proceed. Its focused
`KeyboardInterrupt` check terminated both a synthetic child and grandchild;
the output-path check refused a destination in another corpus before executing
commands or writing a report. These harness checks are separate from the
upstream native-test counts above.

## Acceptance limits

This review establishes the specified native component results.
It does not establish global producer/reader parity, execution of the producer,
whole-source validation, persisted-source or HTTP behavior, a working real
authority provider, or an authorized integrated task. Those are separate
roadmap prerequisites in the
[integration review](../../docs/integration/pr273-review.md).

The exact candidate declares an unmerged schema pin. The published upstream
review withholds merge approval, and the reviewed PR was not mergeable with
current main. This local review cannot change either component ownership or
release acceptance. It creates no branch, worktree, remote commit, PR change,
message or merge.
