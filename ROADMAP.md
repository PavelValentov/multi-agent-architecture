# Implementation roadmap

**Updated: 18 December 2026.** This is the progress tracker.
[EVOLUTION.md](EVOLUTION.md) retains the design rationale and stage exit conditions.

**Current stage:** R1, blocked at the actual producer/reader and task-authority gates.
**Completed here:** the reference design, public-consumer review, hardened local
diagnostics, and concrete research/acceptance procedures through R4.
**Latest retained capture-profile result:** the [explicit-profile follow-up](docs/progress/CAPTURE-PROFILE-2026-12-04.md)
executes all ten declared caller groups and publishes a source-bound audit
canary in draft PR299. At record commit `e09c52ba`, eight of nine Cargo package
groups and all **88 Bats tests** pass. The broker group and root lifecycle
rehearsal fail on the measurement host's Unix-socket permission boundary.
The actual receipt is conformant and bound, with **23 verified, 93 failed and
zero aggregate not-measured entities**; the gate refuses. Group failure
attribution does not mean 93 independent defects, and intermediate JavaScript,
shell and workflow unknowns remain visible. Exact source bytes, modes, HEAD and
index are preserved. The [earlier dependency correction](docs/progress/CAPTURE-DEPENDENCY-2026-12-04.md),
its 99 passing selected native tests, previous profiles and adverse results
remain unchanged. These are component observations; actual task acceptance
and producer/authority integration remain open.
**Latest finite reader result:** the [explicit v2 reader](docs/progress/CAPTURE-V2-2026-12-04.md)
connects five retained files to its exact original native report and independent
criteria. The [new compatibility record](docs/progress/capture-profile-compatibility-2026-12-04.json)
confirms the same two satisfied captures plus one required `NoEffect` refusal
for each v1/v2 profile. Reader code, source pins and old corpora remain unchanged;
new producer observations do not acquire admission through an older finite profile.
The [repository validation](docs/progress/capture-profile-validation-2026-12-04.json)
records the current Python and documentation checks.
**Latest retained PR299 CI snapshot:** the [terminal record-head snapshot](conformance/capture_profile/ci-after-2026-12-04.json)
records **seven successful, one failed and one skipped check**. The aggregate
`ci` workflow passes: security audit, lint/test and both platform jobs succeed
on the record candidate's exact tree. The separate graph-admission workflow
still refuses with `RECEIPT_MISSING`. The newly measured full-profile receipt
is `refused`; the earlier default-profile `paused_safe` diagnostics retain
their original scope. Neither is supplied as affirmative admission. See the
[current source/admission review](docs/integration/capture-profile-source-review.md).
**Latest owning-component result (reported):** the [reconciled R1 candidate](docs/progress/R1-RECONCILED-CANDIDATE-2026-12-09.md)
contains the existing PR298 identity guard and the release-note rejection fix.
Independent comparison confirms the exact four-file change and current lock
preservation. The owning engineer reports 18 focused native tests passing, one
existing ignored test, successful formatting, ShellCheck and four Bash controls;
actionlint is unmeasured. The two candidate commits `07eaa9cf` and `79089530`
are retrievable by SHA, but remote Agent System main remains `0f4efbff`.
**Latest delivery-route follow-up:** the [source and workflow review](docs/progress/DELIVERY-ROUTE-2026-12-09.md)
separates direct-main publication, automatic CI and package release. Current CI
runs on main pushes and performs a package dry run; release remains tag-only.
The release preflight still expects a merged PR for the tagged SHA, a separate
future-release migration. In the subsequent [R2 deployment and R1 PR302 audit](docs/progress/R2-DEPLOYED-AND-R1-PR302-2026-12-09.md),
the unchanged R1 candidate `79089530` was opened as
[PR302](https://github.com/Arcanada-one/arcana-agent-system/pull/302) without
weakening branch protection on `main`. Its CI run `48388924761` passed
`lint-test`, `network-exposure-lint`, `platform-contract-mock / linux` and
`changelog`, but failed `security-audit (rust_cargo)` on three newly yanked
`serde` `1.0.229` crates in the unchanged `Cargo.lock`, while both required
`macos-15` jobs were cancelled with zero executed steps. In the
[10 December Cycle 6 audit](docs/progress/R1-LANDED-AND-R2-MATRIX-SATISFIED-2026-12-10.md),
Agent System `main` advanced five commits from `0f4efbff` to `4754e7ec`,
landing the reconciled PR #298 R1.3a task-row identity guard (`07eaa9cf`), the
release-notes guard (`79089530`), the `serde 1.0.230` lockfile fix
(`2e970392`) and the KCLIVE-11 `first-A` admission-to-session transfer seam
(`5a2510b5`, test-helper split `4754e7ec`). Both PR #298 (with recorded source
disposition) and PR #302 (temporary branch deleted) are closed, and push CI run
`48446201492` passed all 7 of 7 runnable jobs including both `macos-15` suites,
`security-audit (rust_cargo)` and `cargo publish --workspace --dry-run`. In the
subsequent [10 December Cycle 7 audit](docs/progress/R14C-LANDED-AND-R25-R4-CONFORMANCE-2026-12-10.md),
Agent System `main` advanced one 14-file commit to `91c75142` (tree `ae3e9d6e`),
reconciling the R1.4c read-only output capture and audit regressions from draft
[PR #299](https://github.com/Arcanada-one/arcana-agent-system/pull/299) onto
`main`; push CI run `48577302357` passed all 7 of 7 runnable jobs (332 native
tests passing, 1 ignored) and PR #299 closed with recorded source disposition
while the separate four-file non-Rust capture-audit obligations remain open.
**Latest Cycle 8 audit:** in the
[18 December Cycle 8 audit](docs/progress/R13B-ACCEPTED-AND-R25-DEPLOYED-2026-12-18.md),
the authenticated task-run authority provider landed and deployed live at Auth
`b991a073` (migration `0011_task_run_authority`, deploy `49808533171`, live
`/health` `200`) and shipping Agent System wired it into `arcana run --work-item`
at `b3d275e7` through `a3948ef1` (push CI `50180815482` and schedule CI
`50299816141` passed 5/5 runnable jobs with `1,293` passing native tests, MSRV
`1.95` and `cargo publish --workspace --dry-run`; macOS native CI remains
unmeasured), promoting **R1.3b to `ACCEPTED`** with an explicit bounded residual
(live active `403 CONTRACT_REVOKED` probe and HTTP issuance remain unmeasured,
so aggregate `R1.3` stays `BLOCKED`). Knowledge Contract published
`arcanada-kc2-tools/v1` with 68 vectors at `b9c23893` and Agent System
reconciled the member-only strict reader onto `main` at `0979d163` while
closing PR #273 unmerged with disposition (`44/44` reader vectors passing),
leaving `R1.2b`/`R1.2c` `BLOCKED` pending an admitted live protected policy
source and live KC2 endpoint verification. Capture v3 authority snapshots
(`93051070`) and the atomic `observation/v1` exporter (`a3948ef1`) landed on
`main` with two live authorized runs, keeping `R1.4c` `ACTIVE` and `R1.4`
`BLOCKED`.
**Next integration:** record one live active revocation (`403 CONTRACT_REVOKED`)
negative control to close aggregate `R1.3`, admit a live protected policy source
and live KC2 endpoint binding for `R1.2b`/`R1.2c`, close `R1.4c` isolated
snapshot (`--cwd`), rendered web checks and non-Rust obligations, and execute
the selected read-only scenario with fresh-session recovery for `R1.4`. The
[component work package](docs/integration/runtime-conformance.md#6-minimum-owning-component-changes-and-evidence)
names the changes and observations required.
**Active independent component step:** R1.4c Rust CLI read-only output capture
reconciled onto `main` at `91c75142` (PR #299 closed with source disposition;
push CI `48577302357` green); remaining non-Rust capture-audit obligations,
effective policy, production intake and R1.2/R1.3 execution blockers remain
open. Both pinned v1 and explicit v2 finite criteria profiles are
implemented. The identified PR299 test integration defects and yanked dependency
are corrected on separately measured trees. An actual committed canary now
closes its listed audit obligation; source/checker repairs and a qualified host
remain necessary for whole-change admission. The
[bounded owner handoff](conformance/capture_profile/nonrust/next-actions.json)
names the uncovered JavaScript project, shell/workflow closure and signed-bundle
requirements. Existing reader profiles keep their original scope. Continue
from the existing PR273/PR298/PR299 proposals and preserve their recorded review
and CI evidence. Their owning component reconciles selected changes into its
canonical `main` batch, runs focused checks for the changed behavior, and
records the actual source/package outcome. Close superseded proposals only
after their source disposition is recorded. The
[fresh audit/policy review](docs/integration/capture-audit-plan.md)
records the unchanged shipped main and remaining policy/admission gates. The
Knowledge Contract programme remains proposed; its targets are not measured
outcomes of this component work.
**Latest R2 adverse runtime result:** the [four-projection PostgreSQL characterization](docs/progress/R2-POSTGRES-ADVERSE-CHARACTERIZATION-2026-12-06.md),
[cancel → reopen follow-up](docs/progress/R2-REOPEN-OLD-ATTEMPT-2026-12-06.md),
[service-reconstruction follow-up](docs/progress/R2-RESTART-LATE-RESULT-2026-12-06.md)
and [contract-rebinding follow-up](docs/progress/R2-CONTRACT-REBIND-LATE-RESULT-2026-12-08.md)
retain seven passing adverse cases on disposable PostgreSQL 16. The four
cancellation projections accept late results after recorder failure, reopen
reuses the old attempt, reconstruction of Prisma and authority-service objects
restores stale authority, and changing the contract leaves an old attempt able
to commit. The reconstruction test is not an OS or database crash test.
The [9 December source and acceptance review](docs/progress/R2-REPAIR-READINESS-2026-12-09.md)
confirms that the inspected main has no relevant service/schema repair and
specifies monotonic invalidation, including contract A → B → A. That additional
case and the repaired inverse controls have not been executed. The
[owner-intake follow-up](docs/progress/R1-RECONCILED-CANDIDATE-2026-12-09.md#r2-intake-is-confirmed-repair-remains-pending)
confirms the active integrator. The [latest deployed R2 audit](docs/progress/R2-DEPLOYED-AND-R1-PR302-2026-12-09.md#r2-repair-landed-ci-passed-and-deployment-verified)
records the owner's landed execution-epoch repair (`43c72ad4`) and retry-key /
mutation-evidence follow-up (`7346b30d`) on Muneral `main`: CI & Deploy run
`48387769667` succeeded (130 passed Jest suites including 19 baseline and 15 R2
PostgreSQL proofs plus 34/34 mutation-evidence checks), migration
`20261209173000_add_execution_epoch_authority` applied, semantic aggregate
readback reported `integrityOk: true`, and live `/health` serves `0.4.6` at
`7346b30d`. An independent audit of the source and test bodies identifies four
remaining bounded gaps (pre-lock expiry clock sampling, missing fresh reopen in
revocation case 5b, cancellation-only reconstruction in case 7, and
unconditional `updateStatus` without `expectedExecutionEpoch`), and the
combined R1+R2 task path remains open while R1 is blocked. In the
[10 December Cycle 6 audit](docs/progress/R1-LANDED-AND-R2-MATRIX-SATISFIED-2026-12-10.md#r2-all-four-prior-gaps-closed-and-matrix-satisfied-at-dfd4a7ef),
Muneral `main` advanced to `dfd4a7ef`, closing all four prior gaps in source
and disposable PostgreSQL 16 proofs (`CI & Deploy` run `48407781905` `success`,
133 passed Jest suites including 19 baseline and 17 R2 PostgreSQL proofs plus
34/34 mutation-evidence checks, semantic aggregate readback `integrityOk: true`,
and live `/health` serving `0.4.6` at `dfd4a7ef`). The offline
[R2 repair acceptance-matrix assessor](examples/r2-repair-acceptance/README.md)
now evaluates `dfd4a7ef` as `satisfied` across all 9/9 component boundaries
with 0 open gaps (exit code `0`) while keeping `roadmap_promotion_authorized`
`false`. R2.2, R2.3 and R2.4 therefore remain open pending integrated R1+R2
task-path verification. In the
[18 December Cycle 8 audit](docs/progress/R13B-ACCEPTED-AND-R25-DEPLOYED-2026-12-18.md#r25-durable-budget-reservation-ledger-at-muneral-5668399a),
Muneral `main` landed the additive PostgreSQL 16 budget reservation ledger at
`5668399a` (`CI & Deploy` run `48748121537` `success`, `134/134` passed Jest
suites / `2,127` passing tests including `12/12` `budget-ledger.postgres.spec.ts`,
`17/17` R2 epoch, `19/19` baseline and `34/34` mutation-evidence checks,
migration `20261211120000_add_budget_reservation_ledger` applied, semantic
aggregate readback `integrityOk: true`, and live `/health` serving `0.4.6` at
`5668399a`; five subsequent docs/CI-only commits through `92c672cc` had
cancelled push runs `49908331881`–`50086484548`). The offline R2.5 conformance
assessor evaluates
[muneral-5668399a-audit.json](examples/r25-reservations/muneral-5668399a-audit.json)
as `satisfied` across all 5/5 proof classes with `roadmap_promotion_authorized: false`;
`R2.5` remains open pending HTTP/runtime wiring, explicit `dispatched` state and
uncapped-overrun reconciliation closure, `budget_*` readback coverage and
integrated multi-worker execution.
**Design baseline:** [d95fcc8](https://github.com/PavelValentov/multi-agent-architecture/commit/d95fcc828192ca5948f21ee98f9e0d135ff80a9f).

## Status and evidence

| Status | Meaning |
| --- | --- |
| ACCEPTED | The stated deliverable meets its criteria, with linked evidence |
| ACTIVE | Work is underway on this bounded deliverable |
| READY | Its prerequisites permit work to start |
| BLOCKED | A specific prerequisite is missing; independent work may continue |
| PLANNED | Work follows earlier gates and has not started |

Evidence classes are **document review**, **source inspection**, **component
test**, **integrated runtime**, and **deployed observation**. A component check
cannot close an integrated-runtime gate. Document and test counts are not a
percentage of architectural completion.

### Counting completed and remaining work

Count each explicit deliverable ID once. Exclude the five stage rows and the
two aggregate rows R1.2 and R1.3 from the work-item total. Keep R1.4: executing,
accepting and recovering the actual task remains a separate unmet obligation.
Keep R1.2c separate from R1.2c.1: reviewing a candidate does not complete its
integration and adoption. Only a declared `ACCEPTED` status or checked checkbox
counts as done; `ACTIVE`, `READY`, `BLOCKED` and `PLANNED` remain open.

**Current count: 15 done, 20 remaining, 35 total work items.**
**Stage count: 1 done, 4 remaining, 5 total stages.**
These counts do not weight effort or infer stage acceptance from child items.
Do not add artificial preparation items to inflate the completed count.

Run `python3 scripts/check_roadmap.py` after status changes. Its `--json` output
records the source hash, every counted ID and each status qualification; the
[dated count](docs/progress/roadmap-count-cycle8-2026-12-18.json) is derived evidence,
not a second status registry. End every work-session report with the current
done/remaining work-item and stage counts.

## Ordered stages

| Stage | Deliverable | Status | Acceptance evidence |
| --- | --- | --- | --- |
| R0 | Published reference architecture and progress tracker | ACCEPTED | Baseline commit, [review](docs/REVIEW-2026-12-01.md), [sources](docs/EVIDENCE.md), this tracker; document review |
| R1 | One complete authorized read-only task through existing components | BLOCKED — source review and native component work are preparatory evidence | [Candidate and identity follow-up](docs/progress/CANDIDATE-AND-IDENTITY-2026-12-03.md); R1.2b/R1.3 remain open; integrated-runtime evidence is required |
| R2 | Recovery and revocation for the same task path | PLANNED — design complete; cancellation, reopen, reconstruction and contract-rebinding defects reproduced independently | [Fault recipes](docs/research/ROADMAP-CLOSURE.md#5-r2-recovery-and-revocation-recipes), [four-projection PostgreSQL result](docs/progress/R2-POSTGRES-ADVERSE-CHARACTERIZATION-2026-12-06.md), [cancel → reopen result](docs/progress/R2-REOPEN-OLD-ATTEMPT-2026-12-06.md) and [restart-persistence result](docs/progress/R2-RESTART-LATE-RESULT-2026-12-06.md), [contract-rebinding result](docs/progress/R2-CONTRACT-REBIND-LATE-RESULT-2026-12-08.md) and [repair acceptance review](docs/progress/R2-REPAIR-READINESS-2026-12-09.md); owner repair and inverse acceptance remain required |
| R3 | Bounded parallel work with demonstrated benefit | PLANNED — test design complete | [Concurrency recipes](docs/research/ROADMAP-CLOSURE.md#6-r25-and-r3-concurrency-recipes); actual ownership, reservations, dependencies and one-worker comparison |
| R4 | Evaluated method reuse, adaptive execution and governed learning | PLANNED — decision procedure complete | [Reuse procedure](docs/research/ROADMAP-CLOSURE.md#7-r4-reuse-and-fallback-decision-procedure); comparative outcomes and adoption remain unmeasured |

## R0 — Baseline

- [x] R0.1: Rewrite the reference design and preserve exact historical links.
- [x] R0.2: Record source/implementation limits and repeatable documentation checks.
- [x] R0.3: Link this roadmap from README, evolution rationale and agent instructions.
- [x] R0.4: Complete the bounded public-source research review and turn R1–R4
  design questions into [decisions, fault recipes and owner responsibilities](docs/research/ROADMAP-CLOSURE.md).
  Acceptance is document/source review within this repository, not owner
  agreement for another component or evidence that the runtime stages ran.

Preserve the previous review's dated results. Later work gets its own evidence
record instead of rewriting the history to imply it was already completed.

## R1 — One complete authorized task

### Selected scenario

Produce a cited assessment of the public Agent System contract-bound read path:
its execution prerequisites, what the checked bytes cover, the effective tool
policy, and where the shipped path currently stops. The integrated run reads
pinned public sources and returns the assessment with recoverable evidence.
It requires no payment, deployment, outbound message or production mutation.
Durable task/evidence writes remain explicit operations of their owning services.

**Selected delivery path:** the task agent reads protected source snapshots and
returns the assessment to the run harness. The harness retains that exact output
in its explicitly permitted evidence sink. The agent receives no source-write
capability; evidence persistence is a separately attributed effect. Acceptance
checks the retained assessment, cited revisions, protected-source integrity and
permitted effects. Unknown measurement cannot satisfy those criteria.

The current CLI's `--read-only` is an effect expectation, not a write prohibition.
The [native characterization](conformance/read_only/README.md) measures successful
completion after actual `write` and confined-shell mutations, and after incomplete
snapshots. An explicit synthetic read/grep allowlist blocks write, edit and shell
attempts. Its producer/profile eligibility remains unaccepted. The work-item
prompt still asks for a file; the owning runtime must reconcile that prompt,
effective capability policy and exact output capture before this scenario runs.
This describes shipped main. [PR299](https://github.com/Arcanada-one/arcana-agent-system/pull/299)
now supplies measured prompt/output and capture-owned audit proposals. The
[local capture reader](examples/read-only-capture/README.md) connects its retained
index-v1 native corpus to finite criteria; the
[explicit v2 profile](examples/capture-owned-audit/README.md) now assesses the
separately pinned capture-owned audit corpus. Effective task policy, production
intake and owner adoption remain open. See [the acceptance review](docs/integration/read-only-acceptance.md)
and [current bounded result](docs/progress/CAPTURE-V2-2026-12-04.md).

The local inspector is preparation for this run. It does not replace an actual
task, authority provider or acceptance path.

| ID | Deliverable | Status | Acceptance criteria |
| --- | --- | --- | --- |
| R1.1 | Source-pinned read-only contract binding inspector | ACCEPTED | [Source inspection, 39 local tests and captured CLI reports](docs/progress/R1.1-2026-12-01.md); policy/projection limits remain visible |
| R1.1a | Native consumer characterization on retained synthetic vectors | ACCEPTED | [3 December result](docs/progress/NATIVE-READER-2026-12-03.md): 12 upstream tests and 40 raw cases against the actual pinned core; original lockfile/compiler/features, exact input/output evidence and measured Python-domain differences |
| R1.2 | Actual producer/reader agreement for content, projection and enforcement policy | BLOCKED for acceptance; design ready | Named representation and revisions; consumed inputs bound to verified content; altered inputs and unknown mandatory semantics rejected |
| R1.3 | Purpose-correct task-run authority and readiness integration | BLOCKED pending live active revocation probe; R1.3b live provider wired and accepted | Authenticated provider and composition root landed at `b991a073` and `b3d275e7`–`a3948ef1`; aggregate `R1.3` stays `BLOCKED` pending one live active `403 CONTRACT_REVOKED` probe and HTTP issuance route; readiness remains separate |
| R1.4 | Execute, accept and restore the selected task | BLOCKED by R1.2/R1.3 | Live authorized runs executed on legacy `--contract-file` route; actual selected read-only scenario under strict `R1.2b`/`R1.2c` + live KC2, isolated snapshot, acceptance and fresh-session recovery remain open |

### R1.2 work items

| ID | Deliverable | Status | Evidence or prerequisite |
| --- | --- | --- | --- |
| R1.2a | Concrete agreement design using existing representations | ACCEPTED as a design draft | [Proposal, public source map and acceptance vectors](docs/integration/producer-reader-agreement.md); document/source review, not accepted cross-component agreement |
| R1.2b | Confirm producer/reader pair, canonicalizer, projection transformation and protected policy source | BLOCKED on live protected policy admission; public member-only profile and 68 vectors landed at `knowledge-contract@b9c23893` | [Cycle 8 audit](docs/progress/R13B-ACCEPTED-AND-R25-DEPLOYED-2026-12-18.md#r12b-r12c-and-r14c-strict-member-only-reader-capture-v3-and-remaining-r1-blockers) and [2 December diagnostic](docs/progress/RESEARCH-2026-12-02.md); live non-empty `allow` policy emission and owner-pinned full-body/manifest schemas remain open |
| R1.2c | Integrate the agreed binding in the owning components and pass native conformance | BLOCKED by R1.2b and live KC2 endpoint binding; member-only strict reader landed on `main` at `0979d163` | [Cycle 8 audit](docs/progress/R13B-ACCEPTED-AND-R25-DEPLOYED-2026-12-18.md#r12b-r12c-and-r14c-strict-member-only-reader-capture-v3-and-remaining-r1-blockers) and [PR #273 review](docs/integration/pr273-review.md): PR #273 closed unmerged with disposition, 44/44 reader vectors pass; live KC2 endpoint verification and non-synthetic policy remain required |
| R1.2c.1 | Review and execute the existing exact candidate before proposing another reader | ACCEPTED as bounded candidate assessment | [Native evidence](conformance/pr273_candidate/README.md): 125 core and seven CLI tests; original lockfile, strict positive/adverse controls, declared parity limits and separate 40-case legacy replay |

The draft identifies a precise canonicalizer in a published KC diagnostic
reader. It does not assume the actual producer uses that implementation or that
its stored-record representation is identical to the HTTP response. R1.2 work
is independent of R1.3's live authority dependency; neither can substitute for
the other. The earlier main-only inspection did not cover the already open
PR273. It implements `body.tools.allow` for its named profile, not a universal
KC policy location. Continue from that candidate and its published review holds.

### R1.3 independent preparation

| ID | Deliverable | Status | Evidence or prerequisite |
| --- | --- | --- | --- |
| R1.3a | Characterize task-row identity and propose the tested guard upstream | ACCEPTED as bounded repair/adoption evidence; guard landed on upstream `main` (`07eaa9cf`, CI green at `4754e7ec`) | [PR #298 disposition](https://github.com/Arcanada-one/arcana-agent-system/pull/298), [native adoption evidence](conformance/task_identity/adoption/README.md) and [Cycle 6 audit](docs/progress/R1-LANDED-AND-R2-MATRIX-SATISFIED-2026-12-10.md#r1-direct-main-landing-green-ci-and-remaining-gates): guard reconciled onto `main` (`07eaa9cf`), PR #298 closed with recorded disposition, push CI `48446201492` passed 7/7 runnable jobs; live authority provider (R1.3b) and admitted task execution remain open |
| R1.3b | Integrate the authenticated task-run provider | ACCEPTED with bounded residual; live provider deployed (`auth-arcana@b991a073`, deploy `49808533171`) and wired into shipping `work_item` (`arcana-agent-system@b3d275e7`–`a3948ef1`, CI `50180815482` green) | [Cycle 8 audit](docs/progress/R13B-ACCEPTED-AND-R25-DEPLOYED-2026-12-18.md#r13b-live-authenticated-task-run-authority-provider-and-composition-root-wiring): EdDSA verify route live with migration `0011`, `1,293` passing native tests, MSRV `1.95` and `cargo publish --workspace --dry-run` green, positive/mismatch/expired controls and two live runs persisted in Capture v3; bounded residual: live active `403 CONTRACT_REVOKED` probe and HTTP issuance route remain unmeasured, keeping aggregate `R1.3` `BLOCKED` |

The unchanged full CLI also fails to build on its declared Rust 1.88 minimum
in the measured Linux x86-64 environment;
the locked dependency uses file-locking APIs unavailable there. Its successful
Rust 1.89 build and the failed 1.88 attempt are both retained with the identity
corpus. The owning component must align its minimum version, dependency lock and
build verification before claiming that CLI compatibility.

### R1.4 independent preparation

| ID | Deliverable | Status | Evidence or prerequisite |
| --- | --- | --- | --- |
| R1.4a | Characterize native completion, capability enforcement, protected sources and retained output | ACCEPTED as component evidence | [Eleven native controls and seven original tests](conformance/read_only/README.md); actual driver/cascade/tools/audit with a scripted connector; no task grant or admitted work item |
| R1.4b | Apply deterministic finite criteria to the retained component evidence | ACCEPTED as a local finite diagnostic | [Assessor and retained results](examples/read-only-acceptance/README.md): 24 focused regressions and eleven recorded-native assessments (2 satisfied, 8 refused, 1 unmeasured); task acceptance, authority, preventive enforcement and semantic correctness remain unassessed |
| R1.4c | Integrate the selected prompt, effective policy, evidence sink and result acceptance | ACTIVE — Rust CLI capture (`91c75142`), Capture v3 (`93051070`) and atomic `observation/v1` exporter (`a3948ef1`) landed on `main` (CI `50180815482` green); isolated `--cwd` snapshot, rendered web checks, strict policy, non-Rust obligations and macOS CI remain open; actual task execution BLOCKED by R1.2/R1.3 | [Cycle 8 audit](docs/progress/R13B-ACCEPTED-AND-R25-DEPLOYED-2026-12-18.md#r12b-r12c-and-r14c-strict-member-only-reader-capture-v3-and-remaining-r1-blockers), [Cycle 7 landing audit](docs/progress/R14C-LANDED-AND-R25-R4-CONFORMANCE-2026-12-10.md), [profile/canary result](docs/progress/CAPTURE-PROFILE-2026-12-04.md), [current component gates](docs/integration/capture-profile-source-review.md) and [bounded repair handoff](conformance/capture_profile/nonrust/next-actions.json) |

A `satisfied` local criterion assessment is not an accepted Arcanada task. The
assessor consumes caller-supplied evidence and does not authenticate its issuer,
prove capability enforcement or judge the truth of arbitrary prose. A known
criterion violation refuses the finite assessment even if another criterion is
unmeasured. Missing observations alone remain `unmeasured`.

### What the next work session needs

The offline [candidate projection checker](scripts/check_candidate_projection.py)
demonstrates byte/projection equivalence and disagreement on synthetic inputs.
The [2 December result](docs/progress/RESEARCH-2026-12-02.md) recorded
[20 candidate tests](tests/test_candidate_projection.py) and 39 core-inspector
tests: 59 passing component tests. The current suite has **137 passing tests**:
the previous 67 inspector, projection and runner-guard regressions, plus
24 finite-assessor controls, five roadmap-accounting controls,
[16 v1 capture groups](tests/test_read_only_capture.py) and
[25 v2 groups](tests/test_capture_owned_audit.py). The eleven earlier
recorded-native assessments remain a separate check with two satisfied, eight
refused and one unmeasured result. The [v1 replay](examples/read-only-capture/results-2026-12-04.json)
retains its dated outcomes. The [current six-case replay](examples/capture-owned-audit/results-2026-12-04.json)
records two satisfied and one refused result for each explicit source profile
against retained files and independent criteria, without a new native execution.
These are authored regression tests with shared-session peer review,
not independent owner acceptance. Keep this count separate from the native
upstream suites and actual CLI observations in the latest result.

For R1.4c, continue from the [profile/canary result](docs/progress/CAPTURE-PROFILE-2026-12-04.md)
and [current source review](docs/integration/capture-profile-source-review.md).
The original finite reader profiles and their corpora remain immutable; new
captures need their own explicit qualification. The
[actual profile measurements](conformance/capture_profile/README.md) use the
public vendored producer and gate; a private program checkout is not needed
for those diagnostics. They establish that another profile-only attempt cannot
close the unchanged source/checker gaps. Continue the
[concrete owner handoff](conformance/capture_profile/nonrust/next-actions.json):
qualify the four-file source repair, establish real JavaScript compiler coverage,
resolve workflow context and shell closure through the owning checker and
separately qualified signed-bundle workflow, then measure all ten groups on a
host supporting the required Unix sockets. Keep the working interpreter's actual
sealing capabilities explicit. Preserve every adverse result and unresolved
obligation; a successful caller suite cannot replace another required verifier.
The committed canary verifies one audit module, not whole-change admission.
Measure each new content revision and deliver an eligible receipt only through
the supported, independently checked record tail. Reconcile component adoption
with the owners. Production intake still needs authenticated provenance,
trustworthy attempt association and delivery/recovery evidence. Accepted
policy-source derivation, the admitted readable snapshot and actual task-run
authority remain open. A local index or a paused change receipt cannot supply
those conditions; dark-launch verdicts do not establish branch protection.
The finite reader's narrower limits and unsupported audit shapes remain explicit.

The [native consumer harness](conformance/native_reader/README.md) runs a separate
component check against the actual upstream Rust library. Its corpus preserves
raw number tokens, duplicate members, positional arrays and Unicode. Keep its
native observations separate from the Python unit-test count and from an actual
producer/reader conformance result. R1.2 must explicitly decide the accepted
numeric domain and envelope shapes before claiming lossless interpretation.

For R1.2b, start with the [existing candidate and review holds](docs/integration/pr273-review.md).
Its original tree is eight commits behind current main; local candidate tests
do not test a reconciled integration with current main. Resolve the schema pin,
source-to-policy eligibility, four declared parity differences and full-source
validation/transport allocation through the owning components. Retain a
publishable producer source/build declaration and authorized
producer-generated records together with independently supplied expected digests.
Confirm the protected policy derivation, full representation and projection
mapping with the owning components. A locally emitted synthetic fixture is not
evidence of live source eligibility. A private source review cannot be copied
into this public repository or substituted for owner compatibility acceptance.

For R1.3, identify the trusted task-run authority provider and the owning
component's authenticated integration path, including generation and revocation
evidence. Existing source pins show no working default provider. Recheck that
source before resuming; a newer implementation may change the dependency.

**Known dependency:** Agent System
`6df7a605e608c68e031e5d11323b29e70058c4bf` ships an unavailable contract-bound
task-run authority provider. Knowledge Contract's specification pin
`54c0a2279304f9f388aab80b309ee5df1162b330` does not define a universal full-contract
wire format. Its newer planning head `3ffa7991b9f8c58ff5f6794e92b3ea69132b8c0d`
does not change that inspected specification or supply accepted task-run
authority. See [the integration boundaries](docs/ARCANADA.md) and
[source refresh](docs/integration/capture-acceptance-source-review.md).

Matching a hash or providing a synthetic grant does not close R1.3. Repeating a
digest and a policy in a new manifest does not close R1.2 without an established
mapping to the verified content. Continue independent preparation while blocked.

## R2 — Recovery and revocation

- [x] R2.0: Specify [fault locations, positive controls and acceptance observations](docs/research/ROADMAP-CLOSURE.md#5-r2-recovery-and-revocation-recipes); design review only.
- [ ] R2.1: Restart and recover the same task and outstanding-operation identities.
- [ ] R2.2: Expire or revoke authority after planning; reject subsequent dispatch. Muneral `dfd4a7ef` in the [Cycle 6 audit](docs/progress/R1-LANDED-AND-R2-MATRIX-SATISFIED-2026-12-10.md#r2-all-four-prior-gaps-closed-and-matrix-satisfied-at-dfd4a7ef) closes post-lock expiry (`5c`), revocation reopen positive control (`5b`) and revocation/expiry reconstruction (`7`), satisfying the Muneral component matrix boundary; full acceptance remains open pending integrated R1+R2 task execution and adapter-side pre-effect rejection.
- [ ] R2.3: Detect changed requirements, contract content, target or approved arguments. The [contract-rebinding PostgreSQL result](docs/progress/R2-CONTRACT-REBIND-LATE-RESULT-2026-12-08.md) reproduces stale acceptance after a real contract-pointer change. Muneral `7346b30d` in the [R2 deployment audit](docs/progress/R2-DEPLOYED-AND-R1-PR302-2026-12-09.md) and `dfd4a7ef` in the [Cycle 6 audit](docs/progress/R1-LANDED-AND-R2-MATRIX-SATISFIED-2026-12-10.md#r2-all-four-prior-gaps-closed-and-matrix-satisfied-at-dfd4a7ef) satisfy the Muneral component matrix with passing PostgreSQL proofs for A → B → A and condition/metadata/assignee updates; full acceptance remains open pending combined R1+R2 task execution and adapter-side pre-effect checks.
- [ ] R2.4: Cancel queued, running and paused work; reject late acceptance after cancellation. The [four-projection PostgreSQL observation](docs/progress/R2-POSTGRES-ADVERSE-CHARACTERIZATION-2026-12-06.md), [cancel → reopen follow-up](docs/progress/R2-REOPEN-OLD-ATTEMPT-2026-12-06.md) and [restart-persistence follow-up](docs/progress/R2-RESTART-LATE-RESULT-2026-12-06.md) retain the original adverse observations. Muneral `dfd4a7ef` in the [Cycle 6 audit](docs/progress/R1-LANDED-AND-R2-MATRIX-SATISFIED-2026-12-10.md#r2-all-four-prior-gaps-closed-and-matrix-satisfied-at-dfd4a7ef) closes the unconditional-cancel guard (`2d`) and revocation/expiry reconstruction (`7`), satisfying all 9/9 Muneral component repair matrix boundaries; acceptance remains open pending integrated R1+R2 task-path verification and runtime queued/running/paused dispatch cancellation.
- [ ] R2.5: Exhaust concurrent reservations without starting unreserved work. Muneral `5668399a` in the [Cycle 8 audit](docs/progress/R13B-ACCEPTED-AND-R25-DEPLOYED-2026-12-18.md#r25-durable-budget-reservation-ledger-at-muneral-5668399a) lands and deploys the additive PostgreSQL 16 budget reservation ledger (`CI & Deploy` `48748121537` `success`, `12/12` disposable PG16 proofs passing, live `/health` `0.4.6` at `5668399a`), and [muneral-5668399a-audit.json](examples/r25-reservations/muneral-5668399a-audit.json) satisfies all 5/5 component proof classes in [examples/r25-reservations/README.md](examples/r25-reservations/README.md) (`roadmap_promotion_authorized: false`); acceptance remains open pending HTTP/runtime wiring, explicit `dispatched`-state and uncapped-overrun reconciliation closure, `budget_*` readback counters, restoring non-cancelled push deploys after `5668399a`, and integrated multi-worker execution.
- [ ] R2.6: In a separately scoped mutation pilot, reconcile a lost acknowledgement without duplicate effects.

Report the effect classes actually exercised. Read-only recovery does not certify
mutation recovery; the first scenario must not invent payments or deployment
effects merely to satisfy a checklist.

## R3 — Bounded parallel execution

- [x] R3.0: Specify [competing reservations, stale-writer/ABA and dependency controls](docs/research/ROADMAP-CLOSURE.md#6-r25-and-r3-concurrency-recipes); design review only.
- [ ] R3.1: Choose two separable subtasks and declare resources and dependencies. A design/reference two-subtask, resource and dependency specification for the selected read-only scenario is recorded in [examples/r25-reservations/README.md](examples/r25-reservations/README.md#r31-two-subtask-resource-and-dependency-declaration); live multi-worker execution and acceptance remain open.
- [ ] R3.2: Reject stale ownership at the actual write boundary through fencing or conditional writes.
- [ ] R3.3: Reserve and settle a shared allocation without spending the same capacity twice.
- [ ] R3.4: Preserve dependency failure, cancellation and late-result behavior.
- [ ] R3.5: Compare accepted quality, latency and total cost with the single-worker path.

A second worker is useful only if correctness survives and the measured benefit
justifies coordination.

## R4 — Selection, reuse and adaptive execution

The planned policy starts with **Scrutator retrieval of existing tools, methods
and approved reusable code**. Check task fit, input/output requirements, source
and dependency revisions, accepted evidence and permitted effects. Reuse one
uniquely eligible candidate without LLM generation of a replacement. Otherwise
record absence, ambiguity, incompatibility, staleness or missing evidence before
LLM selection, adaptation or generation. Retrieval failure is not a cache miss.

This policy needs implementation and measurement. It is not asserted as existing
integration or made a new prerequisite for the first R1 path. A cached candidate
does not supply authority. Generated code requires review before shared reuse.

- [x] R4.0: Specify [eligibility, scoped uniqueness, invalidation and fallback controls](docs/research/ROADMAP-CLOSURE.md#7-r4-reuse-and-fallback-decision-procedure); design review only.
- [ ] R4.1: Register candidate eligibility, reuse/fallback rules and a capable baseline. An offline Scrutator-first reuse-eligibility and fallback decision evaluator with a 13-case reference corpus is available in [examples/r4-reuse-decision/README.md](examples/r4-reuse-decision/README.md) (`roadmap_promotion_authorized: false`); live Scrutator retrieval, capable baseline registration and comparative trials remain open.
- [ ] R4.2: Measure correct reuse, false eligibility, fallback causes, generation avoided and accepted-outcome quality/cost.
- [ ] R4.3: Evaluate Code Mode for useful compositions, including nested effects and limits.
- [ ] R4.4: Evaluate adaptive teams and handoff formats after the simpler strategies.
- [ ] R4.5: Adopt reviewed improvements within tested scope; retain regressions and rollback conditions.

Use [the evaluation design](docs/EVALUATION.md). The 900-trial sketch is not an
automatic spending commitment. Disputed external quantitative claims remain on HOLD.

## Continuing work

1. Read the tracker and evidence for the current step; recheck source heads, relevant open proposals, review holds and prerequisites.
2. Select the first READY substep or an independent part of an ACTIVE step.
3. Implement and verify a bounded result; record commands, source revisions and limitations.
4. Update only the status justified by that evidence, then publish against the expected branch head.
5. Name a blocking artifact or capability precisely and continue independent authorized work.
6. Run the roadmap counter and finish the user-facing report with completed and remaining work items and stages, preserving their acceptance qualifications.

Do not manufacture a positive grant, deployed result or completed stage to move
the tracker. This document creates no background schedule; each work session
resumes from the recorded state and applicable authorization.
