# R1.4c: finite assessment of retained native captures

**Date:** 4 December 2026, Europe/Istanbul. Machine reports preserve UTC
timestamps. **Status:** bounded capture/criteria integration; the complete
selected-task integration remains active and its producer/authority gates stay
open.

## Outcome

The [capture assessor](../../scripts/assess_read_only_capture.py) connects the
existing PR299 output, receipt, trace and index files to independently selected
finite criteria. It also reads the separately retained audit log and the
protected-source observations recorded after native capture completed. The
[reproducible example](../../examples/read-only-capture/README.md) contains all
three native bundles as exact retained bytes and explains the supported profile.

This is a local assessment of the existing recorded experiment, not a new Rust
execution, a new upstream capture schema or an arbitrary production intake.
The earlier 73 passing native tests and their source remain unchanged. The
current reader measures what the retained evidence supports without creating
a task-run grant, successful CLI delivery or owner acceptance.

## What changed

1. **A concrete capture is selected.** Two observations share the same case,
   task, timestamp and legacy trace identifiers. The reader uses a unique local
   capture ID and exact index bytes, then joins the structured observation to
   its retained raw `CAPTURE_OBSERVATION` output. It does not choose the first
   matching task or assume that an identical receipt identifies an answer.
2. **Actual bytes are checked.** Output, receipt and trace hashes and sizes are
   recomputed from the selected files. Their metadata, native outcome and
   trace-to-receipt links must agree. Original paths in the records remain data;
   the reader opens only explicitly selected inputs and fixed capture filenames.
3. **Tool observations are reconciled.** Audit decisions and results are joined
   by invocation ID and checked against trace steps, hashes, receipt counts and
   effect summaries. Missing evidence and unsupported audit shapes remain
   unmeasured. A familiar tool name or a matching aggregate is insufficient.
4. **Measurement scopes remain separate.** Reported native snapshot completeness
   is derived only under the pinned `Effect` implementation's null/digest
   semantics. Protected source observations must explicitly cover the period
   after `capture.finish`; the earlier native snapshot cannot substitute for
   them.
5. **The result oracle is independent.** The expected 76-byte and 60-byte answers
   and 27-byte protected source come from the pinned native test's pre-execution
   constants. They are not populated from an observed answer merely to obtain
   equality.

Known violations dominate uncertainty. In particular, an independently wrong
answer or observed protected-source mutation must remain a refusal even when
the audit or another report field is incomplete. Checks that were not executed
cannot be reported as satisfied after an input failure.

## Evidence identity and reproduction

| Object | Identity |
| --- | --- |
| Architecture starting point | `ed8820d9f9b05e5e86d1f86fa0cb14faabe0a6e4` |
| Native source baseline | `6df7a605e608c68e031e5d11323b29e70058c4bf` |
| Complete measured proposal tree | `8531535495dcda0cd430c118ee318395d2fe5445` |
| Published PR299 head | `ed52ef7b12c610007b3e7d55d4dabce15ebc154b` |
| Existing native manifest SHA-256 | `545a20a31749556d07117ff41191636f0fc4e7388e144dc62aa8e4e821cb9e11` |
| Existing native report SHA-256 | `81791427c6823094bf98482f7322baa5ee8b8fcd1a44fc8da5dcd35401601c4b` |

The [case manifest](../../examples/read-only-capture/cases.json) lists each
capture, original index identity, artifact hashes, independently supplied
criteria and expected diagnostic outcome. The example provides direct CLI
commands. Hash comparisons use original bytes, including Unicode and trailing
whitespace; the two answer files with intentional trailing spaces have exact
path-specific Git whitespace attributes.

The reader's exit meanings are `0` for satisfied scoped criteria, `2` for an
observed refusal and `3` for incomplete or unsupported evidence without an
observed violation. A negative native control producing exit `2` is a successful
diagnostic observation, not a failed build.

## Measured local result

