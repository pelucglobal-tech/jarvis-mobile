#!/usr/bin/env python3
import json, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
from regi_aula_digital_agent_cycle import AGENT_CONCURRENCY, ROLES, load_brief, request_json, run_cycle, extract_script_section, extract_srt_section, validate_persisted_execution, validate_api_base
import urllib.error

class ManifestTests(unittest.TestCase):
    def test_current_manifest_loads_concrete_script_for_each_short(self):
        batch, items = load_brief()
        self.assertTrue(batch.startswith("AULA-DIGITAL"))
        self.assertEqual(len(items),4)
        self.assertEqual([item["id"] for item in items],["AULA-025-S","AULA-026-S","AULA-027-S","AULA-028-S"])
        self.assertIn("qué opción es mejor",items[0]["description"])
        self.assertIn("LOCUCIÓN:",items[0]["description"])
        self.assertIn("STORYBOARD:",items[0]["description"])
        self.assertLessEqual(max(len(item["description"]) for item in items),1000)
        self.assertTrue(all(item["subtitleSrt"].startswith("1\n00:00:00,000 -->") for item in items))
        self.assertTrue(all(item["durationSeconds"] == 24 for item in items))
    def test_missing_timed_srt_is_rejected(self):
        source = "## AULA-017-S — Título\n**Subtítulos SRT**\nSin bloque SRT"
        with self.assertRaisesRegex(ValueError,"Timed SRT subtitles missing"):
            extract_srt_section(source,"AULA-017-S")
    def test_missing_script_section_is_rejected(self):
        with self.assertRaisesRegex(ValueError,"Script section not found"):
            extract_script_section("## AULA-999 — Otro tema\nTexto", "AULA-017-S")
    def test_publication_enabled_is_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "manifest.json"
            path.write_text(json.dumps({"schemaVersion":1,"policy":"planning_only_owner_review_required",
                "publishing_authorized":True,"external_actions":False,
                "items":[{"title":"Unsafe","publish_authorized":False,"external_actions":False}]}),encoding="utf-8")
            with self.assertRaises(ValueError): load_brief(path)

