# Synthetic candidate projection samples

These are authored examples, **not** real producer responses or grants. They demonstrate only the local [candidate checker](../../scripts/check_candidate_projection.py).

Use the independently supplied digest from [expected-digest.txt](expected-digest.txt). From the repository root:

```bash
python3 scripts/check_candidate_projection.py --document examples/candidate-projection/original.json --expected-digest sha256:fbe703e9500e97daca292ef4b73982be5aa6d1d57b14c2efcb9e2706e474147f
python3 scripts/check_candidate_projection.py --document examples/candidate-projection/changed-projection.json --expected-digest sha256:fbe703e9500e97daca292ef4b73982be5aa6d1d57b14c2efcb9e2706e474147f
python3 scripts/check_candidate_projection.py --document examples/candidate-projection/changed-policy.json --expected-digest sha256:fbe703e9500e97daca292ef4b73982be5aa6d1d57b14c2efcb9e2706e474147f
```

Expected statuses: candidate check passed; projection mismatch refused; candidate check passed but policy still unbound. All reports explicitly leave policy/profile/authority unestablished and report no live effects.
