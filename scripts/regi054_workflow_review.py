"""A051 / D32: static conservative workflow scope audit, no Actions API or execution."""
from pathlib import Path
import hashlib
import re

WORKFLOWS=Path(".github/workflows")
SENSITIVE=re.compile(r"\bsecrets\s*(?:\.|\[|\b)|\bsecrets\s*:\s*inherit\b",re.I)
PRODUCTION_HOST=re.compile(r"https://[a-z0-9.-]+\.workers\.dev\b",re.I)
DEPLOY=re.compile(r"cloudflare/wrangler-action@|actions/deploy-pages@|\bwrangler(?:@[\w.]+)?\s+deploy\b(?![^\n]*--dry-run)|\bwrangler(?:@[\w.]+)?\s+d1\s+execute\b[^\n]*--remote|\bwrangler(?:@[\w.]+)?\s+secret\s+put\b|\bcommand:\s*deploy\b(?![^\n]*--dry-run)",re.I)
MAIN_GUARDS={"github.ref == 'refs/heads/main'",'github.ref == "refs/heads/main"'}
SUPPORTED_EVENTS={"push","pull_request","workflow_dispatch","schedule"}
SUPPORTED_ROOT={"name","on","permissions","concurrency","jobs","env","run-name","defaults"}

def read_workflow(path):
    if path.is_symlink() or not path.is_file() or path.stat().st_size>500_000:
        raise ValueError("workflow_file_invalid")
    raw=path.read_bytes()
    if len(raw)>500_000:raise ValueError("workflow_file_oversize")
    return raw.decode("utf-8"),hashlib.sha256(raw).hexdigest()

def mapping_sections(lines,indent):
    """Recognize only the repository's ordinary block mappings, never arbitrary YAML."""
    entries={}
    current=None
    for number,line in lines:
        if not line.strip() or line.lstrip().startswith("#"):continue
        if "\t" in line[:len(line)-len(line.lstrip())]:raise ValueError("unsupported_yaml_indent")
        spaces=len(line)-len(line.lstrip(" "))
        if spaces<indent:raise ValueError("unexpected_mapping_indent")
        if spaces==indent:
            m=re.fullmatch(r"[ ]{"+str(indent)+r"}([\w-]+):(?:[ ]*(.*))?",line)
            if not m or m[1] in entries:raise ValueError("unsupported_or_duplicate_mapping_key")
            current=m[1];entries[current]={"value":(m[2] or "").strip(),"line":number,"children":[]}
        elif current is None:raise ValueError("orphan_mapping_content")
        else:entries[current]["children"].append((number,line))
    return entries

def scalar(value):
    v=value.strip()
    if len(v)>=2 and v[0] in "'\"" and v[-1]==v[0]:return v[1:-1]
    return v

def read_branches(event):
    if event["value"] or not event["children"]:return None
    children=mapping_sections(event["children"],4)
    if "branches-ignore" in children or "tags" in children or "tags-ignore" in children:return None
    branch=children.get("branches")
    if branch is None:return None
    if branch["value"]:
        val=branch["value"]
        if not (val.startswith("[") and val.endswith("]")) or branch["children"]:raise ValueError("unsupported_branch_list")
        return [scalar(v) for v in val[1:-1].split(",")]
    values=[]
    for _,line in branch["children"]:
        m=re.fullmatch(r" {6}- +(.+)",line)
        if not m:raise ValueError("unsupported_branch_list")
        values.append(scalar(m[1]))
    return values

def read_permissions(section, indent):
    if section is None:return False
    if section["value"]=="{}" and not section["children"]:return True
    if section["value"] or not section["children"]:return False
    values=mapping_sections(section["children"],indent)
    return bool(values) and all(not row["children"] and scalar(row["value"]) in {"read","none"} for row in values.values())

def main_guard(job):
    section=job.get("if")
    if not section or section["children"]:return False
    val=section["value"].strip()
    if val.startswith("${{") and val.endswith("}}"):val=val[3:-2].strip()
    return val in MAIN_GUARDS or val in {guard + " && github.event_name != 'pull_request'" for guard in MAIN_GUARDS}

