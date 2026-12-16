from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
PREVIEW = ROOT / "products/aula-digital/kit-practico-ia-v1/vista-previa/index.html"


class ProductPreviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.html = PREVIEW.read_text(encoding="utf-8")

    def test_mobile_viewport_and_spanish_language_exist(self):
        self.assertIn('<html lang="es">', self.html)
        self.assertIn('name="viewport"', self.html)

    def test_product_links_resolve_inside_repository(self):
        hrefs = re.findall(r'href="([^"]+)"', self.html)
        self.assertGreaterEqual(len(hrefs), 2)
        for href in hrefs:
            self.assertFalse(href.startswith(("http://", "https://", "//", "javascript:")))
            target = (PREVIEW.parent / href).resolve()
            self.assertTrue(target.is_relative_to(ROOT.resolve()))
            self.assertTrue(target.is_file(), f"Broken product link: {href}")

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
