import unittest

from scripts.regi_content_monetization_gate import evaluate_manifest, evaluate_video


def good_video(video_id="A", script=None):
    return {
        "id": video_id,
        "title": f"Lección original {video_id}",
        "script": script or ("En esta lección explicamos un método práctico para reconocer señales de fraude digital y comprobar una dirección antes de compartir información personal. " * 2),
        "original_contribution": "La explicación aporta un ejemplo propio, un razonamiento distinto y una demostración paso a paso creada para esta lección.",
        "viewer_value": "La audiencia aprende a identificar señales concretas, contrastar el dominio y decidir qué hacer antes de introducir datos.",
        "source_materials": [{"kind": "visuals", "rights_status": "original"}],
        "realistic_synthetic_media": False,
        "ai_disclosure_applied": False,
        "human_editorial_review_passed": True,
    }


class ContentMonetizationGateTests(unittest.TestCase):
    def test_complete_original_video_ready_for_owner_review(self):
        result = evaluate_video(good_video())
        self.assertEqual(result["status"], "ready_for_owner_review")
        self.assertFalse(result["publication_authorized"])

    def test_missing_original_contribution_blocks(self):
        video = good_video()
        video["original_contribution"] = ""
        self.assertIn("original_contribution_not_documented", evaluate_video(video)["blockers"])

    def test_missing_viewer_value_blocks(self):
        video = good_video()
        video["viewer_value"] = "short"
        self.assertIn("viewer_value_not_documented", evaluate_video(video)["blockers"])

    def test_third_party_source_without_rights_blocks(self):
        video = good_video()
        video["source_materials"] = [{"kind": "clip", "rights_status": "unknown"}]
        self.assertIn("source_material_0_rights_unverified", evaluate_video(video)["blockers"])

    def test_licensed_source_requires_https_evidence(self):
        video = good_video()
        video["source_materials"] = [{"kind": "music", "rights_status": "licensed", "evidence_url": "http://example.com/license"}]
        self.assertIn("source_material_0_evidence_url_invalid", evaluate_video(video)["blockers"])

    def test_licensed_source_with_https_evidence_passes_rights_gate(self):
        video = good_video()
        video["source_materials"] = [{"kind": "music", "rights_status": "licensed", "evidence_url": "https://example.com/license"}]
        self.assertNotIn("source_material_0_evidence_url_invalid", evaluate_video(video)["blockers"])

    def test_realistic_synthetic_media_requires_disclosure(self):
        video = good_video()
        video["realistic_synthetic_media"] = True
        self.assertIn("realistic_ai_disclosure_missing", evaluate_video(video)["blockers"])

    def test_realistic_synthetic_media_with_disclosure_passes_disclosure_gate(self):
        video = good_video()
        video["realistic_synthetic_media"] = True
        video["ai_disclosure_applied"] = True
        self.assertNotIn("realistic_ai_disclosure_missing", evaluate_video(video)["blockers"])

    def test_human_editorial_review_is_required(self):
        video = good_video()
        video["human_editorial_review_passed"] = False
        self.assertIn("human_editorial_review_missing", evaluate_video(video)["blockers"])

    def test_near_duplicate_scripts_are_flagged_across_batch(self):
        script = " " .join(["educacion seguridad digital dominio web comprobar remitente proteger datos personales"] * 8)
        report = evaluate_manifest({"videos": [good_video("A", script), good_video("B", script)]})
        self.assertEqual(report["needs_revision"], 2)
        self.assertTrue(any("highly_similar_to_video_" in issue for issue in report["videos"][0]["blockers"]))

    def test_report_never_authorizes_publication_or_external_actions(self):
        report = evaluate_manifest({"videos": [good_video()]})
        self.assertFalse(report["publication_authorized"])
        self.assertEqual(report["external_actions"], 0)
        self.assertEqual(report["spending_eur"], 0)

    def test_invalid_manifest_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "manifest_must_contain_videos_array"):
            evaluate_manifest({"items": []})


if __name__ == "__main__":
    unittest.main()
