import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from regi_privacy_preflight import inspect_text
class PrivacyPreflightTests(unittest.TestCase):
 def test_email_detected_without_echo(self):
  r=inspect_text("Contact user@example.org")
  self.assertIn("possible_email",r["finding_types"])
  self.assertNotIn("user@example.org",str(r))
 def test_phone_detected(self):
  self.assertIn("possible_phone",inspect_text("Call +34 600 123 456")["finding_types"])
 def test_private_key_header_detected(self):
  self.assertIn("possible_private_key",inspect_text("-----BEGIN PRIVATE KEY-----")["finding_types"])
 def test_github_token_pattern_detected(self):
  self.assertIn("possible_github_token",inspect_text("ghp_"+"A"*30)["finding_types"])
 def test_safe_text_no_pattern(self):
  self.assertEqual(inspect_text("Borrador interno en español")["status"],"no_pattern_detected")
 def test_invalid_input_rejected(self):
  with self.assertRaisesRegex(ValueError,"text_invalid_or_too_large"): inspect_text(None)
if __name__=="__main__": unittest.main()
