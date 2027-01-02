"""A057 / D38: corpus and CLI recovery rehearsal in disposable local directories."""
from __future__ import annotations

import hashlib
import tempfile
from pathlib import Path
import os
import stat

from regi069_cli import ROOT,verify_origins,demo_request,run_request,verify_output,prepare_snapshots,encode
from regi033_review_cards import materialize
from regi061_knowledge_search import load_cards
from regi026_knowledge_queue import utc_today
from regi084_dashboard import render_verified_cli
from regi066_interop import run_rehearsal

MAX_FILE=512_000
CLI_FILES={"request.json","origins.json","queue.json","capacity-input.json","capacity.json","knowledge.json",
           "experiments.json","manifest.json","index.json","status.json"}

def sha(data):
    return hashlib.sha256(data).hexdigest()

def fingerprints(directory,expected_names=None):
    """Fingerprint a bounded directory of generated regular files, never follow links."""
    directory=Path(directory).absolute()
    if directory.resolve()!=directory or not directory.is_dir():
        raise ValueError("unsafe_rehearsal_directory")
    names=sorted(p.name for p in directory.iterdir())
    if not 1<=len(names)<=42 or expected_names is not None and set(names)!=set(expected_names):
        raise ValueError("unexpected_rehearsal_files")
    result={}
    for name in names:
        fd=os.open(directory/name,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK)
        with os.fdopen(fd,"rb") as f:
            before=os.fstat(f.fileno())
            if not stat.S_ISREG(before.st_mode) or before.st_size>MAX_FILE or before.st_nlink!=1:
                raise ValueError("unsafe_rehearsal_file")
            raw=f.read(MAX_FILE+1)
            after=os.fstat(f.fileno())
            if len(raw)>MAX_FILE or (before.st_size,before.st_mtime_ns,before.st_ino)!=(after.st_size,after.st_mtime_ns,after.st_ino):
                raise ValueError("changed_rehearsal_file")
        result[name]=sha(raw)
    if {p.name for p in directory.iterdir()}!=set(names):raise ValueError("rehearsal_directory_changed")
    return result

def verify_complete_corpus(directory,reference):
    """The search loader checks individual bundles; enforce complete reference here."""
    if fingerprints(directory,set(reference))!=reference:
        raise ValueError("corpus_reference_mismatch")
    return load_cards(directory)

def blocked(call):
    try:call()
    except (ValueError,OSError,KeyError,TypeError):return True
    return False

def verify_clean(output):
    result=verify_output(output)
    return (result["integrity_matches"] is True and result["historical_index_matches"] is True
            and result["physical_counts"]=={"COINCIDE":7} and result["approval"]=="NO_EVALUADA")

