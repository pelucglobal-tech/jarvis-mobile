"""Offline screening for zero-budget automated income ideas; never predicts earnings."""
ALLOWED=("educational_channel","digital_resource","affiliate_content","newsletter")
BLOCKED=("microtask","paid_survey","manual_gig","trading","gambling","paid_ads")
def screen_opportunity(item):
    if not isinstance(item,dict): raise ValueError("opportunity_invalid")
    kind=item.get("kind")
    if kind in BLOCKED:
        return {"agent":"A075_automated_income_screener","status":"rejected_low_priority_or_high_risk","reason":"not_aligned_with_automated_zero_budget_strategy","budgetEUR":0,"income_guaranteed":False,"external_actions":False}
    if kind not in ALLOWED: raise ValueError("opportunity_kind_unknown")
    if item.get("startupCostEUR")!=0 or item.get("monthlyCostEUR")!=0:
        return {"agent":"A075_automated_income_screener","status":"blocked_nonzero_or_unknown_cost","budgetEUR":0,"income_guaranteed":False,"external_actions":False}
    evidence=item.get("evidence")
    if not isinstance(evidence,list) or len(evidence)<2 or any(not isinstance(x,str) or not x.startswith("https://") for x in evidence):
        return {"agent":"A075_automated_income_screener","status":"blocked_insufficient_evidence","budgetEUR":0,"income_guaranteed":False,"external_actions":False}
    owner_fit=item.get("ownerFit")
    if owner_fit not in ("education_tutorials","digital_knowledge","general"):
        return {"agent":"A075_automated_income_screener","status":"owner_review_required","reason":"fit_not_confirmed","budgetEUR":0,"income_guaranteed":False,"external_actions":False}
    return {"agent":"A075_automated_income_screener","status":"owner_review_required","kind":kind,"evidenceCount":len(evidence),"budgetEUR":0,"income_guaranteed":False,"external_actions":False,"publishing_authorized":False,"note":"Screening is not proof of demand, eligibility, monetization or revenue."}
