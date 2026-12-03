# Existing strict-reader candidate: PR273

**Reviewed: 3 December 2026.**
**Scope:** public source, repository ancestry, published upstream review and
retained upstream receipt. The companion [native run](../../conformance/pr273_candidate/README.md)
and [machine result](../../conformance/pr273_candidate/results-2026-12-03.json)
record the separately executed component checks.

## 1. Result and roadmap consequence

An implementation of the required projection/policy binding already exists in
the owning component's open [PR273](https://github.com/Arcanada-one/arcana-agent-system/pull/273).
It adds a strict `arcanada-kc2-tools/v1` reader, schema-byte pins, producer-attributed
synthetic fixtures, shared comparison cases, legacy-route protection and native
tests. The next component review should use this candidate and its existing
tests. A second reader implementation in this architecture repository would
duplicate work and introduce another interpretation to reconcile.

This corrects a limit of the earlier main-only inspection: unchanged default
branches establish the shipped baseline, but do not establish absence of a
proposed implementation. The [native baseline](../progress/NATIVE-READER-2026-12-03.md)
remains valid at its exact main revision. PR273 is a different, unmerged source
revision with its own dependency and acceptance limits.

R1.2b remains open: the inspected public records do not establish an accepted
producer/reader pair, protected policy derivation or the complete persisted-source
and HTTP path. A native candidate test result can advance the implementation
review for R1.2c without closing those prerequisites. R1.3 still requires the
purpose-correct authority provider; PR273 preserves the unavailable default
provider. R1.4 consequently remains blocked.

## 2. Exact revisions and branch relationship

The GitHub repository and compare APIs were checked on 3 December 2026:

| Surface | Revision | Observed scope |
| --- | --- | --- |
| Knowledge Contract `main` | `54c0a2279304f9f388aab80b309ee5df1162b330` | Unchanged public default-branch head |
| Agent System `main` | `6df7a605e608c68e031e5d11323b29e70058c4bf` | Unchanged default-branch baseline used by R1.1a |
| Agent System PR273 head | `00778eb61f896c4c93b0636eb34f3998e5a599d3` | Open, unmerged, non-draft candidate |
| Common ancestor | `ed52641bf7979bab48a6468350b147234f55f2f9` | Merge base of current main and the candidate |

