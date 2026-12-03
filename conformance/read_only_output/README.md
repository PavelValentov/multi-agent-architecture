# Native prompt and exact-output proposal

**Measured and published: 4 December 2026, Europe/Istanbul.** This is R1.4c
component evidence. The timestamps inside the machine reports remain UTC.

[Draft PR #299](https://github.com/Arcanada-one/arcana-agent-system/pull/299)
publishes the exact measured tree in Agent System. It changes both prompt
layers and adds opt-in external result retention for work-item runs. The
original main, native effect expectations, capability rules and unavailable
task-run authority provider remain the baseline for comparison.

## Exact source and result

| Object | Identity |
| --- | --- |
| Original main commit | `6df7a605e608c68e031e5d11323b29e70058c4bf` |
| Original main tree | `73fb41af7e5ae6da1094fd854550e06741a4c799` |
| Published proposal commit | `ed52ef7b12c610007b3e7d55d4dabce15ebc154b` |
| Measured and published proposal tree | `8531535495dcda0cd430c118ee318395d2fe5445` |
| [Manifest](manifest.json) SHA-256 | `545a20a31749556d07117ff41191636f0fc4e7388e144dc62aa8e4e821cb9e11` |
| [Patch](upstream-proposal.patch) SHA-256 | `7e756416f77a604971cfa5c9222f0d8e5939250cd36cd8273ea7230d5b656855` |
| [Final native report](results-2026-12-04-ci-fix.json) SHA-256 | `81791427c6823094bf98482f7322baa5ee8b8fcd1a44fc8da5dcd35401601c4b` |
| Final native report bytes | 901,345 |
| Measured CLI executable SHA-256 | `bc59657b08c99609ec09329264babe293638905925885f5aba91b9f5dbd81875` |

The current head follows the first published commit
`1e9f36bc4575c1489447be8dbde17dd877fe3865`, whose parent is the original main.
Its tree equals the complete tree measured locally, including all seven
modified and three added files. [Follow-up publication evidence](publication-2026-12-04-followup.json)
records that comparison and the observed draft/open/unmerged state. The
[first publication](publication-2026-12-04.json) remains unchanged. A published
draft is not an adopted runtime or an accepted task.

## What is exercised

The work-item brief and actual `driver_config` now use the declared effect
expectation. A read-only assessment does not require a file write. Artifact
instructions, `require_action`, registered tools and the permission cascade
keep their existing meaning. The new `--evidence-dir` option requires a work
item and directly conflicts with literal-prompt and stdin-prompt modes.

After admission, the work-item path prepares a fresh directory below a
resolved external parent. It stores exact final-answer bytes, the unchanged
readiness receipt and learning trace, and a local index with byte counts and
digests. The index is published last. It preserves native completion, output
state and delivery refusal separately from `task_acceptance: not_assessed`.

The private persistence seam has positive and adverse controls for absent,
empty and whitespace-only output, protected workspace aliases, fixed safe
filenames, preexisting files and symlinks, partial capture failure, index
collision and changed receipt bytes. These constructed-summary tests are
distinct from the following real runtime compositions:

| Native composition | Final output | Native outcome | Capture outcome |
| --- | --- | --- | --- |
| Read a protected fixture, first assessment | Exact 76 UTF-8 bytes | `Completed` | Complete, task acceptance unassessed |
| Read again, same task and timestamp | Exact 60 UTF-8 bytes | `Completed` | Separate capture; earlier answer and receipt preserved |
| Same read under artifact expectation | Exact 76 UTF-8 bytes | `NoEffect` | Complete evidence of the negative native outcome |

These three compositions use the actual driver, tools, capability cascade,
audit, snapshot, receipt, trace and private capture code. Only the model
connector is scripted. A synthetic verified read allowlist is used; no live
producer/profile eligibility or authority is supplied. Each capture checks the
declared 27-byte protected `README.md` **after** full persistence. The report
retains exact answer, receipt, trace, index and audit UTF-8 bytes, their sizes
and SHA-256 digests. Independent review rechecked those links against the raw
test output.

A separate actual CLI control reads a local mock task and readiness response,
then refuses at `CONTRACT_AUTHORITY_UNAVAILABLE`. No model credential is
inherited and no capture directory is created. This is negative admission
evidence, not a successful admitted work-item execution.

## Native checks

Rust/Cargo **1.89.0**, the original lockfile, offline dependencies and default
CLI test features were retained. The two baseline controls add only the new
external test file; each must fail at its named assertion. The complete
candidate then produces:

| Target | Passed | Ignored |
| --- | ---: | ---: |
| `read_only_output` | 4 | 0 |
| Original `run_effect` | 7 | 0 |
| Original `run_work_item` | 6 | 0 |
| Original `run_work_item_readiness` | 11 | 1 |
| `docs_truth` | 6 | 0 |
| `prose_claims` | 14 | 0 |
| `printed_output` | 14 | 0 |
| Library filter `work_item::` | 11 | 0 |
| **Total** | **73** | **1** |

Formatting passes. The six original work-item tests belong to main; the
seventh task-identity regression belongs to the separate [PR298 proposal](../task_identity/adoption/README.md).
This proposal does not silently include that guard.

The [last local Rust 1.89 Clippy result](lint-2026-12-04-final.json) remains
**failed** on the first published tree: two `similar_names` diagnostics in
unchanged `usage.rs:167,182`. That `--no-deps --lib --tests -- -D warnings`
invocation stopped at the library and did not establish a binary-target or
full-workspace lint pass.

The [first remote CI observation](ci-2026-12-04-initial.json) separately records
five successful checks, one skipped and three failed. Clippy 1.100.0 found
`main` at 101/100 lines. The follow-up extracts the existing optional Demo
stdin resolution into a private helper without changing its behavior. The
complete native corpus and formatting were then rerun on the new exact tree.
The other two first-head failures concern the unchanged yanked
`pin-project-lite 0.2.17` dependency and missing change-admission receipt.
The [updated-head CI snapshot](ci-2026-12-04-followup.json) records successful
`cargo fmt`, `cargo clippy` and `cargo test` steps. At that UTC observation,
five complete checks succeeded, one was skipped, two failed, and `lint-test`
was still running its final governance/platform verification. Its overall
status was not relabeled as success. The two failures remain the denied
yanked-dependency warning and missing change-admission receipt.

The [terminal CI observation](ci-2026-12-04-terminal.json) subsequently records
**six successful checks, one skipped and two failed**. `lint-test` completed
successfully, including its final governance/platform verification. The two
dependency/admission failures remain. The preceding snapshot is preserved as
observed; neither observation establishes owner adoption or release.

## Preserved adverse and intermediate evidence

| Record | What it establishes |
| --- | --- |
| [First native attempt](results-2026-12-04-first-attempt.json) | 72 passed, one failed, one ignored: `--prompt` could excuse the missing required work item under Clap's conflict/requirement rules. This candidate was refused. |
| [CLI-corrected native attempt](results-2026-12-04.json) | Direct conflicts and explicit error-kind controls pass; 73 passed, one ignored. Its embedded manifest identifies its own earlier tree. |
| [First scoped lint attempt](lint-2026-12-04-first-attempt.json) | Two new functions exceeded the line limit; unchanged date-helper names also triggered diagnostics. |
| [First helper extraction](results-2026-12-04-final.json) | 73 passed, one ignored and formatting passed on that intermediate tree. |
| [Intermediate lint result](lint-2026-12-04.json) | The test helper still exceeded the line limit; that measured warning required one further test-only extraction. |
| [Last local scoped lint](lint-2026-12-04-final.json) | Two unchanged `usage.rs` diagnostics on the first published tree; the library failure does not clear the binary target. |
| [First published native result](results-2026-12-04-reviewed.json) | First published tree, 73 passed, one ignored, both specific baseline failures, formatting and exact checkout restoration. |
| [First published CI](ci-2026-12-04-initial.json) | The changed `main` exceeds the remote line limit; dependency and admission failures are recorded separately. |
| [Final native result](results-2026-12-04-ci-fix.json) | After the private Demo helper extraction: current manifest/tree, 73 passed, one ignored, both baseline failures, formatting and exact restoration. |
| [Follow-up CI snapshot](ci-2026-12-04-followup.json) | New-head formatting, Clippy and Cargo test steps pass; full check statuses, two separate failures and the still-running verification are retained as observed. |
| [Terminal follow-up CI](ci-2026-12-04-terminal.json) | Six checks succeeded, including the complete `lint-test`; one skipped and two dependency/admission failures remain. |

Every native and local lint report embeds its own manifest and exact patch
bytes. Remote CI observations retain check identities and diagnostic excerpts;
they are not full log archives. Earlier reports are not relabeled to match the
latest patch. Their recorded outputs and failed status remain intact.

## Reproduce the bounded native check

Use the single coordinated canonical Agent System checkout on `main`, at the
exact baseline commit, with a clean index and no additional source files.
Hold the exclusive source/build-cache lease throughout. Provide an installed
Rust/Cargo/rustfmt 1.89.0 toolchain and the locked dependencies in Cargo's local
cache. From this architecture repository:

```bash
python3 conformance/read_only_output/run.py \
  --source-checkout /path/to/canonical/arcana-agent-system \
  --cargo /path/to/rust-1.89.0/bin/cargo \
  --rustc /path/to/rust-1.89.0/bin/rustc \
  --build-dir /path/to/separate/cargo-target \
  --output conformance/read_only_output/results-replay.json \
  --manifest-sha256 545a20a31749556d07117ff41191636f0fc4e7388e144dc62aa8e4e821cb9e11
```

Use a new report filename on each invocation. [The runner](run.py) verifies
the full actual source tree, index bytes, file modes and executable identities;
it applies and reverses only its frozen owned patch. Unexpected changes or
unconfirmed child-process cleanup refuse restoration rather than resetting
the checkout. It is a harness for reviewed local processes, not a sandbox for
arbitrary code that deliberately escapes its process group. All recorded
phases restored the exact baseline. The published proposal has the measured
tree; the local checkout remains on the original main.

## Limits that remain

The capture identifier is local correlation, not authenticated attempt
identity. The existing `task_id@recorded_at` trace identity is preserved,
including equal values in the repeat-run control. The production capture does
not copy the external audit log. Native effect snapshots precede retention and
retain their exclusions; read-only expectation does not prohibit mutation.

Exclusive creation and index publication assume a stable operator-controlled
parent. They do not provide hostile-ancestor-swap protection or a multi-file
crash transaction. A final directory-sync and cleanup failure can leave a
written index while the command returns failure. Capture completion does not
establish semantic correctness, protected-source policy eligibility or task
acceptance.

R1.4c remains active. R1.2 producer/profile agreement, R1.3 authority integration,
effective task policy, criterion integration, owner adoption and the actual
accepted/recoverable task remain open. See the [dated progress report](../../docs/progress/READ-ONLY-OUTPUT-2026-12-04.md)
and [roadmap](../../ROADMAP.md).
