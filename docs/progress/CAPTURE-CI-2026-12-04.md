# R1.4c: capture test integration and exact-tree CI repair

**Date:** 4 December 2026, Europe/Istanbul. Machine timestamps remain UTC.
**Architecture baseline:** `78628b068d8bb00c06afc0d42b0bf9441dfcbff4`.
**Status:** corrective producer proposal published and newly measured; R1.4c
remains ACTIVE. R1.2/R1.3 and owning-component adoption remain open.

## Outcome

The next concrete step from the [v2 reader cycle](CAPTURE-V2-2026-12-04.md) is
implemented in [PR299](https://github.com/Arcanada-one/arcana-agent-system/pull/299),
commit
[`a884e3184173f9a516f37d5fcdf98ad83ef195f6`](https://github.com/Arcanada-one/arcana-agent-system/commit/a884e3184173f9a516f37d5fcdf98ad83ef195f6),
complete tree `cff79dfd274df8247d07e7fab95c3aa7f3ada0ab`.
The correction addresses actual test lint, spawn-inventory and environment
declaration failures without changing production behavior or weakening checks.

The [new native package](../../conformance/capture_ci/README.md) records **99
passing native tests**, one existing ignored test, formatting, workspace
all-target Clippy and environment declarations passing on official Rust 1.100.1.
The [publication record](../../conformance/capture_ci/publication-2026-12-04.json)
verifies the measured tree, parent and non-forced branch update with an
expected-head lease. The proposal remains an open, unmerged draft.

All **137 Python tests pass**, and all six historical v1/v2 CLI replays retain
their expected outcomes. The reader implementations and their immutable source
profiles remain unchanged. These compatibility checks do not admit the newly
measured captures through an older profile.

## Why these changes were needed

The [initial exact-head review](../../conformance/capture_ci/upstream-before-2026-12-04.json)
confirmed the previous head's three successful, five failed and one skipped
check. The actual remote compiler was Rust 1.100.1. Three errors concerned new
empty-value assertions; two platform jobs rejected the new raw child-process
site in the audit test source. Dependency and admission failures were separate.

The corrective diff changes five paths:

1. Two capability-set assertions and one empty-audit assertion now compare with
   explicitly typed empty values. Their expectations remain the same, with no
   lint suppression.
2. The already `cfg(test)` audit module moves beneath a real `tests` directory,
   and its path attribute is updated. The semantic module name and exact
   child-routing test identity remain unchanged. The existing inventory scanner
   already excludes that path component; its logic and runtime allowlists are
   unchanged.
3. `.env.example` now declares the existing isolated-child marker without a
   value. The repository explicitly includes test reads in its declaration
   contract. The earlier CI stopped before this later check.

The [first environment-check attempt](../../conformance/capture_ci/environment-first-attempt-2026-12-04.json)
reproduced one undeclared-key failure on the initial repair tree. The initial
manifest and patches remain retained. The final corrected checker result has
zero failures. This was a real source check, not an inferred test pass.

The source correction preserves the production capture implementation,
receipt/trace representations, original lockfile, spawn and environment
scanners, runtime allowlists and governance files. The only `capture.rs` edit
is its test-only path attribute.

## Native verification

The [retained report](../../conformance/capture_ci/results-2026-12-04.json),
SHA-256 `2269ef3e7d2b1cc7fb46c70e5c0cd71995a0a55a66734a29fda3d4febc390671`,
records the run from **09:42:13 to 09:44:48 UTC**. It uses the original locked
dependency set and an explicit offline cache, two build jobs, isolated XDG
directories and an allowlisted environment. Model credentials, network proxies
and compiler wrappers are not inherited by the measurement.

| Native check | Result |
| --- | --- |
| Existing prompt, output, effect, readiness, prose, capture and trace selections | 95 passed; one existing readiness test ignored |
| Existing spawn-inventory controls | All four named tests passed |
| Formatting | Passed |
| Workspace Clippy, all targets, denied warnings | Exit 0; local command additionally uses `--locked --offline` |
| Environment declarations | Exit 0; 31 keys read, 29 declared, zero failures |
| Complete candidate source | Tree `cff79dfd274df8247d07e7fab95c3aa7f3ada0ab` before and after checks |
| Restoration | Exact original main bytes, modes and index restored after both phases |

The new [runner](../../conformance/capture_ci/run.py) verifies both frozen
support implementations before importing them. It retains raw output and
executable identities, checks complete source-tree hashes, reverses only its
owned patch and preserves failures. It does not rerun or relabel the original
red baseline from the [audit cycle](CAPTURE-AUDIT-2026-12-04.md).

Three new complete capture observations retain fifteen artifact files: two
read-only completions and the expected native `NoEffect` control. A
[shared-session peer review](../../conformance/capture_ci/peer-review-2026-12-04.json)
checked raw marker correspondence, artifact hashes, source restoration,
executable identities and the separate expected fixture literals. This is
component evidence and shared-session review, not independent owner acceptance.

The report retains nonfatal diagnostics. Cargo emits existing manifest
unused-dependency warnings and the expected warning for a deliberately applied
dirty candidate. The environment checker retains an unresolved dynamic-read
note in an existing connector test. Successful command exits do not imply
warning-free output or complete resolution of arbitrary environment-key names.

The [toolchain and cache records](../../conformance/capture_ci/README.md#native-measurement-and-reproduction)
also preserve an interrupted DNS-failure preparation attempt, the subsequent
successful locked fetch and offline verification. No lockfile update was used
to make the component pass.

## Remote CI and remaining component gates

All nine checks on the repaired head are terminal: **six successful, two
failed and one skipped**, observed at 09:57:35 UTC. The
[CI run](https://github.com/Arcanada-one/arcana-agent-system/actions/runs/47309593756)
remains failed overall because of security audit; the
[admission run](https://github.com/Arcanada-one/arcana-agent-system/actions/runs/47309592679)
also remains failed. The three previously failing lint/platform checks now pass.

| Remote check | Final result |
| --- | --- |
| Lint/test | Passed, including formatting, Clippy, full workspace tests, publish dry-run, internal versions, workflow trigger, environment and governance/platform checks |
| Platform contract, Linux | Passed, including full workspace tests, broker build and lifecycle/rollback rehearsal |
| Platform contract, macOS | Passed with the same declared job stages |
| Changelog, network-exposure lint, macOS native negative control | All three passed |
| Security audit | Failed on the unchanged denied yanked warning for `pin-project-lite 0.2.17` |
| Graph admission | Failed: `RECEIPT_MISSING` for the new base/head range |
| Release-pending | Skipped; no release occurred |

The actual checkout in the lint and both platform jobs is GitHub's synthetic
merge commit `48626f02cf4d5b8bec4c37537c8bc2f7fdf227ff`, not the bare PR head.
Its parents are original main and the repaired head, and its tree is exactly
`cff79dfd274df8247d07e7fab95c3aa7f3ada0ab`, matching the local measurement.
The admission job separately checks out the exact repaired head. The
[terminal snapshot](../../conformance/capture_ci/ci-after-2026-12-04.json)
retains the job identities, checkout evidence, log hashes and failure excerpts.

The [current source and CI review](../integration/capture-ci-source-review.md)
records check identities, diagnostics, actual checkout source and the remaining
gate qualifications. A GitHub check associated with a PR head does not by
itself prove that the job checked out that exact commit or tree.

The dependency warning concerns an unchanged yanked package, not a reported
vulnerability in this measurement. Change admission requires a legitimate
receipt for the new exact base/head range. The pinned caller describes a
non-required dark launch; its verdict is distinct from verified GitHub
branch-protection enforcement. No receipt, owner decision or release is
manufactured by this correction.

## Reader compatibility and repository validation

The [compatibility record](capture-ci-compatibility-2026-12-04.json) contains
the complete 137-test output and six CLI commands with unchanged input hashes.

| Retained profile | First capture | Second capture | Artifact-expectation control |
| --- | --- | --- | --- |
| V1 | `satisfied`, exit 0 | `satisfied`, exit 0 | `refused`, exit 2 |
| V2 | `satisfied`, exit 0 | `satisfied`, exit 0 | `refused`, exit 2 |

The finite v2 reader still names producer `ecd871a3` and its original tree,
manifest and native runner. New producer evidence needs explicit qualification;
the current repair does not alter old pins or transplant historical artifacts.
V1 is preserved as well. The fresh native report remains separately usable
component evidence without a new production-intake claim.

The [repository validation](capture-ci-validation-2026-12-04.json) records
documentation, roadmap and whitespace checks and preservation of historical
tracked bytes and modes. Prior reports, failed results, corpora, reader code,
tests and `CLAUDE.md` remain unchanged. No diagram was changed or newly rendered.

## Next step and roadmap accounting

Continue the remaining owning-component dependency/admission work and reconcile
the existing reader, task-identity and capture proposals with their owners.
The selected task still needs accepted policy derivation and readable roots,
authenticated current authority, trusted evidence provenance and attempt
association, successful result delivery and recovery. A finite local capture
index supplies none of those permissions or acceptance decisions.

This cycle completes a bounded part of the existing R1.4c item. It does not add
artificial preparation IDs or close its integrated-runtime prerequisites.

**Work items: 14 completed, 21 remaining, 35 total.**

**Stages: 1 completed, 4 remaining, 5 total.**

The [roadmap](../../ROADMAP.md) is the status source; the
[dated count](roadmap-count-capture-ci-2026-12-04.json) records its exact source
hash and status qualifications.
