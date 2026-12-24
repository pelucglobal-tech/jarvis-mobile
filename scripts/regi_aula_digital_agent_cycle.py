#!/usr/bin/env python3
"""Run REGI's four bounded local agent roles on each Aula Digital script."""
from __future__ import annotations
import datetime, json, os, re, sys, urllib.error, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urlparse

API_DEFAULT = "https://regi-api.pelucglobal.workers.dev"
ROLES = ("coordinator", "researcher", "content", "quality")
AGENT_CONCURRENCY = 3  # Bounded parallelism; keep Worker/API load predictable.
REPO_ROOT = Path(__file__).resolve().parents[1]
MANIFEST = REPO_ROOT / "video-production/aula-digital/SHORTS_BATCH_2026-12-24-07.json"  # Fresh four-Short batch; role jobs are idempotent per batch/day.
OUT = REPO_ROOT / "output/regi-aula-digital-agent-cycle.json"

def extract_script_section(source: str, item_id: str) -> str:
    match = re.search(
        rf"(?ms)^##\s+{re.escape(item_id)}\s+—.*?(?=^##\s+|\Z)", source
    )
    if not match:
        raise ValueError(f"Script section not found for {item_id}")
    section = match.group(0)
    narration = re.search(r"(?s)\*\*Locución:\*\*\s*\n«(.*?)»", section)
    if not narration:
        raise ValueError(f"Locution missing for {item_id}")
    storyboard = re.search(r"(?sm)\*\*Storyboard\*\*\s*\n(.*?)(?=^\*\*Subtítulos|\Z)", section)
    visual_notes = storyboard.group(1).strip() if storyboard else ""
    brief = (
        f"GUION ORIGINAL ({item_id})\nLOCUCIÓN: {narration.group(1).strip()}\n"
        f"STORYBOARD: {visual_notes}\n"
        "Usa este material concreto; conserva su sentido, no añadas hechos no verificados. "
        "Propón adaptación multilingüe solo como borrador revisable."
    )
    return brief[:997] + "..." if len(brief) > 1000 else brief

def extract_srt_section(source: str, item_id: str) -> str:
    match = re.search(rf"(?ms)^##\s+{re.escape(item_id)}\s+—.*?(?=^##\s+|\Z)", source)
    if not match:
        raise ValueError(f"Script section not found for {item_id}")
    srt = re.search(r"(?ms)^\*\*Subtítulos SRT\*\*\s*\n\x60\x60\x60srt\n(.*?)\n\x60\x60\x60", match.group(0))
    if not srt:
        raise ValueError(f"Timed SRT subtitles missing for {item_id}")
    value = srt.group(1).strip()
    if not value or len(value) > 4000:
        raise ValueError(f"Timed SRT subtitles invalid for {item_id}")
    return value

def load_brief(path: Path = MANIFEST):
    data = json.loads(path.read_text(encoding="utf-8"))
    if data.get("schemaVersion") != 1 or data.get("policy") != "planning_only_owner_review_required":
        raise ValueError("Aula Digital manifest policy/schema is not approved")
    if data.get("publishing_authorized") is not False or data.get("external_actions") is not False:
        raise ValueError("External actions must remain disabled")
    items = data.get("items")
    if not isinstance(items, list) or not items or len(items) > 8:
        raise ValueError("Aula Digital manifest must contain 1–8 items")
    prepared = []
    for item in items:
        if not isinstance(item, dict) or item.get("publish_authorized") is not False or item.get("external_actions") is not False:
            raise ValueError("Every selected item must explicitly block publication and external actions")
        item_id = str(item.get("id", "")).strip()[:80]
        title = str(item.get("title", "")).strip()[:140]
        source_path = item.get("source")
        if not item_id or not title or not isinstance(source_path, str) or Path(source_path).is_absolute() or ".." in Path(source_path).parts:
            raise ValueError("Aula Digital item has invalid identity, title or source path")
        source_file = REPO_ROOT / source_path
        if not source_file.is_file():
            raise ValueError(f"Source document is missing for {item_id}")
        source = source_file.read_text(encoding="utf-8")
        duration = item.get("durationSeconds")
        if not isinstance(duration, int) or not 1 <= duration <= 180:
            raise ValueError(f"Invalid duration for {item_id}")
        prepared.append({"id":item_id,"title":title,"durationSeconds":duration,
                         "description":extract_script_section(source,item_id),
                         "subtitleSrt":extract_srt_section(source,item_id)})
    batch_id = str(data.get("batchId", "AULA-DIGITAL"))[:100]
    return batch_id, prepared

