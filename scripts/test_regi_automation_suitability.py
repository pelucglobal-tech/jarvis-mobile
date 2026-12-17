import tempfile
import unittest
from pathlib import Path

from scripts.regi_automation_suitability import assess, assess_file


class AutomationSuitabilityTests(unittest.TestCase):
    def row(self, **overrides):
        values = {
            "proceso": "Borrador interno",
            "repeticion_1a5": "5",
            "reglas_claras_1a5": "5",
            "entrada_digital_1a5": "5",
            "juicio_humano_1a5": "1",
            "dato_sensible_1a5": "1",
            "impacto_externo_1a5": "1",
        }
        values.update(overrides)
        return values

    def test_safe_candidate_still_requires_independent_owner_approval(self):
        result = assess(self.row())
        self.assertEqual(result["clasificacion"], "candidata_pendiente_aprobacion_propietario")

    def test_csv_cannot_self_authorize_a_task(self):
        result = assess(self.row(aprobado_propietario_si_no="si"))
        self.assertEqual(result["clasificacion"], "candidata_pendiente_aprobacion_propietario")

    def test_external_effect_blocks_automatic_execution(self):
        result = assess(self.row(impacto_externo_1a5="5"))
        self.assertEqual(result["clasificacion"], "bloqueada_para_ejecucion_automatica")

    def test_out_of_range_score_is_rejected(self):
        with self.assertRaises(ValueError):
            assess(self.row(repeticion_1a5="6"))

    def test_csv_report_is_generated_without_running_tasks(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "input.csv"
            target = Path(directory) / "report.csv"
            source.write_text(
                "proceso,repeticion_1a5,reglas_claras_1a5,entrada_digital_1a5,"
                "juicio_humano_1a5,dato_sensible_1a5,impacto_externo_1a5\n"
                "Resumen,5,5,5,1,1,1\n",
                encoding="utf-8",
            )
            results = assess_file(source, target)
            self.assertEqual(len(results), 1)
            self.assertTrue(target.exists())
            self.assertIn("candidata_pendiente_aprobacion_propietario", target.read_text(encoding="utf-8"))

    def test_existing_report_is_preserved_and_never_overwritten(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "input.csv"
            target = Path(directory) / "report.csv"
            source.write_text(
                "proceso,repeticion_1a5,reglas_claras_1a5,entrada_digital_1a5,"
                "juicio_humano_1a5,dato_sensible_1a5,impacto_externo_1a5\n"
                "Resumen,5,5,5,1,1,1\n",
                encoding="utf-8",
            )
            target.write_text("datos anteriores", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "no se sobrescribirá"):
                assess_file(source, target)
            self.assertEqual(target.read_text(encoding="utf-8"), "datos anteriores")


if __name__ == "__main__":
    unittest.main()
