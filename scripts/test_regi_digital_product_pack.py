import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PRODUCTS = {
    "kit-practico-ia-v1": (
        "GUIA_25_PLANTILLAS.md", "MUESTRA_GRATUITA_5_PLANTILLAS.md",
        "FICHA_PRODUCTO_Y_VALIDACION.md",
    ),
    "kit-calendario-editorial-30-dias": (
        "GUIA_CALENDARIO_30_DIAS.md", "MUESTRA_7_IDEAS.md",
        "FICHA_PRODUCTO.md", "IDEAS_EJEMPLO.csv",
    ),
    "kit-procesos-pequenos-negocios": (
        "GUIA_20_PROCESOS.md", "MUESTRA_5_PROCESOS.md",
        "FICHA_PRODUCTO.md", "MATRIZ_PRIORIZACION_AUTOMATIZACION.csv",
    ),
}

class AulaDigitalProductPackTests(unittest.TestCase):
    def test_catalogue_and_all_three_product_packs_are_present_and_readable(self):
        catalogue = ROOT / "products/aula-digital/README.md"
        self.assertTrue(catalogue.is_file())
        self.assertIn("no están publicados", catalogue.read_text(encoding="utf-8"))
        for product, files in PRODUCTS.items():
            folder = ROOT / "products/aula-digital" / product
            for filename in files:
                path = folder / filename
                self.assertTrue(path.is_file(), f"missing:{product}/{filename}")
                self.assertTrue(path.read_text(encoding="utf-8").strip(), f"empty:{path}")

    def test_catalogue_links_only_to_existing_deliverables(self):
        catalogue = (ROOT / "products/aula-digital/README.md").read_text(encoding="utf-8")
        for product, files in PRODUCTS.items():
            for filename in files:
                self.assertTrue((ROOT / "products/aula-digital" / product / filename).is_file())
                self.assertIn(filename, catalogue)

    def test_no_sales_or_publication_are_enabled_by_the_catalogue(self):
        catalogue = (ROOT / "products/aula-digital/README.md").read_text(encoding="utf-8").casefold()
        for phrase in ("no se publica", "no se publica, vende", "presupuesto inicial: 0 €",
                       "decisión final corresponde al propietario"):
            self.assertIn(phrase, catalogue)

if __name__ == "__main__":
    unittest.main()
