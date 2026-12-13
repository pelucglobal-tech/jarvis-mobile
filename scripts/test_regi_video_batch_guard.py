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

    def valid_manifest(self, videos=None, **overrides):
        data = {
            "schemaVersion": 1,
            "policy": "planning_only_owner_review_required",
            "videos": videos if videos is not None else [self.valid_item()],
        }
        data.update(overrides)
        return data

    def test_accepts_internal_batch(self):
        self.assertEqual(validate(self.valid_manifest()), [])

    def test_rejects_duplicate_ids_case_insensitively(self):
        item = self.valid_item()
        duplicate = self.valid_item(id=" aula-002 ")
        errors = validate(self.valid_manifest([item, duplicate]))
        self.assertTrue(any("Duplicate video id" in error for error in errors))

    def test_rejects_publishing_authorization(self):
        errors = validate(self.valid_manifest([self.valid_item(publish_authorized=True)]))
        self.assertTrue(any("publish_authorized" in error for error in errors))

    def test_rejects_external_actions(self):
        errors = validate(self.valid_manifest([self.valid_item(external_actions=True)]))
        self.assertTrue(any("external_actions" in error for error in errors))

    def test_rejects_unknown_brand_and_stage(self):
        errors = validate(self.valid_manifest([self.valid_item(brand="Otra marca", stage="published")]))
        self.assertTrue(any(".brand" in error for error in errors))
        self.assertTrue(any(".stage" in error for error in errors))

    def test_rejects_empty_queue(self):
        errors = validate(self.valid_manifest([]))
        self.assertTrue(any("non-empty list" in error for error in errors))

    def test_requires_owner_review_policy(self):
        errors = validate(self.valid_manifest(policy="automatic_publish"))
        self.assertTrue(any("policy" in error for error in errors))

    def test_rejects_batches_over_twenty_items(self):
        videos = [self.valid_item(id=f"AULA-{i:03d}") for i in range(21)]
        errors = validate(self.valid_manifest(videos))
        self.assertTrue(any("cannot exceed 20" in error for error in errors))

    def test_rejects_overlong_titles(self):
        errors = validate(self.valid_manifest([self.valid_item(title="x" * 141)]))
        self.assertTrue(any(".title" in error for error in errors))


if __name__ == "__main__":
    unittest.main(verbosity=2)
