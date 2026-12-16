from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
PRODUCT = ROOT / "products/aula-digital/kit-procesos-pequenos-negocios"


class SmallBusinessProcessKitTests(unittest.TestCase):
    def test_guide_contains_twenty_numbered_processes(self):
        guide = (PRODUCT / "GUIA_20_PROCESOS.md").read_text(encoding="utf-8")
        self.assertIn("## 20 procesos editables", guide)
        for number in range(1, 21):
            self.assertIn(f"{number}. ", guide)

    def test_guide_has_reusable_process_template_and_safety_rules(self):
        guide = (PRODUCT / "GUIA_20_PROCESOS.md").read_text(encoding="utf-8").lower()
        for phrase in ("plantilla maestra", "evidencia de finalización", "sin autorización explícita", "datos personales"):
            self.assertIn(phrase, guide)

    def test_free_sample_has_five_processes(self):
        sample = (PRODUCT / "MUESTRA_5_PROCESOS.md").read_text(encoding="utf-8")
        for heading in (
            "## 1. Registrar una consulta",
            "## 2. Preparar una respuesta frecuente",
            "## 3. Registrar una incidencia",
            "## 4. Comprobar calidad antes de entregar",
            "## 5. Resumen semanal",
        ):
            self.assertIn(heading, sample)

    def test_product_sheet_does_not_claim_validated_sales(self):
        sheet = (PRODUCT / "FICHA_PRODUCTO.md").read_text(encoding="utf-8").lower()
        self.assertIn("aún no está validada", sheet)
        self.assertIn("no hay ventas ni ingresos confirmados", sheet)
        self.assertIn("no gastar, publicar, contactar", sheet)


if __name__ == "__main__":
    unittest.main()
