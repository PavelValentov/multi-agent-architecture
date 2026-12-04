# Capture proposal: pin-project-lite dependency correction

**Measured:** 4 December 2026, Europe/Istanbul. Machine timestamps are UTC.
This follow-up preserves the original [test/CI repair package](README.md),
including its failures and original dependency set. It changes one locked
package in the existing draft [PR299](https://github.com/Arcanada-one/arcana-agent-system/pull/299).

## Resolution and exact source

The [primary-source review](dependency-source-review-2026-12-04.json) identifies
`pin-project-lite 0.2.19` as the non-yanked replacement. Both 0.2.17 and 0.2.18
are yanked. The upstream changelog attributes their withdrawal to macro
validation bugs fixed in 0.2.19. This is additional upstream soundness evidence;
the earlier CI observation remains a denied yanked warning, not a RustSec/CVE
finding or an established exploit in this application.

The [actual Cargo resolution](dependency-update-preparation-2026-12-04.json)
runs `cargo update --offline -p pin-project-lite@0.2.17 --precise 0.2.19` with
Rust/Cargo 1.100.1 and a verified cache. All ten workspace `Cargo.toml` files are
identical at original main and the previous PR head. All fourteen locked reverse
dependencies admit the replacement. The resulting [incremental patch](dependency-repair.patch)
replaces only the version and registry checksum: two removed and two added
lines in `Cargo.lock`. No other package or workspace manifest changes.

| Object | Identity |
| --- | --- |
| Original main | `6df7a605e608c68e031e5d11323b29e70058c4bf` |
| Original main tree | `73fb41af7e5ae6da1094fd854550e06741a4c799` |
| Previous PR299 head | `a884e3184173f9a516f37d5fcdf98ad83ef195f6` |
| Previous head tree | `cff79dfd274df8247d07e7fab95c3aa7f3ada0ab` |
| Dependency content commit | `31b8cbe5ac1a390f503522f694f2d41180d099e7` |
| Complete candidate tree | `14ec85dfce1965eea09cad5d9f62bcd546086bcb` |
| New `Cargo.lock` blob | `44c28245a769f86b5783ca13a78228a6bdd897e8` |
| New `Cargo.lock` SHA-256 | `71701b3f419924ea1372f107109f1ba7692942fcb09496c2509e613a5aecbffe` |
| Replacement crate SHA-256 | `f120c8d5021b34abd2f2ffd7ee96687cbcd6c54a3e68d86b6169f4a5cd480ffe` |
| [Manifest](dependency-manifest.json) SHA-256 | `eb49f2440d2bf8ed25fc50fcbe34c5fd84074a75ba5c016c4ab8d31ed8af3645` |
| [Full proposal patch](dependency-proposal.patch) SHA-256 | `023d3fceb2bf9c2d721af49d5a374a0a56656c5167156e6cf413a02815263a0b` |
| [Incremental dependency patch](dependency-repair.patch) SHA-256 | `cba548b371e4fa8ce9bea361e139fb32648df7fd163bca9dbbe86258958a0b16` |

The full patch has original main as its base; the smaller dependency patch has
the previous PR head as its base. The manifest owns all fifteen changed paths
relative to main, including the new lockfile. Preparation restores only the
changed lockfile after checking all tracked source bytes, modes, HEAD and index.
The complete candidate tree is then derived from immutable Git objects.

## Native measurement and reproduction

The unchanged [runner](run.py), SHA-256
`36deac906cf7e4033e359a3490f701aa27360e7f17fdb8e2ba7ee68bf9633272`,
accepts the new explicit manifest and full patch. Its historical support runners
and finite test selection remain unchanged. The new report is
[results-dependency-2026-12-04.json](results-dependency-2026-12-04.json).

Use a clean canonical main checkout at the original base, an exclusive source
and build/cache lease, official Rust/Cargo 1.100.1 and an explicit populated
cache containing the verified replacement crate:

```bash
python3 -B conformance/capture_ci/run.py \
  --source-checkout /absolute/path/to/arcana-agent-system \
  --cargo /absolute/path/to/rust-1.100.1/bin/cargo \
  --cargo-home /absolute/path/to/cargo-cache \
  --build-dir /absolute/path/to/cargo-target \
  --manifest conformance/capture_ci/dependency-manifest.json \
  --patch conformance/capture_ci/dependency-proposal.patch \
  --manifest-sha256 eb49f2440d2bf8ed25fc50fcbe34c5fd84074a75ba5c016c4ab8d31ed8af3645 \
  --output conformance/capture_ci/results-local-dependency.json
```

The report path must be new. The runner uses locked offline dependencies, two
build jobs and isolated XDG directories. It excludes model credentials, proxies,
compiler wrappers and inherited compiler flags. It checks the complete working
source tree before and after measurement, then reverses only the frozen owned
patch. The original main lockfile and index are restored with the other source
bytes. The new lockfile is part of the measured candidate, not an ambient update.

The [toolchain preparation](dependency-cycle-toolchain-preparation.json),
[locked cache preparation](dependency-cycle-cache-preparation.json) and
[replacement archive verification](dependency-cycle-pin-project-lite-prefetch.json)
record this session's environment preparation. Existing Cargo manifest warnings
remain distinct from Clippy's denied Rust-warning check.

## Separate admission and reader boundaries

The [admission diagnostic package](../capture_admission/README.md) runs the
owning component's actual producer and gate on immutable content commits.
Its draft receipt and missing verification obligations are separate from native
test results and hosted CI. No receipt is made affirmative by copying previous
results or attaching an invented exemption.

The [compatibility replay](../../docs/progress/capture-dependency-compatibility-2026-12-04.json)
passes all 137 existing Python tests. Six historical v1/v2 replays match their
expected outcomes: four satisfied results with exit 0 and two required refusal
controls with exit 2. This does not qualify new captures under the older
profiles. Reader code, original source pins and historical corpora remain unchanged.

The [progress report](../../docs/progress/CAPTURE-DEPENDENCY-2026-12-04.md)
and [source/admission review](../../docs/integration/capture-dependency-source-review.md)
record final publication, hosted checks and remaining work. A dependency fix
does not supply R1.2 agreement, R1.3 task authority, owner acceptance or successful
delivery and recovery of the selected task.
