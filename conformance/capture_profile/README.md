# Capture verifier profile: measured results and reproduction

**The final native gate refuses this change.** The record-profile receipt is
schema-conformant and bound to the measured range, with **23 verified, 93 failed,
0 aggregate not-measured and 0 exempted entities**. The committed canary closes
one capture-audit obligation; it does not establish admission for the whole
change. See the [final receipt](record/car.json), [gate](record/gate.json) and
[derived summary](record/summary.json).

This package belongs to the **4–5 December 2026 session in Europe/Istanbul**.
Machine observations retain UTC timestamps. The `2026-12-04` filenames and
`20261204` record directory identify the existing work cycle; they have not been
renamed after local midnight. The
[progress report](../../docs/progress/CAPTURE-PROFILE-2026-12-04.md) and
[source/admission review](../../docs/integration/capture-profile-source-review.md)
explain the roadmap implications.

## Evidence entrypoints

| Package | What it retains |
| --- | --- |
| [Content summary](content/summary.json), [receipt](content/car.json), [gate](content/gate.json), [measurement](content/measurement.json) | First complete declared-profile measurement at content commit `31b8cbe5`; its adverse outcomes remain unchanged |
| [Record summary](record/summary.json), [receipt](record/car.json), [gate](record/gate.json), [measurement](record/measurement.json) | Fresh measurement at `e09c52ba`, with committed canary evidence and the qualified Python build |
| [Record profile](record-profile/verify-profile.json), [suite declaration](record-profile/suite-scope.json), [runner](record-profile/root_suite.py) | Exact ten-group declaration and bounded root execution plan for the record commit |
| [Original profile](verify-profile.json), [original scope](suite-scope.json), [original runner](root_suite.py) | Frozen declaration used for the first content measurement |
| [Canary package](canary/README.md) | Original failed attempts, corrected frozen plan, actual library-test observation, negative control and committed native consumption |
| [Non-Rust package](nonrust/README.md), [failure analysis](nonrust/failure-analysis.md) | Unchanged pinned-tool measurements and source-backed classification of static failures |
| [Bats interpreter diagnosis](nonrust/bats-diagnostic/README.md), [host capabilities](host-capabilities.json) | Separate Python API and AF_UNIX environment findings |
| [Owner handoff](nonrust/next-actions.json), [unapplied patch](nonrust/proposed-repairs.patch), [patch review](nonrust/proposed-repairs-review.json) | Concrete repair proposals and required acceptance evidence; no waiver or source repair applied here |
| [Rust/Bats identities](toolchain.json), [native archive index](native/artifact-index.json), [pinned lint assets](nonrust/release-assets.json) | Tool provenance, build inputs and retained build failure/success records |
| [Publication](canary/publication.json), [terminal hosted CI](ci-after-2026-12-04.json) | Exact three-record commit, remote readback and seven successful, one failed and one skipped check |

## Two actual measurements

Both ranges start at `6df7a605e608c68e031e5d11323b29e70058c4bf` in
`Arcanada-one/arcana-agent-system`.

| Observation | Content profile | Record profile |
| --- | --- | --- |
| Head | `31b8cbe5ac1a390f503522f694f2d41180d099e7` | `e09c52ba489c9a8628bc75926be536233a9528b0` |
| Tree | `14ec85dfce1965eea09cad5d9f62bcd546086bcb` | `8835ebaff91d7832ae23ad1985617ad1c35ce511` |
| Entity verdicts | 22 verified, 1 not measured, 93 failed | 23 verified, 0 aggregate not measured, 93 failed |
| Producer / gate exit | 1 / 5 | 1 / 5 |
| Gate verdict / exemptions | `refuse` / none | `refuse` / none |
| Existing Bats tests | 85 passed, 3 failed, of 88 | All 88 passed |
| Cargo package groups | 8 passed, broker failed, of 9 | 8 passed, broker failed, of 9 |
| Root group | Failed: three Bats cases and lifecycle rehearsal | Failed: lifecycle rehearsal |
| Tracked files preserved | 541 | 544 |

The record invocation takes **199.798 seconds for the producer** and
**50.369 seconds for the gate**, as retained in its
[exact commands and observation](record/measurement.json). The gate records
`VERDICT_FAILED` and `ADMISSION_NOT_ADMITTED`. Schema conformance and correct
binding do not make this receipt eligible admission evidence.

