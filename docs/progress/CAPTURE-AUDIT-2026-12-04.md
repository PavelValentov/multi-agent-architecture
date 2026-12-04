# R1.4c: isolated audit and exact trace input

**Date:** 4 December 2026, Europe/Istanbul. Machine observations preserve UTC.
**Status:** measured and published component extension; R1.4c remains ACTIVE.

## Outcome

The next producer boundary is implemented in the existing
[draft PR299](https://github.com/Arcanada-one/arcana-agent-system/pull/299), commit
[`ecd871a3ded3af3d77960680a71aaf4a5fe76106`](https://github.com/Arcanada-one/arcana-agent-system/commit/ecd871a3ded3af3d77960680a71aaf4a5fe76106).
Each selected capture now receives an initialized private audit before execution,
retains its exact bytes as `audit.jsonl`, and builds its trace from that same
snapshot. The complete remote tree equals the exact native-tested tree
`c517534d8fa355474917ec01e5b98e7afc2ec770`.

The [native package](../../conformance/capture_audit/README.md) retains commands,
source/executable identities, actual capture bytes and failure history. Its final
95 native tests pass, one existing test remains ignored, and formatting passes.
The unchanged primary Python suite also passes all 112 tests. These are component
and local diagnostic observations; no integrated task is accepted here.

## Why this change was needed

The [fresh source/policy review](../integration/capture-audit-plan.md) found a
difference between the old production continuation and its test fixture. The
production path measured a shared log offset before the runtime initialized it.
A missing log supplied no measured origin. A present offset did not isolate
concurrent writers whose executor invocation IDs each begin at one.

The old fixture instead initialized a private log and separately retained its
bytes. Its passing result could not establish production shared-log isolation
or durable delivery of the external audit pathname. This is a source-backed
risk; no claim is made that a particular historical capture was contaminated.

The new red control invokes the previous `Capture::prepare` with only the new
regression module added. It fails specifically for missing pre-execution private
audit, then passes on the candidate. It does not execute an old admitted task.

## Implemented behavior

- Capture preparation initializes and measures the private empty audit before
  model construction, after the existing admission boundary.
- Actual execution uses that selected directory. Ordinary unselected runs keep
  their existing shared-log behavior. The scripted connector seam is test-only.
- After the executor and writer close, capture preserves exact complete audit
  bytes with a 16 MiB bound. It refuses malformed, missing, changed, nonregular
  or symlink evidence and does not truncate it into apparent validity.
- Trace construction and final retention use the same snapshot. The producer
  checks its path, measured origin, exact bytes, record count, derived steps,
  capabilities, witness and native outcome, together with receipt joins.
- Invocation IDs are positive and unique for decisions. Results require a prior
  decision, matching tool and no previous result. Unmatched decisions remain
  incomplete observations; the trace must not invent their outcome.
- The local index explicitly becomes version 2 and includes audit path, size,
  SHA-256, zero offset and `capture_owned_directory` origin. Receipt and trace
  v1 representations are unchanged.

Two overlapping runtime compositions use the same tool and invocation ID but
different inputs/results; each retains only its own audit. Negative cases retain
native denial and `NoEffect`. An unmatched-decision control retains native
Completed together with a negative trace, demonstrating why completion and
acceptance remain separate. Protected fixture inputs are checked after complete
retention, beyond the earlier effect snapshot.

## Verification and adverse evidence

The [final native report](../../conformance/capture_audit/results-2026-12-04-lint-fix.json)
has SHA-256 `616427dcf24ff7eab9bef30691e1c0ef6d7942729aebc597def3a7b4171f262c`.
The [manifest](../../conformance/capture_audit/manifest.json) has SHA-256
`f2e7cc22e7b22d8b4fcf99f177ae8e7596072dbe60206f6d4fa03ee8fcb05b17`.

The 95 passing native tests include 19 work-item library controls and 14 original
learning-trace tests. The previous capture's exact new regression fails for its
intended assertion, not a compilation error. Separate shared-session review
recomputed 204 raw stream hashes and 15 retained artifact byte/hash/length joins,
matched raw and structured observations, checked independent expected fixture
literals and verified complete source restoration. It is not owner acceptance.

The first candidate attempt failed to compile due to a private test import. The
second recorded 93 passes, one prose-claim failure and one ignored test. A third
passed 95 tests before scoped lint found three changed-code/test diagnostics.
Those three were fixed and the complete native corpus rerun on the published
tree. Both scoped Clippy reports remain retained; the
[final one](../../conformance/capture_audit/results-2026-12-04-clippy-final.json)
still fails on two naming diagnostics in unchanged `usage.rs`. It does not prove
that full workspace CI passes.

Three preparation/export attempts recorded index-byte guard refusals while all
tracked source bytes/modes and staged blobs still matched original main. The
latter parsed deltas concerned only stat metadata and the checksum. The final
in-memory export and every native phase preserve their own exact index baseline.
No broad reset or index rewrite was used. The package preserves these distinct
observations and does not relabel preparation failures as successful native runs.

The [local validation record](capture-audit-validation-2026-12-04.json) retains
112 Python tests, document checks, count generation and historical-file
preservation. The old native corpora, v1 reader, old count snapshots and all
`CLAUDE.md` bytes remain unchanged.

## Publication and upstream gates

The [publication record](../../conformance/capture_audit/publication-2026-12-04.json)
verifies the exact remote commit/tree and its parent `ed52ef7b…`; publication used
a non-forced branch update with the expected previous head. PR299 remains open,
draft and unmerged. Shipped main remains `6df7a605…`.

The [exact-head CI snapshot](../../conformance/capture_audit/ci-2026-12-04.json)
returns zero check runs, zero workflow runs and combined status `pending` with
zero contexts. PR299 reports `blocked`. This establishes no CI pass and does not
identify why no run is visible. Earlier dependency/admission failures retain
their original heads and cannot stand in for a new-head result. The draft still
requires owning-component CI, change admission and owner review before adoption.

## Effective policy and next step

The existing contract allowlist already enforces tool-name restrictions. A new
policy engine is unnecessary for the selected read/grep mechanism. The missing
parts are the accepted provenance of those permissions and the readable data
scope: recursive grep over a workspace is not an exact-file grant. The proposed
public-source task should use an admitted, separately identified public snapshot
as its complete readable root, with evidence storage outside it. That admission
has not been established by this change.

The old [finite capture reader](../../examples/read-only-capture/README.md) remains
pinned to the published index-v1 experiment. **Next implement and verify an
explicit finite reader profile for the retained v2 producer evidence**, preserving
independent output criteria, individual invocation joins and post-retention
protected-source checks. Do not remove the old source-profile restrictions merely
to accept a new index.

Production intake further needs authenticated provenance and trustworthy attempt
association, declared parser/resource limits, actual delivery/recovery evidence
and accepted effective policy. R1.2 producer/profile agreement, R1.3 authenticated
task-run authority and upstream adoption remain open. A private audit, matching
hashes or a retained local index supplies none of those grants. Hostile ancestor
replacement, multi-file crash transactions and whole-filesystem no-write behavior
remain outside this producer's measured scope.

## Roadmap accounting

No new preparation item is added and R1.4c is not marked accepted. The
[roadmap](../../ROADMAP.md) remains the status source; its
[dated count](roadmap-count-audit-2026-12-04.json) is derived from that exact file.

**Work items: 14 completed, 21 remaining, 35 total.**
**Stages: 1 completed, 4 remaining, 5 total.**
