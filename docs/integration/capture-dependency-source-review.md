# R1.4c: dependency correction and measured admission requirements

**Reviewed:** 4 December 2026, Europe/Istanbul. Machine timestamps are UTC.
**Scope:** public primary sources, one dependency correction, native component
checks and the owning repository's actual change-admission diagnostic. This
does not establish production intake, task-run authority or owner acceptance.

## 1. Current sources and proposal overlap

The [fresh source snapshot](../../conformance/capture_ci/dependency-upstream-before-2026-12-04.json)
confirms Agent System main at `6df7a605e608c68e031e5d11323b29e70058c4bf`
and Knowledge Contract main at `3ffa7991b9f8c58ff5f6794e92b3ea69132b8c0d`.
PR273 remains an open, non-draft, unmerged strict-reader proposal at
`00778eb61f896c4c93b0636eb34f3998e5a599d3`, with a dirty merge state.
PR298 remains an open unmerged task-identity draft at
`e1240027560ec028439fb974cd7fed5a6ddf7f43`. These source observations do not
change their earlier compatibility or authority limits.

The [dependency-source review](../../conformance/capture_ci/dependency-source-review-2026-12-04.json)
refreshes all 23 open Agent System PRs. The thirteen dependency-proposal heads
and maintenance PR266 match the exact heads in the prior patch review; none of
those reviewed changes supplies the required pin-project-lite update. This is a
claim about the observed proposal set, not every historical proposal.

## 2. Replacement selection and actual solver result

