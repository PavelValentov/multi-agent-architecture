# Working on this repository

## Start here

1. Read [README.md](README.md) for the current scope.
2. Read [ROADMAP.md](ROADMAP.md) for the current step and its prerequisites.
3. Read [ARCHITECTURE.md](ARCHITECTURE.md), the [evidence register](docs/EVIDENCE.md)
   and the [latest research review](docs/progress/RESEARCH-2026-12-02.md) before
   changing design claims. The [baseline review](docs/REVIEW-2026-12-01.md)
   preserves the initial rewrite's findings.
   Read the [native consumer result](docs/progress/NATIVE-READER-2026-12-03.md)
   before changing reader compatibility or numeric-domain claims.
   Continue with the [candidate and task-identity follow-up](docs/progress/CANDIDATE-AND-IDENTITY-2026-12-03.md)
   and [existing PR273 review](docs/integration/pr273-review.md).
   Read the [read-only acceptance and adoption result](docs/progress/READ-ONLY-ACCEPTANCE-2026-12-03.md)
   before changing effect expectations, protected-source or result-acceptance claims.
   Continue with the [prompt/output scope and fresh proposal review](docs/integration/read-only-output-plan.md)
   before changing per-run result retention.
   Read the [published prompt/output component result](docs/progress/READ-ONLY-OUTPUT-2026-12-04.md)
   and its retained failed attempts before extending capture or claiming adoption.
   For capture assessment, read the [fresh source/admission review](docs/integration/capture-acceptance-source-review.md)
   and [retained capture criteria](examples/read-only-capture/README.md). Preserve
   the distinction between a local corpus assessment and authenticated production
   intake; do not infer a successful CLI exit from a capture index alone.
   Continue with the [capture-owned audit result](docs/progress/CAPTURE-AUDIT-2026-12-04.md)
   and [effective-policy review](docs/integration/capture-audit-plan.md). Keep the
   index-v1 corpus and source pins intact. Continue with the
   [explicit v2 reader result](docs/progress/CAPTURE-V2-2026-12-04.md),
   [finite profile and limits](examples/capture-owned-audit/README.md), and
   [current upstream CI review](docs/integration/capture-v2-source-review.md).
   The reader supports the retained v2 corpus, not arbitrary production intake.
   New producer revisions need their own profile/validation evidence. Preserve
   known refusals and missing-policy uncertainty independently.
   Continue with the [test/CI repair result](docs/progress/CAPTURE-CI-2026-12-04.md)
   and [exact repaired-tree package](conformance/capture_ci/README.md).
   Its new Rust 1.100.1 measurement is separate from the frozen v1/v2 reader
   profiles. Do not retarget those pins or relabel historical capture evidence.
   Distinguish a PR-head check association from the actual Actions checkout
   tree, and a change-admission verdict from branch-protection enforcement.
   Continue with the [dependency/admission follow-up](docs/progress/CAPTURE-DEPENDENCY-2026-12-04.md)
   and [measured admission package](conformance/capture_admission/README.md).
   Preserve prior lockfiles, profiles, raw diagnostics and negative controls.
   Require sufficient Git history before interpreting an ancestry refusal.
   A paused receipt is not eligible admission; the gate supports a measured
   content commit followed by a strictly checked receipt-record tail.
   Continue with the [explicit profile and committed canary result](docs/progress/CAPTURE-PROFILE-2026-12-04.md),
   [reproduction package](conformance/capture_profile/README.md) and
   [current verifier/source review](docs/integration/capture-profile-source-review.md).
   Preserve both failed full-profile receipts, canary attempts, build failures
   and the measured interpreter deviation. Root-group attribution is not
   per-file coverage; aggregate failure can hide intermediate missing evidence.
   A verified canary is not whole-change admission. Continue the source-bound
   owner handoff; do not remove requirements or rewrite a signed bundle to make
   this capture proposal pass. Follow the owning bundle's separate refresh path.