The 93 failed entity rows comprise **92 entities attributed to the root
full-suite group and the broker deployable**. They are not 93 demonstrated
independent code defects. Individual type-check, shell and workflow obligations
also remain unresolved; the producer's aggregate rule makes `failed` win when
an entity has both failed and missing evidence. Therefore zero aggregate
`not_measured` does not mean that all mandatory observations succeeded.

The record commit adds exactly three original canary documents under
`receipts/architecture/capture-audit-20261204/`. The executed source and signed
bundle remain unchanged. The [native record validation](canary/record-validation.json)
checks the actual Git objects and permitted record delta. The canary's subject
is the earlier content commit; it does not predict its own containing commit.
The new graph retains the actual record commit's source provenance.

Both [content](content/measurement.json) and [record](record/measurement.json)
observations confirm identical before/after HEAD, tree, symbolic ref, status,
index, tracked listing, source bytes and modes.

## What the ten groups execute

Each Cargo group declares
`cargo test --locked --offline --jobs 2 -p <package>`. The root group invokes
the separately retained Python runner. The producer executes the commands;
the profile declaration alone is not a result.

| Profile group | Package or runner | Record result |
| --- | --- | --- |
| `.` | `record-profile/root_suite.py` | Failed: lifecycle IPC bind |
| `crates/cli` | `arcana-agent` | Passed |
| `crates/connectors` | `arcana-connectors` | Passed |
| `crates/core` | `arcana-core` | Passed |
| `crates/credential-broker` | `arcana-credential-broker` | Failed: seqpacket test bind |
| `crates/execution-boundary` | `arcana-execution-boundary` | Passed |
| `crates/mcp` | `arcana-mcp` | Passed |
| `crates/skills` | `arcana-skills` | Passed |
| `crates/supervisor` | `arcana-supervisor` | Passed |
| `crates/tools` | `arcana-tools` | Passed |

The [root scope](record-profile/suite-scope.json) declares thirteen commands:
the 30-test source-input unittest module; four documented synthetic transition
batteries; internal-version, workflow-trigger and environment-declaration
checks; actual release CLI and debug broker builds; all 13 Bats files with
88 test bodies; unprivileged lifecycle rehearsal; and the existing Bash syntax
command. Twelve commands pass in the record run. The lifecycle fixture fails
when the broker cannot bind its local socket. Its temporary rehearsal root
does not activate a host service manager. The retained two-path `bash -n`
command parses its first script; it is not independent syntax evidence for
both arguments or a replacement for the per-file native syntax checks.

This is the complete **declared, locally available caller scope**, with explicit
limits. Upstream Program selftest fixture corpora and `deploy_gate.py` are not
vendored, and their batteries are not claimed to pass. Live Linux attestation
and containment, native macOS XPC/sandbox behavior, optional live model calls,
and current package-name availability remain outside this execution. The
smoke suite uses local replay and preserves its optional-live skip. Hosted
security/platform jobs, publication and release checks are separate evidence.
The root grouping does not establish semantic test coverage of all 92 files
or the complete upstream Program pipeline.

## Reproduce the record-profile measurement

Use clean sibling checkouts named `arcana-agent-system` and
`multi-agent-architecture`. Agent System must have the exact record head above
checked out, with enough Git history to prove the stated base-to-head ancestry.
A source archive alone is insufficient for these Git-dependent suites. Keep
the observation directory outside the source checkout and use a new directory
for each run; the driver refuses an existing output directory.

Prepare the pinned Rust/Cargo **1.100.1**, Bats **1.14.0**, ShellCheck **0.11.0**
and actionlint **1.7.12** identities recorded in [toolchain.json](toolchain.json),
[release-assets.json](nonrust/release-assets.json) and the
[non-Rust measurement](nonrust/measurement.json). Populate the locked Cargo
cache before an offline run. Use the measured system Python: `/usr/bin/python3`
resolved to `/usr/bin/python3.13` in this session, with required Python modules
available. Its sealing APIs matter to the unchanged governance signing helper.

From the architecture checkout, the following uses the measured record profile,
range and canary; a fresh output directory is shown:

