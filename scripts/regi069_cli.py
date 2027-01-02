"""CLI de capacidades offline integradas. Solo entradas ficticias y corpus curado."""
from __future__ import annotations

import argparse
from datetime import date
import hashlib
import json
import os
import stat
from pathlib import Path
import re
import shutil
import tempfile

ROOT = Path(__file__).resolve().parent.parent
ORIGINS = "governance/REGI_069_ORIGENES.json"
HEX40 = re.compile(r"[a-f0-9]{40}\Z")
HEX64 = re.compile(r"[a-f0-9]{64}\Z")
SAFE_PATH = re.compile(r"(?:scripts|governance)/[A-Za-z0-9_.-]+\Z")
FILE_LIMIT = 256_000


def fail(condition, message):
    if not condition:
        raise ValueError(message)


def encode(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2, allow_nan=False)+"\n").encode()


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def checked_path(path):
    """Trusted local directory only; reject symlink ancestors and traversal."""
    absolute = Path(path).absolute()
    fail(".." not in absolute.parts and absolute.resolve() == absolute,
         "unsafe_path")
    return absolute


def read_json(path, limit=FILE_LIMIT):
    path = checked_path(path)
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, "rb") as stream:
        info = os.fstat(stream.fileno())
        fail(stat.S_ISREG(info.st_mode) and info.st_size <= limit,
             "unsafe_or_oversized_input")
        raw = stream.read(limit + 1)
        fail(len(raw) <= limit, "unsafe_or_oversized_input")
    def pairs(items):
        d = {}
        for k,v in items:
            fail(k not in d, "duplicate_key")
            d[k] = v
        return d
    def constant(_):
        raise ValueError("nonfinite")
    return json.loads(raw.decode("utf-8"), object_pairs_hook=pairs, parse_constant=constant)


def verify_origins(root=ROOT):
    """Check exact byte fingerprints against repository-pinned manifest, not a signature."""
    m = read_json(root/ORIGINS)
    fail(type(m) is dict and set(m)=={"schema","base","entries"} and m["schema"]==1, "origin_manifest")
    fail(type(m["base"]) is str and HEX40.fullmatch(m["base"]) is not None, "origin_base")
    fail(type(m["entries"]) is list and len(m["entries"])==24, "origin_count")
    seen=set()
    for e in m["entries"]:
        fail(type(e) is dict and set(e)=={"path","source_commit","git_blob_sha","sha256"}, "origin_entry")
        name=e["path"]
        fail(type(name) is str and SAFE_PATH.fullmatch(name) is not None and name not in seen, "origin_path")
        fail(all(type(e[k]) is str and HEX40.fullmatch(e[k]) for k in ("source_commit","git_blob_sha"))
             and type(e["sha256"]) is str and HEX64.fullmatch(e["sha256"]), "origin_hash")
        seen.add(name)
        p=root/name
        fail(p.is_file() and not p.is_symlink() and p.parent.resolve()==p.parent.absolute(), "unsafe_origin")
        fail(p.stat().st_size <= FILE_LIMIT, "origin_size")
        raw=p.read_bytes()
        blob=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
        fail(digest(raw)==e["sha256"] and blob==e["git_blob_sha"], "origin_mismatch:"+name)
    return m


def demo_request(root=ROOT):
    return {
        "classification":"FICTIONAL_INTERNAL_WORK",
        "queue":read_json(root/"scripts/regi064_fixture.json"),
        "estimates":{
            "LEARN":{"units":2,"minutes_per_unit":12,"estimated_eur_cents":0},
            "DOC":{"units":1,"minutes_per_unit":7,"estimated_eur_cents":0}
        },
        "capacity":{"cycle_minutes":30,"window_minutes":30,"lanes":1,"reserve_minutes":5,"ops_per_cycle":3},
        "queries":[{"text":"service worker","department":"D31","limit":5},
                   {"text":"idioma HTML","department":"D34","limit":5},
                   {"text":"xyznotfound","department":None,"limit":5}],
    }


def validate_request(req):
    fail(type(req) is dict and set(req)=={"classification","queue","estimates","capacity","queries"}
         and req["classification"]=="FICTIONAL_INTERNAL_WORK", "fictional_request_required")
    fail(type(req["capacity"]) is dict and set(req["capacity"])=={
        "cycle_minutes","window_minutes","lanes","reserve_minutes","ops_per_cycle"}, "capacity_fields")
    fail(type(req["queries"]) is list and 1<=len(req["queries"])<=8, "query_count")
    for q in req["queries"]:
        fail(type(q) is dict and set(q)=={"text","department","limit"}, "query_fields")
        fail(type(q["text"]) is str and 1<=len(q["text"])<=160, "query_text")
        fail(q["department"] is None or type(q["department"]) is str, "query_department")
        fail(type(q["limit"]) is int and 1<=q["limit"]<=10, "query_limit")


def prepare_snapshots(target, root=ROOT):
    # Uses already integrated bytes, not Git fetch or another copy in the repo.
    verify_origins(root)
    from regi066_interop import SNAPSHOTS, verify_snapshots
    target=checked_path(target)
    target.mkdir(exist_ok=False)
    for series,files in SNAPSHOTS.items():
        dest=target/series/"scripts"
        dest.mkdir(parents=True)
        for name in files:
            shutil.copyfile(root/"scripts"/name,dest/name)
    return verify_snapshots(target)


