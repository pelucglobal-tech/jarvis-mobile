import csv
import tempfile
import unittest
from pathlib import Path

from scripts.regi_production_planner import build_plan, rate


class ProductionPlannerTests(unittest.TestCase):
    def row(self, **overrides):
        row = {"id": "idea-1", "idea": "Crear una guía reutilizable", "impacto": "5",
               "reutilizacion": "4", "esfuerzo": "2", "riesgo": "1"}
        row.update(overrides)
        return row

    def test_high_value_reuse_scores_ahead(self):
        high = rate(self.row())
        low = rate(self.row(impacto="1", reutilizacion="1", esfuerzo="5", riesgo="5"))
        self.assertGreater(high[0], low[0])
        self.assertEqual(high[1], "alta")

    def test_rating_out_of_range_is_rejected(self):
        with self.assertRaises(ValueError):
            rate(self.row(riesgo="0"))

    def test_missing_rating_is_rejected(self):
        with self.assertRaises(ValueError):
            rate(self.row(esfuerzo=""))

    def test_batch_is_sorted_and_waits_for_review(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source, output = root / "ideas.csv", root / "plan.csv"
            fields = ["id", "idea", "impacto", "reutilizacion", "esfuerzo", "riesgo"]
            with source.open("w", newline="", encoding="utf-8") as handle:
                writer = csv.DictWriter(handle, fieldnames=fields)
                writer.writeheader()
                writer.writerow(self.row(id="baja", impacto="1", reutilizacion="1", esfuerzo="5", riesgo="5"))
                writer.writerow(self.row(id="alta", idea="Desarrollar un recurso distinto"))
            rows = build_plan(source, output)
            self.assertEqual(rows[0]["id"], "alta")
            self.assertTrue(all(row["estado"] == "pendiente_revision" for row in rows))

    def test_duplicate_ideas_are_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source, output = root / "ideas.csv", root / "plan.csv"
            fields = ["id", "idea", "impacto", "reutilizacion", "esfuerzo", "riesgo"]
            with source.open("w", newline="", encoding="utf-8") as handle:
                writer = csv.DictWriter(handle, fieldnames=fields)
                writer.writeheader()
                writer.writerow(self.row())
                writer.writerow(self.row(id="idea-2", idea="  CREAR   UNA GUÍA REUTILIZABLE "))
            with self.assertRaises(ValueError):
                build_plan(source, output)

    def test_existing_report_is_not_overwritten(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source, output = root / "ideas.csv", root / "plan.csv"
            fields = ["id", "idea", "impacto", "reutilizacion", "esfuerzo", "riesgo"]
            with source.open("w", newline="", encoding="utf-8") as handle:
                writer = csv.DictWriter(handle, fieldnames=fields)
                writer.writeheader()
                writer.writerow(self.row())
            output.write_text("keep", encoding="utf-8")
            with self.assertRaises(ValueError):
                build_plan(source, output)
            self.assertEqual(output.read_text(encoding="utf-8"), "keep")


if __name__ == "__main__":
    unittest.main()
