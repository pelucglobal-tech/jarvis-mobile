import tempfile
import unittest
from pathlib import Path
from regi_skill_loader import load_skill, load_all_skills, SKILL_PATHS

ROOT = Path(__file__).resolve().parents[1]

class RegiSkillLoaderTests(unittest.TestCase):
    def test_loads_exactly_five_allowlisted_skills(self):
        loaded = load_all_skills()
        self.assertEqual(list(loaded), list(SKILL_PATHS))
        self.assertEqual(len(loaded), 5)
        self.assertIn("operations", loaded)
        self.assertTrue(all(item["execution_authorized"] is False for item in loaded.values()))
        self.assertTrue(all(item["external_actions"] == 0 for item in loaded.values()))

    def test_rejects_unknown_skill_name(self):
        with self.assertRaisesRegex(ValueError, "skill_name_not_allowlisted"):
            load_skill("../worker")

    def test_rejects_missing_or_incomplete_skill_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "regi-skills/coordinator").mkdir(parents=True)
            (root / SKILL_PATHS["coordinator"]).write_text("---\nname: regi-coordinator\n---\n# Objetivo\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "skill_metadata_version_invalid"):
                load_skill("coordinator", root=root)

if __name__ == "__main__":
    unittest.main(verbosity=2)
