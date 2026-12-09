# R1 small-fix integration readiness

**9 December 2026 — source inspection and owner handoff.** Two existing, bounded
repairs remain applicable to the inspected Agent System main. All four selected
old-context hunks occur exactly once in the current files. No product patch was
applied and no native product test was executed in this cycle. Integration,
current-dependency verification and owner acceptance remain pending.

The [source-context record](r1-small-fixes-source-context-2026-12-09.json)
records file blobs, context hashes and current line locations. It checks textual
compatibility, not compilation, runtime behavior or release readiness.

## Source revisions and scope

| Source | Inspected revision | What changed since the previous baseline |
| --- | --- | --- |
| Agent System main | [`0f4efbff2ad6829fb81e482dc055a6602226060e`](https://github.com/Arcanada-one/arcana-agent-system/tree/0f4efbff2ad6829fb81e482dc055a6602226060e) | Two commits after `6df7a605`: only `Cargo.lock`, `.github/workflows/ci.yml` and `CHANGELOG.md` |
| Task-identity proposal, PR298 | [`e1240027560ec028439fb974cd7fed5a6ddf7f43`](https://github.com/Arcanada-one/arcana-agent-system/commit/e1240027560ec028439fb974cd7fed5a6ddf7f43) | Existing three-file proposal; still open, draft and unmerged at inspection |
| Muneral main | [`f4c56a15a052ca2a66437da969b3080a4bbd008c`](https://github.com/Arcanada-one/muneral/tree/f4c56a15a052ca2a66437da969b3080a4bbd008c) | One commit after `3496e4a4`: only `.github/workflows/ci.yml` and `scripts/ci/tested_tree.py` |
| Retained repair proposals | [`21868a46132c9012e798865fe5546fdb0bae1123`](https://github.com/PavelValentov/multi-agent-architecture/tree/21868a46132c9012e798865fe5546fdb0bae1123) | Existing identity-adoption and non-Rust repair packages are preserved |

The exact [Agent System comparison](https://github.com/Arcanada-one/arcana-agent-system/compare/6df7a605e608c68e031e5d11323b29e70058c4bf...0f4efbff2ad6829fb81e482dc055a6602226060e)
and [Muneral comparison](https://github.com/Arcanada-one/muneral/compare/3496e4a464844ae2915716c975336beeeaa4ba8f...f4c56a15a052ca2a66437da969b3080a4bbd008c)
bound these observations. They establish published source differences, not the
absence of unpublished owner work or a deployed-state measurement.

## First change: bind the returned task to the requested identity

Reuse [PR298](https://github.com/Arcanada-one/arcana-agent-system/pull/298) and
the [retained adoption package](../../conformance/task_identity/adoption/README.md).
The guard compares `item.id` with `request.id` immediately after fetching the
task. A mismatch produces `WORK_ITEM_IDENTITY_MISMATCH` before printing the
returned task, binding a contract or requesting readiness.

| Path | Current-main blob | Integration consequence |
| --- | --- | --- |
| `crates/cli/src/work_item.rs` | `a18a651645cdab13d42bd2bcea31f5e65aa6ddc0` | Byte-identical to the proposal baseline; the six-line guard remains absent |
| `crates/cli/tests/run_work_item.rs` | `0e51c6d9da45be0c66b54950f36e9968448ffcc8` | Byte-identical to the proposal baseline; retain its existing controls and add the proposed regression |
| `CHANGELOG.md` | `d0dfaac158164fa708717ace6a059ae6d4ecc515` | Add only the four-line Unreleased/Fixed entry; preserve the current release-deferral note |

Do not replace the complete changelog with its old proposal blob. Preserve:

```text
Publication deferred on 2026-09-03 (reconfirmed 2026-12-08): the agent is being substantially reworked
```

Preserve current `Cargo.lock` and CI. The intervening lock update changes
`pin-project-lite` from 0.2.17 to 0.2.19 and `serde_json` from 1.0.151 to 1.0.157.
The previous native result does not certify that updated dependency graph.

The proposed regression
`a_successful_response_for_another_task_is_refused_before_readiness_or_logging`
checks the typed refusal, no foreign task ID/title in either output stream,
exactly one GET for the requested task, no readiness request, and no receipt or
work-directory mutation. Matching-task and access-refusal controls remain.

The historical 3 December package records 18 passing native tests, one existing
ignored test and successful formatting. It also retains a **failed targeted
Clippy run** with two diagnostics in unchanged execution-boundary modules. Its
overall failed status is preserved; no lint waiver or full-suite pass is inferred.

The owning engineer should integrate in the existing canonical checkout, record
the actual branch/HEAD and exclusive writer, then perform at least:

```bash
cargo test --locked -p arcana-agent --test run_work_item --test run_work_item_readiness
cargo fmt --all -- --check
```

Record toolchain, dependency lock, exact resulting tree, commands and full exit
statuses. Use offline mode only if the required dependencies are actually cached.
Current owning-component lint, CI and acceptance gates still apply. The selected
native checks neither waive the retained Clippy failure nor certify release.

## Second change: make the release-note guard reject

The current release workflow blob
`802bc3b7baddfe69074798ae9469327012b0613e` still contains the standalone negated
`grep` pipeline followed by `cat`. The historical
[failure analysis](../../conformance/capture_profile/nonrust/failure-analysis.md)
and [repair probes](../../conformance/capture_profile/nonrust/repair-probes.json)
show forbidden notes being printed with exit 0. This is a retained execution
finding, not a new native run in this cycle.

Use only the `.github/workflows/release.yml` hunk from the existing
[four-file repair proposal](../../conformance/capture_profile/nonrust/proposed-repairs.patch).
Its complete SHA-256 is
`63d8de5de8072885e3fac0d54277038b57763218e7a681f9313d460750db6b40`.
The selected hunk uses an explicit per-line conditional and `exit 1`, avoiding
the old control-flow bypass and the short-circuit pipeline ambiguity. Its old
context has exactly one match in current main. The three unrelated shell/Bats
cleanup hunks are outside this bounded integration request.

Repeat the retained ordinary, forbidden, public-advisory, mixed-line and
5,000-forbidden-line controls in the canonical environment, followed by the
owning workflow checks. Preserve the existing whole-line advisory exception:
a line containing both a recognized advisory and another matching identifier
still passes under the current policy. This is an explicit limitation, not a
claim that the stricter policy has been implemented. No release tag is needed
for this source repair.

This correction does not close PR299's whole-change admission, its separate
checker qualification issue or the selected task's producer/policy requirements.

## R2 remains blocked on a product repair

The inspected Muneral update changes CI orchestration and tested-tree
qualification, including parallel contract checks and the Jest concurrency
setting. It does not modify the task, contract-binding, execution-authority,
result-authority services or schema. The earlier
[repair acceptance matrix](R2-REPAIR-READINESS-2026-12-09.md#repair-acceptance-matrix)
therefore remains open. Its seven historical passing adverse cases describe
unsafe acceptance; inverse repair acceptance, A → B → A invalidation and repeated
recovery are still unmeasured.

Concrete integration requests were delivered to the active owning engineering
roles through the team's canonical mailbox. Delivery is established; a new
R2 repair SHA, accepted integration time and native ownership readback were
not supplied by the end-of-check observation. Private coordination details
remain in the project delivery packet, outside this public source report.

## Verification and roadmap effect

Completed here: pinned-source comparison, four unique context matches, retained
patch hash verification and a concrete owner integration brief. No product
checkout was created, modified or used for execution. The source-context JSON
marks native tests, integration and whole-change admission `NOT_MEASURED`.

PR298 strengthens the identity boundary of R1.3a if accepted. It does not provide
the missing R1.3b authority provider or complete R1.4. The small workflow change
does not grant capture admission. No roadmap status is promoted by this report.

**Work items: 14 done, 21 remaining, 35 total.**
**Stages: 1 done, 4 remaining, 5 total.**
