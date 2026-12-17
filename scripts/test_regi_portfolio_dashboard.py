import csv
import json
import tempfile
import unittest
from pathlib import Path
from scripts.regi_portfolio_dashboard import build_dashboard

class PortfolioDashboardTests(unittest.TestCase):
    def write_csv(self, path, headers, rows):
        with path.open("w", newline="", encoding="utf-8") as handle:
            writer=csv.DictWriter(handle, fieldnames=headers)
            writer.writeheader(); writer.writerows(rows)

    def test_consolidates_catalog_and_plan_without_authorizing(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp); cat=root/"cat.csv"; plan=root/"plan.csv"; out=root/"out.json"
            self.write_csv(cat,["product","readiness","publication_authorized"],[
                {"product":"kit-a","readiness":"listo_para_revision_humana","publication_authorized":"no"},
                {"product":"kit-b","readiness":"documentacion_incompleta","publication_authorized":"no"}])
            self.write_csv(plan,["id","idea","prioridad","estado"],[
                {"id":"1","idea":"Mejorar muestra","prioridad":"alta","estado":"pendiente_revision"}])
            result=build_dashboard(cat,plan,out)
            self.assertEqual(result["catalog"]["documentation_incomplete"],1)
            self.assertEqual(result["production"]["priority_counts"]["alta"],1)
            self.assertFalse(result["publication_authorized"])
            self.assertFalse(result["spending_authorized"])
            self.assertFalse(result["sales_forecast"])

    def test_adds_economic_and_volume_warnings(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp); cat=root/"cat.csv"; plan=root/"plan.csv"
            econ=root/"econ.json"; volume=root/"volume.json"; out=root/"out.json"
            self.write_csv(cat,["product","readiness","publication_authorized"],[])
            self.write_csv(plan,["id","idea","prioridad","estado"],[])
            econ.write_text(json.dumps({"scenarios":[{"product":"kit","unit_economics_positive":False}]}))
            volume.write_text(json.dumps({"scenario_count":2,"products":[{"product":"kit","scenarios":[{"covers_fixed_costs":False}]}]}))
            result=build_dashboard(cat,plan,out,econ,volume)
            self.assertEqual(result["economics"]["products_with_non_positive_contribution"],["kit"])
            self.assertEqual(result["volume_sensitivity"]["products_not_covering_fixed_costs_in_any_scenario"],["kit"])
            self.assertEqual(len(result["blockers"]),2)

    def test_rejects_bad_schema_and_existing_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp); cat=root/"cat.csv"; plan=root/"plan.csv"; out=root/"out.json"
            cat.write_text("product\nkit\n",encoding="utf-8")
            self.write_csv(plan,["id","idea","prioridad","estado"],[])
            with self.assertRaises(ValueError):
                build_dashboard(cat,plan,out)
            self.write_csv(cat,["product","readiness","publication_authorized"],[])
            out.write_text("{}",encoding="utf-8")
            with self.assertRaises(ValueError):
                build_dashboard(cat,plan,out)

    def test_rejects_non_object_json(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp); cat=root/"cat.csv"; plan=root/"plan.csv"
            econ=root/"econ.json"; out=root/"out.json"
            self.write_csv(cat,["product","readiness","publication_authorized"],[])
            self.write_csv(plan,["id","idea","prioridad","estado"],[])
            econ.write_text("[]",encoding="utf-8")
            with self.assertRaises(ValueError):
                build_dashboard(cat,plan,out,econ)

if __name__ == "__main__":
    unittest.main(verbosity=2)
