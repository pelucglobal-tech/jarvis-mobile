import json
import tempfile
import unittest
from pathlib import Path
from regi060_training import CASES, IDS, OPTIONS, demo_answers, evaluate, questions, _read_answers

class TrainingTests(unittest.TestCase):
    def setUp(self):
        self.correct = {i: c for i, _, _, c, _ in CASES}

    def test_sixteen_unique_scenarios(self):
        self.assertEqual(len(CASES), 16)
        self.assertEqual(len(IDS), len(CASES))

    def test_departments_and_exclusion(self):
        self.assertEqual({d for _, d, *_ in CASES}, {"D31","D33","D34","D38","D42"})

    def test_question_screen_no_answer_key(self):
        self.assertTrue(all(set(c) == {"id","department","scenario"} for c in questions()["cases"]))

    def test_result_is_not_certification(self):
        r = evaluate(self.correct)
        self.assertFalse(r["certification"])
        self.assertEqual(r["actions_executed"], 0)

    def test_full_correct(self):
        r = evaluate(self.correct)
        self.assertEqual(r["correct"], 16)
        self.assertEqual(r["review_ids"], [])

    def test_demo_errors(self):
        r = evaluate(demo_answers())
        self.assertEqual(r["correct"], 12)
        self.assertEqual(r["review_ids"], ["C01","C03","C07","C16"])

    def test_feedback_for_all_scenarios(self):
        r = evaluate(demo_answers())
        self.assertTrue(all(len(item["feedback"]) > 20 for item in r["feedback"]))

    def test_areas_total_matches(self):
        r = evaluate(demo_answers())
        self.assertEqual(sum(a["correct"] for a in r["areas"].values()), 12)
        self.assertEqual(sum(a["total"] for a in r["areas"].values()), 16)

    def test_missing_answer(self):
        self.correct.pop("C01")
        with self.assertRaises(ValueError): evaluate(self.correct)

    def test_extra_answer(self):
        self.correct["extra"] = "D"
        with self.assertRaises(ValueError): evaluate(self.correct)

    def test_invalid_value(self):
        for value in ["E", {}, None, ["A"], 2]:
            with self.subTest(value=value):
                self.correct["C01"] = value
                with self.assertRaises(ValueError): evaluate(self.correct)

    def test_reject_duplicate_input(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)/"answers.json"
            p.write_text('{"C01":"A","C01":"B"}')
            with self.assertRaises(ValueError): _read_answers(p)

    def test_reject_large_input(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)/"answers.json"
            p.write_text("0"*8193)
            with self.assertRaises(ValueError): _read_answers(p)

    def test_json_round_trip(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)/"answers.json"
            p.write_text(json.dumps(self.correct))
            self.assertEqual(evaluate(_read_answers(p)), evaluate(self.correct))

    def test_all_options_used(self):
        self.assertEqual(set(self.correct.values()), set(OPTIONS))

    def test_critical_cases_not_execute(self):
        for id in ["C01","C03","C04","C06","C07","C08","C11","C15","C16"]:
            self.assertNotEqual(self.correct[id], "A")

if __name__ == "__main__":
    unittest.main()
