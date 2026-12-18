"""Discriminating controls for the offline R2.5/R3.3 reservation-ledger verifier."""

import copy
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
import unittest


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/assess_r25_reservations.py"
EXAMPLES = ROOT / "examples/r25-reservations"

SPEC = importlib.util.spec_from_file_location("r25_reservations", SCRIPT)
verifier = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(verifier)


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


class ReferenceReservationLedgerTests(unittest.TestCase):
    def test_scenario_1_two_worker_concurrent_exhaustion_strictly_one_commits(self):
        ledger = verifier.ReservationLedger()
        ledger.create_root_account("acct-shared", 1000)
        barrier = threading.Barrier(2)
        outcomes: list[tuple[str, bool, str | None]] = []
        guard = threading.Lock()

        def worker(wid: str, rid: str) -> None:
            barrier.wait()
            try:
                ledger.reserve(rid, "acct-shared", wid, 600, 1000, now=10)
                with guard:
                    outcomes.append((wid, True, None))
            except verifier.LedgerError as err:
                with guard:
                    outcomes.append((wid, False, err.code))

        t1 = threading.Thread(target=worker, args=("worker-1", "res-1"))
        t2 = threading.Thread(target=worker, args=("worker-2", "res-2"))
        t1.start()
        t2.start()
        t1.join()
        t2.join()

        self.assertEqual(sum(1 for _, ok, _ in outcomes if ok), 1)
        self.assertEqual(
            sum(1 for _, ok, code in outcomes if not ok and code == "INSUFFICIENT_CAPACITY"),
            1,
        )
        state = ledger.get_account_state("acct-shared")
        self.assertEqual(state["reserved_exposure"], 600)
        self.assertEqual(state["settled_spend"], 0)
        self.assertLessEqual(
            state["child_allocated"]
            + state["settled_spend"]
            + state["reserved_exposure"]
            + state["unresolved_exposure"],
            state["authorized_limit"],
        )
        ledger.check_invariants()

    def test_scenario_2_completion_duplicate_post_lock_timeout_cancel_and_recovery(self):
        ledger = verifier.ReservationLedger()
        ledger.create_root_account("acct-life", 1000)

        # Completion + unused release + idempotent duplicate settlement.
        ledger.reserve("res-1", "acct-life", "w-1", 400, 500, now=100)
        ledger.dispatch("res-1", now=110)
        r1 = ledger.settle("res-1", 250, settlement_id="s-1", now=120)
        self.assertFalse(r1.idempotent_replay)
        self.assertEqual(ledger.get_account_state("acct-life")["settled_spend"], 250)
        self.assertEqual(ledger.get_account_state("acct-life")["reserved_exposure"], 0)

        # Exact replay returns original receipt without double-charging.
        r1_dup = ledger.settle("res-1", 250, settlement_id="s-1", now=130)
        self.assertTrue(r1_dup.idempotent_replay)
        self.assertEqual(r1_dup.settled_amount, 250)
        self.assertEqual(ledger.get_account_state("acct-life")["settled_spend"], 250)

        # Conflicting payload on same settlement_id raises typed collision.
        with self.assertRaises(verifier.LedgerError) as ctx:
            ledger.settle("res-1", 260, settlement_id="s-1", now=135)
        self.assertEqual(ctx.exception.code, "SETTLEMENT_COLLISION")

        # Distinct settlement_id on already-settled reservation is refused (no double-charge).
        with self.assertRaises(verifier.LedgerError) as ctx:
            ledger.settle("res-1", 250, settlement_id="s-1-new", now=140)
        self.assertEqual(ctx.exception.code, "RESERVATION_ALREADY_SETTLED")
        self.assertEqual(ledger.get_account_state("acct-life")["settled_spend"], 250)

        # Explicit post-lock expiry at hard boundary (now == expires_at).
        with self.assertRaises(verifier.LedgerError) as ctx:
            ledger.reserve("res-exp-at-reserve", "acct-life", "w-2", 100, 200, now=200)
        self.assertEqual(ctx.exception.code, "RESERVATION_EXPIRED_POST_LOCK")

        # Reserve before expiry, then attempt dispatch at hard boundary -> expires & releases.
        ledger.reserve("res-exp-at-dispatch", "acct-life", "w-2", 100, 250, now=249)
        with self.assertRaises(verifier.LedgerError) as ctx:
            ledger.dispatch("res-exp-at-dispatch", now=250)
        self.assertEqual(ctx.exception.code, "RESERVATION_EXPIRED_POST_LOCK")
        self.assertEqual(ledger.get_reservation("res-exp-at-dispatch").status, "expired")
        self.assertEqual(ledger.get_account_state("acct-life")["reserved_exposure"], 0)

        # Post-dispatch timeout preserves exposure as unresolved (never drops it).
        ledger.reserve("res-timeout-inflight", "acct-life", "w-3", 200, 300, now=260)
        ledger.dispatch("res-timeout-inflight", now=270)
        with self.assertRaises(verifier.LedgerError) as ctx:
            ledger.timeout("res-timeout-inflight", now=299)
        self.assertEqual(ctx.exception.code, "RESERVATION_NOT_EXPIRED")
        ledger.timeout("res-timeout-inflight", now=300)
        self.assertEqual(ledger.get_reservation("res-timeout-inflight").status, "unresolved")
        self.assertEqual(ledger.get_account_state("acct-life")["unresolved_exposure"], 200)

        # Cancel unstarted releases; cancel in-flight preserves unresolved exposure.
        ledger.reserve("res-cancel-pre", "acct-life", "w-4", 150, 600, now=310)
        ledger.cancel_reservation("res-cancel-pre", now=315)
        self.assertEqual(ledger.get_reservation("res-cancel-pre").status, "cancelled")

        ledger.reserve("res-cancel-mid", "acct-life", "w-5", 100, 600, now=320)
        ledger.dispatch("res-cancel-mid", now=325)
        ledger.cancel_reservation("res-cancel-mid", now=330)
        self.assertEqual(ledger.get_reservation("res-cancel-mid").status, "cancelled_unresolved")
        self.assertEqual(ledger.get_account_state("acct-life")["unresolved_exposure"], 300)

        # Snapshot recovery preserves balances, reservations, and idempotent receipts.
        restored = verifier.ReservationLedger.restore(ledger.snapshot())
        self.assertEqual(
            restored.get_account_state("acct-life"),
            ledger.get_account_state("acct-life"),
        )
        replay = restored.settle("res-1", 250, settlement_id="s-1", now=400)
        self.assertTrue(replay.idempotent_replay)
        self.assertEqual(restored.get_account_state("acct-life")["settled_spend"], 250)

    def test_scenario_3_single_counted_child_allocation_and_over_allocation_refusal(self):
        ledger = verifier.ReservationLedger()
        ledger.create_root_account("parent", 1000)
        ledger.allocate_child("parent", "child-a", 400)

        # Over-allocation of second child beyond parent headroom is refused.
        with self.assertRaises(verifier.LedgerError) as ctx:
            ledger.allocate_child("parent", "child-b", 601)
        self.assertEqual(ctx.exception.code, "INSUFFICIENT_CAPACITY")

        # Child draws only from child headroom; parent settled_spend stays 0.
        ledger.reserve("res-c1", "child-a", "wc-1", 350, 500, now=10)
        ledger.dispatch("res-c1", now=20)
        ledger.settle("res-c1", 250, settlement_id="sc-1", now=30)

        p_state = ledger.get_account_state("parent")
        c_state = ledger.get_account_state("child-a")
        self.assertEqual(p_state["child_allocated"], 400)
        self.assertEqual(p_state["settled_spend"], 0)
        self.assertEqual(c_state["settled_spend"], 250)

        # Child cannot exceed its remaining 150 headroom even though parent has 600 headroom.
        with self.assertRaises(verifier.LedgerError) as ctx:
            ledger.reserve("res-c2-over", "child-a", "wc-1", 151, 500, now=40)
        self.assertEqual(ctx.exception.code, "INSUFFICIENT_CAPACITY")
        ledger.check_invariants()

    def test_scenario_4_conservative_unresolved_exposure_for_uncapped_and_ambiguous(self):
        ledger = verifier.ReservationLedger()
        ledger.create_root_account("acct-uncapped", 1000)
        ledger.reserve(
            "res-u1",
            "acct-uncapped",
            "w-a",
            500,
            500,
            now=10,
            provider_cap_enforced=False,
        )
        ledger.dispatch("res-u1", now=20)
        # Even if an estimate is provided when provider_cap_enforced=False, hold unresolved_exposure.
        receipt = ledger.settle(
            "res-u1",
            300,
            settlement_id="su-1",
            now=30,
            outcome_ambiguous=False,
            provider_cap_enforced=False,
        )
        self.assertEqual(receipt.status, "unresolved")
        self.assertEqual(receipt.unresolved_amount, 500)
        self.assertEqual(ledger.get_account_state("acct-uncapped")["unresolved_exposure"], 500)
        self.assertEqual(ledger.get_account_state("acct-uncapped")["settled_spend"], 0)

        # Peer cannot steal capacity held in unresolved_exposure (only 500 headroom remains).
        with self.assertRaises(verifier.LedgerError) as ctx:
            ledger.reserve("res-peer-over", "acct-uncapped", "w-b", 501, 500, now=40)
        self.assertEqual(ctx.exception.code, "INSUFFICIENT_CAPACITY")

        # Authoritative reconciliation settles confirmed spend and clears unresolved_exposure.
        recon = ledger.reconcile_unresolved("res-u1", 420, reconciliation_id="rec-1", now=50)
        self.assertEqual(recon.status, "settled")
        self.assertEqual(recon.settled_amount, 420)
        self.assertEqual(ledger.get_account_state("acct-uncapped")["unresolved_exposure"], 0)
        self.assertEqual(ledger.get_account_state("acct-uncapped")["settled_spend"], 420)

        # Replaying reconciliation is idempotent.
        recon_dup = ledger.reconcile_unresolved("res-u1", 420, reconciliation_id="rec-1", now=60)
        self.assertTrue(recon_dup.idempotent_replay)
        self.assertEqual(ledger.get_account_state("acct-uncapped")["settled_spend"], 420)

    def test_scenario_5_lost_settlement_ack_replay_preserves_peer_active_reservation(self):
        ledger = verifier.ReservationLedger()
        ledger.create_root_account("acct-ack", 1000)
        ledger.reserve("res-a", "acct-ack", "worker-a", 400, 500, now=10)
        ledger.reserve("res-b", "acct-ack", "worker-b", 500, 500, now=15)
        ledger.dispatch("res-a", now=20)
        ledger.dispatch("res-b", now=25)

        first = ledger.settle("res-a", 300, settlement_id="sa-1", now=30, ack_lost=True)
        self.assertTrue(first.ack_lost)
        self.assertEqual(ledger.get_account_state("acct-ack")["settled_spend"], 300)
        self.assertEqual(ledger.get_account_state("acct-ack")["reserved_exposure"], 500)

        # Replay twice after lost ack: no double-charge, worker-b untouched.
        for ts in (40, 50):
            replay = ledger.settle("res-a", 300, settlement_id="sa-1", now=ts)
            self.assertTrue(replay.idempotent_replay)
            self.assertFalse(replay.ack_lost)
            self.assertEqual(replay.settled_amount, 300)
            self.assertEqual(ledger.get_account_state("acct-ack")["settled_spend"], 300)
            self.assertEqual(ledger.get_account_state("acct-ack")["reserved_exposure"], 500)
            self.assertEqual(ledger.get_reservation("res-b").status, "dispatched")
            self.assertEqual(ledger.get_reservation("res-b").reserved_amount, 500)

        ledger.check_invariants()

    def test_ledger_rejects_bool_and_float_amounts(self):
        ledger = verifier.ReservationLedger()
        with self.assertRaises(verifier.LedgerError) as ctx:
            ledger.create_root_account("acct-bad-bool", True)
        self.assertEqual(ctx.exception.code, "INVALID_AMOUNT")
        with self.assertRaises(verifier.LedgerError) as ctx:
            ledger.create_root_account("acct-bad-float", 100.5)
        self.assertEqual(ctx.exception.code, "INVALID_AMOUNT")


