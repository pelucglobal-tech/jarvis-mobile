import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from regi_research_and_ops_agents import research_source_triage,score_education_topic,infrastructure_preflight
class ResearchAndOpsTests(unittest.TestCase):
 def test_source_triage_requires_https_and_marks_duplicate(self):
  r=research_source_triage([{"url":"https://example.org/a"},{"url":"https://example.org/a"},{"url":"http://example.org"}])
  self.assertEqual([x["status"] for x in r["results"]],["owner_review_required","duplicate_source","blocked_non_https"])
  self.assertFalse(r["networkAccess"])
 def test_source_triage_blocks_credentials_and_malformed_https_urls(self):
  urls=["https://user:pass@example.org/a","https://example.org@evil.example/a","https://example.org:99999/a","https:///missing-host"]
  r=research_source_triage([{"url":url} for url in urls])
  self.assertTrue(all(row["status"]=="blocked_unsafe_source_url" for row in r["results"]))
  self.assertFalse(r["networkAccess"])
 def test_topic_brief_rejects_credential_bearing_source_urls(self):
  t={"topic":"tema","audience":"todos","learningOutcome":"resultado concreto","sourceUrls":["https://user:pass@example.org"],"originalAngle":"enfoque propio"}
  self.assertEqual(score_education_topic(t)["status"],"blocked_sources")
 def test_source_triage_rejects_bad_record(self):
  with self.assertRaisesRegex(ValueError,"record_invalid"): research_source_triage(["bad"])
 def test_topic_brief_requires_fields(self):
  self.assertEqual(score_education_topic({"topic":"IA"})["status"],"blocked_incomplete_brief")
 def test_topic_score_is_bounded_and_not_revenue_forecast(self):
  t={"topic":"Cómo usar IA para estudiar","audience":"principiantes","learningOutcome":"Crear un resumen con IA paso a paso","sourceUrls":["https://a.example","https://b.example"],"originalAngle":"Explicar con ejemplos cotidianos en español","format":"tutorial"}
  r=score_education_topic(t); self.assertEqual(r["score"],10); self.assertIsNone(r["revenueForecast"]); self.assertFalse(r["publishingAuthorized"])
 def test_topic_blocks_http_sources(self):
  t={"topic":"tema","audience":"todos","learningOutcome":"resultado concreto","sourceUrls":["http://a.example"],"originalAngle":"enfoque propio"}
  self.assertEqual(score_education_topic(t)["status"],"blocked_sources")
 def test_infrastructure_preflight_blocks_missing_controls(self):
  r=infrastructure_preflight({"ownerAuthRequired":True}); self.assertEqual(r["status"],"blocked"); self.assertFalse(r["deploymentAuthorized"])
 def test_infrastructure_ready_still_requires_owner_review(self):
  c={k:True for k in ("healthEndpointConfigured","ownerAuthRequired","corsRestricted","databaseBindingConfigured","secretsStoredServerSide","loggingRedactsSecrets","zeroCostVerified")}
  r=infrastructure_preflight(c); self.assertEqual(r["status"],"owner_review_required"); self.assertFalse(r["deploymentAuthorized"])
if __name__=="__main__": unittest.main()
