# Synthetic contract inspection examples

These three documents demonstrate the boundary of the
[pinned core-reader inspector](../../docs/integration/contract-binding.md).
They are authored test inputs, not producer responses, production records,
credentials or grants. The inspector never executes the named tools.

All three use the same `canonical_bytes` string:

```text
Inspect the pinned public architecture sources.
```

Its UTF-8 SHA-256 digest, calculated independently of the response declaration,
is recorded in [expected-digest.txt](expected-digest.txt):

```text
sha256:0c7cc56f09ff4d676794ede59bd76829ad75bf394969deb4f2cbe5604a88192c
```

## Reproduce

Run from the repository root, changing only the fixture path to compare results:

```bash
python3 scripts/inspect_kc2_binding.py \
  --document examples/contract-inspection/original.json \
  --expected-digest sha256:0c7cc56f09ff4d676794ede59bd76829ad75bf394969deb4f2cbe5604a88192c

python3 scripts/inspect_kc2_binding.py \
  --document examples/contract-inspection/changed-policy.json \
  --expected-digest sha256:0c7cc56f09ff4d676794ede59bd76829ad75bf394969deb4f2cbe5604a88192c

python3 scripts/inspect_kc2_binding.py \
  --document examples/contract-inspection/changed-projection.json \
  --expected-digest sha256:0c7cc56f09ff4d676794ede59bd76829ad75bf394969deb4f2cbe5604a88192c
```

## Expected observations

| Fixture | Byte integrity | Projection binding reported | Effective tool names reported |
| --- | --- | --- | --- |
| [original.json](original.json) | `pass` | `byte_equal` | `read` |
| [changed-policy.json](changed-policy.json) | `pass` | `byte_equal` | `bash`, `read` |
| [changed-projection.json](changed-projection.json) | `pass` | `not_established` | `read` |

All three complete the bounded inspection with exit 0. In every report, tool
policy binding and profile compatibility remain `not_established`, task
readiness remains `not_observed`, authority remains `not_assessed`, and
`live_effects_performed` is false. `byte_equal` records exact string equality
only; it is not proof of meaning, provenance or permission.

The policy mutation demonstrates that a reported allowlist may change without
changing the checked bytes. It does not demonstrate an admitted shell call or
a bypass of another runtime gate. The projection mutation demonstrates an
unresolved relationship between the checked preimage and supplied model text.

The [recorded R1.1 result](../../docs/progress/R1.1-2026-12-01.md) links actual
local CLI output. [R1.2](../../docs/integration/producer-reader-agreement.md)
describes the proposed integration correction and the evidence still needed.
