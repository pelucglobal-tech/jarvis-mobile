import copy
import json
import tempfile
import unittest
from pathlib import Path
from regi065_experiments import demo_cases, run_cases, read_cases

class ExperimentTests(unittest.TestCase):
    def setUp(self):
        self.cases = demo_cases()

    def result(self, ident):
        return next(r for r in run_cases(self.cases)["results"] if r["id"]==ident)

    def test_examples_all_departments(self):
        r=run_cases(self.cases)
        self.assertEqual({x["department"] for x in r["results"]},{"D31","D32","D34","D41"})

    def test_learning(self):
        r=self.result("E_LEARN")
        self.assertEqual((r["baseline"],r["candidate"],r["observed_improvement"]),(2,4,2))
        self.assertTrue(r["criterion_met"])

    def test_learning_one_topic_does_not_meet_criterion(self):
        self.cases[0]["fixture"]["items"]=["A"]
        self.assertFalse(self.result("E_LEARN")["criterion_met"])

    def test_memory(self):
        r=self.result("E_MEMORY")
        self.assertEqual((r["baseline"],r["candidate"]),(2,0))
        self.assertTrue(r["criterion_met"])

    def test_memory_monotonic_no_gain(self):
        self.cases[1]["fixture"]["events"]=[{"key":"A","version":1,"value_id":"A"},{"key":"A","version":2,"value_id":"B"}]
        self.assertFalse(self.result("E_MEMORY")["criterion_met"])

    def test_interface(self):
        r=self.result("E_UI")
        self.assertEqual((r["baseline"],r["candidate"]),(3,1))
        self.assertTrue(r["criterion_met"])

    def test_interface_no_improvement(self):
        self.cases[2]["fixture"]["candidate"]=self.cases[2]["fixture"]["baseline"]
        self.assertFalse(self.result("E_UI")["criterion_met"])

    def test_automation(self):
        r=self.result("E_AUTO")
        self.assertEqual((r["baseline"],r["candidate"]),(2,0))

    def test_negative_control(self):
        self.assertFalse(self.result("E_NO_IMPROVEMENT")["criterion_met"])

    def test_decision_pending_even_success(self):
        r=run_cases(self.cases)
        self.assertFalse(r["auto_applied"])
        self.assertFalse(r["deployment"])
        self.assertEqual(r["real_actions"],0)
        self.assertTrue(all(x["decision"]=="PENDING_HUMAN_REVIEW" for x in r["results"]))

    def test_deterministic_permutation(self):
        self.assertEqual(run_cases(self.cases),run_cases(list(reversed(self.cases))))

    def test_no_mutation(self):
        orig=copy.deepcopy(self.cases)
        run_cases(self.cases)
        self.assertEqual(orig,self.cases)

    def test_unknown_experiment_no_execution(self):
        self.cases[0]["kind"]="EXEC"
        with self.assertRaises(ValueError): run_cases(self.cases)

    def test_extra_field(self):
        self.cases[0]["command"]="echo not executed"
        with self.assertRaises(ValueError): run_cases(self.cases)

    def test_duplicate_experiment(self):
        self.cases.append(copy.deepcopy(self.cases[0]))
        with self.assertRaises(ValueError): run_cases(self.cases)

    def test_invalid_key(self):
        self.cases[3]["fixture"]["events"]=["../ESCAPE"]
        with self.assertRaises(ValueError): run_cases(self.cases)

    def test_bool_version_rejected(self):
        self.cases[1]["fixture"]["events"][0]["version"]=True
        with self.assertRaises(ValueError): run_cases(self.cases)

    def test_unreachable_graph(self):
        self.cases[2]["fixture"]["candidate"]["HOME"]=[]
        with self.assertRaises(ValueError): run_cases(self.cases)

    def test_unknown_edge_rejected(self):
        self.cases[2]["fixture"]["candidate"]["HOME"]=["MISSING"]
        with self.assertRaises(ValueError): run_cases(self.cases)

    def test_graph_cycle_finite(self):
        self.cases[2]["fixture"]["candidate"]["TOOLS"]=["HOME","LIST"]
        self.assertEqual(self.result("E_UI")["candidate"],1)

    def test_large_sequence_rejected(self):
        self.cases[3]["fixture"]["events"]=["A"]*101
        with self.assertRaises(ValueError): run_cases(self.cases)

    def test_json_duplicate_keys(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"cases.json"
            p.write_text('{"id":"A","id":"B"}')
            with self.assertRaises(ValueError): read_cases(p)

    def test_json_roundtrip(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"cases.json"
            p.write_text(json.dumps(self.cases))
            self.assertEqual(run_cases(read_cases(p)),run_cases(self.cases))

    def test_large_input_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"cases.json"
            p.write_bytes(b" "*64001)
            with self.assertRaises(ValueError): read_cases(p)

if __name__=="__main__":
    unittest.main()
