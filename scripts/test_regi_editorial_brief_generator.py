import csv
import tempfile
import unittest
from pathlib import Path

from scripts.regi_editorial_brief_generator import build_brief, generate


class EditorialBriefGeneratorTests(unittest.TestCase):
    def row(self, **overrides):
        values = {
            "dia": "1",
            "pilar": "Enseñar",
            "idea": "Explicar una idea con un ejemplo verificable",
            "audiencia": "Personas que empiezan",
            "objetivo": "Facilitar comprensión",
            "fuentes": "Documentación oficial",
        }
        values.update(overrides)
        return values

    def test_brief_is_review_draft_not_publication(self):
        brief = build_brief(self.row())
        self.assertIn("borrador automático", brief)
        self.assertIn("aprobación expresa del propietario", brief)
        self.assertIn("No programa, publica, envía", brief)

    def test_missing_fields_are_rejected(self):
        with self.assertRaises(ValueError):
            build_brief(self.row(fuentes=""))

    def test_sensitive_credentials_are_rejected(self):
        with self.assertRaises(ValueError):
            build_brief(self.row(idea="Incluir password de la cuenta"))

    def test_invalid_day_is_rejected(self):
        with self.assertRaises(ValueError):
            build_brief(self.row(dia="0"))

    def test_csv_batch_creates_separate_briefs(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = root / "ideas.csv"
            target = root / "briefs"
            with source.open("w", newline="", encoding="utf-8") as handle:
                writer = csv.DictWriter(handle, fieldnames=["dia", "pilar", "idea", "audiencia", "objetivo", "fuentes"])
                writer.writeheader()
                writer.writerow(self.row())
                writer.writerow(self.row(dia="2", idea="Resolver otra duda"))
            files = generate(source, target)
            self.assertEqual(files, ["dia-001.md", "dia-002.md"])
            self.assertTrue((target / "dia-001.md").exists())

    def test_existing_brief_is_never_overwritten(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = root / "ideas.csv"
            target = root / "briefs"
            target.mkdir()
            (target / "dia-001.md").write_text("conservar", encoding="utf-8")
            with source.open("w", newline="", encoding="utf-8") as handle:
                writer = csv.DictWriter(handle, fieldnames=["dia", "pilar", "idea", "audiencia", "objetivo", "fuentes"])
                writer.writeheader()
                writer.writerow(self.row())
            with self.assertRaises(ValueError):
                generate(source, target)
            self.assertEqual((target / "dia-001.md").read_text(encoding="utf-8"), "conservar")


if __name__ == "__main__":
    unittest.main()
