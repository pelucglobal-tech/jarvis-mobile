#!/usr/bin/env python3
"""Offline contract tests for portable REGI Agent Skills."""
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
SKILLS = {
    "coordinator": "regi-coordinator",
    "researcher": "regi-researcher",
    "content": "regi-content",
    "quality": "regi-quality",
    "operations": "regi-operations",
}
REQUIRED_SECTIONS = (
    "# Objetivo", "# Cuándo activarla", "# Entradas",
    "# Procedimiento", "# Herramientas permitidas",
    "# Prohibiciones", "# Criterios de calidad", "# Formato de salida",
)

class RegiPortableSkillTests(unittest.TestCase):
    def test_all_five_skills_exist_and_have_contract_sections(self):
        for folder, name in SKILLS.items():
            with self.subTest(skill=folder):
                path = ROOT / "regi-skills" / folder / "SKILL.md"
                self.assertTrue(path.is_file(), f"missing:{path}")
                content = path.read_text(encoding="utf-8")
                self.assertTrue(content.startswith("---\n"))
                frontmatter = content.split("---\n", 2)[1]
                self.assertRegex(frontmatter, rf"(?m)^name: {re.escape(name)}$")
                self.assertRegex(frontmatter, r"(?m)^version: 1$")
                for section in REQUIRED_SECTIONS:
                    self.assertIn(section, content)
                self.assertIn("0 €", content)
                self.assertIn("No ", content)

    def test_coordinator_and_quality_include_semantic_review_handoff_contract(self):
        coordinator = (ROOT / "regi-skills" / "coordinator" / "SKILL.md").read_text(encoding="utf-8")
        quality = (ROOT / "regi-skills" / "quality" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("revisor independiente", coordinator)
        self.assertIn("alternativa offline de coste cero", coordinator)
        self.assertIn("revisión semántica", quality)
        self.assertIn("huella de la versión", quality)
        self.assertIn("pruebas deterministas", quality)

    def test_research_content_and_quality_have_aula_and_quota_contracts(self):
        researcher = (ROOT / "regi-skills" / "researcher" / "SKILL.md").read_text(encoding="utf-8")
        content = (ROOT / "regi-skills" / "content" / "SKILL.md").read_text(encoding="utf-8")
        quality = (ROOT / "regi-skills" / "quality" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("consumo real de la cuenta", researcher)
        self.assertIn("no afirmes que existe saldo gratuito disponible", researcher)
        self.assertIn("tres adaptaciones breves", content)
        self.assertIn("solución explicada", content)
        self.assertIn("correspondencia entre afirmaciones y fuentes", quality)

    def test_skills_keep_external_actions_explicitly_prohibited(self):
        for folder in SKILLS:
            content = (ROOT / "regi-skills" / folder / "SKILL.md").read_text(encoding="utf-8").casefold()
            for term in ("publicar", "comprar", "contactar", "desplegar"):
                self.assertIn(term, content, f"{folder} missing guard:{term}")

if __name__ == "__main__":
    unittest.main(verbosity=2)
