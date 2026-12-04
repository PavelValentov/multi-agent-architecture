# Capture verifier profile and source review

The explicit verifier profile measures all ten declared caller suite groups,
and the published record commit supplies a native, source-bound canary for
the capture audit test module. Both complete profile runs are **refused**.
Their receipts are conformant and bound to their measured ranges, but required
checks fail and other obligations remain unmeasured. There is no admissible
profile-only path
for the unchanged source and signed verifier bundle reviewed here. No
exemption, disabled verifier or policy relaxation is introduced.

This review continues the [dependency/admission review](capture-dependency-source-review.md).
It distinguishes suite declarations, actual local observations, committed
canary consumption and change admission. Passing a caller suite does not
establish platform execution, coverage of every attributed file, authenticated
production intake, component adoption or completion of R1.4c.

## 1. Exact source and evidence boundaries

| Role | Exact revision or artifact |
| --- | --- |
| Compared main revision | `6df7a605e608c68e031e5d11323b29e70058c4bf` |
| Measured content commit | [`31b8cbe5ac1a390f503522f694f2d41180d099e7`](https://github.com/Arcanada-one/arcana-agent-system/commit/31b8cbe5ac1a390f503522f694f2d41180d099e7) |
| Content tree | `14ec85dfce1965eea09cad5d9f62bcd546086bcb` |
| Published canary record commit in PR299 | [`e09c52ba489c9a8628bc75926be536233a9528b0`](https://github.com/Arcanada-one/arcana-agent-system/commit/e09c52ba489c9a8628bc75926be536233a9528b0) |
| Record tree | `8835ebaff91d7832ae23ad1985617ad1c35ce511` |
| Unchanged vendored program revision | `cdbf3b4e4920a68f08136dca510a0b0c8d2dbec5` |
| Unchanged bundle digest | `sha256:aeb5c081c930f25f05efb1a1109dce22e3342abaa1d75847e1fd95a1cd6470f7` |

The [source snapshot](../../conformance/capture_profile/upstream-before-2026-12-04.json)
records the PRs and checks before this work. The first actual producer/gate
run is retained in the [content measurement](../../conformance/capture_profile/content/measurement.json),
[ChangeAdmissionReceipt](../../conformance/capture_profile/content/car.json)
and [gate result](../../conformance/capture_profile/content/gate.json).
The [committed canary validation](../../conformance/capture_profile/canary/record-validation.json)
separately binds the three record files to the descendant commit. Its
`branch_updated: false` records the time of local Git-object validation,
before the subsequent branch update; it does not negate that object-level
measurement or establish a hosted CI outcome.

The public caller contains the producer, consumer and gate needed for these
diagnostics. The bundle's [manifest and refresh rule](https://github.com/Arcanada-one/arcana-agent-system/blob/31b8cbe5ac1a390f503522f694f2d41180d099e7/.github/graph-admission/BUNDLE.json#L230-L237)
bind its files to one program revision. A bundle refresh must be qualified
through its own pull request. Altering a vendored parser, tool pin, requirement
matrix or signature material inside this capture change would not be a
legitimate profile repair.

## 2. The ten declared full-suite groups

The [content profile](../../conformance/capture_profile/verify-profile.json)
uses the supported `VerifyProfile/v1` structure. Each `deployables` entry
declares a nonempty `full_test` argument list and a
`full_test_timeout_seconds` budget of 7200. The unchanged producer executes
that command in the corresponding repository directory. These rules are
implemented in [`full_fallback_test_runner`, `full_fallback_test_timeout`
and `v_global_fallback_test`](https://github.com/Arcanada-one/arcana-agent-system/blob/31b8cbe5ac1a390f503522f694f2d41180d099e7/.github/graph-admission/tools/graph/verify.py#L3564-L3688).

| Profile key and working directory | Declared suite |
| --- | --- |
| `.` | External, hash-recorded `root_suite.py --repo .`, invoked with `python3 -B` |
| `crates/cli` | `cargo test --locked --offline --jobs 2 -p arcana-agent` |
| `crates/connectors` | `cargo test --locked --offline --jobs 2 -p arcana-connectors` |
| `crates/core` | `cargo test --locked --offline --jobs 2 -p arcana-core` |
| `crates/credential-broker` | `cargo test --locked --offline --jobs 2 -p arcana-credential-broker` |
| `crates/execution-boundary` | `cargo test --locked --offline --jobs 2 -p arcana-execution-boundary` |
| `crates/mcp` | `cargo test --locked --offline --jobs 2 -p arcana-mcp` |
| `crates/skills` | `cargo test --locked --offline --jobs 2 -p arcana-skills` |
| `crates/supervisor` | `cargo test --locked --offline --jobs 2 -p arcana-supervisor` |
| `crates/tools` | `cargo test --locked --offline --jobs 2 -p arcana-tools` |

The root command uses the actual clean Git checkout. The sibling-repository
location convention, exact commit/tree guard, source inventories and omitted
scopes are explicit in [suite-scope.json](../../conformance/capture_profile/suite-scope.json).
The [measurement driver](../../conformance/capture_profile/measure.py) records
the profile, runner, tool identities and environment as inputs. A different
layout requires a separately recorded resolved profile; the command is not
silently redirected to another checkout.

### Root suite scope

The [root runner](../../conformance/capture_profile/root_suite.py) serially
executes thirteen commands and propagates their real output and failures.
Its declared coverage is the complete locally available caller regression
suites under the stated unprivileged Linux conditions:

| Commands | Measured responsibility |
| --- | --- |
| Python unittest discovery for `test_source_input_contract.py` | The tracked source-input contract module, with 30 test declarations |
| `fault_drill/fault_drill.py --selftest` | Documented synthetic fault/replay battery |
| `cutover/drill.py --selftest` | Documented simulated cutover battery |
| `rebuild/rebuild.py --selftest` | Documented rebuild fixture battery |
| `data_gate/consume_data_gate.py --selftest` | Documented synthetic data-gate battery |
| Internal-version, workflow-trigger and environment-declaration checks | Existing caller consistency checks |
| Locked offline release build of `arcana` | Real `target/release/arcana` for the unchanged smoke tests |
| `bats --formatter tap dev-tools/tests` | All 13 tracked Bats files and their 88 declared test bodies |
| Locked offline debug build of `arcana-credential-broker` | Real broker binary required by lifecycle rehearsal |
| `packaging/tests/lifecycle-rehearsal.sh` | Temporary-root, unprivileged install/failed-upgrade/rollback rehearsal |
| Existing `bash -n` lifecycle command | Syntax check declared by the caller's CI |

The release build is genuine; a debug binary is not substituted at the release
path. The lifecycle script runs only its existing rehearsal mode, using its
temporary root and cleanup trap. No host service manager is activated. The
runner keeps its children inside the verifier's bounded process group and
returns a genuine required-command failure in preference to an earlier missing
tool or timeout. It does not print an invented aggregate pass count.

The inventory identifies thirteen Python `--selftest` entry points. Four
documented caller batteries execute; the coordinator entry point delegates
to the same cutover drill. Eight program-level entry points need upstream
fixtures or files absent from this vendored caller, including the graph-change
fixture corpus, readiness fixture corpus and `deploy_gate.py`. Their batteries
remain unmeasured. The available source-input unittest does not replace them.

Native privileged Linux attestation/containment, native macOS XPC/sandbox
execution, a live model connector and current package-name availability are
also outside this local declaration. Their Bats source contracts and local
HTTP fixtures do not establish those native or live outcomes. Existing
optional-live skips remain visible. The scope declaration therefore records
`upstream_program_full_suite_complete: false`,
`platform_native_complete: false` and `no_affirmative_admission: true`.

### Why one root result appears on 92 entity rows

The existing global fallback selects nine deployable units and 92 root code
units. The producer groups non-deployable fallback entities under `.` and
attributes the root command's result to every member. This is the explicit
[full-suite fallback mechanism](https://github.com/Arcanada-one/arcana-agent-system/blob/31b8cbe5ac1a390f503522f694f2d41180d099e7/.github/graph-admission/tools/graph/verify.py#L3595-L3604),
not semantic per-file test coverage. A root failure produces 92 failed entity
rows; it does not mean 92 separate tests failed. Conversely, one unittest
summary cannot establish that all 92 files, every vendored tool or every
platform implementation was independently exercised.

The [verification matrix](https://github.com/Arcanada-one/arcana-agent-system/blob/31b8cbe5ac1a390f503522f694f2d41180d099e7/.github/graph-admission/contracts/graph-verified-change/verifier-matrix.v1.json#L371-L394)
requires these full-suite observations in addition to the normal affected-entity
obligations. A successful full-suite command cannot substitute for type-project
coverage, shell closure, workflow fitness or a required canary.

## 3. First actual profile result on the content commit

The unchanged native producer exits 1. The gate exits 5 and records `refuse`;
the receipt's own admission verdict is `refused`. Its schema is `conformant`,
its range binding is valid, and it contains no exempted entities:

| Entity verdict | Count |
| --- | ---: |
| `verified` | 22 |
| `not_measured` | 1 |
| `failed` | 93 |
| `exempted` | 0 |

These counts belong only to the retained [content gate result](../../conformance/capture_profile/content/gate.json).
Eight Cargo groups pass. The credential-broker group fails at its Unix
seqpacket test. The root suite fails because three governance-capture Bats
tests and lifecycle rehearsal fail. The other eleven root commands succeed,
including the 30-test unittest module, the four synthetic batteries and both
native builds. The one remaining `not_measured` entity is the capture audit
test module: this first invocation supplied no committed canary input.

The 93 failed entity rows comprise the root group's 92 attributed rows and
the broker deployable. The separate shell/workflow failures discussed below
overlap that root group and must not be added again. The
[measurement record](../../conformance/capture_profile/content/measurement.json)
and [source snapshots](../../conformance/capture_profile/content/source-after.json)
show unchanged HEAD, tree, symbolic ref, status, Git index, tracked listing,
file bytes and modes after the run.

### Environment failures are retained as failures

The broker test fails with `Operation not permitted` while creating its local
seqpacket listener. Lifecycle rehearsal fails when the broker binds its IPC
socket. The independent [host capability observation](../../conformance/capture_profile/host-capabilities.json)
records `EPERM` for both unprivileged Unix stream and seqpacket binds. This
supports an environment restriction diagnosis; it does not establish that
the unexecuted broker behavior is correct. The native failed verdicts remain
unchanged. No socket permission or isolation setting is weakened.

The three Bats failures have a different, separately measured cause. The
original selected Python build lacks `fcntl.F_ADD_SEALS` and the related
sealing constants used by the unchanged signing helper. The
[exact-environment replay and interpreter comparison](../../conformance/capture_profile/nonrust/bats-diagnostic/README.md)
retain the same failures, then show the three original tests passing in an
isolated public-source fixture with the available system Python. A nonsecret
memfd probe confirms that build exposes and successfully applies the seals.
This characterizes these executable builds, not all releases of either
Python minor version. The diagnostic does not replace the first full-suite
receipt or establish a successful broker, root-suite or admission result.

## 4. Source and verifier blockers remain after environment repair

The independent [non-Rust measurement](../../conformance/capture_profile/nonrust/measurement.json)
uses the exact pinned ShellCheck 0.11.0 and actionlint 1.7.12 executable hashes.
It records three shell syntax failures, 22 shell syntax `not_measured` results,
two workflow native-fitness failures and two native-fitness passes. All four
workflow shape checks pass, but all four workflow configuration verdicts remain
`not_measured` because their shell caller closure is unresolved.

The [failure analysis](../../conformance/capture_profile/nonrust/failure-analysis.md)
separates the five refusals:

| Source | Finding | Supported interpretation and repair scope |
| --- | --- | --- |
| `dev-tools/smoke/arcana-smoke.sh` | SC2034 | Unused loop binding; proposed bounded source cleanup |
| `dev-tools/tests/sec0030-governance-witness-capture.bats` | SC2120 | Unused optional forwarding for the current helper call; proposed source cleanup |
| `dev-tools/tests/sec0030-macos-native-contract.bats` | SC2034 | Unused constant; proposed source cleanup |
| `.github/workflows/graph-admission.yml` | Four `job.workflow_*` errors | Pinned checker context model lacks documented GitHub properties; requires owning-checker qualification |
| `.github/workflows/release.yml` | SC2251 | Isolated reproduction confirms the negated pipeline fails to enforce intended release-note rejection |

The release-note finding is a behavior defect: a forbidden synthetic note
passes the original extraction block and is printed with exit zero. The
retained repair experiment rejects it while preserving the existing advisory
pattern behavior. The proposed patch has not been applied to this measured
source. It requires its own owning-component review and validation. The
graph-admission workflow finding is not repaired by replacing executing-workflow
`job.*` identity with caller-oriented `github.*` identity; those expressions
carry different meaning. The pinned tool's identity requirement remains in
[`workflow_config.native_fitness`](https://github.com/Arcanada-one/arcana-agent-system/blob/31b8cbe5ac1a390f503522f694f2d41180d099e7/.github/graph-admission/tools/graph/workflow_config.py#L576-L624).

### Shell and workflow closure

All 25 shell entities carry `shell_unknown` findings. The bounded parser
records unresolved directory changes, dynamic or external commands, opaque
statements, heredoc generation and other unclosed execution context. Under
[`shell_source.syntax`](https://github.com/Arcanada-one/arcana-agent-system/blob/31b8cbe5ac1a390f503522f694f2d41180d099e7/.github/graph-admission/tools/graph/shell_source.py#L447-L491),
clean syntax and lint still yield `not_measured` when that uncertainty remains.
The three lint-cleanup proposals therefore do not produce a verified syntax
verdict for the full obligation.

The producer also [retains workflow shell closure separately from YAML validation](https://github.com/Arcanada-one/arcana-agent-system/blob/31b8cbe5ac1a390f503522f694f2d41180d099e7/.github/graph-admission/tools/graph/verify.py#L2931-L2945).
For [shell behavior](https://github.com/Arcanada-one/arcana-agent-system/blob/31b8cbe5ac1a390f503522f694f2d41180d099e7/.github/graph-admission/tools/graph/verify.py#L3714-L3767),
an unresolved closure takes precedence over supplied native fixture evidence.
Even a future complete Bats pass cannot override that branch. Once closure
is legitimately resolved, Bats behavior additionally needs exact committed
process evidence and complete, hash-bound, non-skipped TAP membership.

### The two vendored JavaScript files have no compiler project

The uncovered entities are
`.github/graph-admission/tools/graph/inline_nest_harness.cjs` and
`.github/graph-admission/tools/graph/metadata_contract_observer.cjs`.
Neither belongs to an attributed TypeScript project at the measured revision.
The [native type-check attribution](https://github.com/Arcanada-one/arcana-agent-system/blob/31b8cbe5ac1a390f503522f694f2d41180d099e7/.github/graph-admission/tools/graph/verify.py#L2245-L2275)
first calls [`type_project_of`](https://github.com/Arcanada-one/arcana-agent-system/blob/31b8cbe5ac1a390f503522f694f2d41180d099e7/.github/graph-admission/tools/graph/impact_pair.py#L1225-L1276),
which needs a real deployable or a tracked ancestor/root `tsconfig.json`.
Only after that attribution can a profile's compiler configuration be selected.
An external `synthetic_tsconfig` entry alone cannot create the missing project.

Legitimate compiler coverage therefore requires owning-component source and
project work followed by actual checking. The existing
[`type_check_not_owed` rule](https://github.com/Arcanada-one/arcana-agent-system/blob/31b8cbe5ac1a390f503522f694f2d41180d099e7/.github/graph-admission/tools/graph/impact_pair.py#L1000-L1088)
does not authorize self-exemption: applicable entries must already be identical
at base and head, qualified and unexpired. No such declaration is supplied or
added here. Editing signed vendored contents or broadening a local profile to
declare these obligations away is not an admission path.

## 5. Measured canary and supported record delivery

The capture audit module owes a canary because its source reads `PATH`; its
Rust test path is not covered by the producer's narrow unreachable-test rule.
The [existing isolated routing test](https://github.com/Arcanada-one/arcana-agent-system/blob/31b8cbe5ac1a390f503522f694f2d41180d099e7/crates/cli/src/work_item/tests/capture_audit_tests.rs#L647-L800)
provides a meaningful bounded probe. It executes the actual capture/audit
implementation with a scripted connector, temporary state and explicit
assertions. It does not invoke a live task, deployed service or real model.

The [canary package](../../conformance/capture_profile/canary/README.md)
retains the frozen plans, source evidence, native observations and corrections.
The final probe selects exactly one library test and requires exit zero plus
eleven independently declared stdout assertions. Its protected-source digest
comes from the source's literal seed; the `sha256:` serialization follows
[`digest_of`](https://github.com/Arcanada-one/arcana-agent-system/blob/31b8cbe5ac1a390f503522f694f2d41180d099e7/crates/core/src/contract.rs#L82-L86).
The final driver binds the executable to the actual `arcana_cli` library
test artifact in the successful Cargo JSONL build record. The similarly named
binary test artifact does not contain this test.

The unchanged `process_observation.run` supplies the probe's observation and
verdict. The driver freezes source and plan before execution, records all 541
tracked source files, their modes and index/HEAD state, and includes the exact
test executable and resolved regular shared libraries in its execution manifest.
The [final result](../../conformance/capture_profile/canary/measurement/routing/result.json)
records complete capture and unchanged identity with all eleven checks true.
The separate absent-test control fails despite a zero libtest exit. Both
earlier failed attempts remain preserved; correcting library selection and
the source-defined digest prefix created new frozen plans rather than rewriting
old observations.

The producer's descriptive canary command template still names
`deploy_gate.py`, which is absent from this vendored caller. The actual driver
and supplied-evidence consumption above are recorded explicitly; no execution
of that absent CLI is claimed.

The positive plan declares `read_only: false` and `mutating: true` because
the test creates and removes its own temporary fixtures. The observer retains
stream digests and assertion results, not raw stdout/stderr. It does not prove
the absence of escaped descendants, provide a complete syscall trace or
authenticate the build-record issuer. Those limits remain explicit.

### Actual committed consumption

Commit `e09c52ba489c9a8628bc75926be536233a9528b0` is a direct child of the
measured content commit and adds only these regular, non-executable `100644`
files, with their exact measured bytes:

```text
receipts/architecture/capture-audit-20261204/plan.json
receipts/architecture/capture-audit-20261204/source.json
receipts/architecture/capture-audit-20261204/result.json
```

The subject remains content commit `31b8cbe5`; it does not predict the hash of
the commit that records its own result. The unchanged
[`record_delta_errors`](https://github.com/Arcanada-one/arcana-agent-system/blob/31b8cbe5ac1a390f503522f694f2d41180d099e7/.github/graph-admission/tools/graph/canary_evidence.py#L446-L508)
checks ancestry and complete before/after Git tree entries. The selected
`receipts/` path is inside its record namespace, outside the restricted
work-item ledger prefix, and changes none of the files the probe executed.

The [actual record validation](../../conformance/capture_profile/canary/record-validation.json)
invokes native `canary_evidence.consume` with
`at_head="receipts/architecture/capture-audit-20261204/result.json"` and the
record commit. As required by the
[`at_head` implementation](https://github.com/Arcanada-one/arcana-agent-system/blob/31b8cbe5ac1a390f503522f694f2d41180d099e7/.github/graph-admission/tools/graph/canary_evidence.py#L559-L600),
the result and every sibling reference are read from Git objects. Native
binding errors and record-delta errors are both empty; the one audit entity
is `verified`, with no local execution-freshness gaps.

The producer checkout and executable were still available, so this validation
actually reread their bytes. On a host without that producer tree, the
[consumer's remote-origin branch](https://github.com/Arcanada-one/arcana-agent-system/blob/31b8cbe5ac1a390f503522f694f2d41180d099e7/.github/graph-admission/tools/graph/process_observation.py#L461-L564)
checks committed pins and names unmeasured freshness separately. Neither
mode is an authenticated new execution of the fixture. These three documents
are canary evidence, not an eligible `ChangeAdmissionReceipt/v1` for the whole
change.

### Actual graph change is limited to source provenance metadata

The three record files introduce no graph node IDs or edges. Both actual
Git-object graphs contain 492 node IDs and 1765 identical edges. Their node
objects are **not completely identical**: the existing
`systemd_unit:packaging/linux/arcana-credential-broker.service` updates
`attrs.source_origin.commit` and `attrs.source_origin.tree`, and its derived
unresolved `reference_id` changes accordingly. The unit's blob, byte hash,
mode and parser result remain unchanged. Its pre-existing
`SYSTEMD_KEY_UNKNOWN:39:Service.CapabilityBoundingSet` refusal remains visible.
The [exact comparison](../../conformance/capture_profile/canary/record-validation.json)
preserves this distinction.

The [receipt extractor](https://github.com/Arcanada-one/arcana-agent-system/blob/31b8cbe5ac1a390f503522f694f2d41180d099e7/.github/graph-admission/tools/graph/build_graph.py#L2078-L2107)
accepts schema names ending in `Receipt/v1`; `CanaryPlan/v2`,
`MeasuredGitSource/v1` and `CanaryResult/v2` do not match. File count changes
from 541 to 544, and graph source identity/digest must follow the new commit.
An in-memory comparison retaining the original commit metadata would miss
the systemd provenance change and is insufficient evidence of complete graph
equality.

## 6. Record-profile measurement and remaining integration

The complete [record-profile measurement](../../conformance/capture_profile/record/measurement.json)
now evaluates `6df7a605..e09c52ba`. The producer exits 1 after 199.798 seconds.
The [native gate](../../conformance/capture_profile/record/gate.json) exits 5
after 50.369 seconds and records `refuse`, with reason codes
`ADMISSION_NOT_ADMITTED` and `VERDICT_FAILED`. The new
[ChangeAdmissionReceipt](../../conformance/capture_profile/record/car.json)
is schema-conformant and bound to the actual range:

| Entity verdict | Content profile | Record profile |
| --- | ---: | ---: |
| `verified` | 22 | 23 |
| `not_measured` | 1 | 0 |
| `failed` | 93 | 93 |
| `exempted` | 0 | 0 |

The [native canary verifier output](../../conformance/capture_profile/record/verify-work/verifier-out/v-canary.json)
recognizes exactly one committed-at-head result and verifies the capture audit
entity. This is actual discharge of that one obligation in the complete run.
The zero aggregate `not_measured` count does not mean every obligation was
measured: the producer's
[`aggregate_failed_wins` rule](https://github.com/Arcanada-one/arcana-agent-system/blob/31b8cbe5ac1a390f503522f694f2d41180d099e7/.github/graph-admission/tools/graph/verify.py#L4116-L4182)
retains `failed` when an entity also has missing required evidence. The
[type-check coverage gaps](../../conformance/capture_profile/record/verify-work/verifier-out/v-type-check-uncovered.txt)
and shell/workflow closure gaps remain in their individual verifier outputs.

All 88 Bats tests pass with the selected system Python. The source-input
unittest runs all 30 tests successfully, and the four documented synthetic
selftest batteries pass. Twelve of thirteen root commands exit zero;
lifecycle rehearsal remains failed because the broker cannot bind its IPC
socket. Eight of nine Cargo groups pass; the broker group's seqpacket test
still fails with `EPERM`. These actual outputs are retained in the
[public derived root log](../../conformance/capture_profile/record/verify-work/verifier-out/v-global-fallback-test-root.public-derived.txt)
and the [unchanged broker log](../../conformance/capture_profile/record/verify-work/verifier-out/v-global-fallback-test-crates-credential-broker.txt).
The root failure still attributes 92 failed entity rows, with the broker
deployable accounting for the remaining failed row.

The [archive index](../../conformance/capture_profile/record/artifact-index.json)
records 84 original observation files: 83 are retained byte-for-byte, and one
root log is represented by an explicitly disclosure-filtered derived view.
That view replaces only a fingerprinted transient host value, retains the
original and derived hashes, and is not labelled a raw stream or receipt.
The CAR, gate and original observation hashes remain unchanged. The
[source comparison](../../conformance/capture_profile/record/source-after.json)
confirms unchanged bytes and modes for all 544 tracked files, together with
HEAD, tree, status, symbolic ref and Git index.

The [separate record profile](../../conformance/capture_profile/record-profile/verify-profile.json)
and [record scope](../../conformance/capture_profile/record-profile/suite-scope.json)
pin the new exact commit and tree. The original content profile and adverse
result stay intact. This second run selects `/usr/bin/python3.13` with the
measured sealing API; the declared scope's dependency prose still says
Python 3.12. That description is stale metadata, not an executable pin or a
change to tests. Actual argv, preflight environment and interpreter evidence
determine the executed build. The measured scope bytes remain preserved;
the explanatory correction belongs in a separate observation record.

The remaining path requires a host that can execute the broker IPC and
lifecycle checks, legitimate compiler-project coverage for the two JavaScript
files, qualified shell/workflow closure, owning-component source repairs and
the separately governed checker/bundle update where needed. Each changed
content revision needs its own measurement; the canary record-tail allowance
does not authorize later source changes under the old observation.

Even a future eligible component receipt would leave the accepted
producer/reader agreement, authenticated task-run authority, production
evidence intake, owner adoption, delivery and fresh-session restoration as
separate conditions. [R1.2, R1.3 and R1.4c](../../ROADMAP.md) remain governed by
their existing acceptance criteria. This package supplies reviewable
measurements and concrete blockers; it creates no exemption and claims no
integrated authorized task success.
