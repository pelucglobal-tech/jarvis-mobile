#!/usr/bin/env python3
"""Cross-department offline review agents: evidence inventory and rights gate.

These checks do not browse, decide legal status, certify truth, or publish.
They only validate owner-supplied evidence records and fail closed.
"""
from __future__ import annotations
import argparse, json
from pathlib import Path
from urllib.parse import urlparse

ALLOWED_RIGHTS = {"owner_created", "public_domain", "licensed", "permission_documented"}
ALLOWED_DEPARTMENTS = {f"D{i:02d}" for i in range(1, 43)}

def _text(value, limit=2000):
    return isinstance(value, str) and bool(value.strip()) and len(value) <= limit

def review(payload: dict) -> dict:
    if not isinstance(payload, dict) or payload.get("schemaVersion") != 1:
        raise ValueError("review_schema_invalid")
    dept = payload.get("departmentId")
    if dept not in ALLOWED_DEPARTMENTS:
        raise ValueError("department_id_invalid")
    item_id = payload.get("itemId")
    if not _text(item_id, 120):
        raise ValueError("item_id_invalid")
    claims = payload.get("claims", [])
    assets = payload.get("assets", [])
    if not isinstance(claims, list) or len(claims) > 100:
        raise ValueError("claims_invalid")
    if not isinstance(assets, list) or len(assets) > 100:
        raise ValueError("assets_invalid")

    claim_rows = []
    for index, claim in enumerate(claims):
        if not isinstance(claim, dict) or not _text(claim.get("text"), 1000):
            raise ValueError(f"claim_{index}_invalid")
        sources = claim.get("sources", [])
        if not isinstance(sources, list) or len(sources) > 20:
            raise ValueError(f"claim_{index}_sources_invalid")
        valid_sources = []
        for source in sources:
            if not isinstance(source, dict):
                continue
            url, excerpt = source.get("url"), source.get("excerpt")
            parsed = urlparse(url) if isinstance(url, str) else None
            if (parsed and parsed.scheme == "https" and parsed.netloc and
                _text(excerpt, 1200)):
                valid_sources.append({"url": url, "excerpt": excerpt.strip()})
        claim_rows.append({
            "claim": claim["text"].strip(),
            "evidence_attached": bool(valid_sources),
            "source_count": len(valid_sources),
            "sources": valid_sources,
            "status": "source_evidence_for_owner_fact_check" if valid_sources else "blocked_missing_source"
        })

    asset_rows = []
    for index, asset in enumerate(assets):
        if not isinstance(asset, dict) or not _text(asset.get("assetId"), 120):
            raise ValueError(f"asset_{index}_invalid")
        basis = asset.get("rightsBasis")
        evidence = asset.get("evidenceRef")
        valid = basis in ALLOWED_RIGHTS and _text(evidence, 500)
        asset_rows.append({
            "assetId": asset["assetId"],
            "rights_basis_recorded": basis if basis in ALLOWED_RIGHTS else "unknown",
            "evidence_reference_present": _text(evidence, 500),
            "status": "evidence_recorded_owner_legal_review_required" if valid else "blocked_rights_unproven"
        })

    return {
        "schemaVersion": 1,
        "agent": "REGI_CROSS_DEPARTMENT_EVIDENCE_AND_RIGHTS_REVIEW",
        "departmentId": dept,
        "itemId": item_id,
        "mode": "offline_owner_supplied_records_only",
        "claims": claim_rows,
        "assets": asset_rows,
        "summary": {
            "claims_total": len(claim_rows),
            "claims_with_sources": sum(row["evidence_attached"] for row in claim_rows),
            "claims_blocked": sum(not row["evidence_attached"] for row in claim_rows),
            "assets_total": len(asset_rows),
            "assets_with_recorded_basis": sum(row["status"] == "evidence_recorded_owner_legal_review_required" for row in asset_rows),
            "assets_blocked": sum(row["status"] == "blocked_rights_unproven" for row in asset_rows),
            "release_recommendation": "blocked" if any(not row["evidence_attached"] for row in claim_rows) or any(row["status"] == "blocked_rights_unproven" for row in asset_rows) else "owner_review_required"
        },
        "limitations": [
            "A source URL and excerpt do not prove that a claim is true.",
            "A rights-basis label and evidence reference do not establish legal clearance.",
            "Human owner review remains mandatory.",
            "No network access, AI provider calls, spending, publication, or external actions."
        ],
        "external_actions": False,
        "publishing_authorized": False,
        "spending_eur": 0
    }

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("input", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    payload = json.loads(args.input.read_text(encoding="utf-8"))
    report = review(payload)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\\n", encoding="utf-8")
    print(json.dumps(report["summary"], ensure_ascii=False))

if __name__ == "__main__":
    main()
