# Capture proposal: actual change-admission diagnostics

**Measured:** 4 December 2026, Europe/Istanbul. Machine timestamps are UTC.
This package runs the public admission producer and gate vendored in Agent
System. It records verification requirements for two exact PR299 content
commits. It creates no affirmative admission, exemption or task-run authority.

## Measured result

| Input | Producer | Gate | Entity verdicts |
| --- | --- | --- | --- |
| Parent `a884e3184173f9a516f37d5fcdf98ad83ef195f6` | `paused_safe`, exit 1 | Conformant and bound; `paused_safe`, exit 3 | 14 verified, 102 not measured, 0 failed |
| Dependency commit `31b8cbe5ac1a390f503522f694f2d41180d099e7` | `paused_safe`, exit 1 | Conformant and bound; `paused_safe`, exit 3 | 14 verified, 102 not measured, 0 failed |

Both use base `6df7a605e608c68e031e5d11323b29e70058c4bf`.
The gate's remaining reason codes are `NOT_MEASURED_WITHOUT_EXEMPTION` and
`ADMISSION_NOT_ADMITTED`. No exemptions are attached. The
[comparison](comparison-2026-12-04.json) verifies identical entity/verdict maps,
required verifier sets and unmeasured entity sets. The two receipts have distinct
identities, timestamps, source heads and exact bytes. The dependency change adds
`Cargo.lock` to the change set and global-fallback triggers; `.env.example`
already caused global fallback in the parent.

| Evidence | Parent | Dependency correction |
| --- | --- | --- |
| Raw generated receipt | [car.json](parent/car.json) | [car.json](dependency/car.json) |
| Actual gate result | [gate.json](parent/gate.json) | [gate.json](dependency/gate.json) |
| Commands and exits | [diagnostic-result.json](parent/diagnostic-result.json) | [diagnostic-result.json](dependency/diagnostic-result.json) |
| Classified obligations | [obligations.json](parent/obligations.json) | [obligations.json](dependency/obligations.json) |
| Original-to-retained artifact map | [artifact-index.json](parent/artifact-index.json) | [artifact-index.json](dependency/artifact-index.json) |

The artifact indexes bind original measurement paths to retained relative files
using byte lengths and SHA-256. They include graphs and verifier output. Exact
duplicate artifacts can share retained bytes. Raw CAR references are preserved
as generated; their old absolute paths are resolved through these indexes, not
rewritten to make a different receipt. Exported source checkouts are reproducible
from the pinned Git commits and are not copied into this package.

## What remains unmeasured

The following counts describe overlapping verifier obligations. They must not
be added to obtain a unique entity count.

| Obligation | Affected entities | Observed reason |
| --- | --- | --- |
| Explicit complete fallback suites | 101 | No declared full-test profile: nine deployable groups plus 92 fallback entities grouped at root |
| Type coverage | 2 | Vendored `.cjs` units have no applicable TypeScript project/configuration |
| Workflow configuration/closure | 4 | Opaque, interpolated or unresolved shell caller context |
| Workflow fitness | 4 | Required workflow validation remains unmeasured |
| Shell syntax/closure | 25 | Pinned ShellCheck 0.11.0 is unavailable; closure limits are recorded separately |
| Shell behavior | 25 | Dynamic execution closure is not established by the retained static analysis |
| Canary | 1 | No eligible supplied result for the capture audit test module |

The [profile requirements](profile-requirements-2026-12-04.json) enumerate exact
group keys, working directories and outstanding evidence. This is a diagnostic
requirements record, explicitly **not a `VerifyProfile/v1`** and not a declaration
that any full suite has run. The root group in these measurements contains
`.github`, `dev-tools` and `packaging` units. Grouping an entity at a working
directory does not establish its test coverage.

The actual full-test producer requires explicit `full_test` argv and a bounded
timeout for each relevant group. It does not automatically infer Cargo commands.
The separate [native result](../capture_ci/DEPENDENCY-2026-12-04.md) and hosted CI
are not relabelled as results of this unconfigured verifier.

