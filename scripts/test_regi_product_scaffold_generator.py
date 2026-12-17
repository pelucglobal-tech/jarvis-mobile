import csv
import json
import tempfile
import unittest
from pathlib import Path
from scripts.regi_product_scaffold_generator import generate_scaffolds

class ProductScaffoldGeneratorTests(unittest.TestCase):
    headers=["slug","title","audience","problem","outcome","format","source_notes"]
    def write(self,path,rows):
        with path.open("w",newline="",encoding="utf-8") as f:
            w=csv.DictWriter(f,fieldnames=self.headers); w.writeheader(); w.writerows(rows)
    def row(self,slug="guia-inicial"):
        return dict(zip(self.headers,[slug,"Guía inicial","personas nuevas","falta de estructura","organizar un proceso","PDF","fuentes por revisar"]))
    def test_creates_complete_scaffold_and_manifest_without_authority(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); csvp=root/"ideas.csv"; out=root/"out"
            self.write(csvp,[self.row()])
            result=generate_scaffolds(csvp,out)
            for name in ["README.md","FICHA_PRODUCTO.md","GUIA_BORRADOR.md","MUESTRA_BORRADOR.md","REVISION_CALIDAD.md"]:
                self.assertTrue((out/"guia-inicial"/name).is_file())
            self.assertTrue((out/"guia-inicial"/"PLAN_VALIDACION.md").is_file())
            guide=(out/"guia-inicial"/"GUIA_BORRADOR.md").read_text(encoding="utf-8")
            sample=(out/"guia-inicial"/"MUESTRA_BORRADOR.md").read_text(encoding="utf-8")
            self.assertIn("Módulo 1. Diagnóstico inicial", guide)
            self.assertIn("Módulo 5. Mantener el resultado", guide)
            self.assertIn("Hoja rápida", sample)
            validation=(out/"guia-inicial"/"PLAN_VALIDACION.md").read_text(encoding="utf-8")
            self.assertIn("Accesibilidad móvil", validation)
            self.assertIn("No se autoriza publicación", validation)
            self.assertIn("fuentes fiables", guide)
            self.assertFalse(result["publication_authorized"])
            self.assertFalse(result["spending_authorized"])
            self.assertTrue(result["owner_approval_required"])
            self.assertEqual(json.loads((out/"GENERACION.json").read_text())["products_created"],1)
    def test_generates_multiple_products(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); p=root/"ideas.csv"; out=root/"out"
            self.write(p,[self.row("uno"),self.row("dos")])
            self.assertEqual(generate_scaffolds(p,out)["products_created"],2)
    def test_rejects_bad_slug_duplicate_and_empty_fields(self):
        for rows in [[self.row("../escape")],[self.row(),self.row()],[{**self.row(),"outcome":""}]]:
            with self.subTest(rows=rows), tempfile.TemporaryDirectory() as d:
                p=Path(d)/"ideas.csv"; self.write(p,rows)
                with self.assertRaises(ValueError): generate_scaffolds(p,Path(d)/"out")
    def test_rejects_empty_or_bad_schema(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"ideas.csv"; p.write_text("slug,title\nx,y\n")
            with self.assertRaises(ValueError): generate_scaffolds(p,Path(d)/"out")
            self.write(p,[])
            with self.assertRaises(ValueError): generate_scaffolds(p,Path(d)/"out")
    def test_never_overwrites_existing_output(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"ideas.csv"; out=Path(d)/"out"; self.write(p,[self.row()])
            out.mkdir(); marker=out/"keep"; marker.write_text("safe")
            with self.assertRaises(ValueError): generate_scaffolds(p,out)
            self.assertEqual(marker.read_text(),"safe")

if __name__=="__main__": unittest.main(verbosity=2)
