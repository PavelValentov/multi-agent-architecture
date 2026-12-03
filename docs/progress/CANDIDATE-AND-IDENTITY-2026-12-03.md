# Existing reader candidate and requested task identity

**Date:** 3 December 2026.

**Roadmap:** R1.2c.1 candidate review and R1.3a task-identity preparation.

**Architecture starting revision:** `c12ae40d431d0fc00660876a9635eb5727dc69e7`.

**Evidence:** exact public source, native component tests and synthetic CLI
observations. No live task, release or upstream merge is recorded.

## 1. What this step changes

The previous main-branch review correctly identified the shipped reader's
binding gap, but did not inspect the already open strict-reader PR273. That
candidate supplies the implementation and substantial conformance material.
This step reviews and executes it, then updates the integration agenda to start
from existing work.

A separate actual-CLI experiment reproduces a task identity gap: a successful
response for task B when A was requested reaches readiness A and the later
unavailable-authority refusal. A small patch adds the missing early identity
check. The evidence distinguishes original behavior, locally tested repair and
any future upstream adoption.

Building the complete CLI also exposes a declared-minimum compiler discrepancy.
Both the failed Rust 1.88 build and successful Rust 1.89 build are retained;
the earlier core-only Rust 1.88 result is preserved.

## 2. Sources and existing review decisions

| Source | Exact revision | Role in this step |
| --- | --- | --- |
| Knowledge Contract main | `54c0a2279304f9f388aab80b309ee5df1162b330` | Public specification head rechecked unchanged |
| Agent System main | `6df7a605e608c68e031e5d11323b29e70058c4bf` | Unchanged CLI baseline and earlier native-reader source |
| Agent System PR273 | `00778eb61f896c4c93b0636eb34f3998e5a599d3` | Existing unmerged strict-reader candidate |
| Main/candidate common ancestor | `ed52641bf7979bab48a6468350b147234f55f2f9` | Candidate is 17 commits ahead and eight behind current main |

The [candidate review](../integration/pr273-review.md) links immutable public
code, both published discussion reviews and the retained graph receipt. The PR
was open and unmerged; its API reported a merge conflict. Its compiled normative
pin remains unmerged. The stored graph-admission receipt contains 179 entries:
146 `verified`, 33 `not_measured`, no exemptions and `paused_safe`. Its measured
tree is the candidate's recorded parent. Reading and recounting that receipt
does not rerun its verifiers or close its holds.

The earlier upstream review explicitly supports body-plus-manifest transport.
The remaining agreement must identify where original full-object validation
occurs and how exact bytes are preserved into the reader. This work does not
reclassify a supported transport as a defect merely because full-object checks
belong to another layer.

## 3. Native candidate execution

The [runner and reproduction guide](../../conformance/pr273_candidate/README.md)
retain a bounded execution of the candidate's original source tree and lockfile
with official Rust/Cargo 1.89.0. The
[machine result](../../conformance/pr273_candidate/results-2026-12-03.json)
contains command outputs, compiler/build identities, source and input hashes,
actual native tables, legacy observations and restoration evidence.

| Native test target | Passed |
| --- | ---: |
| `contract_binding` | 19 |
| `contract_bignum_routes` | 4 |
| `contract_profile_route` | 7 |
| `contract_strict_binding` | 6 |
| `contract_strict_canonical_fixtures` | 4 |
| `contract_strict_parity` | 2 |
| `contract_strict_pin` | 10 |
| `contract_strict_profile` | 73 |
| **Core total** | **125** |
| `run_work_item_profile_route` | 3 |
| `run_work_item_refusal_evidence` | 4 |
| **Selected CLI total** | **7** |

Every selected target has zero failures, ignored tests or filtered tests. The
two live-source integration targets were not selected or executed. Their
unmeasured status in the upstream admission gate remains unchanged.

### The corpus counts have different meanings

| Evidence set | Observed result | Interpretation |
| --- | --- | --- |
| 120 shared case records | 119 output-table entries; 113 paired comparisons: 109 same and four declared differences; six producer-inapplicable cases; one separate pin case | The named comparison contract passed, with its declared differences retained |
| 29 canonical raw fixtures | Seven acceptances, nine canonical refusals, nine capability refusals, four `N/A` | Four original-root defects are outside the supplied halves; seven producer-accepted integers exceed the native range |
| 15 producer-attributed named records | Includes two recorded producer refusals | Checked-in synthetic evidence; the producer was not rerun here |
| Earlier 40 raw legacy inputs | 27 changed, 13 unchanged; two verification successes, 30 verification refusals, eight parse refusals | Separate pinned-build comparison, not strict-profile acceptance |

