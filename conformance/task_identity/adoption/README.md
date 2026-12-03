# Upstream adoption of the task-identity guard

This package prepares a narrow upstream review proposal for Agent System
[`6df7a605e608c68e031e5d11323b29e70058c4bf`](https://github.com/Arcanada-one/arcana-agent-system/tree/6df7a605e608c68e031e5d11323b29e70058c4bf).
It preserves the earlier [six-line guard and three-case evidence](../README.md)
unchanged. The additional work is a native regression in the owning component
and its required changelog entry.

**Local validation, 3 December 2026:** the new regression fails on the baseline;
the complete proposal passes 18 native tests with one existing ignored test,
and formatting passes. Targeted Clippy fails on two diagnostics in unchanged
dependency-module source. The [execution report](results-2026-12-03.json)
therefore retains `status: failed`; no failed gate is rewritten as passed.
**Published for review:** [draft PR #298](https://github.com/Arcanada-one/arcana-agent-system/pull/298),
commit `e1240027560ec028439fb974cd7fed5a6ddf7f43`. The
[API readback record](publication-2026-12-03.json) confirms the remote tree equals
the tested proposal, with exactly three changed files. The PR remains open,
draft and unmerged; publication does not close the owning component's gates.

## Exact proposed source

[`upstream-adoption.patch`](upstream-adoption.patch) changes only:

| Upstream path | Change |
| --- | --- |
| `crates/cli/src/work_item.rs` | The previously measured six-line comparison of returned `item.id` with requested `request.id`, before printing the returned row or binding its contract |
| `crates/cli/tests/run_work_item.rs` | One regression with an HTTP-200 response for another task, a valid local contract and a ready response |
| `CHANGELOG.md` | A `Fixed` entry under `Unreleased` describing the new refusal and its precedence |

The [manifest](manifest.json) retains the before/after file hashes and Git blob
identities. Patch SHA-256:
`b6677ecaf8cb60ac4250ca3c268a3246402dc16a7046efc6ca88aaea72ebbc20`.
Proposed complete tracked tree:
`348053b45d901d8469ab64d73da587b902fccb96`.
This is the complete tracked tree measured during the successful native tests
and independently confirmed in the published draft. Owner acceptance and a
released runtime remain separate from that byte identity.

The regression asserts the new refusal and `completed: false`, exactly one GET
for the requested task and no readiness request, no foreign task ID/title or
contract status printed, and no receipt or other file in its temporary working
directory. Its contract is digest-valid so that, without the guard, the native
CLI can reach the existing authority refusal. The existing matching-task and
HTTP-403 controls remain in their original suites.

## Measurement procedure

[`run.py`](run.py) requires exclusive ownership of the single upstream checkout
and build directory. It performs two separate source phases:

1. Apply only the new test, build the actual CLI and native test artifacts, and
   run only that test. Require a failure whose observed CLI refusal is
   `CONTRACT_AUTHORITY_UNAVAILABLE`, then restore the exact baseline.
2. Apply the complete three-file patch, rebuild the actual artifacts, run
   `run_work_item` and `run_work_item_readiness`, then run formatting and targeted
   Clippy checks. Restore the exact baseline again.

### Recorded native and lint results

| Phase or check | Actual result | Meaning |
| --- | --- | --- |
| New regression on baseline implementation | 0 passed, 1 failed, 6 filtered; CLI refusal `CONTRACT_AUTHORITY_UNAVAILABLE` | The new assertion detects the reproduced task-row identity gap |
| Full proposal: `run_work_item` | 7 passed, 0 failed | The mismatch refusal and existing task/contract/403 cases pass |
| Full proposal: `run_work_item_readiness` | 11 passed, 0 failed, 1 ignored | Existing readiness behavior is retained; the ignored timeout case was not exercised |
| `cargo fmt --all -- --check` | Passed | Source formatting matches the installed official Rust 1.89 formatter |
| Targeted `cargo clippy ... -- -D warnings` | Failed, exit 101 | Two `duplicated_attributes` findings in unchanged execution-boundary modules; complete lint success is not established |

Clippy reports duplicate `cfg(unix)` attributes at
[`process.rs:9`](https://github.com/Arcanada-one/arcana-agent-system/blob/6df7a605e608c68e031e5d11323b29e70058c4bf/crates/execution-boundary/src/process.rs#L9)
and [`transcript.rs:3`](https://github.com/Arcanada-one/arcana-agent-system/blob/6df7a605e608c68e031e5d11323b29e70058c4bf/crates/execution-boundary/src/transcript.rs#L3),
also applied by their parent module at
[`lib.rs:41/44`](https://github.com/Arcanada-one/arcana-agent-system/blob/6df7a605e608c68e031e5d11323b29e70058c4bf/crates/execution-boundary/src/lib.rs#L41).
All three files match the pinned baseline. They are outside the proposal and
were not edited. The native successes and failed lint output are retained
together, with no exemption requested.

The [post-run integrity review](verification-2026-12-03.json) independently
checks the frozen report, runner/helper inputs, exported source bodies and
executable hashes after the lint attempt. Both source phases restored clean
`main` at the exact baseline tree. The native report SHA-256 is
`ece92f05db419bc9543a0273d458b210a9a2e78d4060dd5695681e16d403aa66`.

The [first harness attempt](results-first-attempt-2026-12-03.json) stopped before
building: Git's default indent heuristic moved an identical test attribute
between patch context and added lines. The source bytes matched the planned
test, but the exact diff serialization check correctly refused automatic
reversal. A [separate inspected recovery](results-first-attempt-restoration-2026-12-03.json)
verified the HEAD, branch, index, file hashes and full diff with
`--no-indent-heuristic`, then reversed only that test patch. The corrected runner
uses that explicit flag. Both records are retained; this was a harness
normalization failure with zero builds and zero tests, not an upstream test
result.

Example invocation with already installed, official Rust 1.89 tools:

```bash
python3 conformance/task_identity/adoption/run.py \
  --source-checkout /path/to/arcana-agent-system \
  --cargo /path/to/rust-1.89.0/bin/cargo \
  --rustc /path/to/rust-1.89.0/bin/rustc \
  --build-dir /path/to/external-build-cache \
  --export-dir /path/to/new-external-source-export \
  --report conformance/task_identity/adoption/results-reproduction.json
```

The tool directory must also contain the matching `rustfmt`, `cargo-fmt`,
`cargo-clippy` and `clippy-driver`. The runner uses Cargo's `--locked --offline`
mode and a constructed environment with isolated XDG directories. No inherited
Arcana tokens, URLs, proxies, compiler wrappers or build-stamp overrides are
passed to the Cargo or native processes. The native suites supply their own
synthetic key files and Wiremock loopback URLs.

## Evidence and restoration boundaries

The runner selects the CLI and both test executables from Cargo's emitted
artifacts, checks their source manifest and build-directory ownership, hashes
them and supplies the selected CLI through `CARGO_BIN_EXE_arcana`. Each build
refreshes the CLI package so its build script observes the actual dirty tree.
`6df7a60-dirty` therefore describes the baseline HEAD plus local changes; the
separately computed complete working-tree hash identifies the precise source.

Every source phase verifies the unchanged full diff, branch, index, file modes
and hashes before reversal. Child process groups are terminated before cleanup
on interruption. Unexpected changes are preserved for inspection, with no broad
reset. The tracked tree is computed without modifying Git's index or object
database. Report paths are restricted to this directory's `results-*.json`.
The three exact tested source files are also exported to a new external
directory for the separately reviewed upstream draft; the public evidence keeps
their hashes and the patch instead of duplicating complete upstream files.

The model boundary remains a missing-token continuation sentinel and source
control-flow conclusion. There is no measured model-endpoint request counter.
No authority grant, accepted task or production-service result is part of this
package. The change binds a returned task row to the requested ID; it does not
supply authorization, an accepted producer profile or task acceptance.

## Review and upstream gates

The pinned upstream [agent instructions](https://github.com/Arcanada-one/arcana-agent-system/blob/6df7a605e608c68e031e5d11323b29e70058c4bf/AGENTS.md)
and [CI workflow](https://github.com/Arcanada-one/arcana-agent-system/blob/6df7a605e608c68e031e5d11323b29e70058c4bf/.github/workflows/ci.yml)
remain the owning component's rules. The new behavior has an Unreleased entry;
this proposal does not ask for a changelog waiver, assume a collective role or
merge itself. Targeted native checks do not claim full workspace, security audit
or release verification. The branch is protected; the integration could not
read its detailed protection configuration, so no complete list of required
merge checks is inferred here.
