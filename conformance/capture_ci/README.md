# Capture proposal: test and CI integration repair

**Measured:** 4 December 2026, Europe/Istanbul. Machine timestamps are UTC.
This package verifies a bounded correction to the existing draft
[PR299](https://github.com/Arcanada-one/arcana-agent-system/pull/299).
It preserves the earlier [audit producer evidence](../capture_audit/README.md)
and both finite [v1](../../examples/read-only-capture/README.md) and
[v2](../../examples/capture-owned-audit/README.md) reader profiles.

The repaired tree passes **99 native tests**, with one existing ignored test,
formatting, workspace all-target Clippy and environment declarations passing.
It is published as
[`a884e3184173f9a516f37d5fcdf98ad83ef195f6`](https://github.com/Arcanada-one/arcana-agent-system/commit/a884e3184173f9a516f37d5fcdf98ad83ef195f6).
The [publication record](publication-2026-12-04.json) verifies the exact tree,
parent and non-forced update with an expected-head lease. PR299 remains an open
unmerged draft. See the [progress report](../../docs/progress/CAPTURE-CI-2026-12-04.md)
for the separately observed remote CI state.

## Exact change

The previous head has three empty-assertion Clippy diagnostics and two platform
jobs failing the raw-spawn inventory. The
[initial source/CI snapshot](upstream-before-2026-12-04.json) retains the exact
source, check identities and minimal failure excerpts. The correction has five
changed paths relative to that head:

| Path | Change and purpose |
| --- | --- |
| `crates/cli/src/work_item/capture.rs` | Change only the `cfg(test)` module path to `tests/capture_audit_tests.rs` |
| `crates/cli/src/work_item/capture_audit_tests.rs` | Remove the old physical location |
| `crates/cli/src/work_item/tests/capture_audit_tests.rs` | Retain the same test module with two explicitly typed empty-array comparisons |
| `crates/cli/src/work_item/capture_audit_regression.rs` | Use an explicitly typed empty-byte comparison |
| `.env.example` | Declare the existing isolated-child marker, without a value, as required by the repository's environment checker |

The module name and exact child-test identity remain unchanged. The spawn
scanner excludes an actual `tests` path component; moving this already
test-only source uses that existing classification. The scanner, its runtime
allowlists, production execution logic, receipt/trace schemas, original lockfile
and governance files are unchanged. No lint or admission check is suppressed.

The environment declaration was a further concrete defect: the earlier CI
stopped before that step. The [retained first attempt](environment-first-attempt-2026-12-04.json)
applies the initial candidate, invokes the actual checker and observes exit 1
for `ARCANA_CAPTURE_AUDIT_ROUTING_CHILD`. Its source and index are restored
exactly. The [initial manifest](initial-manifest.json),
[full patch](initial-proposal.patch), [incremental patch](initial-repair.patch)
and [preparation](preparation-initial-2026-12-04.json) preserve that intermediate
tree. It was not published or measured as a native success.

## Source identity

| Object | Identity |
| --- | --- |
| Original main | `6df7a605e608c68e031e5d11323b29e70058c4bf` |
| Original main tree | `73fb41af7e5ae6da1094fd854550e06741a4c799` |
| Previous PR299 head | `ecd871a3ded3af3d77960680a71aaf4a5fe76106` |
| Previous head tree | `c517534d8fa355474917ec01e5b98e7afc2ec770` |
| Repaired complete tree | `cff79dfd274df8247d07e7fab95c3aa7f3ada0ab` |
| [Manifest](manifest.json) SHA-256 | `ff28c1bcd0b9f06c530c543fc41fe9ba4c8c0515915463a83b7becceb74d2b1f` |
| [Full proposal patch](upstream-proposal.patch) SHA-256 | `8b84d6f26a87bf2674f00cf9aed684488ca0155e359fb0073721c125880a9651` |
| [Repair patch](repair.patch) SHA-256 | `2e33f66b013790e56db531dc1148a9455a6bde9e27a335bf886ac809e1d38321` |
| [Runner](run.py) SHA-256 | `36deac906cf7e4033e359a3490f701aa27360e7f17fdb8e2ba7ee68bf9633272` |
| Unchanged `Cargo.lock` SHA-256 | `d63f8cab3de4b62dd965229fabff06144fc7118319a8bc49b89486ccaf8d795d` |

The [preparation record](preparation-2026-12-04.json) derives the complete tree
from immutable Git blobs, without editing the canonical main checkout or its
index. The full patch is against original main; the smaller repair patch is
against the previous PR299 head. These are different patch bases.

## Native measurement and reproduction

The [new native report](results-2026-12-04.json) records the actual commands,
output bytes and hashes, executable identities, test selection, complete source
trees and restoration. The [runner](run.py) verifies both historical support
implementations before importing them. It reuses the frozen 95-test capture
selection and formatting check, then runs all four existing spawn-gate tests,
workspace Clippy and the environment-declaration checker. The earlier named
red baseline remains historical; it is not rerun or relabeled here.

Use an exclusive lease over one clean canonical main checkout at the exact
base above, an outside build directory, a populated explicit Cargo cache and
official Rust/Cargo 1.100.1:

```bash
python3 -B conformance/capture_ci/run.py \
  --source-checkout /absolute/path/to/arcana-agent-system \
  --cargo /absolute/path/to/rust-1.100.1/bin/cargo \
  --cargo-home /absolute/path/to/cargo-cache \
  --build-dir /absolute/path/to/cargo-target \
  --output conformance/capture_ci/results-local.json \
  --manifest-sha256 ff28c1bcd0b9f06c530c543fc41fe9ba4c8c0515915463a83b7becceb74d2b1f
```

The report path must be new. `--rustc` defaults to the Cargo binary's sibling.
The isolated environment uses two build jobs, locked offline dependencies and
fresh XDG directories. It does not inherit model credentials, network proxies,
compiler wrappers or compiler flags. Workspace Clippy has the same workspace,
targets and denied-warning scope as upstream CI, with `--locked --offline`
added for this local measurement. Source restoration reverses only the frozen
owned patch after process cleanup and strict byte/mode/index checks.

The native total comprises the same 95 capture/output/trace tests plus all four
spawn-inventory tests. The one ignored readiness test remains ignored. Clippy
exit 0 is not a warning-free claim: Cargo retains unused-dependency manifest
warnings and the expected warning for the deliberately applied dirty source.
The declaration checker reports zero failures while retaining its existing
unresolved dynamic `env::var(k)` note; this is not proof that it resolves every
possible runtime key.

The [toolchain record](toolchain-2026-12-04.json) retains official package URLs,
archive SHA-256 values and actual versions. Initial cache preparation without
the managed network proxy failed at DNS resolution and was interrupted;
its [record](dependency-first-attempt-2026-12-04.json) and
[log](dependency-first-attempt-2026-12-04.log) remain. The subsequent
[locked fetch](dependency-preparation-2026-12-04.json) and its
[log](dependency-fetch-2026-12-04.log) succeeded with only the required network
settings added. The [offline verification](dependency-offline-2026-12-04.json)
succeeded without them and confirmed the unchanged lockfile. These are
environment-preparation observations, not native test passes.

## Reader boundary and remaining work

The finite v2 reader still supports its retained corpus from the previous
`ecd871a3` producer tree. Its source, runner and manifest pins remain unchanged.
This new tree and its newly observed captures are separate component evidence;
they are not silently admitted through the old profile. V1 remains unchanged
as well. A future reader extension needs explicit new source/profile evidence,
not a renamed old report or an additional hash alias alone.

Remote CI must be recorded separately. A check associated with a PR head can
build a synthetic merge commit; the actual checkout tree must be compared with
the candidate before claiming exact-tree coverage. Passing local native and
lint checks does not establish full CI, dependency acceptance, an affirmative
change-admission verdict, owner adoption or an admitted task.

The unchanged yanked-dependency warning and exact-range admission requirements
remain separate owning-component work. The current graph-admission caller
describes a non-required dark launch; a failed verdict alone does not establish
GitHub branch-protection enforcement. R1.2 producer/reader agreement, R1.3
current task authority, effective-policy provenance, authenticated attempt
association and delivery/recovery evidence remain open.
