# Capture-owned audit: native component proposal

**Measured:** 4 December 2026. This package extends the selected-capture producer
in [draft PR299](https://github.com/Arcanada-one/arcana-agent-system/pull/299).
The final exact tree passes **95 native tests**, with one existing ignored test
and formatting passing. It is not an admitted task, an owner acceptance decision
or an arbitrary production-intake validator.

## Source and evidence identity

| Object | Exact identity |
| --- | --- |
| Original main | `6df7a605e608c68e031e5d11323b29e70058c4bf` |
| Original main tree | `73fb41af7e5ae6da1094fd854550e06741a4c799` |
| Previous published capture | `ed52ef7b12c610007b3e7d55d4dabce15ebc154b` |
| Published audit extension | [`ecd871a3ded3af3d77960680a71aaf4a5fe76106`](https://github.com/Arcanada-one/arcana-agent-system/commit/ecd871a3ded3af3d77960680a71aaf4a5fe76106) |
| Final complete candidate tree | `c517534d8fa355474917ec01e5b98e7afc2ec770` |
| [Candidate manifest](manifest.json) SHA-256 | `f2e7cc22e7b22d8b4fcf99f177ae8e7596072dbe60206f6d4fa03ee8fcb05b17` |
| [Candidate patch](upstream-proposal.patch) SHA-256 | `ede8f1ff692fc476a7e2f594c651f8e8d7ddc96cff145434e996dff44e7f62b6` |
| [Baseline manifest](baseline-manifest.json) SHA-256 | `9167780771fc9b32d115522b2567645a38b6e6e196c9d56037532b7d44925162` |
| Baseline complete tree | `0e0f2e5e05fef9f61db9f44944c33c362b434680` |
| [Final native report](results-2026-12-04-lint-fix.json) SHA-256 | `616427dcf24ff7eab9bef30691e1c0ef6d7942729aebc597def3a7b4171f262c` |
| [Runner](run.py) SHA-256 | `f92194febc1aa32cf8035841c27c8870c536383a86fdd2f2060048adfa3b87f8` |

The [publication record](publication-2026-12-04.json) verifies the remote tree,
parent and leased non-forced branch update. The proposal remains an unmerged
draft. The original lockfile, main checkout and upstream governance files are
preserved. The old [index-v1 corpus](../read_only_output/README.md) and its
[finite reader](../../examples/read-only-capture/README.md) retain their exact
source profiles; this new index-v2 producer does not silently extend that reader.

## What is measured

The previous work-item path measured a starting offset in a shared audit before
runtime initialization. A missing log supplied no measured offset, and a shared
slice did not isolate concurrent writers reusing invocation IDs. This is a
source-level association risk, not a claim of observed historical contamination.
The [source/policy review](../../docs/integration/capture-audit-plan.md) preserves
the distinction between that path and the old initialized private test fixture.

The new producer initializes its own private audit before model execution and
uses the same production run composition with the selected directory. The test
connector seam exists only under `cfg(test)`. After the executor closes its
writer, the producer retains exact bounded bytes in `audit.jsonl`, derives the
unchanged trace representation from that snapshot, checks the joins and publishes
a local index v2. Receipt and trace v1 schemas remain unchanged.

Selected audit input must be complete UTF-8 JSONL with supported record identity,
no more than 16 MiB. Decision IDs are positive and unique; a result requires its
preceding decision, the same tool and no earlier result. An unmatched decision
remains incomplete evidence; it does not invent an outcome. These association
checks do not implement a full audit schema or issuer authentication.

The named regression invokes the **previous `Capture::prepare`** with only the
new test module added. It fails with `CAPTURE_AUDIT_PREEXECUTION_LOG_MISSING`.
The same exact test passes on the candidate. A compilation error cannot satisfy
this red control; it does not execute an old admitted task or demonstrate actual
shared-log contamination.

| Candidate suite | Passed | Ignored |
| --- | ---: | ---: |
| Prompt/output CLI controls | 4 | 0 |
| Original run effects | 7 | 0 |
| Work-item CLI controls | 6 | 0 |
| Readiness controls | 11 | 1 |
| Documentation truth | 6 | 0 |
| Prose claims | 14 | 0 |
| Printed output | 14 | 0 |
| Work-item library, including capture controls | 19 | 0 |
| Legacy learning trace | 14 | 0 |
| **Total** | **95** | **1** |

The capture controls cover cold/global-log independence, ordinary legacy routing,
two overlapping real runtime compositions with equal invocation IDs, exact byte
retention, missing/malformed/nonregular/symlink/oversized logs, changed snapshots,
foreign capture tokens, contradictory trace input and native denials. Seven
association mutations produce six complete-index refusals and one retained
unmatched decision with **native Completed and a negative trace**. That negative
trace is not accepted task evidence. Original output controls retain two positive
captures and one `NoEffect` control, with protected sources measured again after
full retention.

The report retains actual command streams, executable identities, source trees,
three full capture observations and their exact artifact bytes. Shared-session
peer review checked all 204 raw stream hashes, 15 artifact byte/hash/length joins,
raw-to-structured observations, separate expected fixture literals and source
restoration. This is not independent owning-component acceptance.

## Retained failures and preparation history

| Record | Observed result |
| --- | --- |
| [First attempt](results-2026-12-04-first-attempt.json) | Baseline reaches the expected assertion; candidate compilation fails because a test imports private `hash_value` |
| [Second attempt](results-2026-12-04-second-attempt.json) | 93 pass, 1 fails, 1 ignored; `prose_claims` rejects a documented compound path absent as a literal from scanned program text |
| [Third attempt](results-2026-12-04-third-attempt.json) | 95 pass, 1 ignored; formatting passes on the intermediate tree |
| [Initial scoped Clippy](results-2026-12-04-clippy.json) | Two existing `usage.rs` naming diagnostics and three diagnostics in the changed code/tests |
| [Final native run](results-2026-12-04-lint-fix.json) | 95 pass, 1 ignored; formatting passes after fixing the three new lint findings |
| [Final scoped Clippy](results-2026-12-04-clippy-final.json) | Still fails on the two unchanged `usage.rs` naming diagnostics; no full workspace CI pass is inferred |

The [first](preparation-2026-12-04.json),
[second](preparation-2026-12-04-second.json) and
[third](preparation-2026-12-04-third.json) authoring/export attempts separately
record index-byte guard refusals. All tracked source bytes/modes and staged blob
entries were verified against original main. The latter two parsed index deltas
only changed ctime/mtime metadata for eight owned files plus the trailing checksum;
the first record preserves its narrower diagnosis. No reset or index rewrite
was used. The exact command causing the metadata refresh was not established.

The [final preparation](preparation-2026-12-04-final.json) generates its patch
in memory and compares actual source bytes/modes with Git objects, omitting
working-tree `git diff` commands. It passes exact source/index restoration.
Every native run retains its own unchanged, strict index-byte guard; both the
baseline and candidate phases restore their own starting main state. The final
native and lint reports preserve index SHA-256
`58519cddcdca4904247b830ebdd1a11033dc699f60ec1c0eb4a9a406ff6fdb81`.
These preparation observations are not native test passes.

## Reproduce

Use one clean canonical main checkout at the exact original revision, an
exclusive checkout/build-cache lease and official Rust/Cargo 1.89.0. The declared
upstream Rust 1.88 discrepancy remains documented in the earlier
[identity package](../task_identity/README.md). The harness runs locked and
offline, with an allowlisted toolchain environment and isolated XDG paths;
model credentials, proxy settings and compiler wrappers are not inherited.

```bash
python3 conformance/capture_audit/run.py \
  --source-checkout /absolute/path/to/arcana-agent-system \
  --cargo /absolute/path/to/rust-1.89.0/bin/cargo \
  --rustc /absolute/path/to/rust-1.89.0/bin/rustc \
  --build-dir /absolute/path/outside/source/cargo-target \
  --output conformance/capture_audit/results-local.json \
  --manifest-sha256 f2e7cc22e7b22d8b4fcf99f177ae8e7596072dbe60206f6d4fa03ee8fcb05b17 \
  --baseline-manifest-sha256 9167780771fc9b32d115522b2567645a38b6e6e196c9d56037532b7d44925162
```

The output path must be new. Use a different report path and `--lint-only` for
the separately scoped CLI Clippy command. The runner reuses the unchanged
[source/process guard implementation](../read_only_output/run.py), pinned at
`982a9004cbaaa59262a6121f3815812139e185159d8ebb5c09de65bb6d6f595c`.
It reverses only its frozen patch after child-process cleanup and exact source
verification; it does not reset the checkout or stage upstream changes.

## Remaining gates

A stable operator-controlled evidence parent remains an assumption. These checks
do not establish protection against hostile ancestor swaps, a multi-file crash
transaction, whole-filesystem no-write behavior, transient source immutability
or successful admitted CLI delivery from an index alone. Parser association
checks do not replace a supported production reader, provenance authentication,
trustworthy attempt identity or independent result criteria.

Current policy provenance, the admitted readable snapshot, real task-run
authority, reconciliation with existing reader/identity proposals and owner
adoption remain open. The [progress report](../../docs/progress/CAPTURE-AUDIT-2026-12-04.md)
records the [exact-head CI snapshot](ci-2026-12-04.json) separately: zero observed
checks/runs, combined pending with zero contexts, and a blocked draft. No CI pass
is inferred. R1.4c remains ACTIVE: **14 completed / 21 remaining
work items; 1 completed / 4 remaining stages**.
