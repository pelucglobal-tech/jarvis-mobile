"""Fresh offline dashboard from the candidate's reviewed corpus and synthetic demo only."""
from __future__ import annotations

import argparse
from pathlib import Path
import tempfile
import sys
import hashlib

import regi070_dashboard as dashboard
from regi069_cli import ROOT, demo_request, prepare_snapshots, run_request, verify_output, encode, validate_request
from regi033_review_cards import materialize
from regi066_interop import run_rehearsal
from regi088_corpus_gate import verify_recorded_searches

FILES = {"knowledge": "knowledge.json", "inventory": "index.json",
         "capacity": "capacity.json", "queue": "queue.json",
         "experiments": "experiments.json", "status": "status.json"}
EXPECTED = {"request.json", "origins.json", "queue.json", "capacity-input.json",
            "capacity.json", "knowledge.json", "experiments.json"}


def render_verified_cli(output: Path, interop: Path) -> str:
    """Check all seven artifact hashes, not only the status/index relationship."""
    output = dashboard.checked_path(output)
    result = verify_output(output)
    dashboard.require(result["integrity_matches"] is True
                      and result["historical_index_matches"] is True
                      and result["physical_counts"] == {"COINCIDE": 7},
                      "integridad CLI")
    manifest, manifest_hash = dashboard.read_report(output / "manifest.json")
    entries = manifest["entries"]
    dashboard.require(len(entries) == 7 and {e["path"] for e in entries} == EXPECTED,
                      "manifiesto CLI incompleto")
    by_path = {entry["path"]: entry["sha256"] for entry in entries}
    reports, hashes = {}, {}
    # Render only the public catalog from the current local candidate. All other
    # source data are produced by reviewed offline tools. No user/account inputs.
    catalog = ROOT / "preview/v0835/regi-org-catalog-v1.json"
    reports["catalog"], hashes["catalog"] = dashboard.read_report(catalog)
    reports["interop"], hashes["interop"] = dashboard.read_report(interop)
    for key, name in FILES.items():
        reports[key], hashes[key] = dashboard.read_report(output / name)
        if name in EXPECTED:
            dashboard.require(hashes[key] == by_path[name], "archivo CLI modificado")
    dashboard.require(reports["status"]["manifest_sha256"] == manifest_hash, "manifiesto CLI modificado")
    request, request_hash = dashboard.read_report(output / "request.json")
    dashboard.require(request_hash == by_path["request.json"], "solicitud CLI modificada")
    validate_request(request)
    mode, day = verify_recorded_searches(reports["knowledge"], request)
    dashboard.require(verify_output(output) == result, "resultado CLI modificado")
    document = dashboard.render(reports, hashes)
    date_text = ("Fecha UTC explícita de referencia histórica" if mode == "explicit_reference_date"
                 else "Fecha UTC declarada al generar la consulta")
    note = (f"<p class=muted>{date_text}: {dashboard.esc(day)}. "
            "No acredita vigencia actual ni revalida fuentes.</p>")
    return document.replace('<section id="hechos">', note + '<section id="hechos">', 1)


def build(destination: Path) -> dict:
    checked = dashboard.checked_path(destination)
    dashboard.require(checked.suffix.lower() == ".html" and not checked.exists(),
                      "salida existente o inválida")
    with tempfile.TemporaryDirectory(prefix="regi084-") as work:
        root = Path(work)
        corpus = root / "corpus"
        corpus.mkdir()
        counts = materialize(corpus)
        cli = root / "cli"
        status = run_request(demo_request(), corpus, cli)
        snapshots = root / "snapshots"
        prepare_snapshots(snapshots)
        interop = root / "interop.json"
        with interop.open("xb") as file:
            file.write(encode(run_rehearsal(snapshots, fault="absence_and_change")))
        document = render_verified_cli(cli, interop)
    raw = (document + "\n").encode("utf-8")
    with checked.open("xb") as file:
        file.write(raw)
    return {"source_count": counts["source_count"], "knowledge_card_count": counts["card_count"],
            "catalog_department_count": 42, "artifact_matches": status["artifact_matches"],
            "matches": status["matches"], "executed_units": 0, "reservations_made": 0,
            "external_sources_verified": False, "actual_usage_verified": False,
            "html_sha256": hashlib.sha256(raw).hexdigest(), "html_bytes": len(raw)}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args(argv)
    try:
        print(encode(build(args.output)).decode(), end="")
        return 0
    except (ValueError, OSError, KeyError, TypeError, RecursionError, RuntimeError):
        print("REGI-084: entrada, evidencia o salida inválida; tablero no generado.", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
