import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PRODUCT = ROOT / "products/aula-digital/kit-practico-ia-v1"


class AulaDigitalProductTests(unittest.TestCase):
    def test_full_guide_contains_25_numbered_templates(self):
        content = (PRODUCT / "GUIA_25_PLANTILLAS.md").read_text(encoding="utf-8")
        numbers = re.findall(r"^### (\d+)\.", content, flags=re.MULTILINE)
        self.assertEqual(numbers, [str(n) for n in range(1, 26)])

    def test_free_sample_contains_five_templates(self):
        content = (PRODUCT / "MUESTRA_GRATUITA_5_PLANTILLAS.md").read_text(encoding="utf-8")
        numbers = re.findall(r"^### (\d+)\.", content, flags=re.MULTILINE)
        self.assertEqual(numbers, [str(n) for n in range(1, 6)])

    def test_commercial_sheet_does_not_claim_guaranteed_income(self):
        content = (PRODUCT / "FICHA_PRODUCTO_Y_VALIDACION.md").read_text(encoding="utf-8").lower()
        self.assertIn("no inventar testimonios", content)
        self.assertIn("no existe autorización de venta", content)
        self.assertIn("ingreso neto efectivamente cobrado", content)

    def test_product_contains_privacy_and_verification_guidance(self):
        content = (PRODUCT / "GUIA_25_PLANTILLAS.md").read_text(encoding="utf-8").lower()
        for phrase in ("contraseñas", "comprueba los datos", "derechos de autor", "no garantiza"):
            self.assertIn(phrase, content)

    def test_no_external_action_or_sale_is_authorized(self):
        content = (PRODUCT / "FICHA_PRODUCTO_Y_VALIDACION.md").read_text(encoding="utf-8").lower()
        self.assertIn("no publicado", content)
        self.assertIn("sin autorización expresa", content)


if __name__ == "__main__":
    unittest.main()
