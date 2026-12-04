# R1.4c: repaired capture tests and current component gates

**Reviewed:** 4 December 2026, Europe/Istanbul. Machine timestamps are UTC.
**Scope:** public source, exact-tree native measurement and remote CI observation.
No production task, authority provider, owner acceptance or deployment is
established by this review.

## 1. Source and proposal identity

The [pre-change snapshot](../../conformance/capture_ci/upstream-before-2026-12-04.json)
was refreshed between 09:33:31 and 09:35:52 UTC. Agent System main and Knowledge
Contract main were unchanged. The open reader, task-identity and authority
proposals retained their prior heads and adoption limits.

| Source | Exact revision | Observation |
| --- | --- | --- |
| [Agent System main](https://github.com/Arcanada-one/arcana-agent-system/commit/6df7a605e608c68e031e5d11323b29e70058c4bf) | `6df7a605e608c68e031e5d11323b29e70058c4bf` | Shipped-main source unchanged |
| [Knowledge Contract main](https://github.com/Arcanada-one/knowledge-contract/commit/3ffa7991b9f8c58ff5f6794e92b3ea69132b8c0d) | `3ffa7991b9f8c58ff5f6794e92b3ea69132b8c0d` | Unchanged public source |
| [PR273](https://github.com/Arcanada-one/arcana-agent-system/pull/273) | `00778eb61f896c4c93b0636eb34f3998e5a599d3` | Open, non-draft, unmerged; mergeable false, `dirty` |
| [PR298](https://github.com/Arcanada-one/arcana-agent-system/pull/298) | `e1240027560ec028439fb974cd7fed5a6ddf7f43` | Open unmerged draft; `blocked` |
| [PR299 before repair](https://github.com/Arcanada-one/arcana-agent-system/commit/ecd871a3ded3af3d77960680a71aaf4a5fe76106) | `ecd871a3ded3af3d77960680a71aaf4a5fe76106` | Original finite-v2 producer; evidence remains immutable |
| [PR299 correction](https://github.com/Arcanada-one/arcana-agent-system/commit/a884e3184173f9a516f37d5fcdf98ad83ef195f6) | `a884e3184173f9a516f37d5fcdf98ad83ef195f6` | Published corrective head; open, unmerged draft |

The correction's complete tree is
`cff79dfd274df8247d07e7fab95c3aa7f3ada0ab`, with the previous PR299 head as its
sole parent. The [publication readback](../../conformance/capture_ci/publication-2026-12-04.json)
checks that identity against the actual measured tree. The complete prior tree
contained only the root `AGENTS.md`; no nested rule file was found.

## 2. Corrected test integration

The [bounded repair](../../conformance/capture_ci/repair.patch) changes three
empty-value assertions, relocates the already test-only audit module under a
`tests` path component and declares its existing child-routing marker in
`.env.example`. The
[spawn scanner](https://github.com/Arcanada-one/arcana-agent-system/blob/a884e3184173f9a516f37d5fcdf98ad83ef195f6/crates/execution-boundary/tests/spawn_gate.rs)
already uses that directory classification; the scanner and its runtime
allowlists are unchanged. Semantic module identity and the exact isolated-child
test filter are preserved.

The
[environment checker](https://github.com/Arcanada-one/arcana-agent-system/blob/a884e3184173f9a516f37d5fcdf98ad83ef195f6/dev-tools/check-env-declared.py)
also scans tests and resolves same-file constants. Its actual first run on the
initial repair produced one missing-declaration failure, now retained in the
[negative record](../../conformance/capture_ci/environment-first-attempt-2026-12-04.json).
The final declared marker has an empty value and is labeled for isolated tests.
The checker itself is unchanged.

The [new native run](../../conformance/capture_ci/results-2026-12-04.json) passes
95 capture/output/trace controls plus all four spawn tests, with one existing
ignored test. Formatting, workspace all-target Clippy and environment checks
pass on Rust 1.100.1. Cargo manifest warnings and the checker's unresolved
dynamic-read note remain recorded. This local scope is separate from full CI,
dependency remediation or an affirmative change-admission verdict.

## 3. Remote checks and actual checkout source

The [terminal snapshot](../../conformance/capture_ci/ci-after-2026-12-04.json)
records all nine completed checks on the repaired head: **six successful, two
failed, one skipped**, first observed terminal at 09:57:35 UTC.

| Check | Final result and evidence |
| --- | --- |
| [Lint/test](https://github.com/Arcanada-one/arcana-agent-system/actions/runs/47309593756/job/144961226674) | Success: formatting, Clippy, workspace tests, publish dry-run and subsequent repository/governance checks |
| [Linux platform](https://github.com/Arcanada-one/arcana-agent-system/actions/runs/47309593756/job/144961226603) | Success: full workspace tests, broker build, lifecycle/rollback rehearsal and shell validation |
| [macOS platform](https://github.com/Arcanada-one/arcana-agent-system/actions/runs/47309593756/job/144961226659) | Success: the same declared platform job stages |
| [Security audit](https://github.com/Arcanada-one/arcana-agent-system/actions/runs/47309593756/job/144961226922) | Failure: unchanged denied yanked warning for `pin-project-lite 0.2.17` |
| [Graph admission](https://github.com/Arcanada-one/arcana-agent-system/actions/runs/47309592679/job/144961222975) | Failure: no eligible exact-range receipt; `RECEIPT_MISSING` |
| Changelog, network-exposure lint, macOS native negative control | Three successes |
| Release-pending | Skipped; no release evidence |

The aggregate CI run remains failed because of security audit. The separate
admission run is also failed. Correcting the three former lint/platform failures
does not override these remaining adverse results.

The actual lint/platform checkout logs identify synthetic merge commit
`48626f02cf4d5b8bec4c37537c8bc2f7fdf227ff`, whose parents are
`6df7a605e608c68e031e5d11323b29e70058c4bf` and
`a884e3184173f9a516f37d5fcdf98ad83ef195f6`. The
[merge commit](https://github.com/Arcanada-one/arcana-agent-system/commit/48626f02cf4d5b8bec4c37537c8bc2f7fdf227ff)
has complete tree `cff79dfd274df8247d07e7fab95c3aa7f3ada0ab`, identical to
the locally measured candidate. The admission job checks out the repaired head
itself. These source identities are observed separately from check association.

The full workspace commands pass on both platforms. The snapshot keeps any
reported test-summary counts qualified: child test executables can print nested
summaries, and macOS runner announcements can interleave with earlier summaries.
An unqualified sum of every summary line would overcount tests. Successful
workflow logs also suppress ordinary successful capture output; they are not
substitutes for the separately retained five-artifact native observations.

The old [terminal snapshot](capture-v2-source-review.md) remains an accurate
historical observation for `ecd871a3`. It is not overwritten by the new result.

## 4. Dependency and admission boundaries

Main and both capture revisions retain the original `Cargo.lock`, SHA-256
`d63f8cab3de4b62dd965229fabff06144fc7118319a8bc49b89486ccaf8d795d`.
The pre-change denied warning names yanked `pin-project-lite 0.2.17`; it is not
a reported vulnerability finding. The refresh inspected all thirteen open
dependency proposals plus maintenance PR266; none changes that package. This
is a statement about the observed open set, not all historical proposals.

The pinned
[graph-admission caller](https://github.com/Arcanada-one/arcana-agent-system/blob/a884e3184173f9a516f37d5fcdf98ad83ef195f6/.github/workflows/graph-admission-call.yml)
describes a non-required dark launch. Its failed verdict does not by itself
establish GitHub branch-protection enforcement; branch protection was not
inspected. An affirmative verdict still needs a legitimate, conformant
`ChangeAdmissionReceipt/v1` for the exact new base/head, matching graph evidence
and explicit affected-entity verdicts. CI is described as post-hoc to the local
gate. A prior-range receipt or another proposal's receipt cannot supply this.

The source review also preserves the bounded KC PR130 review: its formal state
is `COMMENTED`, with textual approval of that checker head and explicit
producer-compatibility and real-ingest holds. It is neither an absence of review
nor acceptance of the wider task-run integration.

## 5. Reader and task scope

The [finite v2 reader](../../examples/capture-owned-audit/README.md) remains tied
to its original `ecd871a3` corpus, manifest and runner. V1 is unchanged. The new
native report's actual captures are not silently converted into old evidence
or accepted under a copied profile name. The
[compatibility record](../progress/capture-ci-compatibility-2026-12-04.json)
confirms 137 existing tests and the six unchanged historical-corpus outcomes.

Accepted policy-source derivation, the admitted readable snapshot, R1.2
producer/reader agreement, R1.3 authenticated current authority, trusted attempt
and evidence provenance, delivery/recovery and owning-component adoption remain
open. The [roadmap](../../ROADMAP.md) therefore keeps R1.4c ACTIVE. The
[dated progress report](../progress/CAPTURE-CI-2026-12-04.md) separates this
bounded repair from those integration obligations.
