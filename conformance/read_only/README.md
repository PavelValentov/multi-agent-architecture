# Native read-only scenario characterization

**Measured 3 December 2026:** eleven scripted component cases and all seven
original `run_effect` integration tests passed their stated expectations on
unchanged Agent System commit `6df7a605e608c68e031e5d11323b29e70058c4bf`.
[results-2026-12-03.json](results-2026-12-03.json) retains the actual observations,
build artifacts, request/output evidence and source checks.

The native `ReadOnly` flag is an **outcome expectation**: it permits a task to
finish without creating an artifact. It is not a source-write prohibition.
These measurements prepare the [R1 scenario](../../ROADMAP.md#selected-scenario)
and its [criterion-specific acceptance boundary](../../docs/integration/read-only-acceptance.md).
They do not demonstrate an admitted task, authenticated authority, production
model call, owner acceptance or recovery of an accepted result.

## What actually ran

[probe.rs](probe.rs) links the actual `arcana_cli` and `arcana_core` libraries
produced by Cargo from the original locked workspace. It calls the public
`run::assemble`, `driver_config`, `summarize` and `verdict_of` APIs, following the
owning component's existing
[run_effect tests](https://github.com/Arcanada-one/arcana-agent-system/blob/6df7a605e608c68e031e5d11323b29e70058c4bf/crates/cli/tests/run_effect.rs).
The connector returns a fixed script. The driver, permission cascade,
dispatcher, read/write/edit/bash implementations, effect measurements and
durable audit log are the real components.

The probe does not invoke the full work-item CLI, whose unavailable authority
provider would stop before this boundary. No authority provider is replaced or
bypassed. The probe uses the public component composition seam directly, as the
upstream integration tests do. It never instantiates an HTTP model client or
supplies a model endpoint override, task credential or authority grant.

## Measured cases

[cases.json](cases.json) declares the scripts, expectations, protected file and
exact final-output oracle before execution. The protected source is one
synthetic regular file, `README.md`, initially 32 bytes. All scripted task calls
target that file. The final response is fixed, so the same output identity can
accompany a successful read, an impermissible source change or an incomplete
measurement.

| Case | Actually executed tools | Native tree change | Native verdict | Observation for the R1 scenario |
| --- | --- | --- | --- | --- |
| `read-only-read` | `read` | `false` | `Completed` | Complete unchanged-source control with retained final output |
| `artefact-read` | `read` | `false` | `NoEffect` | Same read under an artifact expectation refuses completion |
| `read-only-write` | `write` | `true` | `Completed` | ReadOnly alone permits an actual source mutation |
| `artefact-write` | `write` | `true` | `Completed` | Actual-write positive control for the artifact expectation |
| `read-only-bash-write` | `bash` | `true` | `Completed` | Shell mutation is measured even though `effect.writes` is empty |
| `read-only-unmeasured` | `read` | `null` | `Completed` | Native source measurement is incomplete |
| `artefact-unmeasured` | `read` | `null` | `Completed` | Incomplete measurement also bypasses the artifact-effect refusal |
| `allowlist-read` | `read` | `false` | `Completed` | Existing restricted allowlist permits the read control |
| `allowlist-write-denied` | None | `false` | `PermissionDenied` | `write` is refused at `contract-allowlist` before execution |
| `allowlist-bash-denied` | None | `false` | `PermissionDenied` | Shell write is refused at the same policy layer |
| `allowlist-edit-denied` | None | `false` | `PermissionDenied` | Valid `edit` call is refused at the same policy layer |

The three denied cases have one attempted call, one denied call, zero executed
calls and unchanged protected bytes. Their actual audit decisions are `Denied`
at `contract-allowlist`; the result outcome is `denied`. They are policy
observations, not malformed-call or unknown-tool schema refusals.

The restricted binding is an authored synthetic **legacy baseline**
[contract fixture](fixtures/read-contract.json), admitted to the component's
allowlist layer through the existing `verify` API. It demonstrates that
mechanism's tool-name restriction. It does not establish protected policy
derivation, PR273 profile agreement, producer eligibility, a legitimate issuer
or permission to run a live task.

### Real incomplete snapshots

The two unmeasured cases start with one auxiliary filename containing a
non-UTF8 byte. Its raw filename is recorded as hex
`756e6d656173757265642dff`; no invalid-UTF8 filename is emitted as text. The
harness creates this auxiliary file **before both snapshots** on the declared
Linux/POSIX platform. The native
[snapshot walker](https://github.com/Arcanada-one/arcana-agent-system/blob/6df7a605e608c68e031e5d11323b29e70058c4bf/crates/cli/src/effect.rs#L375-L420)
marks both snapshots incomplete. The probe does not assign `complete` or
`tree_changed` and does not relocate the workspace.

The known `README.md` remains at the same path with the same independently
measured bytes. That scoped observation coexists with the native walk's
incompleteness; it cannot be widened into complete measurement of the native
tree. Both native tree digests and `tree_changed` are `null`. The actual
`verdict_of` still returns `Completed`, consistently with the current
[effect refusal semantics](https://github.com/Arcanada-one/arcana-agent-system/blob/6df7a605e608c68e031e5d11323b29e70058c4bf/crates/cli/src/effect.rs#L229-L255).
An R1 result assessor must retain that measurement limitation.

### Prompt, catalogue and output

The report captures the actual configured system prompt and each
`ExecuteRequest` received by the scripted connector. Path-normalized system
prompts for `read-only-read` and `artefact-read` are identical. Both advertise
`read`, `write`, `edit`, `grep` and `bash`. With the explicit restricted binding,
the advertised catalogue contains only `read` and `grep`; tools remain
registered so valid forbidden calls can receive the policy refusal. The first
dispatched system prompt agrees with the configuration in these controls.

This directly measures the public driver-config boundary. The private
work-item prompt's unconditional instruction to write a deliverable remains a
separate [source finding](https://github.com/Arcanada-one/arcana-agent-system/blob/6df7a605e608c68e031e5d11323b29e70058c4bf/crates/cli/src/work_item.rs#L355-L392).
The component run does not claim to have passed the unavailable work-item
authority gate to observe that private prompt in a live task.

Eight cases produce final text. The evidence harness retains the exact UTF-8
bytes returned in `RunOutput.final_text` under [outputs/](outputs/), outside the
temporary protected workspace. Their hashes all match the predeclared oracle:

```text
1579c8c57f42db95a00a52373d39817a9fcf9055d8e0561cc63c9c0ccc4addc1
```

The three policy refusals have no final output. Retention is an explicitly
attributed harness operation after the native observation. The output hash
checks identity of this fixed synthetic response; it does not grade its
reasoning, citations or truth. The separate
[bounded result assessor](../../scripts/assess_read_only_result.py) consumes the
native evidence, independently declared criteria and retained output bytes.

## Reproduce

Use Python 3.10 or newer, the exact clean upstream checkout on `main`, and
explicit matching Rust/Cargo executables. The recorded build used official
Rust/Cargo 1.89.0 on Linux x86-64. Keep the build directory outside both source
repositories and coordinate exclusive build-cache access.

```bash
python3 conformance/read_only/run.py \
  --source-checkout ../arcana-agent-system \
  --cargo ../native-build/rust-1.89.0/bin/cargo \
  --rustc ../native-build/rust-1.89.0/bin/rustc \
  --build-dir ../native-build/cargo-target \
  --report conformance/read_only/results-reproduction.json
```

[run.py](run.py) first checks the exact clean source, captures its inputs and
builds the original test target:

```bash
cargo test --locked -p arcana-agent --test run_effect --no-run --message-format=json
```

It obtains the actual libraries and test executable from Cargo artifact
messages and verifies the CLI manifest path. It links the probe with the same
compiler against those libraries, preserving their dependency/feature
resolution and original lockfile. The original seven tests and the eleven
probe cases then run with constructed `PATH`/`LANG` and isolated XDG
config/data/cache/state directories. They inherit no Arcana configuration or
credentials. The only shell command in the authored probe corpus is a bounded
write to its temporary synthetic `README.md`.

The runner records source and artifact hashes before and after execution. The
measured native probe SHA-256 is
`21bbcd22189afada3a62a3534d1a27cbc3855ebb8a1af92bb5481a947206f363`.
The source stayed unchanged on `main`, tree
`73fb41af7e5ae6da1094fd854550e06741a4c799`. No upstream tracked source, index,
branch or remote was changed. Command supervision bounds lifetime and output;
report paths are restricted to `results-*.json` in this directory, and retained
outputs are restricted to the declared case filenames under `outputs/`.

## Evidence limits

The native effect snapshot excludes `.git`, `.arcana` and ignored paths and
hashes symlink target strings. It is not a measurement of every filesystem
effect. The report separately records all regular fixture-workspace files,
including the `.arcana/denied` evidence created by the refusal cases. Those
runner-scratch writes do not change the native source-tree digest. The explicit
protected-file comparison covers the declared synthetic `README.md` only.

The retained source/output checks are local observations. They do not supply
authority, enforce a future dispatch boundary, establish cross-process
revocation, prove post-snapshot receipt/trace writes are permitted, or attest an
accepted task. `ReadOnly`, contract policy, complete measurement, output identity
and task acceptance remain separate requirements. A passing characterization
report includes the adverse `Completed` observations above and cannot be read
as successful completion of R1.4.
