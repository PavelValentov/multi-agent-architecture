# Exact capture audit process canary

This authored driver uses the **unchanged** public
`.github/graph-admission/tools/graph/process_observation.py` and
`canary_evidence.py` from Agent System commit
`31b8cbe5ac1a390f503522f694f2d41180d099e7`. The vendored tree does not contain
the `deploy_gate.py` CLI named by the verifier's descriptive command template.
The driver does not claim that absent CLI executed.

## Scope and frozen criteria

The subject is the existing native test
`work_item::capture::audit_tests::selected_capture_is_independent_of_global_log_and_legacy_routing`.
Its source is `crates/cli/src/work_item/tests/capture_audit_tests.rs` at the
commit above. The test runs a scripted connector through the real runtime,
audit, retention and trace helpers. Its nested process uses a cleared
environment and temporary state/config roots. It creates and removes temporary
fixtures; the plan therefore declares `read_only: false` and `mutating: true`.
No service, live task, deployment or real model connector is invoked.

Before execution, the driver freezes an explicit `CanaryPlan/v2`. Its
independently declared expectations are derived from the source assertions:
one test must run and pass, the cold selected audit starts at zero, the global
canary must remain unchanged by the selected run, the legacy shared log must
grow, previously retained captures must remain unchanged after shared-log
append/removal, and the protected seed must retain SHA-256
`dc1696174fd59d6f727b1edf046382da3d214f3456bd2fa6bbd55eca54274c4f`.
That digest is calculated from the source's literal
`# Source protected across audit retention\n`, not from observed output. The
serialized field must include `sha256:`: the test calls
`arcana_core::contract::digest_of`, whose source explicitly prepends that tag.

The driver invokes native `process_observation.run()` after the plan is written.
It derives the entity row from that returned observation and passes the full
package to native `canary_evidence.consume()`. The native consumer recomputes
the outcome from the original plan. No authored constant supplies a passing
verdict.

A second, separate frozen plan selects an absent test name but retains the
one-test expectations. Its expected diagnostic result is `failed` even though
libtest exits zero. That result is retained as an adverse control and must not
be submitted as positive evidence.

## Source and execution identity

The driver requires a clean checkout at the exact measured content commit.
It checks every tracked file's Git blob, bytes and executable mode. It records
the index digest, symbolic HEAD and source tree before and after execution.
The process plan includes all tracked source files, the exact test executable
and its `ldd`-resolved regular shared libraries, each with a SHA-256 binding.
The original build record is separately identified by its exact bytes. Its
successful Cargo JSON-lines must contain the exact `arcana_cli` **library**
unit-test artifact (`crates/cli/src/lib.rs`, `profile.test: true`). The similarly
named `arcana` binary test target contains none of these library tests.

The process receives only explicit `PATH` and `TMPDIR` values. All fixture
output is outside tracked source. The native observer's process-group cleanup
and digest-only stdout/stderr retention are unchanged. This is a trusted
fixture runner; it does not prove the absence of escaped descendants or supply
a complete syscall/dependency trace. Build provenance and harness trust remain
separate from the consumer's consistency checks.

## Run

```bash
python3 -I -B run_capture_canary.py \
  --repo /absolute/path/to/arcana-agent-system \
  --executable /absolute/path/to/the/arcana_cli-LIBTESTHASH \
  --build-evidence /absolute/path/to/original-build-output.jsonl \
  --output /absolute/path/to/new-canary-observation
```

The source checkout must remain at the measured commit for this command.
The output directory must be new. Local validation deliberately records
`committed_at_head: false` and `eligible_admission_claimed: false`.

For admission, commit the exact positive `routing/{plan,source,result}.json`
as sibling files in the permitted `receipts/` namespace, then invoke native
`canary_evidence.consume(..., at_head=...)` and the actual verifier/gate on
that record-tail commit. The result's subject remains the original content
commit. The gate independently verifies the narrow record-only delta. Source,
configuration or executable changes require a fresh measurement.

An eligible canary would discharge only its own listed test-module obligation.
It would not settle full-suite, JavaScript, shell/workflow closure, task-run
authority, producer/reader agreement or owner-adoption requirements.

## Measured observations and retained corrections

The final [native measurement](measurement/summary.json) records a `verified`
routing probe: exit zero, complete capture, unchanged execution identity, and
all eleven frozen assertions matched. The separate zero-test control is
`failed` with exit zero. Both packages pass native producer-side canary
validation without structural or binding errors. All 541 tracked source
files, their modes, HEAD and the Git index remain identical before and after.
The native observer retains stdout/stderr digests and output-check results;
it does not retain raw stream bytes.

Two earlier failed attempts remain unchanged:

| Attempt | Actual observation | Correction |
| --- | --- | --- |
| [Initial binary-target attempt](initial-bin-attempt/summary.json) | The binary test target selected zero tests; exit zero failed all eleven required assertions | Bind the actual library artifact named by Cargo and by the source module declaration |
| [Library attempt with untagged digest](initial-format-attempt/summary.json) | The exact test passed; ten of eleven frozen assertions matched; the untagged digest-field assertion failed | Preserve the same independently calculated hex digest and require the `sha256:` serialization established by `digest_of` source |

The [source-format review](expectation-format-review.json) and
[correction decision](correction-decision.json) retain exact source blobs,
the independently calculated digest and the narrow driver changes. Each repeat
used a fresh frozen plan. No old plan, failed observation, implementation or
runtime assertion was edited. Native verdicts come from actual process
observations and are independently recomputed by the native consumer.

The [artifact index](artifact-index.json) maps the preserved original paths to
the retained bytes. The exact positive plan, source and result are now published
in the Agent System [record-only commit
`e09c52ba489c9a8628bc75926be536233a9528b0`](https://github.com/Arcanada-one/arcana-agent-system/commit/e09c52ba489c9a8628bc75926be536233a9528b0).
The measured source remains `31b8cbe5ac1a390f503522f694f2d41180d099e7`; the
later commit adds only the three evidence records. The
[native committed-evidence validation](record-validation.json) reads all
siblings from Git objects, verifies the allowed record delta and returns the
one test-module canary row as `verified`, with no binding or freshness errors.
Its historical `branch_updated: false` describes that prepublication check;
publication is a separate event. A positive native canary verifies this listed
obligation only. It does not constitute an admitted ChangeAdmissionReceipt,
component-owner acceptance or authority for the selected production task.
