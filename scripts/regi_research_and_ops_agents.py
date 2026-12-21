"""Offline research, Spanish education topic and infrastructure readiness agents."""
from __future__ import annotations
from urllib.parse import urlparse

def research_source_triage(records):
    if not isinstance(records,list) or len(records)>1000: raise ValueError("records_invalid")
    seen=set(); results=[]
    for row in records:
        if not isinstance(row,dict): raise ValueError("record_invalid")
        url=row.get("url")
        if not isinstance(url,str): raise ValueError("url_invalid")
        parsed=urlparse(url)
        if parsed.scheme!="https" or not parsed.netloc:
            status="blocked_non_https"
        elif url in seen:
            status="duplicate_source"
        else:
            status="owner_review_required"
        seen.add(url)
        results.append({"url":url,"status":status,
                        "hasTitle":bool(str(row.get("title","")).strip()),
                        "hasPublicationDate":bool(str(row.get("publishedAt","")).strip()),
                        "hasExcerpt":bool(str(row.get("excerpt","")).strip())})
    return {"agent":"A076_research_source_triage","results":results,
            "networkAccess":False,"claimsVerified":False}

def score_education_topic(topic):
    if not isinstance(topic,dict): raise ValueError("topic_invalid")
    required=("topic","audience","learningOutcome","sourceUrls","originalAngle")
    missing=[key for key in required if not topic.get(key)]
    if missing:
        return {"agent":"A077_spanish_education_topic_planner","status":"blocked_incomplete_brief","missing":missing,"score":0}
    urls=topic["sourceUrls"]
    if not isinstance(urls,list) or not urls or any(not isinstance(u,str) or not u.startswith("https://") for u in urls):
        return {"agent":"A077_spanish_education_topic_planner","status":"blocked_sources","missing":["valid_https_sources"],"score":0}
    score=0
    score+=2 if len(topic["topic"])>=12 else 0
    score+=2 if len(topic["learningOutcome"])>=20 else 0
    score+=2 if len(topic["originalAngle"])>=20 else 0
    score+=2 if len(urls)>=2 else 0
    score+=2 if topic.get("format") in ("short","tutorial","series") else 0
    return {"agent":"A077_spanish_education_topic_planner","status":"owner_review_required",
            "score":score,"maxScore":10,"language":"es","publishingAuthorized":False,
            "revenueForecast":None,"note":"Heuristic editorial prioritization only; no audience or revenue validation."}

def infrastructure_preflight(config):
    if not isinstance(config,dict): raise ValueError("config_invalid")
    required=("healthEndpointConfigured","ownerAuthRequired","corsRestricted","databaseBindingConfigured",
              "secretsStoredServerSide","loggingRedactsSecrets","zeroCostVerified")
    missing=[key for key in required if config.get(key) is not True]
    if config.get("debugMode") is True: missing.append("debug_mode_must_be_disabled")
    return {"agent":"A078_infrastructure_preflight","status":"blocked" if missing else "owner_review_required",
            "missingControls":missing,"secretsRead":False,"networkAccess":False,
            "deploymentAuthorized":False,"budgetEUR":0}
