# Three governance-capture Bats failures: interpreter capability diagnosis

**Observed result:** all three selected failures have the same environment
cause. The Python executable selected by the first full profile lacks the
`fcntl.F_ADD_SEALS` API used by the unchanged Linux signing helper. An isolated
replay of the same three original tests with the available system Python passes
all three. This does not replace the first profile result or establish root
suite, broker, native-verifier or admission success.

## Original environment and retained failure

[The exact-environment replay](filtered-run/diagnostic.json) uses the original
preflight environment without changes, at Agent System commit
[`31b8cbe5ac1a390f503522f694f2d41180d099e7`](https://github.com/Arcanada-one/arcana-agent-system/commit/31b8cbe5ac1a390f503522f694f2d41180d099e7).
It selects exactly these three tests from the original
[`sec0030-governance-witness-capture.bats`](https://github.com/Arcanada-one/arcana-agent-system/blob/31b8cbe5ac1a390f503522f694f2d41180d099e7/dev-tools/tests/sec0030-governance-witness-capture.bats):

| Original test | Exact original environment | System-Python fixture replay |
| --- | --- | --- |
| Captures, validates, signs, and posts an exact governance witness | Failed at the signing helper | Passed |
| Disables inherited xtrace before reading or expanding credentials | Failed at the signing helper | Passed |
| Disables operator curl configuration before injecting authorization | Failed at the signing helper | Passed |

The replay runs Bats with an anchored filter and
`--print-output-on-failure`. The unchanged
[`sec0030-ssh-sign-from-fd.py`](https://github.com/Arcanada-one/arcana-agent-system/blob/31b8cbe5ac1a390f503522f694f2d41180d099e7/dev-tools/sec0030-ssh-sign-from-fd.py)
raises `AttributeError: module 'fcntl' has no attribute 'F_ADD_SEALS'` at line 71
in each case. The assertions about the successful capture are not reached. The
error precedes signing and the mocked post operation; it does not establish a
defect in xtrace handling or curl configuration handling.

The [raw TAP output](filtered-run/stdout.txt) and
[empty stderr](filtered-run/stderr.txt) are retained unchanged. The source guard
compares HEAD, tree, symbolic ref, status, Git index, tracked listing, and bytes
and modes of all 541 tracked files before and after the replay. Every comparison
passes. The shared checkout was released before the parent advanced it.

## Capability probe and bounded remedy

[The interpreter probe](system-python-probe/interpreter-capabilities.json)
starts both interpreters under the same original environment and records their
resolved executables, executable SHA-256 hashes, versions, `fcntl` constants and
an actual nonsecret `memfd` sealing operation:

| Executable build observed here | Seal API | Nonsecret memfd probe |
| --- | --- | --- |
| Primary runtime Python 3.12.16 | `F_ADD_SEALS`, `F_GET_SEALS`, `F_SEAL_SEAL`, `F_SEAL_SHRINK`, `F_SEAL_GROW`, `F_SEAL_WRITE` all absent | Not attempted because the interpreter APIs are absent |
| System `/usr/bin/python3.13`, Python 3.13.5 | All six constants available | Seals installed and read back: requested 15, observed 15 |

Both builds expose `os.memfd_create` and `os.MFD_ALLOW_SEALING`. Therefore the
first failure is more specific than a missing Linux memfd facility: the selected
interpreter build does not expose the required sealing constants. These
measurements describe these two executable builds; they do not imply that all
Python 3.12 builds lack this API or that Python 3.13 is generally required.

[The second fixture replay](system-python-probe/diagnostic.json) exports only
four exact public source files from the original pinned Git objects into a
disposable directory. Their bytes and source file modes are recorded. The only
environment difference is a prepended directory containing the symlink
`python3 -> /usr/bin/python3`; all other preflight variables and PATH entries
remain unchanged. The exported sources stay byte-identical throughout.

[Its TAP output](system-python-probe/stdout.txt) reports `1..3` and three `ok`
results, exit code 0, without a timeout. Thus selecting an interpreter that
provides the existing signing helper's required APIs is a concrete remedy for
these three tests. The helper, sealing requirements, private-key FD handling,
original Bats assertions and mocked network behavior are unchanged. No constants
are invented, no signing controls are disabled, and no source repair is applied.

This is an isolated source-subset diagnostic, not a second complete admission
measurement. A verifier owner may pin such an interpreter in a new measured
environment and retain that new preflight beside the original failed one.
Changing interpreters does not resolve the independently observed socket-bind
permission limitation or any outstanding static/closure obligations.

## Fixture isolation and disclosure

The selected original Bats setup creates a disposable synthetic token and a
disposable SSH key. It prepends its own `curl` script, which returns fixture JSON
and copies a synthetic request body locally; it never calls a network client.
The tests use the original mocked clock and fixture account/repository data.
No actual GitHub message or request is sent by either replay.

The retained records contain command arguments, public source hashes, tool
hashes, ordinary traceback/TAP output and the declared environment. They contain
no fixture private key bytes. The runners reject publication of any captured
stream containing a private-key PEM header. Disposable key files are not copied
into this evidence directory.

## Reproduction

[diagnose.py](diagnose.py) requires a clean checkout at the pinned original
commit and the first preflight JSON. It performs only the three-test failure
replay. [probe_interpreters.py](probe_interpreters.py) requires that the pinned
commit remain available as Git objects and that the two recorded interpreter
paths exist; it does not require changing the shared checkout. It performs the
nonsecret capability checks and the separate three-test replay. Both runners
require a fresh output directory and retain failed results independently.

```bash
python3 -B diagnose.py \
  --repo /path/to/arcana-agent-system-at-31b8cbe5 \
  --preflight /path/to/original-preflight.json \
  --out-dir /path/to/new-exact-environment-diagnostic

python3 -B probe_interpreters.py \
  --repo /path/to/arcana-agent-system-with-pinned-git-objects \
  --preflight /path/to/original-preflight.json \
  --out-dir /path/to/new-system-python-diagnostic
```

The scripts' own exit code indicates completion with unchanged measured source,
not admission. Read each retained child `exit_code` and TAP stream for the test
outcome. Neither runner runs the full root suite or native verifier.