4. For ecosystem claims, inspect the relevant public source and revision named
   in [ARCANADA.md](docs/ARCANADA.md). Do not assume source code is deployed.
   Check relevant open implementation proposals and their review decisions
   before concluding that a missing main-branch feature needs a new implementation.
   Keep shipped main, exact candidate, locally tested patch and owner acceptance
   separate; passing candidate tests do not authorize upstream release.
5. Review the diff and run the documented checks before publishing. Update the
   roadmap only to the extent demonstrated by the recorded evidence.
6. Run the roadmap counter after status changes and report completed and
   remaining work items and stages at the end of every work session. Use the
   [declared counting rule](ROADMAP.md#counting-completed-and-remaining-work);
   do not infer task or stage acceptance from component tests or create extra
   preparation items to inflate progress.

## Scope and language

This is an English-language public reference architecture, evaluation plan and
collection of bounded diagnostic tools.
It is not an implementation of Knowledge Contract, an agent runtime, a new
ecosystem-wide protocol or a record of production deployment.

The current documents separate knowledge, control, execution and assurance. A
proposal in this repository does not change the authority, schema or release
policy of a component repository.

Use one canonical physical checkout on `main` for this project. Assign file
ownership across agents, serialize shared-file edits, and publish only after
reviewing the complete diff and rechecking the remote head. Do not create
worktrees for parallel implementation. This collaboration rule grants no access
to other components and does not replace their own release gates.

## Evidence and compatibility

- Distinguish observed source, reported results, reference design, proposals,
  historical material and unresolved claims. Use [EVIDENCE.md](docs/EVIDENCE.md).
- Prefer primary public sources; pin code citations to a commit and other
  sources to a version/date where possible. State the limit of each claim.
- Preserve adverse results and uncertainty. Do not turn a passing schema check
  or a component test into an end-to-end success claim.
- Do not redefine upstream Knowledge Contract primitives or claim a universal
  wire format. Name the producer/reader/profile and disclose migration losses.
- Historical seven-kind Variant A and the current Core's nine logical groups
  are different dimensions. A source-backed migration is separate work.
- Distinguish an agent, role, skill, competency, model and execution principal.
  A competency/profession layer is not silently added as a primitive.
- Do not use a retrieved document, prompt or model output as a grant of authority.
- Keep L5–L7 labeled as the project's authored conceptual taxonomy, not a
  standard, certification or established production capability.

## Public disclosure and history

- Do not publish private source material, credentials, internal infrastructure,
  operational task identifiers or inaccessible internal links.
- Keep `origin/`, `TASK.md`, `POST.md` and backups untracked.
- Do not carry proprietary implementation identifiers from the historical study
  into current generic architecture text. Public identifiers cited from the
  relevant open-source implementation are appropriate when necessary.
- Preserve the April study through the exact links in the
  [historical index](docs/archive/2026-04/README.md); do not rewrite Git history.
- Preserve the existing governance preamble in `CLAUDE.md` verbatim. Its
  project-specific section may be updated to reflect this documentation.
- Do not select a redistribution license as a side effect of an architecture edit.

## Diagrams and checks

Use focused Mermaid diagrams with short labels and supporting prose. Prefer
top-down layouts, no more than five nodes horizontally, no HTML labels, no
initialization directives and no colors that imply an unproved implementation
status. Keep Markdown links relative for files in this repository.

Run:

```bash
python3 scripts/check_docs.py
python3 scripts/check_roadmap.py
python3 -m unittest discover -s tests -v
git diff --check
```

The checker covers local links, anchors, source references, fences and basic
Mermaid hygiene. It does not parse/render Mermaid or contact external sites.
Use an actual Mermaid parser/renderer when changing diagrams. Report
documentation checks and local component tests separately from native runtime
or deployment verification. For the current contract inspector, preserve the
distinction between byte integrity, policy/projection binding, profile agreement,
task readiness and authority.

Do not manufacture executable schemas or tests merely to make a conceptual
document look implemented. Add a runtime example only with a clear purpose,
explicit profile and behavior that can be meaningfully checked.