Sources: [KC main](https://github.com/Arcanada-one/knowledge-contract/tree/54c0a2279304f9f388aab80b309ee5df1162b330),
[Agent System main](https://github.com/Arcanada-one/arcana-agent-system/tree/6df7a605e608c68e031e5d11323b29e70058c4bf),
[candidate tree](https://github.com/Arcanada-one/arcana-agent-system/tree/00778eb61f896c4c93b0636eb34f3998e5a599d3),
[main-to-candidate comparison](https://github.com/Arcanada-one/arcana-agent-system/compare/6df7a605e608c68e031e5d11323b29e70058c4bf...00778eb61f896c4c93b0636eb34f3998e5a599d3).

The candidate is **17 commits ahead and eight behind** current main. Both refs
belong to the same repository. The PR API's `base.ref` is `main`, while its
reported base SHA is the common ancestor above; that SHA must not replace the
independently checked current main head. The eight later main commits include
dependency and graph-admission tooling changes. Testing the candidate's original
lockfile measures that candidate, not a proposed integration with today's main.

At the check, the PR API reported `mergeable: false`, `mergeable_state: dirty`,
and no submitted formal pull reviews. The two published discussion reviews
provide bounded findings and holds; neither grants merge or live-task approval.
These are dated observations, not permanent predictions of the PR's state.

## 3. What the candidate implements

The changes below are observed in the pinned candidate source. Execution
outcomes belong to the companion native record.

| Boundary | Candidate behavior | Remaining scope limit |
| --- | --- | --- |
| Projection and policy | Derives the projection and `body.tools.allow` from the verified body/manifest preimage; conflicting envelope copies refuse with `CONTRACT_POLICY_UNBOUND` | A digest-bound allowlist is still not a task-run grant or proof of semantic source eligibility |
| Strict profile | Requires the supported profile, preferred canonical byte route, complete vendored schema validation, canonical round-trip and explicit tool vocabulary/order | This is the named reader's domain, not a universal Knowledge Contract wire format |
| Legacy routing | Profile-marked content cannot enter the legacy reader by omitting the profile flag; it refuses with `CONTRACT_PROFILE_ROUTE_REQUIRED` | Actual legacy inputs retain separately documented behavior and fallbacks |
| Numeric domain | Integers outside `[i64::MIN, u64::MAX]` produce `CONTRACT_READER_UNSUPPORTED` on the tested strict and legacy canonical-half routes | Larger exact integers accepted by the recorded producer-side reader remain a declared capability difference |
| Source presence | A nonempty allowlist with an empty revision list refuses with `CONTRACT_POLICY_SOURCE_UNRESOLVED` | Nonempty revisions do not by themselves establish admitted source versions or semantic derivation of the allowlist |
| Admission order | Policy/profile failures precede readiness, authority and model continuation | The shipped authority provider remains unavailable; positive synthetic providers do not authenticate a real issuer |

Source: [binding and routing](https://github.com/Arcanada-one/arcana-agent-system/blob/00778eb61f896c4c93b0636eb34f3998e5a599d3/crates/core/src/contract.rs),
[strict parsing and validation](https://github.com/Arcanada-one/arcana-agent-system/blob/00778eb61f896c4c93b0636eb34f3998e5a599d3/crates/core/src/contract/strict.rs),
[work-item composition](https://github.com/Arcanada-one/arcana-agent-system/blob/00778eb61f896c4c93b0636eb34f3998e5a599d3/crates/cli/src/work_item.rs),
[profile-route tests](https://github.com/Arcanada-one/arcana-agent-system/blob/00778eb61f896c4c93b0636eb34f3998e5a599d3/crates/cli/tests/run_work_item_profile_route.rs).

### Schema identity is explicit; release acceptance remains separate

The candidate vendors five schema files and recomputes their Git blob identities
over the compiled bytes. Four files form the strict profile's referenced schema
closure; the fifth preserves the legacy contract schema. A changed or incomplete
pin refuses as unsupported before contract interpretation. The pin uses SHA-1
for Git object identity; contract bytes are still bound with SHA-256.
[Pin implementation](https://github.com/Arcanada-one/arcana-agent-system/blob/00778eb61f896c4c93b0636eb34f3998e5a599d3/crates/core/src/contract/pin.rs),
[vendored schema inventory](https://github.com/Arcanada-one/arcana-agent-system/tree/00778eb61f896c4c93b0636eb34f3998e5a599d3/crates/core/src/contract/schema).

At this exact candidate revision, the compiled pin declares `merged: false` and
the capability reports `PinnedVerifiedUnmerged`. Its source commentary requires
repinning to the normative owner's merged source before the feature can merge.
This review records that public consumer declaration; it does not assert the
current status of a separately hosted normative-owner repository. The candidate
can satisfy its local profile-capability predicate with this unmerged state.
That predicate therefore must not be reported as release acceptance or agreement
by the producer and reader owners.
[Pin and re-pin procedure](https://github.com/Arcanada-one/arcana-agent-system/blob/00778eb61f896c4c93b0636eb34f3998e5a599d3/crates/core/src/contract/schema/README.md),
[capability predicate](https://github.com/Arcanada-one/arcana-agent-system/blob/00778eb61f896c4c93b0636eb34f3998e5a599d3/crates/core/src/contract.rs).

## 4. Existing corpora and the meaning of a passing test

The candidate already carries three useful evidence sets:

| Evidence set | Contents | What a local replay can establish |
| --- | --- | --- |
| Producer-attributed fixtures | 15 named synthetic cases, including positive examples and two recorded producer refusals | The actual native reader's behavior on those retained bytes; producer execution is separately attributed |
| Shared parity corpus | 120 case records and a retained producer-side outcome map | Agreement or declared disagreement with the recorded outcomes, subject to the test's applicability and pin exclusions |
| Canonical fixture corpus | 29 exact byte files with index hashes and expected outcomes | Byte preservation and canonical-domain behavior at the reader boundary, with explicit whole-object exclusions |

Sources: [synthetic fixture generator](https://github.com/Arcanada-one/arcana-agent-system/blob/00778eb61f896c4c93b0636eb34f3998e5a599d3/crates/core/tests/fixtures/kc2_tools_producer/emit.py),
[retained fixtures](https://github.com/Arcanada-one/arcana-agent-system/blob/00778eb61f896c4c93b0636eb34f3998e5a599d3/crates/core/tests/fixtures/kc2_tools_producer/producer_positives.json),
[parity test](https://github.com/Arcanada-one/arcana-agent-system/blob/00778eb61f896c4c93b0636eb34f3998e5a599d3/crates/core/tests/contract_strict_parity.rs),
[canonical fixture test](https://github.com/Arcanada-one/arcana-agent-system/blob/00778eb61f896c4c93b0636eb34f3998e5a599d3/crates/core/tests/contract_strict_canonical_fixtures.rs).

The synthetic generator explicitly states that its source contract has no native
revision and supplies no evidence of source eligibility. Its filename does not
make every case positive: the retained no-revision/nonempty-policy case and lone
surrogate case carry producer refusals. Running Rust against those files does
not independently rerun the producer or establish how actual source revisions
become enforcement policy.

The parity test permits exactly four named differences and fails on an
unexpected difference or a declared difference that disappears:

| Case | Declared difference |
| --- | --- |
| `POS-hint-absent` | The legacy transport can accept from the digest-bound inner profile marker, while the whole-source reader requires top-level `schema_version`; the source comments explicitly deny a source-schema waiver or full parity pass |
| `R1-hint-kind-wrong` | Both readers refuse, with different refusal codes |
| `O-bad-digest-and-invalid` | Digest and structural checks run in a different order, changing the earliest refusal |
| `M11-bignum-in-open-bounds` | The native reader's integer domain is narrower, with a typed capability refusal |

A green parity test therefore means that its named comparison contract holds;
it does not mean identical producer and consumer semantics on all inputs. The
producer result map remains upstream-reported evidence unless the exact producer
is independently rerun.

For the 29 canonical fixtures, four defects occur in original top-level keys or
`kind` values outside the two halves supplied to this reader. The test explicitly
records those entries as `N/A` and checks the unchanged halves as controls.
Seven producer-accepted integer fixtures exceed the declared native range and
are expected to refuse as unsupported. These categories must remain visible in
any result summary; “29 contracts accepted” or “complete canonical parity” would
misstate the test.

The earlier 40-vector characterization is a **legacy consumer corpus**. Replaying
it on this candidate can expose changed behavior, but cannot establish strict
profile conformance. Its simple opaque positive with an envelope tool list may
now refuse before reaching a projection mutation. A discriminating binding
test needs a valid candidate-profile control whose one-defect variant reaches
the intended check. Reuse the candidate's profile and binding tests for that
purpose, and retain the legacy replay as a separately named comparison.

### Recorded native component results

The [3 December execution record](../../conformance/pr273_candidate/results-2026-12-03.json)
now reports **125 passing tests across the eight original core suites and seven
passing tests across the two original CLI suites**, using Rust 1.89.0 and the
candidate's original lockfile. No selected test was failed, ignored or filtered.
These totals count test functions; they are separate from the cases iterated
inside the fixture tests. The record retains the actual command output, artifact
hashes and generated comparison tables.

The shared comparison actually compares 113 cases from the 120-record corpus:
one pin case is tested separately and six producer outcomes are not applicable.
The four declared differences remain. The canonical table records seven accepts,
nine canonical-invalid refusals, nine reader-unsupported refusals and four
whole-object `N/A` entries. Seven of the nine unsupported outcomes concern
integers accepted by the recorded producer-side reader. This run executes the
native reader and compares retained producer results; it does not rerun that
producer.

The 40-case legacy replay records 27 changed observations and 13 unchanged ones:
two inputs verify, 30 refuse during verification and eight refuse during
deserialization. All 27 newly refusing cases report `CONTRACT_POLICY_UNBOUND`.
That includes the original simple control, its projection/policy mutations and
the earlier numeric, duplicate-key and unknown-marker probes. Their shared
opaque-input policy refusal is not evidence that each downstream condition was
independently checked. The two still-verifying cases omit tools or set them to
null; both retain the legacy `edit`, `grep`, `read`, `write` fallback. A passing
legacy replay therefore establishes neither read-only policy nor strict-profile
acceptance.

Source identity is the recorded candidate tree
`360899bb120a404b3e2a20ff4b8dbb19843a6411`, with a matching index and working
files. The canonical checkout's `HEAD` remained on baseline main, so the build
script's `6df7a60-dirty` stamp is expected and is not used as the candidate pin.
The run records unchanged inputs and restoration to the clean baseline tree
`73fb41af7e5ae6da1094fd854550e06741a4c799`. This is component execution and
source-restoration evidence, not the upstream graph-admission gate or merge
approval.

## 5. Full-source validation and the two-half transport

The published [earlier upstream review](https://github.com/Arcanada-one/arcana-agent-system/pull/273#issuecomment-6706705287)
explicitly recognizes body-plus-manifest transport as supported. It requests one
exact-pin chain through producer, persisted bytes, actual HTTP response and the
strict Rust reader. This review does not classify reconstruction from those
agreed halves as a defect by itself.

The current strict reader receives those halves and optional envelope hints. Its
schema-validation helper builds an object with the supplied digest and fixed
profile/root values. Consequently it validates that reader input and its declared
mapping; it cannot independently validate every field of an original whole
object that was not delivered. The canonical fixture test names this limit and
assigns its four top-level negatives to producer/source ingestion.
[Strict schema validation](https://github.com/Arcanada-one/arcana-agent-system/blob/00778eb61f896c4c93b0636eb34f3998e5a599d3/crates/core/src/contract/strict.rs),
[whole-object exclusions](https://github.com/Arcanada-one/arcana-agent-system/blob/00778eb61f896c4c93b0636eb34f3998e5a599d3/crates/core/tests/contract_strict_canonical_fixtures.rs).

The candidate's ignored source-route test fetches a whole-object response,
extracts its original body and manifest byte spans, and constructs the reader
envelope. It has body mutation controls, but does not supply complete execution
evidence for original-root acceptance or for the production client's path. The
production connector continues to use its contract endpoint; the test's source
endpoint and helper are a separately observable route.
[Source-route test](https://github.com/Arcanada-one/arcana-agent-system/blob/00778eb61f896c4c93b0636eb34f3998e5a599d3/crates/cli/tests/kc2_source_route_e2e.rs),
[production contract client](https://github.com/Arcanada-one/arcana-agent-system/blob/00778eb61f896c4c93b0636eb34f3998e5a599d3/crates/connectors/src/contract_source.rs).

The acceptance question is therefore precise: which component validates the
original whole object, which exact values and byte spans its transport preserves,
and which profile requirements the downstream reader enforces. If a selected
profile requires original full-object validation, retain evidence from the layer
that actually receives it, including missing/changed root metadata and extra
members. If an accepted legacy mapping assigns those checks upstream, record
and test that allocation rather than pretending the downstream reader saw them.
The unexecuted source-route helper cannot settle the agreement by itself.

## 6. Upstream admission remains on hold

The [published review of the exact candidate head](https://github.com/Arcanada-one/arcana-agent-system/pull/273#issuecomment-6715399854)
maintains a bounded hold and explicitly supplies no merge approval. The
[retained graph-admission receipt](https://github.com/Arcanada-one/arcana-agent-system/blob/00778eb61f896c4c93b0636eb34f3998e5a599d3/receipts/graph/change-admission-KCLIVE-11-canonical-policy-binding-pr273.json)
was independently read here as a public source. Its blob identity is
`6499d1603e317346e7884a90acca30d79118211a`; its recorded verdicts are:

| Receipt property | Recorded value |
| --- | --- |
| Total verdict entities | 179 |
| `verified` | 146 |
| `not_measured` | 33 |
| Exemptions | 0 |
| Admission | `paused_safe` |

The 33 unmeasured entries comprise 25 shell/Bats paths, four workflows, two
JavaScript helpers and two ignored integration tests. The counts and verdict
were recomputed from the stored receipt; its verifiers were **not rerun** by this
source review. The receipt was captured on 7 November 2026 and names candidate
parent `dacf0be48e51dff27650e9413731f1a54f44733d` as its measured tree. The final
candidate commit retains the reissued receipt. “Receipt at the candidate head”
must not become a claim that this session measured the final tree's graph gate.

The published disposition allows only specifically justified, separately
reviewed treatment of some unchanged tooling paths. It grants no exemption for
the two integration tests' source routing, tool effects, authority or a positive
live-task claim. Its suggested maximum expiry for any future temporary
exemption was 15 November 2026; the receipt contains no actual exemption, and
that date cannot supply present authority. Resolving the gate belongs to the
owning component and its reviewers.

## 7. A concrete documentation discrepancy

The candidate [work-item guide](https://github.com/Arcanada-one/arcana-agent-system/blob/00778eb61f896c4c93b0636eb34f3998e5a599d3/docs/how-to/run-work-item-under-kc2-contract.md)
still says that an out-of-range integer yields `CONTRACT_CANONICAL_INVALID` and
that the normative reader accepts a lone surrogate. At the same candidate
revision, the native source/tests instead require
`CONTRACT_READER_UNSUPPORTED` for the numeric capability limit, and the retained
producer fixture records `CONTRACT_CANONICAL_INVALID` for a lone surrogate.
The guide should be reconciled with those exact code and fixture revisions by
the component owner. This is an observed documentation inconsistency, not an
additional executed failure or evidence of a live unauthorized run.
[Numeric route tests](https://github.com/Arcanada-one/arcana-agent-system/blob/00778eb61f896c4c93b0636eb34f3998e5a599d3/crates/core/tests/contract_bignum_routes.rs),
[retained producer cases](https://github.com/Arcanada-one/arcana-agent-system/blob/00778eb61f896c4c93b0636eb34f3998e5a599d3/crates/core/tests/fixtures/kc2_tools_producer/producer_positives.json).

## 8. Next owning-component actions

1. Use the existing candidate's native tests and corpora at the recorded source
   revision, retaining actual outputs and declared differences. The companion
   [execution record](../../conformance/pr273_candidate/README.md) supplies this
   repository's bounded evidence. Do not convert a legacy-vector replay into a
   strict-reader or producer execution claim.
2. Reconcile the candidate with current main in the owning component, preserving
   the later dependency/tooling changes and rerunning checks on the resulting
   exact revision. A successful build of the old candidate is not evidence of a
   conflict-free or accepted merge with current main.
3. Resolve the normative pin and obtain the scoped producer/reader decision:
   canonicalizer and integer domain, original-object requirements, transport
   mapping, projection derivation and protected policy source. The existing
   nonempty-revision check does not close source admission or semantic fitness.
4. Execute the actual producer-to-persistence-to-HTTP-to-reader positive and
   one-defect cases in the authorized owning harness. Preserve full-object checks
   at their receiving layer and exact byte identity through the halves adapter.
   Keep the two ignored integration tests unmeasured until their required path
   actually runs; synthetic test providers cannot replace a real issuer.
5. Resolve the component's graph-admission evidence and the stale guide under
   its existing review process. Keep source/profile acceptance, task readiness,
   authenticated authority and task-result acceptance as separate decisions.

These actions reuse existing ownership and artifacts. This review creates no
permission to merge, deploy, waive an upstream gate or issue a task-run grant.
It provides a concrete candidate and a narrower integration agenda for the
[roadmap](../../ROADMAP.md).
