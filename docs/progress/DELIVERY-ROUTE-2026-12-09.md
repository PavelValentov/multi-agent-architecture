# Direct-main delivery and R2 execution follow-up — 9 December 2026

## Result and scope

This follow-up corrects the live integration instructions and distinguishes
source publication, automatic CI, a package rehearsal and an actual release.
It preserves the [reconciled candidate](R1-RECONCILED-CANDIDATE-2026-12-09.md),
all historical adverse evidence and the existing acceptance criteria.
No runtime roadmap item is promoted by this review.

The two R1 fixes remain a source-reviewed candidate. The owner previously
reported 18 focused native tests passing, one existing ignored test, successful
formatting, ShellCheck and four Bash controls. Those are retained owner-reported
results; this follow-up did not rerun them. Remote Agent System main remains
`0f4efbff2ad6829fb81e482dc055a6602226060e` at the bounded 17:04 UTC metadata read.
Candidate `790895304288a1d3341592ef0b9b73886a860556` has no associated check runs
or Actions runs in that snapshot. Six pre-push check requirements still prevent
the owner's normal publication. Configuration inspection is not an applied
setting, an accepted push or completed delivery migration.

## Correct the current integration route

The tracker previously instructed current work to continue PR273/PR298/PR299
through the former review/CI route. It now tells the owning component to
reconcile selected changes into its canonical main batch, run focused checks
for changed behavior, and record the actual source/package outcome. Existing
proposals, review findings, failed checks and source disposition remain evidence.
Closing a superseded proposal requires its source disposition first.

This correction does not change producer/reader acceptance, authority,
provenance, effective policy or result-admission requirements. Historical
hash-pinned profiles and receipts remain unchanged. No new implementation
workspace, branch, PR, status result, tag or release was created by this review.

## Main-push evidence is narrower than release evidence

The source was inspected at exact revisions:

| Source | Revision / blob | Observed behavior |
| --- | --- | --- |
| [Current CI workflow](https://github.com/Arcanada-one/arcana-agent-system/blob/0f4efbff2ad6829fb81e482dc055a6602226060e/.github/workflows/ci.yml) | `0f4efbff`; blob `cd175a0a6d993e7079fe5998cc7c13d91fcbec0f` | Push to main is a trigger. The workflow also declares PR, schedule and manual dispatch events. |
| Same CI workflow | Same exact blob | The hosted lint/test job runs `cargo publish --workspace --dry-run`. No artifact-upload step retains an installable package. |
| Same CI workflow | Same exact blob | Changelog checks run for PR/manual-dispatch events and skip a push; release-pending runs for non-PR events with the existing deferral grace. |
| [Candidate release workflow](https://github.com/Arcanada-one/arcana-agent-system/blob/790895304288a1d3341592ef0b9b73886a860556/.github/workflows/release.yml) | `79089530`; blob `afdceb2b11863328ec1dda823b3a8ace3e3c554c` | Only a `v*` tag triggers the package build/sign/attestation/publication path. |
| [Deployment documentation](https://github.com/Arcanada-one/arcana-agent-system/blob/0f4efbff2ad6829fb81e482dc055a6602226060e/docs/how-to/deployment.md) | `0f4efbff`; blob `b73b8d4d6daa7c92111d51552fd8504a2b77419c` | The repository also packages a credential broker with a real service activation and rollback path. |

After an accepted main update, the owner should retain its actual push
acknowledgement/event, exact accepted commit/tree, automatic push-run URL and
applicable step results in the existing record. A successful dry run is a
package rehearsal. A green aggregate workflow does not mean every job executed.
No retained binary or published package is inferred when none was observed.
A source-only CLI change does not establish a broker deployment, and the whole
repository should not be classified as nondeployable merely because it has a CLI.
The observed hosted workflow does not prove complete self-hosted delivery
migration.

## Separate future-release incompatibility

The candidate release preflight still selects exactly one closed, merged PR
whose base is main and whose merge commit equals the tagged SHA. This is a
source-derived incompatibility for a future tag on a direct-main commit that
has no such merged PR. It was not demonstrated by publishing a tag.

The owning engineer received the exact source finding for a separate, bounded
migration before an authorized future release. The appropriate source/check
identity must follow the actual delivery route; inventing a PR mapping is not
acceptable. This is not an added gate for the current two-fix main publication:
the release workflow is tag-only, and release deferral remains intentional.
Tag protections and the deferred release are preserved.

## R2: restored general pipeline, repair still pending

Observed Muneral main is `48b5be6a7f51d5503147d835a59eb19e0a8490c6`
(commit timestamp 16:44:19 UTC), compared with previous main
`d9f11db5a9b47d47ef503a89471f107c91cd6aa9`. That timestamp does not establish
when the remote push was accepted. The
[complete source comparison](https://github.com/Arcanada-one/muneral/compare/d9f11db5a9b47d47ef503a89471f107c91cd6aa9...48b5be6a7f51d5503147d835a59eb19e0a8490c6)
contains only `.github/workflows/ci.yml` and `scripts/ci/tested_tree.py`.
No authority service, task writer, schema or R2 repair is changed in this delta.

[CI & Deploy run 48352842334](https://github.com/Arcanada-one/muneral/actions/runs/48352842334)
is a successful push run associated with that head, created at 16:44:25 UTC and
completed at 16:49:27 UTC. Job metadata reports successful static/web checks,
lint/test, deploy readiness and deploy. Health/canary/readback step metadata
is successful. Raw logs, the actual checkout tree and served SHA were not
independently audited in this follow-up. This general pipeline result cannot
establish repaired R2 behavior.

The active owner received a continuation of its existing accepted repair intake:
execute one canonical batch, reconcile the native task assignment and return
the repair SHA/tree with focused PostgreSQL inverse evidence. This does not
create a duplicate task or transfer task authority to this repository.
The [existing repair matrix](R2-REPAIR-READINESS-2026-12-09.md#repair-acceptance-matrix)
continues to require durable non-reused execution epoch, transactional
invalidation/result acceptance, A → B → A refusal, exact committed-receipt
replay, positive controls and invalidation through reconstruction/repeated
recovery. The seven retained passing adverse cases still describe unsafe
acceptance, not a repair. Native assignment readback, repair publication and
inverse acceptance remain unmeasured here.

## Remaining action and verification limits

1. Resolve the specific pre-push configuration step through the existing
   authorized route; retain access boundaries and independent no-force/no-delete.
2. The R1 integrator publishes the existing reconciled batch and records the
   actual main/push-run outcome. This alone does not close producer/reader or
   authenticated task-run acceptance.
3. The R2 integrator executes the already accepted repair on the recovered CI
   baseline and returns the focused inverse evidence. The R1 GitHub setting is
   not a dependency of that independent Muneral repair.
4. Reconcile the merged-PR release predicate before a future authorized release,
   within its own scope. Do not cut a tag to make this progress report look complete.

The accompanying [source/CI snapshot](delivery-route-source-state-2026-12-09.json)
records the exact public evidence; [validation](delivery-route-validation-2026-12-09.json)
describes the checks actually performed. Product code, native suites, production
behavior and complete delivery migration were not executed by this reviewer.
Documentation syntax/link checks do not substitute for those observations.

**Work items: 14 done, 21 remaining, 35 total.**
**Stages: 1 done, 4 remaining, 5 total.**
No status or acceptance criterion changed. See the [derived counter](roadmap-count-delivery-route-2026-12-09.json).
