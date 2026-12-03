# Requested and returned task identity

This bounded characterization exercises the **actual `arcana run --work-item`
CLI** built from unchanged public Agent System commit
`6df7a605e608c68e031e5d11323b29e70058c4bf`. It compares a matching task row, a row
whose `id` is different from the requested task, and an HTTP 403 response. All
responses are authored synthetic fixtures served on loopback. There is no live
task, authenticated authority provider, accepted result or production service
configuration.

The purpose is to distinguish an identity rejection from a later authority
refusal. A process that exits unsuccessfully in both cases does not establish
that it rejected the same condition. This check supports the R1.3 preparation
in the [roadmap](../../ROADMAP.md); it cannot close that gate.

## Native result: 3 December 2026

[results-2026-12-03.json](results-2026-12-03.json) records a successful build
using official Rust/Cargo 1.89.0 and all three actual CLI observations below.
The source remained tracked-clean at the pinned commit before and after the
run. The binary reported `arcana 0.2.0 (6df7a60)` and its SHA-256 was
`ff53b352bc9baa7b30e04f00b865ad5ea62c56e5e86ed893893a87289bac4763`.

[cases.json](cases.json) is pinned to this exact baseline. Every case requests
`synthetic-task-a`; the two HTTP 200 task fixtures differ only in their `id`.
Both receive the same valid local contract and readiness for the requested task.

| Case | Task response | Observed refusal at the pinned baseline | Observed readiness GETs |
| --- | --- | --- | --- |
| Matching task control | HTTP 200, `id = synthetic-task-a` | `CONTRACT_AUTHORITY_UNAVAILABLE` | 1 |
| Foreign task identity | HTTP 200, `id = synthetic-task-b` | `CONTRACT_AUTHORITY_UNAVAILABLE` | 1 |
| Forbidden task control | HTTP 403 | `WORK_ITEM_UNREADABLE` | 0 |

These are **characterization expectations**, including an adverse outcome. A
passing report means the recorded behavior matched this table; it does not mean
the baseline validates task identity or is ready for an authorized pilot.
All three processes exited with code 1 and `completed: false`; their protected
files were unchanged and no receipt was created. The foreign-id response and
the matching response both reached `CONTRACT_AUTHORITY_UNAVAILABLE`. This is a
measured identity-check gap on the existing CLI, while its default authority
refusal still prevented admission.

The source explains why the foreign row can reach the authority gate:

- [`MuneralClient::work_item`](https://github.com/Arcanada-one/arcana-agent-system/blob/6df7a605e608c68e031e5d11323b29e70058c4bf/crates/connectors/src/muneral.rs#L164-L207)
  deserializes a successful response without comparing its `id` with the
  requested identifier.
- [The work-item path](https://github.com/Arcanada-one/arcana-agent-system/blob/6df7a605e608c68e031e5d11323b29e70058c4bf/crates/cli/src/work_item.rs#L86-L137)
  uses the returned row's digest and project, but the request's task identifier
  for readiness and the authority scope. It makes no intervening row-identity
  comparison. Readiness does separately verify its own `taskId`.
- [The admitted continuation](https://github.com/Arcanada-one/arcana-agent-system/blob/6df7a605e608c68e031e5d11323b29e70058c4bf/crates/cli/src/work_item.rs#L200-L279)
  would later use the returned row's identity in its receipt and learning trace.
  This continuation is behind the unavailable authority provider at this pin;
  the observation is not evidence that such a receipt was issued.

Before adding a working authority adapter, the owning component should reject
a returned task whose identifier differs from the requested task **before** it
uses the returned binding or asks for readiness. The intended regression needs
the matching control to continue to authority and the mismatched case to refuse
before readiness. The HTTP 403 control distinguishes this from transport access
denial. Any implementation and release remain component-owner decisions.

[requested-task-identity.patch](requested-task-identity.patch) contains the
minimal proposed CLI guard against this exact baseline. It compares the two
identifiers immediately after the task fetch and returns
`WORK_ITEM_IDENTITY_MISMATCH` with static text before printing the returned row,
loading its contract or requesting readiness. The six-line patch was applied
locally, compiled and measured on 3 December 2026. It is retained for owner
adoption; it is not an upstream release or an authority adapter.

## Validated adoption patch

[results-guard-2026-12-03.json](results-guard-2026-12-03.json) records the same
three actual CLI cases with that exact patch. The manifest and raw response
fixtures match the baseline run; only the foreign case's expected refusal and
readiness request count change.

| Case | Patched CLI observation | Readiness GETs | Comparison with baseline |
| --- | --- | --- | --- |
| Matching task control | `CONTRACT_AUTHORITY_UNAVAILABLE` | 1 | Unchanged |
| Foreign task identity | `WORK_ITEM_IDENTITY_MISMATCH` | 0 | Refuses before contract/readiness; no returned foreign identifier is logged |
| Forbidden task control | `WORK_ITEM_UNREADABLE` | 0 | Unchanged |

All three behavioral controls passed, with exit code 1, `completed: false`,
unchanged protected files and no receipt. The patch SHA-256 is
`d794da82e9a5a2cf584a8b10d6cc6191ddfc09115c11571ea9226a9a0db693c3`.
The report records its exact full Git diff and original/patched file hashes.
The rebuilt binary truthfully reports `6df7a60-dirty`; its SHA-256 is
`2df5377170c2e70c641851499d64f1fc78cb698efe19c32c283d4a192c036658`.
The source revision alone does not identify this patched binary: its recorded
patch, source diff and Cargo artifact provide the additional provenance.

After the cases, the runner reversed only its unchanged patch and verified the
original tracked-clean source at `6df7a605e608c68e031e5d11323b29e70058c4bf`, tree
`73fb41af7e5ae6da1094fd854550e06741a4c799`. It made no upstream commit, branch or
remote change. This is a tested local adoption patch; the shipped source still
needs its own integration, review and release.

## Run

Use Python 3.10 or newer, an unchanged checkout at the exact commit above, and
explicit official Rust and Cargo executables. Keep the build directory outside
both repositories. For example, from this repository's root:

```bash
python3 conformance/task_identity/run.py \
  --source-checkout ../arcana-agent-system \
  --cargo ../native-build/rust-1.89.0/bin/cargo \
  --rustc ../native-build/rust-1.89.0/bin/rustc \
  --build-dir ../native-build/cargo-target \
  --report conformance/task_identity/results-2026-12-03.json
```

The runner does not accept an arbitrarily labelled executable. It checks the
source HEAD and clean tracked tree, hashes the relevant source and fixture
files, and runs:

```bash
cargo build --locked -p arcana-agent --bin arcana --message-format=json
```

It selects the binary from the successful Cargo artifact for the exact CLI
manifest, checks its embedded revision, and records the binary hash. It verifies
source, input and binary stability again after the cases. The build directory
can reuse dependency artifacts. This is a recorded local build, not a claim of
a hermetic build or independent supply-chain attestation.

Each CLI subprocess receives a constructed environment with `PATH`, `LANG`,
isolated XDG config/data/cache/state directories, a loopback Muneral URL and the
path to a synthetic mode-0600 key file. It receives no inherited Arcana settings,
model token, proxy variables, authority grant or model endpoint override. The
normal production-model configuration checks remain intact. The contract,
protected sentinel, key and runtime state live in temporary directories.

The report retains exact UTF-8 response bytes and their hashes, an ordered log
of request method/path/status and response-body hash, actual CLI output, refusal
markers, exit codes and protected-file hashes. Request headers are never
recorded. Process output paths are normalized for publication; its recorded hash
covers the original bytes before normalization. Each command has bounded output
and lifetime, and the local HTTP server is stopped after each case.
Report destinations are restricted to this directory and `results-*.json` or
`build-failure-*.json` names, checked before any subprocess or write. A report
cannot be directed at an unrelated conformance corpus or machine oracle.

### Reproduce the patch measurement

The separate [run_guard.py](run_guard.py) reuses the frozen baseline helper and
corpus, so the earlier reports retain their original runner hashes. It needs
exclusive use of the source checkout and build directory for the duration of
the run:

```bash
python3 conformance/task_identity/run_guard.py \
  --source-checkout ../arcana-agent-system \
  --cargo ../native-build/rust-1.89.0/bin/cargo \
  --rustc ../native-build/rust-1.89.0/bin/rustc \
  --build-dir ../native-build/cargo-target \
  --report conformance/task_identity/results-guard-2026-12-03.json
```

The runner requires the exact clean baseline on `main`, the fixed patch hash
and the original target-file hash. It snapshots the patch bytes, applies that
snapshot, and requires the entire working diff to match it. Its fresh
`cargo clean -p arcana-agent` rebuild ensures the CLI build script observes the
modified source and emits a dirty stamp; the report verifies the actual Cargo
binary artifact and its hash.

On completion or a caught failure, restoration checks the current branch,
index, full tracked diff, target bytes and mode before reversing the retained
patch. An unexpected change is preserved for inspection, with restoration
reported as refused or failed. The patch runner's command supervisor stops the
child process group on interruption or another exception before restoration
can begin. No general reset or broad checkout is used. Patch reports are
restricted to `results-guard-*.json` in this directory.

A shared-session peer reviewed the lifecycle and independently checked the
retained baseline and patched observations. This review is local diagnostic
review, not acceptance by an upstream component owner.

## Limits of the observation

The unavailable provider refuses before the admitted continuation in the
[actual CLI source](https://github.com/Arcanada-one/arcana-agent-system/blob/6df7a605e608c68e031e5d11323b29e70058c4bf/crates/cli/src/work_item.rs#L118-L224).
The absent `ARCANA_MC_TOKEN` also makes its missing-token failure a continuation
sentinel. This harness does **not** attach a model-endpoint request counter and
does not report a measured zero for model calls. In particular, it does not use
the diagnostic model-probe constructor to bypass the
[normal model-origin restriction](https://github.com/Arcanada-one/arcana-agent-system/blob/6df7a605e608c68e031e5d11323b29e70058c4bf/crates/connectors/src/model_connector.rs#L133-L179).

The matching task control is a control for reaching the authority refusal, not
a positive authenticated execution. Readiness and task-row identity are not
authority proofs. R1.3 still requires an authenticated task-run adapter, exact
subject/issuer/scope bindings and current-generation evidence; R1.4 still needs
an accepted task result and recovery evidence.

## Rust 1.88 build failure

[build-failure-rust-1.88-2026-12-03.json](build-failure-rust-1.88-2026-12-03.json)
preserves the failed unmodified Linux CLI build using official Rust 1.88.0.
Cargo selected locked `rustyline 18.0.1`, whose calls to `File::lock` and
`File::lock_shared` produced three `E0658` errors for the unstable `file_lock`
feature. This failed build executed no identity cases.

The upstream workspace
[declares Rust 1.88](https://github.com/Arcanada-one/arcana-agent-system/blob/6df7a605e608c68e031e5d11323b29e70058c4bf/Cargo.toml#L18),
while its [toolchain file selects `stable`](https://github.com/Arcanada-one/arcana-agent-system/blob/6df7a605e608c68e031e5d11323b29e70058c4bf/rust-toolchain.toml).
This is an observed compatibility discrepancy for this locked CLI on this
platform, separate from the task-identity finding. No lockfile, dependency,
compiler feature gate or upstream source was altered to bypass it.
