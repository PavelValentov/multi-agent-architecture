# R1.4c: dependency correction and actual admission diagnostic

**Date:** 4 December 2026, Europe/Istanbul. Machine timestamps remain UTC.
**Architecture baseline:** `002bdb1dcf0feb31e3afc72117e3c25f8a635ac3`.
**Status:** dependency correction published in the existing producer draft;
R1.4c remains ACTIVE. R1.2, R1.3 and owning-component acceptance remain open.

## Outcome

The next concrete step from the [test/CI repair](CAPTURE-CI-2026-12-04.md) is
published in [PR299](https://github.com/Arcanada-one/arcana-agent-system/pull/299)
as commit
[`31b8cbe5ac1a390f503522f694f2d41180d099e7`](https://github.com/Arcanada-one/arcana-agent-system/commit/31b8cbe5ac1a390f503522f694f2d41180d099e7).
It replaces yanked `pin-project-lite 0.2.17` with non-yanked `0.2.19`. Cargo's
actual resolution changes exactly two lines in one package entry: the version
and registry checksum. The complete candidate tree is
`14ec85dfce1965eea09cad5d9f62bcd546086bcb`.

The [publication record](../../conformance/capture_ci/dependency-publication-2026-12-04.json)
verifies the measured tree, sole parent, expected-head non-forced branch update
and open unmerged draft state. The [reproduction package](../../conformance/capture_ci/DEPENDENCY-2026-12-04.md)
retains the new manifest, full and incremental patches, actual Cargo resolution,
native output and source restoration.

The owning component's public admission producer is also exercised directly.
The [diagnostic package](../../conformance/capture_admission/README.md) records
real draft receipts and gate outcomes, including the initial incomplete-history
failure. This turns a generic missing-receipt description into specific measured
verification requirements. No affirmative receipt, exemption or owner approval
is manufactured.

## Why this replacement

The [primary-source review](../../conformance/capture_ci/dependency-source-review-2026-12-04.json)
checks the official registry, release, pinned upstream manifest and changelog.
Both 0.2.17 and 0.2.18 are yanked; 0.2.19 corrects the reported macro validation
defects. All fourteen locked reverse dependents allow the replacement. Its
declared minimum Rust version remains 1.37, with no new normal or build
dependencies.

The [actual offline update](../../conformance/capture_ci/dependency-update-preparation-2026-12-04.json)
uses the same ten workspace manifests as the current PR. The replacement
archive is independently matched to its registry checksum. Source and index
observations establish that preparation changes and restores only `Cargo.lock`.
The [separate reviewer](../../conformance/capture_ci/dependency-peer-review-2026-12-04.json)
reconstructs the complete tree from immutable Git objects and checks every
manifest entry. This is another reviewer in the same session, not independent
component-owner acceptance.

The earlier security finding remains accurately described as a denied yanked
warning. Upstream's additional soundness rationale does not establish a CVE,
RustSec advisory or exploit path in this application. No audit ignore, accepted
risk entry or workflow check is changed.

## Native and reader validation

The [new native report](../../conformance/capture_ci/results-dependency-2026-12-04.json),
SHA-256 `31fe19072a08c8357cb7b1214bdd1686221e50b7f24249a7dab01fdbc60e9b86`,
records measurement from **14:51:15 to 14:54:46 UTC** using official Rust/Cargo
1.100.1, an explicit offline cache and two build jobs. The existing runner and
its support implementations are unchanged.

| Check | Result |
| --- | --- |
| Existing capture/output/trace and related native selections | 95 passed; one existing readiness test ignored |
| Spawn-inventory controls | All four named tests passed |
| Formatting | Passed |
| Workspace all-target Clippy with denied Rust warnings | Passed |
| Environment declaration checker | Passed |
| Exact source restoration after both native phases | Main HEAD/tree, tracked bytes, modes and index restored |
| Existing Python suite | All 137 tests passed |
| Historical v1/v2 CLI replay | Six expected outcomes: two satisfied and one required refusal per profile |

The native total is **99 passing tests**. Existing Cargo manifest warnings and
the declaration checker's dynamic-read limitation remain visible. These results
do not claim full-platform CI or declared-MSRV coverage.

The [reader compatibility record](capture-dependency-compatibility-2026-12-04.json)
checks the unchanged readers and historical inputs. Original v1/v2 profiles,
source pins, native reports and adverse controls remain intact. Captures from
the dependency-updated producer are separate component evidence and are not
automatically admitted through an older finite profile.

## Hosted CI on the new tree

The [terminal snapshot](../../conformance/capture_ci/dependency-ci-after-2026-12-04.json)
records all nine completed checks: **seven successful, one failed and one
skipped**. The aggregate `ci` workflow succeeds; the separate graph-admission
workflow fails.

| Hosted check | Result |
| --- | --- |
| [Security audit](https://github.com/Arcanada-one/arcana-agent-system/actions/runs/47359191585/job/145131793013) | Success: unchanged `cargo audit --deny warnings` and `cargo deny check advisories licenses` |
| [Lint/test](https://github.com/Arcanada-one/arcana-agent-system/actions/runs/47359191585/job/145131792906) | Success, including workspace tests, publish dry-run and subsequent repository/governance checks |
| [Linux platform](https://github.com/Arcanada-one/arcana-agent-system/actions/runs/47359191585/job/145131792712) | Success: full workspace tests and broker lifecycle/rollback rehearsal |
| [macOS platform](https://github.com/Arcanada-one/arcana-agent-system/actions/runs/47359191585/job/145131792961) | Success: full workspace tests and broker lifecycle/rollback rehearsal |
| Changelog, network-exposure lint and macOS native negative control | Three successes |
| [Graph admission](https://github.com/Arcanada-one/arcana-agent-system/actions/runs/47359190802/job/145131789723) | Failure: `RECEIPT_MISSING` |
| Release-pending | Skipped; no release evidence |

The actual lint/platform/security consumer checkout is synthetic merge
`80a26731d4ab023de3f8b4f593bc92a0366ec590`, with parents original main and the
new PR head. Its complete tree equals the native candidate tree
`14ec85dfce1965eea09cad5d9f62bcd546086bcb`. The admission job checks out the PR
head itself. The reusable security tooling checkout is separately identified
in the report. Job association alone is not used as proof of source equality.

The security log still contains a yanked-package warning during installation
of the audit tool's own dependencies. The project's new locked dependency set
passes the actual denied-warning audit. No global warning-free claim is made.
Full workspace commands pass on both platforms; nested child summaries are
not summed into an inflated cross-platform test count.

The admission log also lists `AUTOMATED_AUTHOR_NOT_ELIGIBLE`, with an
informational `admit` verdict: this author does not use the registered automated
change shortcut. The blocking `refuse` is `RECEIPT_MISSING`. There are zero
eligible receipt candidates in that event's head tree, PR body or explicit
input. The paused local receipts below are retained as diagnostic evidence in
this architecture repository, not presented as an affirmative admission input.

## Actual admission measurement

The public vendored producer and gate were run separately for the previous
`a884e318` content commit and the new `31b8cbe5` content commit. Both receipts
are conformant and bound to their exact ranges, with **14 verified, 102
not-measured and zero failed entity verdicts**. The producer exits 1 and the
gate exits 3 with `paused_safe`. The
[machine-readable comparison](../../conformance/capture_admission/comparison-2026-12-04.json)
confirms the same required-verifier and entity/verdict sets. These are two
distinct measurements, not a receipt copied to a new head.

The remaining obligations include explicit full-suite declarations for ten
working-directory groups, type coverage for two vendored `.cjs` files,
workflow and shell closure/validation, and one source-bound canary result for
the capture audit test module. The
[requirements record](../../conformance/capture_admission/profile-requirements-2026-12-04.json)
enumerates the actual inputs; it is explicitly not an active verifier profile.
The `.env.example` change already triggered global fallback in the parent;
`Cargo.lock` adds another trigger without changing the measured verdict map.

An initial gate refusal came from insufficient local Git history. Both endpoints
were shallow boundaries, so ancestry could not be proven. Fetching enough
history resolves that input defect while preserving the source and index.
The [initial result and replay](../../conformance/capture_admission/parent/initial-default-run/summary.json)
remain recorded, separately from the substantive missing-verification result.
The repository is still shallow beyond the verified range. The public repeated
measurements use an explicit host label and retain raw receipts unchanged.

The [archive validation](../../conformance/capture_admission/archive-validation-2026-12-04.json)
checks 265 logical artifact mappings, their exact bytes/digests, receipt/gate
association and source-preservation records. It establishes archive integrity
within this session, not external authentication of the measurer or owner
acceptance. No Rust build, live model call or external task is performed by
these default-profile diagnostics.

## Integration boundaries

The [source/admission review](../integration/capture-dependency-source-review.md)
records the actual verifier requirements and the supported content-commit plus
receipt-record sequence. A receipt need not predict its own containing commit
hash; the gate checks the measured ancestor and allowed record tail. A paused
diagnostic cannot be turned into admission by attaching it to the PR.

The next work is to qualify the complete verifier profile and its real evidence,
then transport an eligible receipt through the existing gate. The measured
JavaScript, workflow/shell and canary obligations must be resolved explicitly;
successful Rust tests cannot substitute for them. Component owners still need
to accept the proposal and the applicable integration choices.

R1.2 actual producer/reader agreement, the effective policy and admitted readable
snapshot, R1.3 authenticated current task-run authority, trusted provenance and
attempt association, actual result delivery and recovery remain open. No live
authorized task, production intake or deployment is claimed.

The [repository validation](capture-dependency-validation-2026-12-04.json)
records documentation, Python, whitespace and historical-preservation checks.
The [final review](capture-dependency-final-review-2026-12-04.json) records
another reviewer's findings within this same session; it is not component-owner
acceptance. The [roadmap count](roadmap-count-capture-dependency-2026-12-04.json)
is derived from the final tracker declarations.

The roadmap remains **14 completed and 21 remaining work items out of 35**,
with **one accepted and four remaining stages out of five**. This cycle advances
the existing R1.4c item without creating extra preparation items or closing the
integrated task gate.
