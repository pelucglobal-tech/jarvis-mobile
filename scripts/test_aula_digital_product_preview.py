from pathlib import Path
import re
import unittest
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
PREVIEW = ROOT / "products/aula-digital/kit-practico-ia-v1/vista-previa/index.html"


class ProductPreviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.html = PREVIEW.read_text(encoding="utf-8")

    def test_mobile_viewport_and_spanish_language_exist(self):
        self.assertIn('<html lang="es">', self.html)
        self.assertIn('name="viewport"', self.html)

    def test_product_links_point_to_expected_draft_sources(self):
        hrefs = re.findall(r'href="([^"]+)"', self.html)
        self.assertEqual(len(hrefs), 2)
        expected = {
            "https://github.com/pelucglobal-tech/jarvis-mobile/blob/main/products/aula-digital/kit-practico-ia-v1/MUESTRA_GRATUITA_5_PLANTILLAS.md",
            "https://github.com/pelucglobal-tech/jarvis-mobile/blob/main/products/aula-digital/kit-practico-ia-v1/GUIA_25_PLANTILLAS.md",
        }
        self.assertEqual(set(hrefs), expected)
        for href in hrefs:
            parsed = urlparse(href)
            self.assertEqual(parsed.scheme, "https")
            self.assertEqual(parsed.netloc, "github.com")
            self.assertIn(parsed.path, {urlparse(url).path for url in expected})

    def test_no_forms_tracking_or_external_scripts(self):
        lowered = self.html.lower()
        self.assertNotIn("<form", lowered)
        self.assertNotIn("<script", lowered)
        self.assertNotIn("google-analytics", lowered)
        self.assertNotIn("googletagmanager", lowered)
        self.assertNotIn("facebook.net", lowered)

    def test_draft_and_no_payment_notice_is_present(self):
        self.assertIn("borrador", self.html.lower())
        self.assertIn("no procesa pagos", self.html.lower())
        self.assertIn("no realiza ventas", self.html.lower())


if __name__ == "__main__":
    unittest.main()