class AgentCycleTests(unittest.TestCase):
    def test_api_base_requires_clean_https_origin(self):
        self.assertEqual(validate_api_base("https://regi.example/"), "https://regi.example")
        for value in ("http://regi.example", "https://user:pass@regi.example",
                      "https://regi.example/path", "https://regi.example/?token=x",
                      "https://regi.example/#fragment", ""):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    validate_api_base(value)

    def test_invalid_api_base_stops_before_owner_token_is_sent(self):
        with patch("regi_aula_digital_agent_cycle.request_json") as request:
            with self.assertRaisesRegex(ValueError, "clean HTTPS"):
                run_cycle("http://attacker.example", "x" * 40, "test-batch", [])
            request.assert_not_called()

    def test_persisted_execution_must_match_exact_job_role_and_draft(self):
        draft = "BORRADOR DE LECCIÓN\n" + ("Contenido validado para revisión humana. " * 4)
        detail = {"ok":True,"job":{"job_id":"12345678-1234-1234-1234-123456789012",
            "status":"completed","payload":{"agentExecution":{"agentType":"content",
            "mode":"offline_rules","provider":"local","text":draft,
            "completedAt":"2026-12-21T00:00:00Z"}}}}
        result = validate_persisted_execution(detail,"12345678-1234-1234-1234-123456789012","content",draft)
        self.assertEqual(result["text"],draft)
        with self.assertRaisesRegex(RuntimeError,"does not match"):
            validate_persisted_execution(detail,"different-job-id","content",draft)
        with self.assertRaisesRegex(RuntimeError,"does not match"):
            validate_persisted_execution(detail,"12345678-1234-1234-1234-123456789012","quality",draft)
        with self.assertRaisesRegex(RuntimeError,"does not match"):
            validate_persisted_execution(detail,"12345678-1234-1234-1234-123456789012","content",draft+" altered")

    def test_partial_cycle_resumes_only_missing_roles(self):
        from datetime import datetime, timezone
        day = datetime.now(timezone.utc).date().isoformat()
        titles = {role: f"Aula AULA-017-S test-batch {day} — {role}" for role in ROLES}
        calls = []
        def fake_request(url, token, method="GET", payload=None):
            if url.endswith("/api/agents/status"):
                return {"ok":True,"executionMode":"offline_rules","geminiExecutionEnabled":False,"cloudflareWorkersAIExecutionEnabled":False,"scheduledQueueWorker":{"mode":"offline_rules"}}
            if url.endswith("/api/jobs"):
                return {"ok":True,"jobs":[{"title":titles["coordinator"],"status":"completed","job_id":"done-1"}]}
            raise AssertionError("Unexpected API call")
        def fake_role(api, token, batch_id, item, role, title):
            calls.append(role)
            return {"itemId":item["id"],"role":role,"status":"completed","jobId":"new-"+role}
        item=[{"id":"AULA-017-S","title":"Test","description":"Script"}]
        with patch("regi_aula_digital_agent_cycle.request_json",side_effect=fake_request), \
             patch("regi_aula_digital_agent_cycle.run_agent_role",side_effect=fake_role):
            report=run_cycle("https://example.invalid","x"*40,"test-batch",item)
        self.assertEqual(calls,["researcher","content","quality"])
        self.assertEqual(len(report["roles"]),4)
        self.assertEqual(report["roles"][0]["status"],"already_completed")

    def test_incomplete_existing_role_blocks_without_duplicate_creation(self):
        from datetime import datetime, timezone
        day = datetime.now(timezone.utc).date().isoformat()
        title = f"Aula AULA-017-S test-batch {day} — coordinator"
        def fake(url, token, method="GET", payload=None):
            if url.endswith("/api/agents/status"):
                return {"ok":True,"executionMode":"offline_rules","geminiExecutionEnabled":False,"cloudflareWorkersAIExecutionEnabled":False,"scheduledQueueWorker":{"mode":"offline_rules"}}
            if url.endswith("/api/jobs"):
                return {"ok":True,"jobs":[{"title":title,"status":"running"}]}
            raise AssertionError("Unexpected API call")
        item=[{"id":"AULA-017-S","title":"Test","description":"Script"}]
        with patch("regi_aula_digital_agent_cycle.request_json",side_effect=fake) as request, \
             patch("regi_aula_digital_agent_cycle.run_agent_role") as run:
            with self.assertRaisesRegex(RuntimeError,"refusing to duplicate"):
                run_cycle("https://example.invalid","x"*40,"test-batch",item)
            self.assertEqual(request.call_count,2)
            run.assert_not_called()

    def test_api_calls_use_expected_headers(self):
        class Response:
            def __enter__(self): return self
            def __exit__(self, *args): return False
            def read(self, size): return b'{"ok":true,"executionMode":"offline_rules"}'
        def fake_open(request, timeout):
            self.assertEqual(request.get_header("Origin"), "")
            self.assertEqual(request.get_header("User-agent"), "curl/8.5.0")
            return Response()
        with patch("regi_aula_digital_agent_cycle.urllib.request.urlopen", side_effect=fake_open):
            self.assertTrue(request_json("https://example.invalid/api/agents/status", "x"*40)["ok"])

    def test_http_failure_reports_status_and_route_without_body(self):
        error = urllib.error.HTTPError("https://example.invalid/api/jobs", 401, "unauthorized", {}, None)
        with patch("regi_aula_digital_agent_cycle.urllib.request.urlopen", side_effect=error):
            with self.assertRaisesRegex(RuntimeError, r"HTTP 401 for GET /api/jobs \(non_json_response\)"):
                request_json("https://example.invalid/api/jobs", "x" * 40)

    def test_all_roles_are_required_and_ordered(self):
        self.assertEqual(ROLES,("coordinator","researcher","content","quality"))

    def test_parallel_agent_execution_is_bounded(self):
        self.assertEqual(AGENT_CONCURRENCY, 3)
        self.assertLessEqual(AGENT_CONCURRENCY, len(ROLES))

    def test_generative_provider_modes_skip_scheduled_agent_inference(self):
        statuses = [
            {"ok":True,"executionMode":"gemini","geminiExecutionEnabled":True,
             "cloudflareWorkersAIExecutionEnabled":False,
             "scheduledQueueWorker":{"mode":"offline_rules"}},
            {"ok":True,"executionMode":"cloudflare_workers_ai","geminiExecutionEnabled":False,
             "cloudflareWorkersAIExecutionEnabled":True,
             "scheduledQueueWorker":{"mode":"offline_rules"}}
        ]
        for status in statuses:
            with self.subTest(mode=status["executionMode"]), \
                 patch("regi_aula_digital_agent_cycle.request_json",return_value=status) as request:
                report=run_cycle("https://example.invalid","x"*40,"test-batch",[])
                self.assertEqual(report["status"],"skipped")
                self.assertEqual(report["skipReason"],"manual_only_provider_enabled")
                self.assertEqual(report["providerCalls"],0)
                self.assertFalse(report["externalActions"])
                self.assertEqual(request.call_count,1)

    def test_unconfirmed_scheduled_queue_mode_skips_without_creating_jobs(self):
        status={"ok":True,"executionMode":"offline_rules","geminiExecutionEnabled":False,
                "cloudflareWorkersAIExecutionEnabled":False,
                "scheduledQueueWorker":{"mode":"unknown"}}
        with patch("regi_aula_digital_agent_cycle.request_json",return_value=status) as request:
            report=run_cycle("https://example.invalid","x"*40,"test-batch",[])
            self.assertEqual(report["status"],"skipped")
            self.assertEqual(report["skipReason"],"scheduled_queue_not_confirmed_offline")
            self.assertEqual(report["providerCalls"],0)
            self.assertEqual(request.call_count,1)

    def test_completed_cycle_is_idempotent_for_each_item_and_role(self):
        def fake(url, token, method="GET", payload=None):
            if url.endswith("/api/agents/status"):
                return {"ok":True,"executionMode":"offline_rules","geminiExecutionEnabled":False,"cloudflareWorkersAIExecutionEnabled":False,"scheduledQueueWorker":{"mode":"offline_rules"}}
            if url.endswith("/api/jobs"):
                from datetime import datetime, timezone
                day = datetime.now(timezone.utc).date().isoformat()
                return {"ok":True,"jobs":[{"title":f"Aula AULA-017-S test-batch {day} — {role}","status":"completed"} for role in ROLES]}
            raise AssertionError("A completed cycle must not create or run jobs")
        item=[{"id":"AULA-017-S","title":"Test","description":"Script"}]
        with patch("regi_aula_digital_agent_cycle.request_json",side_effect=fake) as request:
            report = run_cycle("https://example.invalid","x"*40,"test-batch",item)
            self.assertTrue(report["skippedDuplicate"])
            self.assertEqual(request.call_count,2)

if __name__ == "__main__": unittest.main(verbosity=2)