def validate_api_base(api: str) -> str:
    """Only send the owner token to a clean HTTPS API origin."""
    if not isinstance(api, str) or not api.strip():
        raise ValueError("REGI API URL is missing")
    parsed = urlparse(api.strip())
    if (parsed.scheme != "https" or not parsed.hostname or parsed.username or
            parsed.password or parsed.query or parsed.fragment):
        raise ValueError("REGI API URL must be a clean HTTPS URL without credentials, query or fragment")
    if parsed.path not in ("", "/"):
        raise ValueError("REGI API URL must be an origin, not a path")
    return api.strip().rstrip("/")


def request_json(url, token, method="GET", payload=None):
    body = None if payload is None else json.dumps(payload, ensure_ascii=False).encode("utf-8")
    request = urllib.request.Request(url, data=body, method=method, headers={
        "Authorization": f"Bearer {token}", "Content-Type": "application/json",
        "Origin": "", "User-Agent": "curl/8.5.0"})
    try:
        with urllib.request.urlopen(request, timeout=25) as response:
            result = json.loads(response.read(256000).decode("utf-8"))
    except urllib.error.HTTPError as exc:
        path = urllib.parse.urlparse(url).path
        error_code = "non_json_response"
        try:
            body = json.loads(exc.read(4096).decode("utf-8"))
            candidate = body.get("error") if isinstance(body, dict) else None
            if isinstance(candidate, str) and candidate.replace("_", "").isalnum():
                error_code = candidate[:80]
        except (UnicodeDecodeError, json.JSONDecodeError):
            pass
        raise RuntimeError(f"REGI API returned HTTP {exc.code} for {method} {path} ({error_code})") from exc
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
        path = urllib.parse.urlparse(url).path
        raise RuntimeError(f"REGI API request failed for {method} {path}: {type(exc).__name__}") from exc
    if not isinstance(result, dict) or result.get("ok") is not True:
        code = result.get("error", "invalid_api_response") if isinstance(result, dict) else "invalid_api_response"
        raise RuntimeError(f"REGI API rejected the cycle: {code}")
    return result

def validate_persisted_execution(detail, job_id: str, role: str, draft: str) -> dict:
    """Require the D1 record to match the exact completed role output."""
    job = detail.get("job", {}) if isinstance(detail, dict) else {}
    execution = job.get("payload", {}).get("agentExecution", {}) if isinstance(job, dict) else {}
    if (detail.get("ok") is not True or job.get("job_id") != job_id or
        job.get("status") != "completed" or execution.get("agentType") != role or
        execution.get("mode") != "offline_rules" or execution.get("provider") != "local" or
        not isinstance(execution.get("text"), str) or len(execution["text"]) < 80 or
        execution.get("text") != draft or not isinstance(execution.get("completedAt"), str)):
        raise RuntimeError(f"D1 persisted output does not match completed role {role}/{job_id}")
    return execution

def run_agent_role(api, token, batch_id, item, role, title):
    """Create, run and verify one bounded local role execution."""
    created = request_json(api + "/api/jobs", token, "POST", {
        "title": title, "description": item["description"], "scope": "internal",
        "steps": [{"id":"prepare","title":f"Preparar entregable para {item['id']}"},
                  {"id":"safety","title":"Confirmar ausencia de publicación y acciones externas"}],
        "metadata": {"source":"aula-digital-per-short-cycle","batchId":batch_id,"itemId":item["id"],"agentRole":role,
                     "durationSeconds":item["durationSeconds"],"subtitleSrt":item["subtitleSrt"]}})
    job_id = created.get("job", {}).get("id")
    if not isinstance(job_id, str) or len(job_id) != 36:
        raise RuntimeError(f"REGI did not return a valid job id for {item['id']}/{role}")
    result = request_json(api + "/api/agents/run", token, "POST", {"jobId":job_id,"agentType":role})
    if result.get("mode") != "offline_rules" or result.get("provider") != "local" or result.get("job",{}).get("status") != "completed":
        raise RuntimeError(f"Agent {item['id']}/{role} did not complete in local deterministic mode")
    detail = request_json(api + "/api/jobs/" + job_id, token)
    draft = result.get("draft", "")
    if not isinstance(draft, str) or len(draft) < 80:
        raise RuntimeError(f"Agent {item['id']}/{role} returned an empty or invalid draft")
    execution = validate_persisted_execution(detail, job_id, role, draft)
    return {"itemId":item["id"],"title":item["title"],"role":role,"jobId":job_id,
            "status":"completed","mode":"offline_rules","provider":"local",
            "draft":draft,"persisted":True,"persistedCharacters":len(execution["text"]),
            "completedAt":execution["completedAt"]}


