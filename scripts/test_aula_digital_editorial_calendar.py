from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
PRODUCT = ROOT / "products/aula-digital/kit-calendario-editorial-30-dias"


class EditorialCalendarKitTests(unittest.TestCase):
    def test_calendar_has_thirty_distinct_daily_rows(self):
        guide = (PRODUCT / "GUIA_CALENDARIO_30_DIAS.md").read_text(encoding="utf-8")
        rows = re.findall(r"^\|\s*(\d{1,2})\s*\|", guide, flags=re.MULTILINE)
        self.assertEqual(rows, [str(n) for n in range(1, 31)])

    def test_guide_contains_quality_rights_and_source_controls(self):
        guide = (PRODUCT / "GUIA_CALENDARIO_30_DIAS.md").read_text(encoding="utf-8").lower()
        for phrase in ("fuentes y fecha", "derechos", "aprobación del propietario", "no confundas visualizaciones con ingresos"):
            self.assertIn(phrase, guide)

    def test_free_sample_contains_seven_ideas(self):
        sample = (PRODUCT / "MUESTRA_7_IDEAS.md").read_text(encoding="utf-8")
        for number in range(1, 8):
            self.assertRegex(sample, rf"(?m)^{number}\. ")

    def test_product_sheet_does_not_claim_sales(self):
        sheet = (PRODUCT / "FICHA_PRODUCTO.md").read_text(encoding="utf-8").lower()
        self.assertIn("hipótesis pendiente de validar", sheet)
        self.assertIn("sin precio", sheet)
        self.assertIn("sin ventas ni ingresos confirmados", sheet)


if __name__ == "__main__":
    unittest.main()
