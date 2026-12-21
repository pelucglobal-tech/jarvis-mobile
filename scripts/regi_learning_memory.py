#!/usr/bin/env python3
"""Persist bounded public-source evidence in REGI's owner-authenticated knowledge sync category.

This is evidence collection, not autonomous code modification or an LLM claim engine.
Every item remains pending owner review and is never applied as a rule automatically.
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

INPUT = Path("output/safe-source-research.json")
OUTPUT = Path("output/regi-learning-memory.json")
MAX_BYTES = 200 * 1024
MAX_ITEMS = 1000


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def is_safe_evidence_url(value: object) -> bool:
    """Accept only ordinary HTTPS URLs; reject malformed authority and fragments."""
    if not isinstance(value, str) or not value or value != value.strip():
        return False
    if any(ord(char) < 33 or ord(char) == 127 for char in value):
        return False
    try:
        parsed = urlparse(value)
        port = parsed.port  # Access validates malformed and out-of-range ports.
        return (
            parsed.scheme == "https"
            and bool(parsed.hostname)
            and parsed.username is None
            and parsed.password is None
            and parsed.fragment == ""
            and port in (None, 443)
        )
    except ValueError:
        return False


def build_records(sources: list[dict], recorded_at: str | None = None) -> list[dict]:
    recorded_at = recorded_at or utc_now()
    records = []
    for source in sources:
        if not isinstance(source, dict) or source.get("fetch_ok") is not True:
            continue
        title = source.get("title")
        url = source.get("url")
        excerpt = source.get("excerpt")
        observed_at = source.get("checked_at_utc")
        if not all(isinstance(value, str) and value.strip() for value in (title, url, excerpt, observed_at)):
            continue
        if not is_safe_evidence_url(url):
            continue
        excerpt = " ".join(excerpt.split())[:650]
        if not excerpt:
            continue
        fingerprint = hashlib.sha256((url + "\n" + excerpt).encode("utf-8")).hexdigest()
        records.append({
            "id": int(fingerprint[:12], 16),
            "evidenceId": fingerprint,
            "title": title.strip()[:160],
            "body": excerpt,
            "category": "Investigación",
            "source": url,
            "tags": ["fuente pública", "Aula Digital", "pendiente revisión"],
            "createdAt": recorded_at,
            "updatedAt": recorded_at,
            "sourceObservedAt": observed_at[:80],
            "reviewStatus": "pending_review",
            "reviewRequired": True,
            "autoApplied": False,
            "origin": "scheduled_public_source_monitor"
        })
    return records


def merge_knowledge(existing, incoming: list[dict], updated_at: str | None = None) -> tuple[list[dict], int]:
    if existing is None:
        existing = []
    if not isinstance(existing, list) or any(not isinstance(item, dict) for item in existing):
        raise ValueError("existing_knowledge_items_invalid")
    merged = list(existing)
    known = {
        item.get("evidenceId") or item.get("id")
        for item in existing
        if isinstance(item.get("evidenceId") or item.get("id"), (str, int))
    }
    added = 0
    for item in incoming:
        identity = item.get("evidenceId") or item.get("id")
        if identity not in known:
            merged.append(item)
            known.add(identity)
            added += 1
    if len(merged) > MAX_ITEMS:
        raise ValueError("knowledge_capacity_review_required")
    if len(json.dumps(merged, ensure_ascii=False).encode("utf-8")) > MAX_BYTES:
        raise ValueError("knowledge_category_size_limit")
    return merged, added

def api_request(api_url: str, token: str, method: str, payload: dict | None = None) -> tuple[int, dict]:
    body = None if payload is None else json.dumps(payload, ensure_ascii=False).encode("utf-8")
    request = urllib.request.Request(
        api_url.rstrip("/") + "/api/sync/state",
        data=body,
        method=method,
        headers={
            "Authorization": "Bearer " + token,
            "Accept": "application/json",
            "Content-Type": "application/json",
            "User-Agent": "REGI-Learning-Memory/1.0"
        }
    )
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            raw = response.read(MAX_BYTES + 1)
            if len(raw) > MAX_BYTES:
                raise RuntimeError("sync_response_too_large")
            return response.status, json.loads(raw.decode("utf-8"))
    except urllib.error.HTTPError as error:
        raw = error.read(4096)
        try:
            result = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            result = {"error": "non_json_response"}
        return error.code, result


def validate_api_base(api_url: str) -> str:
    """Only send the owner token to a clean HTTPS API origin."""
    if not isinstance(api_url, str) or not api_url.strip():
        raise ValueError("owner_authenticated_https_configuration_required")
    parsed = urlparse(api_url.strip())
    if (parsed.scheme != "https" or not parsed.hostname or parsed.username or
            parsed.password or parsed.query or parsed.fragment or parsed.path not in ("", "/")):
        raise ValueError("owner_authenticated_https_configuration_required")
    return api_url.strip().rstrip("/")


def persist(api_url: str, token: str, incoming: list[dict]) -> dict:
    api_url = validate_api_base(api_url)
    if not token or len(token) < 32:
        raise RuntimeError("owner_authenticated_https_configuration_required")
    if not incoming:
        return {"written": 0, "skipped": 0, "reason": "no_new_public_evidence"}
    for attempt in range(2):
        status, current = api_request(api_url, token, "GET")
        if status != 200 or current.get("ok") is not True:
            raise RuntimeError("knowledge_read_failed:" + str(current.get("error", status))[:80])
        revision = current.get("revision")
        data = current.get("data")
        if not isinstance(revision, int) or revision < 0 or not isinstance(data, dict):
            raise RuntimeError("knowledge_sync_snapshot_invalid")
        categories = data.get("categories")
        if data.get("schemaVersion") != 1 or not isinstance(categories, dict):
            raise RuntimeError("knowledge_sync_snapshot_invalid")
        merged, added = merge_knowledge(categories.get("knowledge"), incoming)
        if added == 0:
            return {"written": 0, "skipped": len(incoming), "revision": revision, "reason": "already_present"}
        next_data = {"schemaVersion": 1, "categories": dict(categories)}
        next_data["categories"]["knowledge"] = merged
        payload_size = len(json.dumps(next_data, ensure_ascii=False).encode("utf-8"))
        if payload_size > MAX_BYTES:
            raise RuntimeError("sync_payload_size_limit")
        status, result = api_request(api_url, token, "PUT", {
            "expectedRevision": revision,
            "data": next_data
        })
        if status == 200 and result.get("ok") is True and result.get("revision") == revision + 1:
            return {"written": added, "skipped": len(incoming) - added, "revision": result["revision"]}
        if status == 409 and attempt == 0:
            continue
        raise RuntimeError("knowledge_write_failed:" + str(result.get("error", status))[:80])
    raise RuntimeError("knowledge_revision_conflict")


def main() -> int:
    token = os.environ.get("REGI_OWNER_TOKEN", "")
    api_url = os.environ.get("REGI_API_URL", "https://regi-api.pelucglobal.workers.dev")
    if not INPUT.exists():
        raise RuntimeError("public_source_research_file_missing")
    sources = json.loads(INPUT.read_text(encoding="utf-8"))
    if not isinstance(sources, list):
        raise RuntimeError("public_source_research_format_invalid")
    incoming = build_records(sources)
    result = persist(api_url, token, incoming)
    report = {
        "schemaVersion": 1,
        "recordedAt": utc_now(),
        "candidateEvidence": len(incoming),
        "persisted": result.get("written", 0),
        "duplicatesSkipped": result.get("skipped", 0),
        "revision": result.get("revision"),
        "reviewRequired": True,
        "autoApplied": False,
        "providerCalls": 0,
        "externalActions": False
    }
    OUTPUT.parent.mkdir(exist_ok=True)
    OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as error:
        # Do not print request headers, tokens, response bodies, or source payloads.
        print("REGI learning memory blocked: " + str(error)[:160], file=sys.stderr)
        sys.exit(1)
