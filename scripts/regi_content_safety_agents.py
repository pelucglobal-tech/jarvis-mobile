"""Additional deterministic REGI content and product safeguards; synthetic fixtures only."""
from __future__ import annotations


def accessibility_review(item: dict) -> dict:
    required = {"captions_present", "contrast_checked", "plain_language", "alt_text_present"}
    if not isinstance(item, dict) or set(item) != required:
        raise ValueError("accessibility_schema_invalid")
    checks = {key: item[key] is True for key in required}
    missing = [key for key, passed in checks.items() if not passed]
    return {"agent": "A083_accessibility_review",
            "status": "ready_for_owner_review" if not missing else "blocked_accessibility_gaps",
            "checks": checks, "missing_checks": missing,
            "publication_authorized": False, "external_actions": 0, "owner_review_required": True}


def rights_clearance_preflight(item: dict) -> dict:
    required = {"assets_original_or_licensed", "license_evidence_recorded", "music_rights_checked"}
    if not isinstance(item, dict) or set(item) != required:
        raise ValueError("rights_schema_invalid")
    checks = {key: item[key] is True for key in required}
    missing = [key for key, passed in checks.items() if not passed]
    return {"agent": "A084_rights_clearance_preflight",
            "status": "ready_for_owner_review" if not missing else "blocked_rights_evidence",
            "checks": checks, "missing_checks": missing,
            "assets_downloaded": False, "publication_authorized": False,
            "external_actions": 0, "owner_review_required": True}


def claims_quality_review(item: dict) -> dict:
    required = {"claims_listed", "sources_attached", "high_impact_claims_checked"}
    if not isinstance(item, dict) or set(item) != required:
        raise ValueError("claims_review_schema_invalid")
    claims = item["claims_listed"]
    if isinstance(claims, bool) or not isinstance(claims, int) or claims < 0:
        raise ValueError("claims_count_invalid")
    checks = {"sources_attached": item["sources_attached"] is True,
              "high_impact_claims_checked": item["high_impact_claims_checked"] is True}
    missing = [key for key, passed in checks.items() if not passed]
    return {"agent": "A085_claims_quality_review",
            "status": "ready_for_editorial_review" if claims and not missing else "blocked_claim_evidence",
            "claims_count": claims, "checks": checks, "missing_checks": missing,
            "claims_independently_verified": False, "publication_authorized": False,
            "owner_review_required": True}


def digital_product_readiness(item: dict) -> dict:
    required = {"problem_defined", "sample_prepared", "zero_cost_checked", "terms_and_tax_reviewed"}
    if not isinstance(item, dict) or set(item) != required:
        raise ValueError("digital_product_schema_invalid")
    checks = {key: item[key] is True for key in required}
    missing = [key for key, passed in checks.items() if not passed]
    return {"agent": "A086_digital_product_readiness",
            "status": "ready_for_owner_review" if not missing else "blocked_product_readiness",
            "checks": checks, "missing_checks": missing, "budget_eur": 0,
            "store_created": False, "price_set": False, "sales_enabled": False,
            "owner_review_required": True}
