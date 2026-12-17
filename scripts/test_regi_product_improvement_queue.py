import json
import tempfile
import unittest
from pathlib import Path

from scripts.regi_product_improvement_queue import (
    build_improvement_queue, render_markdown, write_queue,
)


class ProductImprovementQueueTests(unittest.TestCase):
    def test_incomplete_documents_are_high_priority(self):
        rows = [{"product": "kit-a", "readiness": "documentacion_incompleta",
                 "missing_items": "guide; sample", "document_issues": ""}]
        queue = build_improvement_queue(rows)
        self.assertEqual(queue[0]["priority"], "alta")
        self.assertEqual(queue[0]["type"], "documentacion")

    def test_complete_documents_still_require_human_review(self):
        rows = [{"product": "kit-b", "readiness": "listo_para_revision_humana",
                 "document_issues": ""}]
        queue = build_improvement_queue(rows)
        self.assertEqual(queue[0]["type"], "revision_editorial")
        self.assertTrue(queue[0]["owner_approval_required"])
        self.assertFalse(queue[0]["automatic_changes_allowed"])

    def test_repetition_creates_review_for_both_products(self):
        match = {"left": {"product": "a", "file": "x.md"},
                 "right": {"product": "b", "file": "y.md"}, "similarity": 0.9}
        queue = build_improvement_queue([], [match])
        self.assertEqual({item["product"] for item in queue}, {"a", "b"})
        self.assertTrue(all(item["type"] == "posible_repeticion" for item in queue))

    def test_ids_are_deterministic_and_outputs_are_non_authorizing(self):
        rows = [{"product": "kit-a", "readiness": "documentacion_incompleta",
                 "missing_items": "guide", "document_issues": ""}]
        first = build_improvement_queue(rows)
        second = build_improvement_queue(rows)
        self.assertEqual(first, second)
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            write_queue(rows, [], root / "queue.json", root / "queue.md")
            saved = json.loads((root / "queue.json").read_text(encoding="utf-8"))
            self.assertFalse(saved["publication_authorized"])
            self.assertFalse(saved["spending_authorized"])
            self.assertTrue(saved["owner_approval_required"])
            self.assertIn("aprobación del propietario", (root / "queue.md").read_text(encoding="utf-8").lower())

    def test_existing_output_is_never_overwritten(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            existing = root / "queue.json"
            existing.write_text("keep", encoding="utf-8")
            with self.assertRaises(ValueError):
                write_queue([], [], existing, root / "queue.md")
            self.assertEqual(existing.read_text(encoding="utf-8"), "keep")


if __name__ == "__main__":
    unittest.main()
