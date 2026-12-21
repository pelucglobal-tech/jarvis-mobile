#!/usr/bin/env python3
"""Conservative editorial and rights preflight for REGI Aula Digital drafts.

This tool only creates review reports. It does not certify facts, grant licenses,
approve content, publish, or perform network requests.
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any

BATCHES = [
    "video-production/aula-digital/SHORTS_BATCH_2026-12-13.json",
    "video-production/aula-digital/SHORTS_BATCH_2026-12-13-02.json",
    "video-production/aula-digital/SHORTS_BATCH_2026-12-13-03.json",
    "video-production/aula-digital/SHORTS_BATCH_2026-12-14-04.json",
    "video-production/aula-digital/SHORTS_BATCH_2026-12-14-05.json",
    "video-production/aula-digital/SHORTS_BATCH_2026-12-14-06.json",
]
POLICY = "planning_only_owner_review_required"
CLAIM_PATTERN = re.compile(
    r"(?i)(\\b\\d+(?:[.,]\\d+)?\\s*(?:%|euros?|€|años?|días?|horas?|"
    r"minutos?|segundos?|veces?)\\b|\\b(?:siempre|nunca|todos|todas|"
    r"ninguno|garantiza|garantizado|el primero|el único)\\b)"
)


def _source_text(item: dict[str, Any], root: Path) -> str:
    """Read only regular files that resolve inside root; reject escaping symlinks."""
    source = item.get("source")
    if not isinstance(source, str):
        return ""
    relative = Path(source)
    if relative.is_absolute() or ".." in relative.parts:
        return ""

    resolved_root = root.resolve()
    try:
        candidate = (resolved_root / relative).resolve(strict=True)
        candidate.relative_to(resolved_root)
        if not candidate.is_file():
            return ""
        return candidate.read_text(encoding="utf-8")
    except (OSError, RuntimeError, ValueError):
        # Missing files, symlink loops, permission errors, and paths outside
        # the configured project root are all treated as unavailable evidence.
        return ""


def audit_item(item: dict[str, Any], root: Path) -> dict[str, Any]:
    ident = str(item.get("id", "UNKNOWN"))
    source_text = _source_text(item, root)
    title = str(item.get("title", "")).strip()
    # Existing batch schemas have no structured claim-to-source evidence field.
    structured_sources = item.get("sources")
    has_sources = isinstance(structured_sources, list) and bool(structured_sources)
    claims = CLAIM_PATTERN.findall(title + "\\n" + source_text)
    factual_status = "ready_for_human_fact_check" if has_sources else "blocked_missing_claim_sources"
    if not source_text:
        factual_status = "blocked_missing_script_source"

    # No per-item asset/license register exists in the current batch schema.
    asset_register = item.get("asset_register")
    valid_assets = isinstance(asset_register, list) and bool(asset_register)
    rights_status = "ready_for_human_rights_review" if valid_assets else "blocked_missing_asset_register"

    return {
        "id": ident,
        "title": title,
        "factual_review": {
            "status": factual_status,
            "source_evidence_count": len(structured_sources) if has_sources else 0,
            "claim_like_matches_for_human_review": len(claims),
            "automatically_verified": False,
        },
        "rights_review": {
            "status": rights_status,
            "asset_count": len(asset_register) if valid_assets else 0,
            "license_evidence_verified": False,
            "requires_provenance_for": [
                "visual assets and icons",
                "fonts and templates",
                "music and sound effects, if any",
                "synthetic voice/toolchain",
            ],
        },
        "owner_approval_required": True,
        "publish_authorized": False,
        "external_actions": False,
    }


def build_report(root: Path) -> dict[str, Any]:
    records = []
    batch_ids = []
    errors = []
    for relative in BATCHES:
        path = root / relative
        if not path.is_file():
            errors.append(f"missing batch file: {relative}")
            continue
        batch = json.loads(path.read_text(encoding="utf-8"))
        if batch.get("policy") != POLICY or batch.get("publishing_authorized") is not False or batch.get("external_actions") is not False:
            errors.append(f"unsafe or unexpected policy gates: {relative}")
            continue
        if batch.get("language") != "es-ES":
            errors.append(f"unexpected language: {relative}")
        batch_ids.append(batch.get("batchId"))
        items = batch.get("items")
        if not isinstance(items, list):
            errors.append(f"invalid items list: {relative}")
            continue
        for item in items:
            if not isinstance(item, dict):
                errors.append(f"invalid item record: {relative}")
                continue
            if item.get("publish_authorized") is not False or item.get("external_actions") is not False:
                errors.append(f"external-action gate not closed: {item.get('id', 'UNKNOWN')}")
                continue
            records.append(audit_item(item, root))

    ids = [record["id"] for record in records]
    if len(ids) != 24 or len(set(ids)) != 24:
        errors.append(f"expected 24 unique items; found {len(ids)}")
    factual_blocked = sum(r["factual_review"]["status"].startswith("blocked") for r in records)
    rights_blocked = sum(r["rights_review"]["status"].startswith("blocked") for r in records)
    return {
        "schemaVersion": 1,
        "reportType": "owner_review_only_editorial_and_rights_preflight",
        "batchIds": batch_ids,
        "itemsExpected": 24,
        "itemsAudited": len(records),
        "factualBlocked": factual_blocked,
        "rightsBlocked": rights_blocked,
        "status": "blocked_for_owner_review" if errors or factual_blocked or rights_blocked else "ready_for_human_review",
        "errors": errors,
        "items": records,
        "publishingAuthorized": False,
        "externalActions": False,
        "automatedFactApproval": False,
        "automatedRightsApproval": False,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--output", type=Path, default=Path("output/aula-review/editorial-rights-preflight.json"))
    args = parser.parse_args()
    report = build_report(args.root.resolve())
    target = args.root / args.output
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\\n", encoding="utf-8")
    print(
        f"REGI editorial/rights preflight: {report['itemsAudited']}/24 items; "
        f"factual blockers={report['factualBlocked']}; rights blockers={report['rightsBlocked']}; "
        f"status={report['status']}; no publishing or external actions."
    )
    return 1 if report["errors"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