class ReservationAssessorTests(unittest.TestCase):
    def setUp(self):
        self.criteria = load_json(EXAMPLES / "criteria.json")
        self.observation = load_json(EXAMPLES / "reference-scenarios.json")

    def test_reference_scenarios_fixture_matches_live_reference_ledger_run(self):
        generated = verifier.run_reference_scenarios()
        self.assertEqual(generated, self.observation)
        report = verifier.assess(generated, self.criteria)
        self.assertEqual(report["status"], "satisfied")
        self.assertEqual(report["summary"]["proof_classes_total"], 5)
        self.assertEqual(report["summary"]["proof_classes_satisfied"], 5)
        self.assertEqual(report["summary"]["proof_classes_refused"], 0)
        self.assertEqual(report["summary"]["proof_classes_unmeasured"], 0)
        self.assertIs(report["roadmap_promotion_authorized"], False)
        self.assertEqual(
            report["not_assessed"],
            [
                "live_postgresql_16_execution",
                "integrated_r1_r2_r3_runtime",
                "os_db_crash_recovery",
            ],
        )
        self.assertFalse(report["raw_content_emitted"])

    def test_negative_control_over_allocation_refused(self):
        obs = copy.deepcopy(self.observation)
        obs["proof_classes"]["concurrent_reservation_exhaustion"]["reservations_committed"] = 2
        obs["proof_classes"]["concurrent_reservation_exhaustion"]["reservations_refused"] = 0
        obs["proof_classes"]["concurrent_reservation_exhaustion"]["final_ledger_state"][
            "reserved_exposure"
        ] = 1200
        report = verifier.assess(obs, self.criteria)
        self.assertEqual(report["status"], "refused")
        refusals = report["proof_classes"]["concurrent_reservation_exhaustion"]["refusals"]
        self.assertIn("LEDGER_INVARIANT_VIOLATED", refusals)
        self.assertIn("CONCURRENT_EXHAUSTION_COMMIT_COUNT_INVALID", refusals)

    def test_negative_control_unreserved_work_started_refused(self):
        obs = copy.deepcopy(self.observation)
        obs["proof_classes"]["concurrent_reservation_exhaustion"]["unreserved_work_started"] = 1
        report = verifier.assess(obs, self.criteria)
        self.assertEqual(report["status"], "refused")
        self.assertIn(
            "UNRESERVED_WORK_STARTED",
            report["proof_classes"]["concurrent_reservation_exhaustion"]["refusals"],
        )

    def test_negative_control_double_counted_child_bug_detected(self):
        obs = copy.deepcopy(self.observation)
        # Bug: parent settled_spend adds child's 250 spend on top of parent direct 300 -> 550.
        obs["proof_classes"]["single_counted_child_allocation"]["parent_state"][
            "settled_spend"
        ] = 550
        report = verifier.assess(obs, self.criteria)
        self.assertEqual(report["status"], "refused")
        self.assertIn(
            "DOUBLE_COUNTED_CHILD_SPEND",
            report["proof_classes"]["single_counted_child_allocation"]["refusals"],
        )

    def test_negative_control_premature_release_of_unresolved_charge_detected(self):
        obs = copy.deepcopy(self.observation)
        # Bug: unresolved_exposure prematurely dropped to 0 before reconciliation.
        obs["proof_classes"]["conservative_unknown_charge_exposure"][
            "pre_reconciliation_state"
        ]["unresolved_exposure"] = 0
        report = verifier.assess(obs, self.criteria)
        self.assertEqual(report["status"], "refused")
        self.assertIn(
            "PREMATURE_RELEASE_OF_UNRESOLVED_EXPOSURE",
            report["proof_classes"]["conservative_unknown_charge_exposure"]["refusals"],
        )

    def test_negative_control_duplicate_settlement_double_charge_detected(self):
        obs = copy.deepcopy(self.observation)
        obs["proof_classes"]["lifecycle_completion_duplicate_timeout_cancel_recovery"][
            "duplicate_settlement_extra_charge"
        ] = 220
        obs["proof_classes"]["lifecycle_completion_duplicate_timeout_cancel_recovery"][
            "final_ledger_state"
        ]["settled_spend"] = 440
        report = verifier.assess(obs, self.criteria)
        self.assertEqual(report["status"], "refused")
        self.assertIn(
            "DUPLICATE_SETTLEMENT_DOUBLE_CHARGE",
            report["proof_classes"]["lifecycle_completion_duplicate_timeout_cancel_recovery"][
                "refusals"
            ],
        )

    def test_negative_control_lost_ack_double_charge_and_peer_altered_detected(self):
        obs = copy.deepcopy(self.observation)
        obs["proof_classes"]["lost_settlement_ack_with_active_peer"]["final_ledger_state"][
            "settled_spend"
        ] = 600
        obs["proof_classes"]["lost_settlement_ack_with_active_peer"]["final_ledger_state"][
            "reserved_exposure"
        ] = 200
        report = verifier.assess(obs, self.criteria)
        self.assertEqual(report["status"], "refused")
        refusals = report["proof_classes"]["lost_settlement_ack_with_active_peer"]["refusals"]
        self.assertIn("LOST_ACK_REPLAY_DOUBLE_CHARGED", refusals)
        self.assertIn("PEER_ACTIVE_RESERVATION_ALTERED", refusals)

    def test_refused_dominates_unmeasured(self):
        obs = copy.deepcopy(self.observation)
        obs["proof_classes"]["concurrent_reservation_exhaustion"]["unreserved_work_started"] = 1
        obs["proof_classes"]["conservative_unknown_charge_exposure"][
            "reconciled_confirmed_spend"
        ] = None
        report = verifier.assess(obs, self.criteria)
        self.assertEqual(report["status"], "refused")
        self.assertEqual(report["summary"]["proof_classes_refused"], 1)
        self.assertEqual(report["summary"]["proof_classes_unmeasured"], 1)

    def test_missing_observation_without_refusal_is_unmeasured(self):
        obs = copy.deepcopy(self.observation)
        obs["proof_classes"]["lost_settlement_ack_with_active_peer"][
            "reconciliation_replay_count"
        ] = None
        report = verifier.assess(obs, self.criteria)
        self.assertEqual(report["status"], "unmeasured")
        self.assertIn(
            "RECONCILIATION_REPLAY_COUNT_UNMEASURED",
            report["proof_classes"]["lost_settlement_ack_with_active_peer"]["unmeasured"],
        )

    def test_strict_type_and_schema_rejections(self):
        bad_bool_as_int = copy.deepcopy(self.observation)
        bad_bool_as_int["proof_classes"]["concurrent_reservation_exhaustion"][
            "workers_competing"
        ] = True
        with self.assertRaises(verifier.InputError) as ctx:
            verifier.assess(bad_bool_as_int, self.criteria)
        self.assertEqual(ctx.exception.code, "OBSERVATION_VALUE_INVALID")

        bad_float_minor_unit = copy.deepcopy(self.observation)
        bad_float_minor_unit["proof_classes"]["concurrent_reservation_exhaustion"][
            "final_ledger_state"
        ]["reserved_exposure"] = 600.0
        with self.assertRaises(verifier.InputError) as ctx:
            verifier.assess(bad_float_minor_unit, self.criteria)
        self.assertEqual(ctx.exception.code, "OBSERVATION_LEDGER_STATE_INVALID")

        bad_extra_field = copy.deepcopy(self.observation)
        bad_extra_field["proof_classes"]["single_counted_child_allocation"]["extra"] = 1
        with self.assertRaises(verifier.InputError) as ctx:
            verifier.assess(bad_extra_field, self.criteria)
        self.assertEqual(ctx.exception.code, "OBSERVATION_FIELDS_INVALID")

        bad_criteria = copy.deepcopy(self.criteria)
        bad_criteria["spec_source"] = "../outside.md"
        with self.assertRaises(verifier.InputError) as ctx:
            verifier.assess(self.observation, bad_criteria)
        self.assertEqual(ctx.exception.code, "CRITERIA_VALUE_INVALID")

    def test_cli_exit_codes_zero_two_three_and_input_hardening(self):
        # Exit code 0 on reference scenarios fixture.
        proc_ok = subprocess.run(
            [
                sys.executable,
                str(SCRIPT),
                "--criteria",
                str(EXAMPLES / "criteria.json"),
                "--observation",
                str(EXAMPLES / "reference-scenarios.json"),
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc_ok.returncode, 0)
        ok_report = json.loads(proc_ok.stdout)
        self.assertEqual(ok_report["status"], "satisfied")
        self.assertIs(ok_report["roadmap_promotion_authorized"], False)
        self.assertEqual(
            ok_report["not_assessed"],
            [
                "live_postgresql_16_execution",
                "integrated_r1_r2_r3_runtime",
                "os_db_crash_recovery",
            ],
        )

    def test_cli_audited_muneral_5668399a_fixture_matches_expected_verdict(self):
        expected = load_json(EXAMPLES / "expected-5668399a-verdict.json")
        proc = subprocess.run(
            [
                sys.executable,
                str(SCRIPT),
                "--criteria",
                str(EXAMPLES / "criteria.json"),
                "--observation",
                str(EXAMPLES / "muneral-5668399a-audit.json"),
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0)
        report = json.loads(proc.stdout)
        self.assertEqual(report, expected)
        self.assertEqual(report["status"], "satisfied")
        self.assertEqual(report["execution_mode"], "component_harness")
        self.assertEqual(report["ledger_implementation"], "muneral-budget-ledger-service-5668399a")
        self.assertEqual(report["summary"]["proof_classes_satisfied"], 5)
        self.assertEqual(report["summary"]["proof_classes_refused"], 0)
        self.assertEqual(report["summary"]["proof_classes_unmeasured"], 0)
        self.assertIs(report["roadmap_promotion_authorized"], False)
        self.assertEqual(
            report["not_assessed"],
            [
                "live_postgresql_16_execution",
                "integrated_r1_r2_r3_runtime",
                "os_db_crash_recovery",
            ],
        )

    def test_cli_negative_and_input_hardening_exit_codes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)

            # Exit code 2 on refused observation (double-counted child spend).
            obs_ref = copy.deepcopy(self.observation)
            obs_ref["proof_classes"]["single_counted_child_allocation"]["parent_state"][
                "settled_spend"
            ] = 550
            ref_path = root / "refused.json"
            ref_path.write_text(json.dumps(obs_ref), encoding="utf-8")
            proc_ref = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT),
                    "--criteria",
                    str(EXAMPLES / "criteria.json"),
                    "--observation",
                    str(ref_path),
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc_ref.returncode, 2)
            self.assertEqual(json.loads(proc_ref.stdout)["status"], "refused")

            # Exit code 3 on unmeasured observation.
            obs_unm = copy.deepcopy(self.observation)
            obs_unm["proof_classes"]["concurrent_reservation_exhaustion"][
                "barrier_synchronized"
            ] = None
            unm_path = root / "unmeasured.json"
            unm_path.write_text(json.dumps(obs_unm), encoding="utf-8")
            proc_unm = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT),
                    "--criteria",
                    str(EXAMPLES / "criteria.json"),
                    "--observation",
                    str(unm_path),
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc_unm.returncode, 3)
            self.assertEqual(json.loads(proc_unm.stdout)["status"], "unmeasured")

            # Exit code 3 on duplicate JSON keys.
            dup_path = root / "dup.json"
            dup_path.write_text('{"version": 1, "version": 1}', encoding="utf-8")
            proc_dup = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT),
                    "--criteria",
                    str(EXAMPLES / "criteria.json"),
                    "--observation",
                    str(dup_path),
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc_dup.returncode, 3)
            self.assertEqual(json.loads(proc_dup.stdout)["input_failure"], "DUPLICATE_JSON_KEY")

            # Exit code 3 on nonfinite JSON constant (NaN).
            nan_path = root / "nan.json"
            nan_path.write_text('{"version": NaN}', encoding="utf-8")
            proc_nan = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT),
                    "--criteria",
                    str(EXAMPLES / "criteria.json"),
                    "--observation",
                    str(nan_path),
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc_nan.returncode, 3)
            self.assertEqual(json.loads(proc_nan.stdout)["input_failure"], "NONFINITE_JSON_VALUE")

            # Exit code 3 on symlink input.
            link_path = root / "obs-link.json"
            link_path.symlink_to(EXAMPLES / "reference-scenarios.json")
            proc_link = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT),
                    "--criteria",
                    str(EXAMPLES / "criteria.json"),
                    "--observation",
                    str(link_path),
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc_link.returncode, 3)
            self.assertEqual(
                json.loads(proc_link.stdout)["input_failure"],
                "SYMLINK_OR_UNREADABLE_INPUT",
            )


if __name__ == "__main__":
    unittest.main()
