"""Offline accessibility, sync-conflict and release-readiness validators."""
from __future__ import annotations

def accessibility_review(item:dict)->dict:
    if not isinstance(item,dict): raise ValueError("item_invalid")
    issues=[]
    if not str(item.get("title","")).strip(): issues.append("title_missing")
    if not str(item.get("captions","")).strip(): issues.append("captions_missing")
    if item.get("language")!="es": issues.append("spanish_language_not_confirmed")
    if not isinstance(item.get("durationSeconds"),(int,float)) or not 5<=item["durationSeconds"]<=180:
        issues.append("duration_out_of_range")
    if item.get("contrastChecked") is not True: issues.append("contrast_not_checked")
    if item.get("humanReview") is not True: issues.append("human_review_missing")
    return {"agent":"A069_accessibility_review","status":"blocked" if issues else "owner_review_required",
            "issues":issues,"publishing_authorized":False}

def sync_conflict_review(local:dict,remote:dict)->dict:
    if not isinstance(local,dict) or not isinstance(remote,dict): raise ValueError("snapshot_invalid")
    if local.get("schemaVersion")!=remote.get("schemaVersion"): return {"agent":"A071_sync_conflict_review","status":"blocked_schema_mismatch","overwrite":False}
    if not isinstance(local.get("revision"),int) or not isinstance(remote.get("revision"),int): raise ValueError("revision_invalid")
    if local["revision"]!=remote["revision"]:
        return {"agent":"A071_sync_conflict_review","status":"conflict_requires_owner_choice","overwrite":False}
    if local.get("payloadHash")!=remote.get("payloadHash"):
        return {"agent":"A071_sync_conflict_review","status":"same_revision_content_mismatch","overwrite":False}
    return {"agent":"A071_sync_conflict_review","status":"snapshots_match","overwrite":False}

def release_gate(evidence:dict)->dict:
    if not isinstance(evidence,dict): raise ValueError("evidence_invalid")
    required=("testsPassed","rightsReviewed","privacyReviewed","accessibilityReviewed","ownerApproved")
    missing=[key for key in required if evidence.get(key) is not True]
    return {"agent":"A072_release_readiness","status":"blocked" if missing else "ready_for_explicit_release_confirmation",
            "missingEvidence":missing,"publishing_authorized":False,"externalActions":False}
