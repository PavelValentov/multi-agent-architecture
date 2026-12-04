# R1.4c: source and admission review for capture assessment

**Reviewed:** 4 December 2026, Europe/Istanbul.
**Observed through the GitHub API:** 3 December 2026, 23:36–23:39 UTC.
**Scope:** the public source heads, the two Knowledge Contract changes since
the previous pin, and Agent System PR273, PR298 and PR299.

This review supports the next bounded integration between retained capture
bytes and finite result criteria. It does not establish an accepted task,
producer/profile agreement, runtime deployment or owner adoption. Source heads,
proposal contents, CI observations and acceptance decisions remain distinct.

## 1. Source revisions at the observation time

| Source | Observed commit | Observed tree | Relationship to the preceding review |
| --- | --- | --- | --- |
| [Architecture main](https://github.com/PavelValentov/multi-agent-architecture/commit/ed8820d9f9b05e5e86d1f86fa0cb14faabe0a6e4) | `ed8820d9f9b05e5e86d1f86fa0cb14faabe0a6e4` | `23a4b0492ec80b806b4b675302dcd7f8099c41b5` | Unchanged starting point for this continuation |
| [Agent System main](https://github.com/Arcanada-one/arcana-agent-system/tree/6df7a605e608c68e031e5d11323b29e70058c4bf) | `6df7a605e608c68e031e5d11323b29e70058c4bf` | `73fb41af7e5ae6da1094fd854550e06741a4c799` | Unchanged shipped-source baseline |
| [Knowledge Contract main](https://github.com/Arcanada-one/knowledge-contract/commit/3ffa7991b9f8c58ff5f6794e92b3ea69132b8c0d) | `3ffa7991b9f8c58ff5f6794e92b3ea69132b8c0d` | `a0c7ccc28431dd599649585358cf6b7195d5df3b` | Two planning/editorial commits after `54c0a2279304f9f388aab80b309ee5df1162b330` |

The existing reports retain their original source pins. The Knowledge Contract
advance is a new freshness observation; it does not retroactively change which
source the earlier inspectors, reader probes or document reviews measured.

## 2. Public proposal and review state

| Proposal | Observed head | State and reviewed evidence |
| --- | --- | --- |
| [PR273: strict reader](https://github.com/Arcanada-one/arcana-agent-system/pull/273) | `00778eb61f896c4c93b0636eb34f3998e5a599d3` | Open, not draft, unmerged; `mergeable=false`, `mergeable_state=dirty`. No formal review submissions; two existing issue comments, last dated 8 November. Those comments retain their original review scopes and provide no new approval. |
| [PR298: task identity](https://github.com/Arcanada-one/arcana-agent-system/pull/298) | `e1240027560ec028439fb974cd7fed5a6ddf7f43` | Open, draft, unmerged; `mergeable=true`, `mergeable_state=blocked`. No formal reviews, issue comments or inline review comments. |
| [PR299: prompt and output capture](https://github.com/Arcanada-one/arcana-agent-system/pull/299) | `ed52ef7b12c610007b3e7d55d4dabce15ebc154b` | Open, draft, unmerged; `mergeable=true`, `mergeable_state=blocked`. No formal reviews, issue comments or inline review comments. |

The PR299 Git commit object still has tree
`8531535495dcda0cd430c118ee318395d2fe5445` and parent
`1e9f36bc4575c1489447be8dbde17dd877fe3865`. Its measured capture implementation
and local index profile have therefore not changed since the
[published native result](../../conformance/read_only_output/README.md).
This tree equality is a source-identity observation; the proposal remains
separate from shipped main and from the other two proposals.

### CI results and their limits

Fresh check-run queries for both PR298 and PR299 returned **six successful
checks, one skipped and two failed**. The complete `lint-test` check succeeded
for each head. The failed checks remain security audit and graph admission.

For PR299 the check identities and job URLs match the preserved
[terminal observation](../../conformance/read_only_output/ci-2026-12-04-terminal.json).
The recorded diagnostic causes are a denied warning for the yanked
`pin-project-lite 0.2.17` dependency in the unchanged lockfile, and
`RECEIPT_MISSING`. The dependency warning is not a reported vulnerability
finding. Neither a passing code check nor the ability to merge cleanly supplies
a change-admission receipt.

Sources: [PR298 CI](https://github.com/Arcanada-one/arcana-agent-system/actions/runs/47203873836),
[PR298 graph admission](https://github.com/Arcanada-one/arcana-agent-system/actions/runs/47203873468/job/144602584101),
[PR299 CI](https://github.com/Arcanada-one/arcana-agent-system/actions/runs/47220458838),
and [PR299 graph admission](https://github.com/Arcanada-one/arcana-agent-system/actions/runs/47220458175/job/144661018666).

The check-run query for the exact PR273 head returned no entries. That response
does not establish a CI pass or the absence of historical verification.
PR273 still requires reconciliation with current main and its existing
acceptance obligations.

### Historical receipt scope in PR273

The [receipt retained at PR273's head](https://github.com/Arcanada-one/arcana-agent-system/blob/00778eb61f896c4c93b0636eb34f3998e5a599d3/receipts/graph/change-admission-KCLIVE-11-canonical-policy-binding-pr273.json)
declares `admission.verdict=paused_safe`, with **179 verdict entries:
146 verified and 33 not_measured**, and **zero exemptions**.

Its own `change_set.head` and `tree.commit` are
`dacf0be48e51dff27650e9413731f1a54f44733d`, with base
`ed52641bf7979bab48a6468350b147234f55f2f9`. Its capture and freshness observations
are dated 7 November. Locating that receipt inside commit `00778eb6…` does not
remeasure it at the enclosing commit or turn its historical freshness verdict
into a current-head admission result.

The [8 November disposition](https://github.com/Arcanada-one/arcana-agent-system/pull/273#issuecomment-6715399854)
also preserves the unmeasured obligations and explicitly does not grant a merge
or an exemption. This review records that evidence without manufacturing a
replacement receipt or interpreting the earlier review as present authority.

## 3. Knowledge Contract changed its programme, not the measured runtime path

The verified ancestry is:

- `54c0a2279304f9f388aab80b309ee5df1162b330`: the preceding source pin.
- [`552057e446b4d5fe6fd0b1a193abfa114163f72f`](https://github.com/Arcanada-one/knowledge-contract/commit/552057e446b4d5fe6fd0b1a193abfa114163f72f):
  publishes the Custodium/Code A programme and preserves Coordinated Work
  planning material; 15 changed paths.
- [`3ffa7991b9f8c58ff5f6794e92b3ea69132b8c0d`](https://github.com/Arcanada-one/knowledge-contract/commit/3ffa7991b9f8c58ff5f6794e92b3ea69132b8c0d):
  binds roadmap translations and provenance to the preceding source; three
  changed paths, of which two overlap the first commit.

The complete changed-file lists contain **16 unique paths**:

| Group | Paths | Content |
| --- | ---: | --- |
| Root documents | 2 | `ROADMAP.md`, `SOURCES.md` |
| Full roadmap translations | 2 | Russian and Simplified Chinese renditions |
| Task-reader documents/data | 3 | `roadmap/TASKS.md` and its Russian/Chinese JSON readers |
| Coordinated Work plan | 5 | Three programme renditions, task contracts and execution graph |
| Custodium/Code A programme | 3 | English, Russian and Simplified Chinese programme files |
| Localization binding | 1 | `roadmap/localizations.json` |

These changes do not modify engineering specifications, runtime implementation,
tooling or CI. The
[Coordinated Work programme](https://github.com/Arcanada-one/knowledge-contract/blob/3ffa7991b9f8c58ff5f6794e92b3ea69132b8c0d/roadmap/coordinated-work/plan/PROGRAMME.md)
labels its packages, owners and graph as a proposal for reconciliation. The
newly present task-contract and graph files do not prove native registration,
assignment or execution. Earlier scientific and native records keep their
original scope.

### Relevant Custodium research boundary

The source-pinned
[Custodium/Code A programme](https://github.com/Arcanada-one/knowledge-contract/blob/3ffa7991b9f8c58ff5f6794e92b3ea69132b8c0d/roadmap/custodium-code-a/PROGRAMME.md)
defines five hypotheses and six proposed engineering outputs. Its approximate
5% LLM-participation figure is a target. Independent validation, target
achievement, production benefit and complete integration remain
`NOT_MEASURED`.

For this continuation, its useful constraints are current identity and
permissions, explicit invalidation, separate candidate retrieval and admission,
and independent expected-result checks. Its evaluation accounts for the whole
call chain, retains failed runs and treats incomplete telemetry as unknown.
Reusing a method does not inherit permissions or establish that a stored result
can currently be released.

Those principles inform the existing R4 reuse/evaluation work and the bounded
capture assessor. Publishing the programme does not demonstrate the planned
experiments, validate a reusable method or complete an R4 runtime gate.

## 4. Authority and compatibility for the capture bridge

The inspected shipped
[work-item authority boundary](https://github.com/Arcanada-one/arcana-agent-system/blob/6df7a605e608c68e031e5d11323b29e70058c4bf/crates/cli/src/work_item.rs)
still constructs scope with `subject_id: None` and calls `admit_then` with
`UnavailableContractAuthority`. That default source path refuses before model
construction. The reviewed source, programme changes and PR discussion streams
supply no new accepted producer/profile pair, task-run provider or owner
adoption decision. That conclusion is limited to this review's named public
sources; other branches, private work and deployed services were not examined.

The next local bridge is scoped to the
[existing exact native corpus](../../conformance/read_only_output/results-2026-12-04-ci-fix.json)
and the
[unchanged PR299 capture implementation](https://github.com/Arcanada-one/arcana-agent-system/blob/ed52ef7b12c610007b3e7d55d4dabce15ebc154b/crates/cli/src/work_item/capture.rs).
It connects the actual fixed capture files—index, receipt, trace and the answer
when present—with explicitly supplied retained audit bytes and post-retention
protected-input observations. A trace's historical audit pathname alone cannot
supply a missing audit file. The local capture ID and legacy trace ID remain
correlation data, not authenticated attempt identity.

The existing [finite assessor](../../examples/read-only-acceptance/README.md)
provides the criterion semantics. Byte consistency, native completion,
capture completion and criterion satisfaction retain separate meanings.
Unmeasured evidence stays unmeasured; the bridge cannot authenticate a caller
or approve arbitrary model prose. This is a bounded corpus integration, not an
arbitrary production capture-intake contract or an accepted Arcanada task.

The [roadmap](../../ROADMAP.md) retains the independent producer/profile,
authority, effective-policy, adoption and actual-task obligations. This source
refresh supplies no additional completed roadmap item.