The four declared paired differences concern a missing outer profile hint,
a wrong hint's refusal code, check ordering when digest and structure are both
wrong, and a large integer outside the native domain. The
[detailed assessment](../integration/pr273-review.md#4-existing-corpora-and-the-meaning-of-a-passing-test)
records their individual meanings; “all producer/reader semantics agree” would
misrepresent this result.

All 27 changed legacy cases now refuse as `CONTRACT_POLICY_UNBOUND`, including
the old simple positive and numeric examples. They stop before some later
conditions, so their new refusal cannot individually prove that those later
conditions were fixed. The strict candidate suites supply their own valid-profile
controls and adverse variants. The two still-verified legacy examples have
absent/null tools and keep the existing write-capable fallback. The baseline
used Rust 1.88 and the candidate used 1.89; this is a comparison of two pinned
builds, not a single-variable causal experiment.

### Source identity during the run

The single canonical upstream checkout stayed on main with HEAD at the baseline.
The runner temporarily materialized the exact candidate index/working tree:
`360899bb120a404b3e2a20ff4b8dbb19843a6411`. The CLI build stamp correctly reports
`6df7a60-dirty`; it is not used as the candidate revision identifier. The exact
tree and hashed sources establish what was built. The runner then verified
restoration to baseline tree `73fb41af7e5ae6da1094fd854550e06741a4c799`, with
no tracked or nonignored untracked source changes. No branch, worktree or upstream commit
was created. Unexpected source changes would prevent automatic restoration.

## 4. Requested versus returned task identity

The [three-case CLI corpus](../../conformance/task_identity/README.md) requests
the same synthetic task A in every case. Two HTTP 200 task fixtures differ only
in `id`. Their digest, project and remaining fields are identical; a local file
supplies the same contract and a loopback server supplies readiness for A.

| Control | Baseline refusal | Readiness requests |
| --- | --- | ---: |
| Returned A | `CONTRACT_AUTHORITY_UNAVAILABLE` | 1 |
| Returned B | `CONTRACT_AUTHORITY_UNAVAILABLE` | 1 |
| HTTP 403 | `WORK_ITEM_UNREADABLE` | 0 |

The [baseline result](../../conformance/task_identity/results-2026-12-03.json)
records three matched characterization expectations. The foreign-row expectation
is adverse. A passing characterization report means the observation was
reproduced; it does not mean task identity is correctly bound.

All three CLI processes exit with code 1 and `completed: false`; protected
files remain unchanged and no runtime receipt is created. The authority refusal
still prevents admission. The report has no measured model-network counter;
absence of the missing-token error is only an indirect continuation sentinel.
No production model-origin restriction is bypassed.

The [adoption patch](../../conformance/task_identity/requested-task-identity.patch)
compares the returned and requested IDs immediately after the fetch, before
printing the row, binding its contract or asking for readiness. Its static
`WORK_ITEM_IDENTITY_MISMATCH` refusal does not echo the foreign row. The matching
and HTTP 403 controls retain their intended later/earlier refusals.

The [patched CLI result](../../conformance/task_identity/results-guard-2026-12-03.json)
passes all three behavioral controls using the same response bytes:

| Control | Patched refusal | Readiness requests |
| --- | --- | ---: |
| Returned A | `CONTRACT_AUTHORITY_UNAVAILABLE` | 1 |
| Returned B | `WORK_ITEM_IDENTITY_MISMATCH` | 0 |
| HTTP 403 | `WORK_ITEM_UNREADABLE` | 0 |

The six-line patch has SHA-256
`d794da82e9a5a2cf584a8b10d6cc6191ddfc09115c11571ea9226a9a0db693c3`.
The runner checks the complete tracked diff, original and patched file hashes,
build origin and runtime outputs. Its binary is explicitly a dirty local build
of the baseline plus this patch, not a released upstream revision. The unchanged
baseline was restored after all controls. Upstream adoption and the real
authenticated task-run provider remain separate owning-component work; this
guard does not manufacture a grant or complete R1.3.

## 5. Full CLI and the declared Rust minimum

The workspace declares Rust 1.88, but the unchanged locked Linux x86-64 CLI build
fails under official Rust 1.88.0 with three `E0658` diagnostics in
`rustyline 18.0.1`. The dependency calls `File::lock`/`lock_shared`, documented as
available from [Rust 1.89](https://doc.rust-lang.org/std/fs/struct.File.html#method.lock).
The [failure report](../../conformance/task_identity/build-failure-rust-1.88-2026-12-03.json)
retains the failed build and zero executed identity cases.

Official Rust/Cargo 1.89.0 successfully builds the same unchanged source and
executes the three baseline cases. The earlier Rust 1.88 core-only success
remains valid: it exercised a different dependency/feature graph. The component
owner should either align the minimum compiler version or select a compatible
dependency, then verify the full locked CLI at the declared minimum. This run
does not decide the component's platform support or release policy.

## 6. Roadmap consequence and remaining work

The [roadmap](../../ROADMAP.md) now distinguishes completed bounded evidence
from accepted component integration:

| Work | Consequence |
| --- | --- |
| Existing strict-reader review | R1.2c.1 is accepted as native candidate assessment; start further integration from PR273 |
| Task-row identity guard | R1.3a is accepted within the scope of a reproducible adverse observation and a locally tested adoption patch |
| Actual producer/reader agreement | R1.2b stays blocked on owner-accepted mapping, source eligibility, normative pin and exact composed-path evidence |
| Owning reader integration | R1.2c stays blocked on the above agreement, current-main reconciliation and upstream admission holds |
| Authenticated task-run provider | R1.3 stays blocked; identity/readiness/digest checks do not supply it |
| Selected task and recovery | R1.4 remains blocked; read-only capability/prompt/result acceptance and actual accepted output are still required |

The next concrete owner actions are to adopt the identity guard, align CLI build
compatibility, reconcile the existing strict-reader candidate with current main,
resolve its schema/source/transport agreement and complete the actual authenticated
authority adapter. The separate read-only scenario, receipt semantics and R2–R4
experiments remain recorded work, without an invented success percentage.

All **67 Python tests** pass: the earlier 63 plus four report/checkout guard
regressions. The new tests preserve protected corpus bytes, including symlinked
destinations, and verify refusal before subprocesses or native work. They address
the report overwrite risk found and fixed during peer review; they are not
additional native contract or task runs. Shared-session peer review checked
the runner lifecycles and actual artifacts without claiming owner acceptance.

Repository validation, retained artifact integrity, preserved governance text
and exact toolchain package provenance are recorded in
[candidate-validation-2026-12-03.json](candidate-validation-2026-12-03.json).
These checks establish the consistency of this publication; they do not
supersede upstream ownership or turn synthetic evidence into a live deployment.