```bash
/usr/bin/python3 -B conformance/capture_profile/measure.py \
  --repo ../arcana-agent-system \
  --output ../profile-record-replay \
  --profile conformance/capture_profile/record-profile/verify-profile.json \
  --toolchain ../toolchain/rust-1.100.1 \
  --cargo-home ../native-cargo-home \
  --tool-bin ../nonrust-tools/bin \
  --tool-bin ../toolchain/bats-core/bin \
  --base 6df7a605e608c68e031e5d11323b29e70058c4bf \
  --head e09c52ba489c9a8628bc75926be536233a9528b0 \
  --host-label public-capture-record-profile \
  --canary ../arcana-agent-system/receipts/architecture/capture-audit-20261204/result.json
```

[measure.py](measure.py) records the resolved profile, producer/gate commands,
tool/input hashes and a cleared environment in preflight. It supplies
`CARGO_BUILD_JOBS=2`, `CARGO_INCREMENTAL=0`, `CARGO_PROFILE_DEV_DEBUG=0`,
`CARGO_PROFILE_TEST_DEBUG=0` and `CARGO_NET_OFFLINE=true`; the root runner sets
`ARCANA_MC_LIVE=0`. Output includes `car.json`, `gate.json`, phase streams,
command records and before/after source snapshots. **The driver's exit zero
means the diagnostic completed with its preservation checks; inspect the
producer and gate exits and verdicts to determine admission.** The observed
record run remains a refusal.

The retained canary binds the original executable and execution-input paths.
On another host the native consumer can validate committed pins while separately
listing `execution_freshness_not_measured` for producer paths it cannot reread;
a partially present or changed local producer tree can instead fail validation.
The empty local freshness-gap list measured here is not portable evidence of a
new execution. New source or executable bytes require a fresh run of the
[canary driver](canary/run_capture_canary.py), a separately qualified record
commit and the corresponding profile. Never edit paths or verdicts in an old
plan/result to make a new host resemble the original measurement.

The [first default-debug build failure](native/initial-default-debug/failure-summary.json)
retains `ENOSPC`. The [successful compact-debug build](native/compact-debug/build.json)
uses the flags above on unchanged source and test selection. This is an
environment adjustment, not a replacement of the failed historical record.

The original content run selected a Python build lacking `F_ADD_SEALS`; its
three Bats failures remain retained. A separate bounded diagnostic established
the system-Python remedy, and the final full declared profile then passed all
88 Bats tests. The record scope's frozen dependency prose still says Python
3.12: [environment-deviation.json](record-profile/environment-deviation.json)
explains that stale description against actual argv, preflight and interpreter
evidence. The measured scope bytes are not rewritten to disguise the deviation.
Preflight and root-log input hashes bind the external profile, runner and scope;
the [input validation](measurement-inputs-validation.json) compares the
before/after identities for both runs against the retained driver, profile,
runner, scope, native checker and Rust tools.

## Archive integrity and remaining work

Each [content archive index](content/artifact-index.json) and
[record archive index](record/artifact-index.json) describes **84 original
observation files: 83 retained byte-for-byte and one root log represented by an
explicit public-derived view**. The transformation removes only the exact
fingerprinted transient host value. The index retains original and derived
sizes/hashes; the derived log is not a raw stream or a substitute for the
receipt's original output digest. Receipts, gate results and their original
hash bindings remain unchanged. Read the
[record public-derived root log](record/verify-work/verifier-out/v-global-fallback-test-root.public-derived.txt)
with that distinction.

The [canary package](canary/README.md) retains its earlier wrong-artifact and
expectation-format attempts, the successful exact library-test observation
with eleven assertions, and the absent-test negative control. Native committed
consumption verifies the single audit entity in the record-profile run. This
bounded fixture observation does not authenticate a production task or establish
whole-change admission.

[next-actions.json](nonrust/next-actions.json) is the source- and hash-bound
handoff for continuation. It separates the unapplied four-file source repair,
the documented GitHub context/checker gap and authorized signed-bundle update,
real compiler coverage for two `.cjs` files, closure for all **25 shell and
four workflow entities**, the measured interpreter remedy, and a qualified
AF_UNIX host. The [host probe](host-capabilities.json) retains `EPERM` for both
stream and seqpacket binds. These failures remain failures; no enforcement
setting, obligation, tool pin or gate rule is weakened.

Every changed content revision needs its own measurement. A future eligible
component receipt would still leave producer/reader agreement, authenticated
task authority and evidence intake, owner adoption, delivery and fresh-session
restoration as separate roadmap conditions. This package supplies concrete
measurements and repair paths, with no exemption or integrated-task success
claim.