def run_request(req, corpus, output, root=ROOT, reference_date=None):
    output = checked_path(output)
    origin=verify_origins(root)
    validate_request(req)
    # Only import modules once source bytes match the pinned manifest.
    from regi061_knowledge_search import search
    from regi062_inventory import inventory
    from regi063_capacity import simulate
    from regi064_queue import plan
    from regi065_experiments import demo_cases,run_cases
    from regi066_interop import capacity_input,check_capacity
    q=plan(req["queue"])
    # REGI-066 adapter preserves rank; max four proposals by the original contract.
    config=capacity_input(q,req["estimates"],window_minutes=req["capacity"]["window_minutes"])
    config.update(req["capacity"])
    cap=simulate(config)
    check_capacity(cap,config)
    hits=[search(corpus,item["text"],department=item["department"],limit=item["limit"],as_of=reference_date)
          for item in req["queries"]]
    for hit in hits:
        fail(hit["automatic_execution"] is False and hit["external_sources_verified"] is False, "knowledge_contract")
        fail(all(x["review_status"]=="pending_review" and x["execution_authorized"] is False
                 and x["publication_authorized"] is False for x in hit["results"]), "knowledge_review_contract")
    experiments=run_cases(demo_cases())
    fail(experiments["real_actions"]==0 and experiments["auto_applied"] is False
         and experiments["deployment"] is False, "experiment_contract")
    fail(all(e["decision"]=="PENDING_HUMAN_REVIEW" for e in experiments["results"]), "experiment_decision")
    fail(verify_origins(root)==origin, "origin_changed")
    artifacts={
        "request.json":req, "origins.json":origin, "queue.json":q,
        "capacity-input.json":config,"capacity.json":cap,
        "knowledge.json":{"queries":hits,"source_corpus":"REGI-033","automatic_application":False},
        "experiments.json":experiments,
    }
    # New directory only; marker written last after hash verification.
    output.mkdir(exist_ok=False)
    entries=[]
    for name,value in sorted(artifacts.items()):
        raw=encode(value)
        with (output/name).open("xb") as fp: fp.write(raw)
        entries.append({"id":name[:-5],"version":"v1","path":name,"sha256":digest(raw),"declared_state":"PREPARADO"})
    manifest={"schema":1,"entries":entries}
    idx=inventory(output,manifest)
    fail(idx["physical_counts"]=={"COINCIDE":len(entries)} and not idx["needs_review"]
         and idx["approval"]=="NO_EVALUADA", "artifact_integrity")
    for name,value in (("manifest.json",manifest),("index.json",idx)):
        with (output/name).open("xb") as fp: fp.write(encode(value))
    status={
        "classification":"OFFLINE_CLI_RESULTS_NOT_REAL_ACTIONS",
        "complete":True, "approval":"NO_EVALUADA","executed_units":0,"reservations_made":0,
        "quota_verified":False,"automatic_application":False,
        "queries":len(hits), "matches":[h["match_count"] for h in hits],
        "proposed_order":q["proposed_order"], "planned_units":cap["planned_units"],
        "experiments":len(experiments["results"]), "artifact_matches":len(entries),
        "manifest_sha256":digest(encode(manifest)), "index_sha256":digest(encode(idx)),
    }
    with (output/"status.json").open("xb") as fp: fp.write(encode(status))
    return status


def verify_output(output):
    from regi062_inventory import inventory
    output = checked_path(output)
    status=read_json(output/"status.json")
    fail(status.get("classification")=="OFFLINE_CLI_RESULTS_NOT_REAL_ACTIONS" and status.get("complete") is True
         and status.get("approval")=="NO_EVALUADA"
         and all(type(status.get(key)) is int and status[key] == 0
                 for key in ("executed_units", "reservations_made"))
         and status.get("quota_verified") is False
         and status.get("automatic_application") is False, "incomplete_or_invalid_status")
    m=read_json(output/"manifest.json")
    idx=read_json(output/"index.json")
    fail(digest((output/"manifest.json").read_bytes())==status["manifest_sha256"]
         and digest((output/"index.json").read_bytes())==status["index_sha256"],"evidence_metadata_changed")
    report=inventory(output,m)
    return {"integrity_matches":not report["needs_review"],"approval":"NO_EVALUADA",
            "physical_counts":report["physical_counts"],"historical_index_matches":report==idx,
            "notice":"Manifiesto local no firmado; integridad no equivale a aprobación."}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    mode=parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--demo-request",action="store_true")
    mode.add_argument("--request",type=Path)
    mode.add_argument("--prepare-snapshots",type=Path)
    mode.add_argument("--verify-output",type=Path)
    parser.add_argument("--corpus",type=Path,help="Corpus REGI-033 existente y autorizado; si se omite, materializar en temporal con fecha UTC vigente.")
    parser.add_argument("--output",type=Path)
    parser.add_argument("--as-of",type=date.fromisoformat,help="Fecha explícita de evaluación (modo reproducible, no revalida fuentes).")
    args=parser.parse_args()
    try:
        verify_origins()
        if args.demo_request:
            result=demo_request()
        elif args.prepare_snapshots:
            result={"snapshots":prepare_snapshots(args.prepare_snapshots)}
        elif args.verify_output:
            result=verify_output(args.verify_output)
            print(encode(result).decode(),end="")
            return 0 if result["integrity_matches"] and result["historical_index_matches"] else 1
        else:
            fail(args.output is not None,"output_required")
            req=read_json(args.request)
            if args.corpus:
                result=run_request(req,args.corpus,args.output,reference_date=args.as_of)
            else:
                from regi033_review_cards import materialize
                with tempfile.TemporaryDirectory(prefix="regi069-corpus-") as path:
                    corpus=Path(path)
                    materialize(corpus)
                    result=run_request(req,corpus,args.output,reference_date=args.as_of)
        print(encode(result).decode(),end="")
        return 0
    except (ValueError,OSError,KeyError,TypeError,AttributeError,RecursionError,RuntimeError):
        print("REGI-069: entrada, origen o evidencia inválida; no se ha ejecutado tarea externa.",file=__import__("sys").stderr)
        return 2


if __name__=="__main__":
    raise SystemExit(main())