def inspect(name,text):
    lines=list(enumerate(text.splitlines(),1))
    # Refuse YAML alias/merge syntax; ignore known shell/heredoc data only at step
    # indentation. This is intentionally a bounded policy scanner, not a YAML parser.
    if any(re.match(r"^\s*(?:<<:|[?]\s|---\s*$|\.\.\.\s*$)",line) for _,line in lines if len(line)-len(line.lstrip())<6):
        raise ValueError("unsupported_yaml_alias_or_marker")
    root=mapping_sections(lines,0)
    if set(root)-SUPPORTED_ROOT or not {"on","jobs","permissions"}<=set(root) or root["on"]["value"] or root["jobs"]["value"]:
        raise ValueError("unsupported_workflow_shape")
    events=mapping_sections(root["on"]["children"],2)
    if not events or set(events)-SUPPORTED_EVENTS:
        raise ValueError("unsupported_or_privileged_trigger")
    push=read_branches(events["push"]) if "push" in events else None
    pr=read_branches(events["pull_request"]) if "pull_request" in events else None
    jobs=mapping_sections(root["jobs"]["children"],2)
    root_read=read_permissions(root.get("permissions"),2)
    findings=[]
    def finding(code,job=None,line=None):
        findings.append({"workflow":name,"job":job,"line":line,"code":code})
    if not root_read:finding("workflow_permissions_not_explicit_read_only",line=root["permissions"]["line"])
    root_other=[line for key,entry in root.items() if key!="jobs" for _,line in entry["children"]]
    root_sensitive=any(SENSITIVE.search(line) for line in root_other)
    if root_sensitive:finding("global_secret_scope_requires_review")
    deployment_jobs=0;secret_jobs=0;production_refs=0;isolated_jobs=0
    candidate_branch=bool(push and all(re.fullmatch(r"work/nexo/REGI-\d+",b) for b in push))
    for job_name,entry in jobs.items():
        if entry["value"]:raise ValueError("unsupported_inline_job")
        job=mapping_sections(entry["children"],4)
        if "permissions" in job and not read_permissions(job["permissions"],6):finding("job_permissions_not_read_only",job_name,job["permissions"]["line"])
        if "uses" in job:finding("reusable_job_unreviewed",job_name,job["uses"]["line"])
        content=[(number,line) for number,line in entry["children"] if not line.lstrip().startswith("#")]
        secrets=[number for number,line in content if SENSITIVE.search(line)]
        deploy=[number for number,line in content if DEPLOY.search(line)]
        prod=[number for number,line in content if PRODUCTION_HOST.search(line)]
        secret_jobs+=bool(secrets);deployment_jobs+=bool(deploy);production_refs+=bool(prod)
        for number,line in content:
            if re.search(r"(?:-X|--request)\s+POST\s+[^\n]*https://[^\s]+/api/ai/chat",line,re.I):
                finding("declared_live_inference_post_requires_owner_review",job_name,number)
        if candidate_branch:
            isolated_jobs+=1
            if set(events)!={"push"}:finding("candidate_trigger_not_push_only",job_name,entry["line"])
            if secrets or deploy or prod or root_sensitive:finding("candidate_job_has_sensitive_or_production_reference",job_name,(secrets+deploy+prod or [entry["line"]])[0])
            # Isolated branch checkouts must not retain an Actions token.
            steps=[]
            for number,line in job.get("steps",{}).get("children",[]):
                if re.match(r"^ {6}- ",line):steps.append([])
                if steps:steps[-1].append((number,line))
            for step in steps:
                if any("actions/checkout@" in line for _,line in step) and not any(re.fullmatch(r" {10}persist-credentials:\s*false\s*",line) for _,line in step):
                    finding("candidate_checkout_credentials_not_disabled",job_name,step[0][0])
        if deploy or secrets or root_sensitive:
            # PR branch filters select *base*, not checkout source, so never
            # credit them as a production-ref guard. A non-PR gate is separate.
            if "push" in events and push!=["main"]:
                finding("sensitive_push_not_main_only",job_name,(deploy+secrets or [entry["line"]])[0])
            if "workflow_dispatch" in events and not main_guard(job):
                finding("sensitive_manual_dispatch_not_main_guarded",job_name,(deploy+secrets or [entry["line"]])[0])
            if "pull_request" in events and not (main_guard(job) or (job.get("if",{}).get("value")=="github.event_name != 'pull_request'" and not job["if"]["children"])):
                finding("sensitive_job_not_excluded_from_pr",job_name,(deploy+secrets or [entry["line"]])[0])
            # Any checkout ref override in a sensitive job requires explicit review.
            if any(re.match(r"\s*ref\s*:",line) for _,line in content):
                finding("sensitive_checkout_ref_override_unreviewed",job_name,entry["line"])
    return {"workflow":name,"events":sorted(events),"push_branches":push,"pr_base_branches":pr,
            "jobs":len(jobs),"candidate_push_jobs":isolated_jobs,"secret_reference_jobs":secret_jobs,
            "production_reference_jobs":production_refs,"deployment_reference_jobs":deployment_jobs,
            "findings":findings}

