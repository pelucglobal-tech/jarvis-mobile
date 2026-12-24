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
}
REQUIRED_SECTIONS = (
    "# Objetivo", "# Cuándo activarla", "# Entradas",
    "# Procedimiento", "# Herramientas permitidas",
    "# Prohibiciones", "# Criterios de calidad", "# Formato de salida",
)

class RegiPortableSkillTests(unittest.TestCase):
    def test_all_four_skills_exist_and_have_contract_sections(self):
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

    def test_skills_keep_external_actions_explicitly_prohibited(self):
        for folder in SKILLS:
            content = (ROOT / "regi-skills" / folder / "SKILL.md").read_text(encoding="utf-8").casefold()
            for term in ("publicar", "comprar", "contactar", "desplegar"):
                self.assertIn(term, content, f"{folder} missing guard:{term}")

if __name__ == "__main__":
    unittest.main(verbosity=2)
