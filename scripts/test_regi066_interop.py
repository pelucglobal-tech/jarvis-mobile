from datetime import date
import copy
import os
from pathlib import Path
import shutil
import tempfile
import unittest

from regi066_interop import (
    FIXTURE_ESTIMATES, RehearsalError, capacity_input, invoke,
    run_rehearsal, verify_snapshots,
)


class InteropTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(os.environ["REGI066_SNAPSHOTS"]).absolute()
        verify_snapshots(cls.root)
        cls.reference = date(2027, 1, 2)

    def test_graph_to_inventory_real_snapshots(self):
        result = run_rehearsal(self.root, reference_date=self.reference)
        self.assertEqual(result["snapshot_files_verified_pre_and_post"], 9)
        self.assertEqual(result["proposal_order"], ["LEARN", "DOC"])
        self.assertEqual(result["deferred_capacity"], ["TRAIN"])
        self.assertEqual([j["priority"] for j in result["capacity_input"]["jobs"]], [0, 1])
        self.assertEqual(result["planned_units"], 2)
        self.assertEqual(result["capacity_jobs"][1]["remaining_units"], 1)
        self.assertEqual(result["knowledge"]["loaded_cards"], 45)
        self.assertEqual(result["knowledge"]["review_status"], "pending_review")
        self.assertEqual(result["knowledge"]["date_mode"], "explicit_reference_date")
        self.assertEqual(sum(r["criterion_met"] for r in result["experiment_results"]), 4)
        self.assertTrue(all(r["decision"] == "PENDING_HUMAN_REVIEW" for r in result["experiment_results"]))
        self.assertEqual(result["clean_inventory"]["physical_counts"], {"COINCIDE": 5})
        self.assertEqual(result["approval"], "NO_EVALUADA")
        self.assertFalse(result["quota_verified"])
        self.assertEqual((result["executed_units"], result["real_actions"], result["reservations_made"]), (0, 0, 0))

    def test_missing_and_changed_artifacts_are_not_approved(self):
        result = run_rehearsal(self.root, reference_date=self.reference, fault="absence_and_change")
        self.assertEqual(result["fault_inventory"]["physical_counts"],
                         {"AUSENTE": 1, "CAMBIADO": 1, "COINCIDE": 3})
        self.assertEqual(result["fault_inventory"]["approval"], "NO_EVALUADA")
        self.assertTrue(result["fault_inventory"]["needs_review"])

    def test_same_content_duplicate_is_flagged(self):
        result = run_rehearsal(self.root, reference_date=self.reference, fault="duplicate")
        self.assertEqual(result["fault_inventory"]["physical_counts"], {"COINCIDE": 6})
        self.assertTrue(result["fault_inventory"]["needs_review"])
        kinds = {group["kind"] for group in result["fault_inventory"]["duplicates"]}
        self.assertEqual(kinds, {"SHA_ESPERADO", "SHA_REAL"})

    def test_estimates_not_inferred_for_missing_offer(self):
        with tempfile.TemporaryDirectory() as local:
            plan = invoke(self.root, "064", "regi064_queue.py",
                          [str(self.root / "064/scripts/regi064_fixture.json")], Path(local))
        with self.assertRaisesRegex(RehearsalError, "explicit_estimate_per_proposal_required"):
            capacity_input(plan, {"LEARN": FIXTURE_ESTIMATES["LEARN"]})
        # The fixture has a genuine blocked external task; adding it to the
        # hypothetical proposal set cannot smuggle it into the capacity model.
        plan["proposed_order"] = ["EXTERNAL"]
        with self.assertRaisesRegex(RehearsalError, "ineligible_proposal"):
            capacity_input(plan, {"EXTERNAL": FIXTURE_ESTIMATES["LEARN"]})

    def test_unknown_cost_not_planned(self):
        estimates = copy.deepcopy(FIXTURE_ESTIMATES)
        estimates["LEARN"]["estimated_eur_cents"] = None
        result = run_rehearsal(self.root, reference_date=self.reference, estimates=estimates)
        self.assertEqual(result["capacity_jobs"][0]["planned_units"], 0)
        self.assertEqual(result["capacity_jobs"][0]["remaining_units"], 2)
        self.assertEqual(result["capacity_jobs"][0]["exclusion"], "cost_unknown")
        self.assertEqual(result["capacity_jobs"][1]["planned_units"], 1)
        self.assertFalse(result["quota_verified"])

    def test_snapshot_tampering_rejected_before_execution(self):
        with tempfile.TemporaryDirectory() as local:
            destination = Path(local) / "snapshots"
            shutil.copytree(self.root, destination)
            with (destination / "063/scripts/regi063_capacity.py").open("ab") as file:
                file.write(b"\n# fixture mutation\n")
            with self.assertRaisesRegex(RehearsalError, "snapshot_hash_mismatch"):
                run_rehearsal(destination, reference_date=self.reference)

    def test_replay_deterministic_with_explicit_date(self):
        first = run_rehearsal(self.root, reference_date=self.reference)
        second = run_rehearsal(self.root, reference_date=self.reference)
        self.assertEqual(first, second)


if __name__ == "__main__":
    unittest.main()
