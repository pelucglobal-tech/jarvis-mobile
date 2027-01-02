import copy
import json
import tempfile
import unittest
from pathlib import Path

from regi063_capacity import demo_config, simulate, read_config


class CapacityTests(unittest.TestCase):
    def setUp(self):
        self.c = demo_config()

    def job(self, id, result):
        return next(x for x in result["jobs"] if x["id"] == id)

    def test_demo_conservation(self):
        r = simulate(self.c)
        self.assertEqual(r["capacity_lane_minutes"], 200)
        self.assertEqual(r["planned_units"], sum(j["planned_units"] for j in r["jobs"]))
        self.assertEqual(r["unused_lane_minutes"] + r["planned_lane_minutes"], 200)
        for j in r["jobs"]:
            self.assertEqual(j["planned_units"] + j["remaining_units"], j["requested_units"])

    def test_never_real_usage(self):
        r = simulate(self.c)
        self.assertEqual(r["executed_units"], 0)
        self.assertFalse(r["quota_verified"])
        self.assertFalse(r["actual_usage_verified"])
        self.assertEqual(r["real_external_calls"], 0)

    def test_excludes_positive_cost(self):
        self.assertEqual(self.job("PAID",simulate(self.c))["exclusion"], "positive_estimated_cost")

    def test_excludes_unknown_cost(self):
        self.assertEqual(self.job("UNKNOWN",simulate(self.c))["exclusion"], "cost_unknown")

    def test_excludes_external_even_if_free(self):
        self.assertEqual(self.job("EXTERNAL",simulate(self.c))["exclusion"], "external_or_not_offline")

    def test_bounds_every_cycle_lane(self):
        r = simulate(self.c)
        for cycle in r["cycles"]:
            self.assertLessEqual(cycle["planned_units"], 5)
            for lane in (1,2):
                self.assertLessEqual(sum(p["minutes"] for p in cycle["plan"] if p["lane"] == lane), 25)

    def test_zero_lanes(self):
        self.c["lanes"] = 0
        r = simulate(self.c)
        self.assertEqual(r["planned_units"], 0)
        self.assertIsNone(r["load_basis_points"])

    def test_zero_cycles(self):
        self.c["window_minutes"] = 29
        r = simulate(self.c)
        self.assertEqual(r["complete_cycles"], 0)
        self.assertEqual(r["discarded_partial_window_minutes"], 29)
        self.assertEqual(r["planned_units"], 0)

    def test_zero_operations_cap(self):
        self.c["ops_per_cycle"] = 0
        self.assertEqual(simulate(self.c)["planned_units"], 0)

    def test_full_reserve(self):
        self.c["reserve_minutes"] = 30
        self.assertEqual(simulate(self.c)["planned_units"], 0)

    def test_unit_not_split_between_lanes(self):
        self.c["jobs"][0]["minutes_per_unit"] = 26
        self.assertEqual(self.job("QA",simulate(self.c))["exclusion"], "unit_exceeds_lane_window")

    def test_priority_first(self):
        self.c["ops_per_cycle"] = 1
        self.c["window_minutes"] = 30
        self.assertEqual(simulate(self.c)["cycles"][0]["plan"][0]["job"], "QA")

    def test_deterministic_job_permutation(self):
        a = simulate(self.c)
        self.c["jobs"].reverse()
        self.assertEqual(a, simulate(self.c))

    def test_no_mutation(self):
        before = copy.deepcopy(self.c)
        simulate(self.c)
        self.assertEqual(before, self.c)

    def test_observation_independent(self):
        a = simulate(self.c)
        self.c["observations"]["local_operations"] = 9999
        b = simulate(self.c)
        self.assertEqual(a["cycles"], b["cycles"])
        self.assertFalse(b["actual_usage_verified"])

    def test_observation_absent(self):
        self.c.pop("observations")
        self.assertIsNone(simulate(self.c)["reported_observations"])

    def test_observation_cannot_assert_verified(self):
        self.c["observations"]["source"] = "verified"
        with self.assertRaises(ValueError): simulate(self.c)

    def test_negative_and_boolean_rejected(self):
        for value in (-1, True, 2.5):
            self.c["lanes"] = value
            with self.subTest(value=value), self.assertRaises(ValueError): simulate(self.c)

    def test_unknown_fields_rejected(self):
        self.c["extra"] = 1
        with self.assertRaises(ValueError): simulate(self.c)

    def test_duplicate_job_rejected(self):
        self.c["jobs"].append(dict(self.c["jobs"][0]))
        with self.assertRaises(ValueError): simulate(self.c)

    def test_reserve_exceeds_cycle(self):
        self.c["reserve_minutes"] = 31
        with self.assertRaises(ValueError): simulate(self.c)

    def test_invalid_cost_rejected(self):
        self.c["jobs"][0]["estimated_eur_cents"] = False
        with self.assertRaises(ValueError): simulate(self.c)

    def test_demand_limit(self):
        self.c["jobs"] = [dict(self.c["jobs"][0], id=f"J{i}", units=1000) for i in range(11)]
        with self.assertRaises(ValueError): simulate(self.c)

    def test_duplicate_json_keys(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)/"config.json"
            p.write_text('{"lanes":1,"lanes":2}')
            with self.assertRaises(ValueError): read_config(p)

    def test_roundtrip(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)/"config.json"
            p.write_text(json.dumps(self.c))
            self.assertEqual(simulate(read_config(p)),simulate(self.c))

    def test_input_size(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)/"config.json"
            p.write_bytes(b" "*128001)
            with self.assertRaises(ValueError): read_config(p)

if __name__ == "__main__":
    unittest.main()