def workflow_review(root):
    folder=root/WORKFLOWS
    if any((root/Path(*WORKFLOWS.parts[:i])).is_symlink() for i in range(1,len(WORKFLOWS.parts)+1)) or not folder.is_dir():
        raise ValueError("workflow_source_missing_or_symlink")
    paths=sorted(p for p in folder.iterdir() if p.suffix in (".yml",".yaml"))
    if not paths or len(paths)>200:raise ValueError("workflow_count_invalid")
    rows=[];findings=[];failed=[]
    for path in paths:
        try:
            text,sha=read_workflow(path)
            row=inspect(path.name,text);row["sha256"]=sha;rows.append(row)
            findings.extend(row["findings"])
        except (OSError,ValueError,UnicodeError):
            failed.append(path.name);findings.append({"workflow":path.name,"job":None,"line":None,"code":"unreviewable_workflow_syntax_or_file"})
    checks={"all_workflows_read_and_parsed_scoped_syntax":not failed,
            "all_workflow_and_job_permissions_read_only":not any("permissions_not" in f["code"] for f in findings),
            "candidate_jobs_isolated_from_secrets_and_production":not any(f["code"].startswith("candidate_") for f in findings),
            "sensitive_jobs_main_and_pr_scope_protected":not any(f["code"].startswith("sensitive_") or f["code"]=="global_secret_scope_requires_review" for f in findings),
            "no_unreviewed_reusable_jobs":not any(f["code"]=="reusable_job_unreviewed" for f in findings),
            "no_declared_live_inference_post":not any(f["code"]=="declared_live_inference_post_requires_owner_review" for f in findings)}
    details={"mode":"offline_versioned_workflow_scope_review","workflows_checked":len(paths),"workflows_parsed":len(rows),
             "jobs_checked":sum(row["jobs"] for row in rows),"candidate_jobs_checked":sum(row["candidate_push_jobs"] for row in rows),
             "secret_reference_jobs":sum(row["secret_reference_jobs"] for row in rows),"deployment_reference_jobs":sum(row["deployment_reference_jobs"] for row in rows),
             "production_reference_jobs":sum(row["production_reference_jobs"] for row in rows),"findings":findings,"findings_count":len(findings),
             "scope_status":"blocked_pending_workflow_review" if findings else "static_scope_checks_passed",
             "workflow_evidence":rows,"limitations":"Bounded indentation/source-marker scan, not full YAML/Actions semantics. Does not verify repo settings, environment protection, secret values, transitive scripts, token scopes or execution.",
             "production_verified":False,"live_account_permissions_verified":False,"quota_verified":False,
             "workflow_execution_authorized":False,"owner_review_required":True,
             "deployment_authorized":False,"external_actions":0,"ai_calls":0,"spending_eur":0}
    return checks,details