The official [registry entry](https://github.com/rust-lang/crates.io-index/blob/11de4cd8cc198aa24043d259a251b6077737f55f/pi/n-/pin-project-lite)
marks versions 0.2.17 and 0.2.18 yanked and 0.2.19 non-yanked. The replacement
was published on 2 December 2026, with crate checksum
`f120c8d5021b34abd2f2ffd7ee96687cbcd6c54a3e68d86b6169f4a5cd480ffe`.
Its [pinned manifest](https://github.com/taiki-e/pin-project-lite/blob/84b4841c36fc562b54b8c4be8f31d741cf20dc83/Cargo.toml)
keeps the declared Rust minimum at 1.37 and has no normal or build dependencies.
The project's declared 1.88 minimum is a separate historical compatibility issue;
this cycle validates the actual candidate on Rust 1.100.1 and makes no new MSRV
claim.

The [upstream changelog](https://github.com/taiki-e/pin-project-lite/blob/84b4841c36fc562b54b8c4be8f31d741cf20dc83/CHANGELOG.md)
links withdrawal of both earlier versions to bugs corrected in 0.2.19. The
corrections reject invalid combinations of `project_replace` and `PinnedDrop`,
incorrect conditional/custom drop combinations, a mismatched `PinnedDrop` type
and unsupported trait names in the projection attribute. The upstream issue is
labelled for soundness. These sources do not establish exploitation in Agent
System, and do not retroactively turn the previous yanked warning into a CVE or
RustSec advisory.

All fourteen locked reverse dependencies admit the replacement. The
[actual offline Cargo update](../../conformance/capture_ci/dependency-update-preparation-2026-12-04.json)
independently confirms the narrow resolution: exactly the version and checksum
of this one package change. All ten workspace manifests are byte-identical
between main and the previous proposal. The
[incremental patch](../../conformance/capture_ci/dependency-repair.patch) does
not change runtime capture code, policy, audit routing, scanners or workflows.

The content commit is
[`31b8cbe5ac1a390f503522f694f2d41180d099e7`](https://github.com/Arcanada-one/arcana-agent-system/commit/31b8cbe5ac1a390f503522f694f2d41180d099e7),
parent `a884e3184173f9a516f37d5fcdf98ad83ef195f6`, complete tree
`14ec85dfce1965eea09cad5d9f62bcd546086bcb`. See the
[reproduction package](../../conformance/capture_ci/DEPENDENCY-2026-12-04.md)
for source, patch, manifest and lockfile identities.

## 3. Hosted security and integration result

The [terminal hosted snapshot](../../conformance/capture_ci/dependency-ci-after-2026-12-04.json)
records seven successful, one failed and one skipped check on the new PR head.
The aggregate `ci` workflow is successful. Security runs the unchanged denied-
warning audit and advisory/license check successfully; lint/test, Linux and
macOS jobs also pass, including full workspace tests and their later checks.
The separate graph-admission workflow remains failed with `RECEIPT_MISSING`.

Actual checkout logs identify synthetic merge
`80a26731d4ab023de3f8b4f593bc92a0366ec590`. Its parents are original main and
`31b8cbe5`, and its complete tree is exactly the native candidate's
`14ec85dfce1965eea09cad5d9f62bcd546086bcb`. Admission checks out the PR head
itself. The report distinguishes the assessed consumer source from the reusable
security tool's own checkout and dependency installation. An installation-stage
yanked warning in that tool does not contradict the successful project audit.

The admission log's `AUTOMATED_AUTHOR_NOT_ELIGIBLE` entry is informational with
polarity `admit`; the actual blocking refusal is `RECEIPT_MISSING`. No eligible
receipt was delivered in that event's tree, PR body or explicit input. The
local paused diagnostic below is a separate measurement and is not passed off
as an affirmative receipt. The earlier [failed security result](capture-ci-source-review.md)
remains preserved for its original dependency tree.

## 4. A local admission producer is available

The vendored public bundle contains the actual
[producer](https://github.com/Arcanada-one/arcana-agent-system/blob/31b8cbe5ac1a390f503522f694f2d41180d099e7/.github/graph-admission/tools/graph/verify.py)
and [gate](https://github.com/Arcanada-one/arcana-agent-system/blob/31b8cbe5ac1a390f503522f694f2d41180d099e7/.github/graph-admission/tools/graph/admit_change.py).
Access to a separate private program checkout is not needed to run this
diagnostic. It builds exact base/head graphs and a draft
`ChangeAdmissionReceipt/v1`; the gate independently checks the receipt's
binding and affected-entity verdicts. Missing evidence produces `paused_safe`
and cannot be replaced by a successful unrelated test command.

The [measured diagnostic package](../../conformance/capture_admission/README.md)
preserves actual commands, raw receipts, gate results, graph/verifier outputs
and source-preservation observations. The initial shallow-clone ancestry
refusal is recorded separately. Fetching missing history repairs that local
input limitation; it does not change source or make missing checks verified.
Public measurements use the producer's supported `--host-label` option.

The default profile does not automatically discover Cargo full-suite commands.
The existing `.env.example` change already invokes global fallback before this
dependency correction. The lockfile change is an additional global trigger.
A meaningful profile must declare complete suites for nine deployable groups
and the root group containing 92 fallback entities selected in these runs.
It must also account for the observed JavaScript
coverage, workflow closure, shell checks and canary obligation. A Rust workspace
test pass alone cannot discharge those separate requirements.

The canary obligation arises from the test module's literal `PATH` read. The
existing isolated subprocess test offers a concrete candidate probe; this does
not imply that a live service or task grant is needed for that particular probe.
A legitimate canary still needs independently specified expectations, measured
execution and the bundle's required plan/result/source binding. No synthetic
grant or copied previous-head result is supplied here.

## 5. Receipt transport and the measured content commit

The gate's `GATEORDER-0` handling resolves the apparent receipt/head cycle.
The measured `change_set.head` may be a content commit inside the gated range.
Gate checks C05/C06 verify its ancestry and the narrowly supported trailing
record commits, including the exact bound receipt bytes. A later arbitrary
code, configuration or documentation change is not a permitted record tail.

The legitimate sequence is to finish content, measure that content commit,
commit the exact eligible receipt as a separate record, then gate the complete
range. This corrects the overly literal reading of “exact base/head” in the
earlier [CI review](capture-ci-source-review.md): it requires exact binding under
the gate's rule, not a receipt that predicts its own containing commit hash.
This source-supported path is not exercised as an affirmative admission here.

The [CI entry point](https://github.com/Arcanada-one/arcana-agent-system/blob/31b8cbe5ac1a390f503522f694f2d41180d099e7/.github/graph-admission/tools/graph/ci_gate.py)
can also consume fenced receipt JSON from the PR event body. It reads the saved
event payload. The current caller has no `pull_request.edited` trigger, so a
body edit alone, or replay of an older event, does not demonstrate receipt
delivery. The diagnostic's paused receipt is not committed or advertised as an
eligible affirmative receipt.

The caller describes a non-required dark launch. Local external-repository
`enforcement: off` concerns the program ledger, not successful receipt
validation, and is not changed in this work. A failed verdict does not establish
GitHub branch protection; that protection was not inspected.

## 6. Integration scope and next work

The [new progress record](../progress/CAPTURE-DEPENDENCY-2026-12-04.md) separates
native tests, hosted checks, measured admission and compatibility. All 137
Python tests pass in the
[fresh compatibility record](../progress/capture-dependency-compatibility-2026-12-04.json).
Six historical v1/v2 replays match their expected outcomes: four satisfied
results with exit 0 and two required refusal controls with exit 2.
The original profiles and corpora are unchanged. New dependency-tree captures
remain separate native evidence and are not admitted through an old profile.

The next admission work is to qualify the real verifier profile and evidence
against the observed obligations, including the vendored JavaScript and
workflow/shell coverage limits, then generate and deliver a conformant receipt
using the supported record sequence. Owning-component review remains required;
changing matrix requirements, adding unsupported exemptions or relabelling
measurements is not a remedy.

Code-change admission remains distinct from R1.3. The shipped contract-bound
task path still stops at its unavailable authenticated task-run provider.
R1.2 producer/reader agreement, admitted effective policy/readable roots,
authenticated evidence and attempt provenance, actual result delivery/recovery
and component adoption remain open. R1.4c therefore remains ACTIVE.
