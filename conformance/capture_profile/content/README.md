# First complete profile observation: original content commit

This package retains the first explicit full-profile measurement of Agent
System content commit `31b8cbe5ac1a390f503522f694f2d41180d099e7`, against base
`6df7a605e608c68e031e5d11323b29e70058c4bf`. It supplied no canary. Later
measurements do not rewrite this result.

The original [producer receipt](car.json) is **refused**, with **22 verified,
1 not measured and 93 failed graph entities**. Producer exit is 1. The actual
[gate result](gate.json) confirms that receipt is conformant and bound, then
refuses admission with exit 5. Its reason codes are `VERDICT_FAILED`,
`NOT_MEASURED_WITHOUT_EXEMPTION` and `ADMISSION_NOT_ADMITTED`. There are no
exemptions.

The [derived summary](summary.json) records the actual commands and results:
ten declared full-suite groups ran; eight Rust package groups passed, the
credential-broker group failed, and the root group failed. The root group ran
13 commands: 11 passed and two failed. Its Python source-input tests passed
30/30; Bats reported 85 passed and three failed from 88 cases. The lifecycle
rehearsal and broker unit test both retain their observed IPC permission error.
The original logs preserve the exact failing tests and lint observations.

**93 failed entities does not mean 93 independent test defects.** The root
full-suite failure is attributed to 92 graph entities, and the broker group
adds one. Additional actionlint and ShellCheck failures overlap the root group;
their separate verifier outputs remain retained. The summary does not turn
environment errors or unsuccessful fixture assertions into a diagnosed source
defect.

All 541 tracked source files, their modes, HEAD and the Git index match before
and after. See [measurement](measurement.json), [preflight](preflight.json),
[before](source-before.json) and [after](source-after.json).

## Exact evidence and the public derived log

The original observation contains **84 files and 2,919,341 bytes**. The full
original observation remains unchanged at the original paths listed by the
[artifact index](artifact-index.json). No reproducible checkout/export tree was
present or omitted.

This public package retains **83 original files byte-for-byte**. One nested
selftest in the root-suite log printed a transient host value once. That full
original log is withheld from the public package; its original length and
SHA-256 remain in the index. The separately named
[public derived root-suite log](verify-work/verifier-out/v-global-fallback-test-root.public-derived.txt)
replaces only that exact host value with `<transient-host-omitted>` and preserves
all pass/fail text. It is a disclosure-filtered derived view, **not a raw stream
or receipt**. The index records its own hash and the one replacement.

No receipt, gate result, source observation, stream digest or verdict was edited.
The native receipt keeps its original output reference. Its original referenced
bytes and the public derived view are distinguishable through the index.

[archive_public_observation.py](archive_public_observation.py) reproduces this
packaging decision with an exact host-value fingerprint. It refuses an existing
destination and leaves the original observation untouched. It does not run any
test, rewrite a verdict or create admission evidence.
