import unittest

from regi_multi_area_agents import (
    support_triage, privacy_preflight, localization_quality_review,
    channel_metrics_readiness,
)


class MultiAreaAgentTests(unittest.TestCase):
    def test_support_prepares_spanish_draft_without_sending(self):
        report = support_triage({"category": "content_question", "message": "¿Dónde encuentro el tutorial?", "language": "es"})
        self.assertEqual(report["status"], "draft_ready_owner_review")
        self.assertFalse(report["message_sent"])
        self.assertEqual(report["external_actions"], 0)

    def test_support_blocks_sensitive_data(self):
        report = support_triage({"category": "account_access", "message": "Mi password es example", "language": "es"})
        self.assertEqual(report["status"], "blocked_sensitive_data")
        self.assertTrue(report["sensitive_data_detected"])
        self.assertFalse(report["message_sent"])

    def test_support_blocks_spanish_credentials_and_bank_details(self):
        messages = [
            "Mi contraseña es ejemplo123",
            "Te paso mi clave de acceso",
            "Mi cuenta bancaria es ES123456789",
            "El número de tarjeta es 4111111111111111",
            "Aquí tienes mi API key",
            "Authorization: Bearer abcdef123",
        ]
        for message in messages:
            with self.subTest(message=message):
                report = support_triage({"category": "account_access", "message": message, "language": "es"})
                self.assertEqual(report["status"], "blocked_sensitive_data")
                self.assertTrue(report["sensitive_data_detected"])
                self.assertFalse(report["message_sent"])

    def test_privacy_preflight_lists_missing_controls(self):
        report = privacy_preflight({"purpose": "Soporte", "data_minimized": True, "consent_required": False, "retention_defined": False})
        self.assertEqual(report["missing_controls"], ["consent_required", "retention_defined"])
        self.assertEqual(report["personal_data_read"], False)

    def test_localization_review_requires_sources_and_keeps_publication_blocked(self):
        report = localization_quality_review({"source_language": "es", "title": "Seguridad digital", "script": "Un guion de ejemplo suficientemente largo para superar la validación.", "has_source_citations": True})
        self.assertEqual(report["status"], "ready_for_editorial_review")
        self.assertFalse(report["translation_performed"])
        self.assertFalse(report["publication_authorized"])

    def test_metrics_agent_never_invents_revenue(self):
        report = channel_metrics_readiness({"views": 120, "watch_time_minutes": 40, "subscribers_gained": 3, "source": "fixture"})
        self.assertEqual(report["status"], "blocked_missing_owner_data")
        self.assertIsNone(report["revenue_forecast"])
        self.assertFalse(report["source_verified"])


if __name__ == "__main__":
    unittest.main()