def recovery_review(root,risk_result):
    """Rebuild from verified repository sources, not from altered bytes or production memory."""
    checks={};details={"mode":"offline_disposable_corpus_and_cli_recovery_rehearsal",
        "real_memory_recovered":False,"cross_device_verified":False,"cloud_write_performed":False,
        "execution_authorized":False,"automatic_application":False,"external_sources_verified":False,
        "owner_review_required":True,"ai_calls":0,"external_actions":0,"spending_eur":0}
    if Path(root).resolve()!=ROOT.resolve():
        return {"actual_repository_scope":False},details
    checks["actual_repository_scope"]=True
    origin=verify_origins(root)
    checks["pinned_origin_manifest_complete"]=len(origin["entries"])==24
    checks["current_risk_result_scope"]=(all(type(risk_result.get(k)) is int and risk_result[k]>=0 for k in ("risks_total","high","medium"))
        and risk_result["risks_total"]>0 and risk_result["high"]+risk_result["medium"]<=risk_result["risks_total"])
    day=utc_today()
    with tempfile.TemporaryDirectory(prefix="regi086-") as tmp:
        work=Path(tmp)
        corpus=work/"corpus";corpus.mkdir()
        counts=materialize(corpus)
        # load_cards compares canonically against the content-identity
        # structure of the real curated repository corpus (not network truth).
        cards,department_count=load_cards(corpus)
        source_count=len({card["evidence_id"] for card in cards})
        base_corpus=fingerprints(corpus)
        checks["original_real_corpus_verified"]=(counts["source_count"]==source_count==7 and len(base_corpus)==counts["department_count"]==department_count==26
              and counts["card_count"]==len(cards)==45 and all(c["review_status"]=="pending_review" and c["execution_authorized"] is False
                  and c["publication_authorized"] is False and c["department_id"]!="D13" for c in cards))
        output=work/"cli";status=run_request(demo_request(root),corpus,output,root=root,reference_date=day)
        base_cli=fingerprints(output,CLI_FILES)
        checks["fresh_cli_integrity_and_no_execution"]=(verify_clean(output) and status["artifact_matches"]==7
                and status["executed_units"]==0 and status["reservations_made"]==0 and status["automatic_application"] is False)
        snapshots=work/"snapshots";snapshot_count=prepare_snapshots(snapshots,root)
        interop=work/"interop.json"
        # Existing 066 runs only SHA-pinned snapshot scripts in a stripped
        # environment and denies network/process creation inside child probes.
        interop_result=run_rehearsal(snapshots,reference_date=day,fault="absence_and_change")
        interop.write_bytes(encode(interop_result))
        interop_sha=sha(interop.read_bytes())
        clean_page=render_verified_cli(output,interop)
        page_sha=sha(clean_page.encode("utf-8"))
        checks["dashboard_accepts_verified_chain"]=(len(clean_page)>0 and snapshot_count==interop_result["snapshot_files_verified_pre_and_post"]
            and interop_result["clean_inventory"]["physical_counts"]=={"COINCIDE":5}
            and interop_result["fault_inventory"]["physical_counts"]=={"AUSENTE":1,"CAMBIADO":1,"COINCIDE":3}
            and interop_result["executed_units"]==interop_result["real_actions"]==interop_result["reservations_made"]==0)
        # All mutations are deliberately restricted to disposable files.
        first,second=sorted(base_corpus)[:2]
        (corpus/first).write_bytes(b"synthetic corruption\n")
        checks["changed_corpus_blocked"]=(blocked(lambda:load_cards(corpus)) and blocked(lambda:verify_complete_corpus(corpus,base_corpus)))
        # Test absence independently: the changed copy cannot be the reason
        # a different missing-only corpus is rejected.
        incomplete_corpus=work/"incomplete-corpus";incomplete_corpus.mkdir()
        materialize(incomplete_corpus)
        if fingerprints(incomplete_corpus)!=base_corpus:raise ValueError("incomplete_fixture_base_changed")
        (incomplete_corpus/second).unlink()
        # The existing loader may accept the remaining subset; never rely
        # on its expected-department count for completeness.
        legacy_missing_rejected=blocked(lambda:load_cards(incomplete_corpus))
        checks["incomplete_corpus_blocked_by_exact_reference"]=blocked(lambda:verify_complete_corpus(incomplete_corpus,base_corpus))
        (output/"knowledge.json").write_bytes(b"synthetic corruption\n")
        (output/"experiments.json").unlink()
        tampered=verify_output(output)
        checks["cli_detects_change_and_absence"]=(tampered["integrity_matches"] is False
             and tampered["historical_index_matches"] is False
             and tampered["physical_counts"]=={"AUSENTE":1,"CAMBIADO":1,"COINCIDE":5})
        checks["dashboard_refuses_tampered_chain"]=blocked(lambda:render_verified_cli(output,interop))
        # Recover by regenerating from the pinned source in new directories,
        # not overwriting, trusting or editing the damaged copy.
        recovered_corpus=work/"recovered-corpus";recovered_corpus.mkdir()
        materialize(recovered_corpus)
        recovered_cards,recovered_departments=verify_complete_corpus(recovered_corpus,base_corpus)
        checks["corpus_recreated_byte_identical"]=(fingerprints(recovered_corpus)==base_corpus and recovered_departments==department_count and recovered_cards==cards)
        recovered_output=work/"recovered-cli"
        recovered_status=run_request(demo_request(root),recovered_corpus,recovered_output,root=root,reference_date=day)
        checks["cli_recreated_byte_identical"]=(verify_clean(recovered_output)
                 and fingerprints(recovered_output,CLI_FILES)==base_cli and recovered_status==status)
        checks["dashboard_recreated_byte_identical"]=(sha(render_verified_cli(recovered_output,interop).encode("utf-8"))==page_sha
                    and sha(interop.read_bytes())==interop_sha)
        checks["damaged_copies_preserved_not_overwritten"]=(not (incomplete_corpus/second).exists() and not (output/"experiments.json").exists()
                    and (corpus/first).read_bytes()==(output/"knowledge.json").read_bytes()==b"synthetic corruption\n")
        checks["source_origins_unchanged_and_date_stable"]=(verify_origins(root)==origin and utc_today()==day)
        details.update(source_count=source_count,card_count=len(cards),corpus_files=len(base_corpus),
                 origin_files=len(origin["entries"]),cli_files=len(base_cli),cli_manifest_sha256=status["manifest_sha256"],
                 cli_index_sha256=status["index_sha256"],corpus_fingerprint_sha256=sha(encode(base_corpus)),
                 cli_fingerprint_sha256=sha(encode(base_cli)),dashboard_html_sha256=page_sha,interop_sha256=interop_sha,
                 snapshot_files_verified=snapshot_count,detected_faults=tampered["physical_counts"],
                 upstream_search_rejected_missing_bundle=legacy_missing_rejected,complete_corpus_gate_applied_by_reviewer=True,
                 recovery_scope="regenerated_fictional_cli_and_curated_public_corpus_in_new_temporary_directories")
    return checks,details