The canary obligation is reached through the test module's literal `PATH` read.
The existing isolated test
`work_item::capture::audit_tests::selected_capture_is_independent_of_global_log_and_legacy_routing`
is a concrete candidate probe. A valid result still needs independent expected
outcomes, execution closure and the bundle's plan/result/source binding. The
`v-canary` command field is a descriptive template; the named `deploy_gate.py`
CLI is not present in this bundle and is not claimed to have run. The public
`process_observation.py` source is available for further qualified work.

## Initial ancestry failure and public repeat

The [initial diagnostic summary](parent/initial-default-run/summary.json)
records a real first gate failure: exit 5, `RECEIPT_NOT_BOUND_TO_RANGE` and
`RECEIPT_MISSING`. The local clone stopped at both base and head as shallow
boundaries, so Git could not prove the required ancestry. The retained
ancestry/fetch observations and [gate replay](parent/initial-default-run/gate-after-history.json)
show that fetching sufficient history produces a conformant, bound receipt and
the actual paused verdict. Remaining older shallow history is outside the
verified range. Source files and index are unchanged.

The initial producer used its default transient host name. That unchanged raw
receipt remains outside this public package; its digest and outcome are recorded
in a derived summary, which is labelled accordingly. A separate producer and
gate execution uses the supported public `--host-label` option. Its raw output
is retained unchanged with a fresh identity. This public repeat does not erase
the initial failure or substitute edited bytes for the original receipt.

## Reproduction

Use one clean source checkout with the exact public commits and sufficient
history. The `range-ancestry.json` and preflight records show the checked source
and bundle identities. Choose a new output directory outside the source tree:

```bash
python3 -B .github/graph-admission/tools/graph/verify.py \
  --repo /absolute/path/to/arcana-agent-system \
  --diff 6df7a605e608c68e031e5d11323b29e70058c4bf..31b8cbe5ac1a390f503522f694f2d41180d099e7 \
  --graph auto \
  --workdir /absolute/path/to/observation/verify-work \
  --out /absolute/path/to/observation/car.json \
  --host-label public-dependency-admission \
  --json
```

Then run the actual gate on that newly generated receipt:

```bash
python3 -B .github/graph-admission/tools/graph/admit_change.py gate \
  --repo /absolute/path/to/arcana-agent-system \
  --repo-name Arcanada-one/arcana-agent-system \
  --range 6df7a605e608c68e031e5d11323b29e70058c4bf..31b8cbe5ac1a390f503522f694f2d41180d099e7 \
  --receipt /absolute/path/to/observation/car.json \
  --workdir /absolute/path/to/observation/gate-work \
  --out /absolute/path/to/observation/gate.json \
  --json
```

The retained [measurement entry point](dependency/measurement-entrypoint.py)
records the explicit credential-free environment and source observations. In
this measurement the requested head is exported through `git archive` because
the canonical checkout stays on main. The archive has no Git metadata; future
profiles requiring that metadata must validate the appropriate exact checkout.
There is no profile override, disabled verifier or native Rust build in these
diagnostics. HEAD, symbolic branch, Git index and every tracked file's bytes and
mode match before and after each complete measurement.

## Admission transport and integration limits

The [source review](../../docs/integration/capture-dependency-source-review.md)
explains the supported measured-content commit followed by a strictly checked
receipt-record tail. The paused receipt here is diagnostic evidence in the
architecture repository; it is not an eligible admission input committed to
PR299. The hosted `RECEIPT_MISSING` observation therefore remains separate from
the locally measured paused receipt.

Change admission does not grant task-run authority. R1.2 producer/reader
agreement, R1.3 authenticated current authority, effective policy, result
provenance, delivery/recovery and owner acceptance remain open. See the
[progress record](../../docs/progress/CAPTURE-DEPENDENCY-2026-12-04.md) and
[roadmap](../../ROADMAP.md).
