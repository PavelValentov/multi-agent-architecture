"""Controls for roadmap accounting across mixed declarations and independent gates."""

import importlib.util
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("roadmap_counter", ROOT / "scripts/check_roadmap.py")
counter = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(counter)

BASE = """| Stage | Deliverable | Status | Evidence |
| --- | --- | --- | --- |
| R0 | Baseline | ACCEPTED | observed |
| R1 | Actual task | BLOCKED | missing |
| R2 | Recovery | PLANNED | pending |
| R3 | Parallelism | PLANNED | pending |
| R4 | Reuse | PLANNED | pending |
| R1.2 | Agreement aggregate | BLOCKED | pending |
| R1.3 | Authority aggregate | BLOCKED | pending |
"""


class RoadmapCountTests(unittest.TestCase):
    def test_mixed_rows_count_only_explicit_deliverables_and_preserve_live_gate(self):
        text = BASE + """- [x] R0.1: Baseline document.
| R1.4 | Execute, accept and restore actual task | BLOCKED | no accepted task |
| R1.4a | Native component characterization | ACCEPTED as component evidence | tests |
| R1.4c | Prompt and result integration | ACTIVE; actual execution BLOCKED | in progress |
- [ ] R2.1: Restart task.
"""
        report = counter.count_roadmap(text)
        self.assertEqual(report["work_items"]["total"], 5)
        self.assertEqual(report["work_items"]["done_ids"], ["R0.1", "R1.4a"])
        self.assertEqual(report["work_items"]["remaining_ids"], ["R1.4", "R1.4c", "R2.1"])
        self.assertEqual(report["stages"]["done"], 1)
        self.assertEqual(report["stages"]["remaining"], 4)

    def test_candidate_review_does_not_remove_unmet_integration_obligation(self):
        text = BASE + """| R1.2c | Integrate accepted reader | BLOCKED | no adoption |
| R1.2c.1 | Review exact candidate | ACCEPTED as local evidence | tests |
"""
        report = counter.count_roadmap(text)
        self.assertEqual(report["work_items"]["done_ids"], ["R1.2c.1"])
        self.assertEqual(report["work_items"]["remaining_ids"], ["R1.2c"])

    def test_duplicate_ids_refuse_even_if_statuses_agree(self):
        for status in ("ACCEPTED", "BLOCKED"):
            with self.subTest(status=status):
                text = BASE + "- [x] R0.1: First declaration.\n" + f"| R0.1 | Second declaration | {status} | evidence |\n"
                with self.assertRaisesRegex(counter.RoadmapError, "duplicate roadmap ID R0.1"):
                    counter.count_roadmap(text)

    def test_status_words_in_evidence_and_fenced_examples_do_not_complete_work(self):
        text = BASE + """| R1.4 | Actual task | BLOCKED; accepted tests only | ACCEPTED component |
```markdown
- [x] R1.4: Example, not an actual declaration.
```
"""
        report = counter.count_roadmap(text)
        self.assertEqual(report["work_items"]["done"], 0)
        self.assertEqual(report["work_items"]["remaining_ids"], ["R1.4"])

    def test_unknown_status_and_missing_gate_refuse_a_partial_count(self):
        with self.assertRaisesRegex(counter.RoadmapError, "unsupported status"):
            counter.count_roadmap(BASE + "| R1.4 | Actual task | MOSTLY_DONE | claims |\n")
        with self.assertRaisesRegex(counter.RoadmapError, "missing stage or aggregate"):
            counter.count_roadmap(BASE.replace("| R1.3 | Authority aggregate | BLOCKED | pending |\n", ""))


if __name__ == "__main__":
    unittest.main()