The [retained CLI report](../../examples/read-only-capture/results-2026-12-04.json)
records the exact commands, stdout/stderr, reader/support hashes and all input
identities before and after assessment. Two read-only captures satisfy their
finite criteria with exit `0`; the artifact-expectation control refuses with
exit `2`, preserving native `NoEffect`. All three expected diagnostic outcomes
match, all inputs remain unchanged and stderr is empty.

The reader source measured by that report has SHA-256
`63424c1b21902c9eda713e276e1079bbea077305adc6a4611568ee7c7d86e751`.
Its CLI checks required non-following/nonblocking file-read support before
opening inputs. Unsupported platforms return unmeasured evidence; the pure
byte-input API has no filesystem-platform requirement.

The complete Python suite passes **112 tests**: 96 existing tests and
[16 new capture-assessment groups](../../tests/test_read_only_capture.py).
Subcases exercise coherent tampering of linked descriptors, independent output
oracles, ambiguous capture selection, audit ordering and invocation joins,
missing/unreadable files, strict numeric types, negative-trace contradictions
and refusal precedence under incomplete evidence. CLI controls cover redacted
output, input preservation, symlink/nonregular/oversized files and unavailable
platform flags. The measured tests have SHA-256
`26922d7ce331d09e824657783fdae861b74dca4b82d0dba6fc75830fcc4a91b9`.

The [validation record](capture-acceptance-validation-2026-12-04.json) retains
the complete local suite output and repository checks. These authored
regressions and the shared-session peer review do not replace independent
owner acceptance. Existing native reports, previous count snapshots and
`CLAUDE.md` remain unchanged; the upstream source checkout is still its clean
original baseline.

## Source refresh and Custodium

The [fresh source/admission review](../integration/capture-acceptance-source-review.md)
confirmed unchanged Agent System main and PR299 capture source. PR273 still
needs reconciliation and its historical receipt does not measure the current
head. PR298 and PR299 remain unmerged drafts; their code checks do not supply
the missing change-admission receipts or resolve the denied warning for the
unchanged yanked dependency.

Knowledge Contract main has advanced to
`3ffa7991b9f8c58ff5f6794e92b3ea69132b8c0d`. Its new proposed Custodium/Code A
programme informs this work through independent expected outcomes, explicit
unknown telemetry and current permissions on reuse. The programme's approximate
5% LLM-participation target and production benefits remain unmeasured.

The local capture assessor uses no model or network call. That property does
not measure the full development, experiment or task chain: those involve
additional work and must be accounted for separately under the programme's
evaluation rules. No performance or cost advantage over another implementation
is claimed by this integration.

## Remaining boundaries and next work

The supported input is the pinned published native corpus plus explicit retained
files. The current fixture has a bounded offset-zero audit and one selected
protected source. Additional profiles, independent observation collectors and
arbitrary production captures need their own evidence and controls.

Local input provenance remains unauthenticated. Consistent local hashes cannot
establish a trusted issuer or detect every coherently fabricated evidence set.
The supported native test observes successful component capture; it does not
establish a successful admitted work-item command or durability after a crash.
Native completion, retained bytes, criterion satisfaction and actual task
acceptance remain different statements.

Continue R1.4c with the selected task's effective-policy and production-intake
requirements, reconciling the prompt/capture and criteria work with the owning
component's adoption process. R1.2 still needs accepted producer/profile evidence,
R1.3 still needs an authenticated provider, and the actual R1 task still needs
independent assessment and recoverable acceptance evidence. Do not manufacture
a provider, receipt or new completed preparation item to remove those gates.

## Roadmap accounting

The source/admission review and this bounded integration do not change the
declared completion status of R1.4c. It remains **ACTIVE**.

**Work items: 14 completed, 21 remaining, 35 total.**
**Stages: 1 completed, 4 remaining, 5 total.**

The [roadmap](../../ROADMAP.md) remains the status source; the
[counter](../../scripts/check_roadmap.py) derives the totals without counting
aggregate rows twice or upgrading a component observation to an accepted task.
