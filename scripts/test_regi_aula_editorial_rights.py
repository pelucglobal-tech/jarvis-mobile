"""Unit tests for conservative Aula Digital editorial/rights preflight."""
import tempfile
import unittest
from pathlib import Path

from regi_aula_editorial_rights import audit_item


class EditorialRightsTests(unittest.TestCase):
    def test_missing_sources_and_asset_register_block_both_reviews(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "script.md").write_text("La IA puede ayudar, pero revisa el resultado.", encoding="utf-8")
            item = {"id": "AULA-TEST", "title": "Prueba", "source": "script.md"}
            result = audit_item(item, root)
        self.assertEqual(result["factual_review"]["status"], "blocked_missing_claim_sources")
        self.assertEqual(result["rights_review"]["status"], "blocked_missing_asset_register")
        self.assertFalse(result["publish_authorized"])
        self.assertFalse(result["external_actions"])

    def test_missing_script_source_is_explicitly_blocked(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = audit_item({"id": "AULA-404", "title": "Sin fuente", "source": "missing.md"}, Path(tmp))
        self.assertEqual(result["factual_review"]["status"], "blocked_missing_script_source")
        self.assertFalse(result["factual_review"]["automatically_verified"])

    def test_traversal_source_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = audit_item({"id": "AULA-PATH", "title": "Ruta", "source": "../outside.md"}, Path(tmp))
        self.assertEqual(result["factual_review"]["status"], "blocked_missing_script_source")

    def test_symlink_to_file_outside_root_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            root = base / "project"
            root.mkdir()
            outside = base / "outside.md"
            outside.write_text("Contenido que no debe leerse.", encoding="utf-8")
            (root / "script-link.md").symlink_to(outside)
            result = audit_item(
                {"id": "AULA-SYMLINK", "title": "Enlace simbólico", "source": "script-link.md"},
                root,
            )
        self.assertEqual(result["factual_review"]["status"], "blocked_missing_script_source")
        self.assertEqual(result["factual_review"]["claim_like_matches_for_human_review"], 0)

    def test_symlink_inside_root_is_allowed(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "actual.md").write_text("Texto interno.", encoding="utf-8")
            (root / "script-link.md").symlink_to(root / "actual.md")
            result = audit_item(
                {"id": "AULA-INTERNAL-LINK", "title": "Enlace interno", "source": "script-link.md"},
                root,
            )
        self.assertNotEqual(result["factual_review"]["status"], "blocked_missing_script_source")


if __name__ == "__main__":
    unittest.main()