def run_cycle(api, token, batch_id, items):
    api = validate_api_base(api)
    status = request_json(api + "/api/agents/status", token)
    cycle_day = datetime.datetime.now(datetime.timezone.utc).date().isoformat()
    scheduled_mode = (status.get("scheduledQueueWorker") or {}).get("mode")
    if (status.get("executionMode") != "offline_rules"
            or status.get("geminiExecutionEnabled") is not False
            or status.get("cloudflareWorkersAIExecutionEnabled") is True):
        # /api/agents/run inherits the manually enabled provider. Never call it
        # from a scheduled workflow while generative AI is enabled; that would
        # turn a deterministic offline cycle into unattended inference.
        return {"schemaVersion":1,"batchId":batch_id,"cycleDayUtc":cycle_day,
                "status":"skipped","skipReason":"manual_only_provider_enabled",
                "executionMode":status.get("executionMode"),
                "scheduledExecutionMode":scheduled_mode,"providerCalls":0,
                "externalActions":False,"publicationAuthorized":False,"roles":[]}
    if scheduled_mode != "offline_rules":
        return {"schemaVersion":1,"batchId":batch_id,"cycleDayUtc":cycle_day,
                "status":"skipped","skipReason":"scheduled_queue_not_confirmed_offline",
                "executionMode":status.get("executionMode"),
                "scheduledExecutionMode":scheduled_mode,"providerCalls":0,
                "externalActions":False,"publicationAuthorized":False,"roles":[]}
    cycle_tag = f"{batch_id} {cycle_day}"
    existing = request_json(api + "/api/jobs", token).get("jobs", [])
    prior = {job.get("title"): job for job in existing if isinstance(job, dict) and isinstance(job.get("title"), str)}
    expected = {(item["id"], role): f"Aula {item['id']} {cycle_tag} — {role}" for item in items for role in ROLES}
    blocked = [(key, prior[title].get("status")) for key, title in expected.items()
               if title in prior and prior[title].get("status") != "completed"]
    if blocked:
        raise RuntimeError("A previous per-Short role is not completed; refusing to duplicate or take over queued/running/failed jobs")
    completed = []
    pending_by_item = {}
    for item in items:
        pending_roles = []
        for role in ROLES:
            title = expected[(item["id"], role)]
            existing_job = prior.get(title)
            if existing_job:
                completed.append({"itemId":item["id"],"role":role,"status":"already_completed",
                                  "jobId":existing_job.get("job_id")})
            else:
                pending_roles.append(role)
        pending_by_item[item["id"]] = pending_roles
    if not any(pending_by_item.values()):
        return {"schemaVersion":1,"batchId":batch_id,"cycleDayUtc":cycle_day,"executionMode":"offline_rules",
                "providerCalls":0,"externalActions":False,"publicationAuthorized":False,
                "skippedDuplicate":True,"roles":completed}
    for item in items:
        # Resume only missing roles. Existing completed roles are preserved; any
        # queued/running/failed role blocks the cycle to avoid duplicate execution.
        pending_roles = pending_by_item[item["id"]]
        if not pending_roles:
            continue
        with ThreadPoolExecutor(max_workers=AGENT_CONCURRENCY) as pool:
            futures = [pool.submit(run_agent_role, api, token, batch_id, item, role, expected[(item["id"], role)])
                       for role in pending_roles]
            completed.extend(future.result() for future in futures)
    return {"schemaVersion":1,"batchId":batch_id,"cycleDayUtc":cycle_day,"executionMode":"offline_rules",
            "providerCalls":0,"externalActions":False,"publicationAuthorized":False,
            "itemsProcessed":len(items),"rolesPerItem":len(ROLES),"maxParallelRoles":AGENT_CONCURRENCY,"roles":completed}

def main():
    token = os.environ.get("REGI_OWNER_TOKEN", "")
    if len(token) < 32:
        print("REGI_OWNER_TOKEN missing or invalid; no API request made.", file=sys.stderr); return 2
    api = validate_api_base(os.environ.get("REGI_API_URL", API_DEFAULT))
    batch_id, items = load_brief()
    report = run_cycle(api, token, batch_id, items)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    if report.get("status") == "skipped":
        print("Aula Digital cycle skipped safely: " + str(report.get("skipReason"))
              + "; no agent jobs created, no provider calls, no external actions.")
        return 0
    print(f"Aula Digital cycle completed: {len(report['roles'])}/{len(items)*len(ROLES)} per-Short local roles; D1 persistence verified; no provider calls.")
    return 0

if __name__ == "__main__":
    try: raise SystemExit(main())
    except (OSError,ValueError,RuntimeError,json.JSONDecodeError) as exc:
        print(f"Aula Digital cycle stopped safely: {exc}",file=sys.stderr); raise SystemExit(1)
