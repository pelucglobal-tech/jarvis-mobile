import unittest

from regi_video_batch_guard import validate


class BatchGuardTests(unittest.TestCase):
    def valid_item(self, **overrides):
        item = {
            "id": "AULA-002",
            "brand": "Aula Digital con REGI",
            "title": "Cómo funciona un asistente de IA",
            "stage": "idea",
            "publish_authorized": False,
            "external_actions": False,
        }
        item.update(overrides)
        return item

    def test_accepts_internal_batch(self):
        self.assertEqual(validate({"schemaVersion":  1, "videos": [self.valid_item()]}), [])

    def test_rejects_duplicate_ids(self):
        item = self.valid_item()
        errors = validate({"schemaVersion": 1, "videos": [item, dict(item)]})
        self.assertTrue(any("Duplicate video id" in error for error in errors))

    def test_rejects_publishing_authorization(self):
        errors = validate({"schemaVersion": 1, "videos": [self.valid_item(publish_authorized=True)]})
        self.assertTrue(any("publish_authorized" in error for error in errors))

    def test_rejects_external_actions(self):
        errors = validate({"schemaVersion": 1, "videos": [self.valid_item(external_actions=True)]})
        self.assertTrue(any("external_actions" in error for error in errors))

    def test_rejects_unknown_brand_and_stage(self):
        errors = validate({"schemaVersion": 1, "videos": [self.valid_item(brand="Otra marca", stage="upload") ]})
        self.assertTrue(any(".brand" in error for error in errors))
        self.assertTrue(any(".stage" in error for error in errors))

    def test_rejects_empty_queue(self):
        errors = validate({"schemaVersion": 1, "videos": []})
        self.assertTrue(any("non-empty list" in error for error in errors))


if __name__ == "__main__":
    unittest.main()
