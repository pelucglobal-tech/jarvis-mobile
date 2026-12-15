#!/usr/bin/env python3
"""REGI supervised background worker: validate internal drafts and report safe research."""
from __future__ import annotations

import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(".")
BATCH = ROOT / "video-production/aula-digital/SHORTS_BATCH_2026-12-13.json"
ADDITIONAL_BATCHES = [
    ROOT / "video-production/aula-digital/SHORTS_BATCH_2026-12-13-02.json",
    ROOT / "video-production/aula-digital/SHORTS_BATCH_2026-12-13-03.json",
    ROOT / "video-production/aula-digital/SHORTS_BATCH_2026-12-14-04.json",
    ROOT / "video-production/aula-digital/SHORTS_BATCH_2026-12-14-05.json",
    ROOT / "video-production/aula-digital/SHORTS_BATCH_2026-12-14-06.json",
]
RESEARCH = ROOT / "output/safe-source-research.json"
OUT = ROOT / "output"
REQUIRED_KEYS = {"id", "title", "durationSeconds", "stage", "source", "publish_authorized", "external_actions"}


def load_json(path: Path):
    with path.open(encoding="utf-8") as handle:
        return json.load(handle)


def inspect_script(source: Path, title: str) -> dict:
    """Check structure only; this does not certify factual accuracy or rights."""
    text = source.read_text(encoding="utf-8")
    folded = text.casefold()
    # Some approved draft batches put the hook as the first spoken sentence
    # rather than labelling it "Gancho". Accept either documented format.
    spoken_opening = re.search(r"locuci[oó]n[^\n]*\n\s*[«\"¿¡]", text, re.IGNORECASE) is not None
    checks = {
        "title_present": title.casefold() in folded,
        "hook_or_spoken_opening_present": "gancho" in folded or spoken_opening,
        "narration_present": "locución" in folded or "locucion" in folded,
        "storyboard_present": "storyboard" in folded,
        "subtitles_present": "subtítulos" in folded or "subtitulos" in folded,
    }
    passed = all(checks.values())
    return {
        "checks": checks,
        "passed": passed,
        "status": "structure_complete_owner_review_required" if passed else "blocked_missing_script_sections",
    }


def build_report(batch_path: Path = BATCH, research_path: Path = RESEARCH, out_dir: Path = OUT, root_dir: Path = ROOT) -> dict:
    additional = [root_dir / path.relative_to(ROOT) for path in ADDITIONAL_BATCHES]
    batch_paths = [batch_path] + [path for path in additional if path.is_file()]
    batches = [load_json(path) for path in batch_paths]
    tasks = []
    batch_ids = []
    seen_batch_ids = set()
    seen_task_ids = set()

    for batch in batches:
        if batch.get("policy") != "planning_only_owner_review_required":
            raise ValueError("Batch policy must require owner review")
        if batch.get("publishing_authorized") is not False or batch.get("external_actions") is not False:
            raise ValueError("Batch-level external-action gate must remain closed")
        items = batch.get("items")
        if not isinstance(items, list) or not items:
            raise ValueError("Batch must contain at least one item")
        batch_id = batch.get("batchId")
        if not isinstance(batch_id, str) or not batch_id.strip() or batch_id in seen_batch_ids:
            raise ValueError("Batch IDs must be non-empty and unique")
        seen_batch_ids.add(batch_id)
        batch_ids.append(batch_id)

        for item in items:
            if not isinstance(item, dict) or not REQUIRED_KEYS.issubset(item):
                raise ValueError("Each item must contain all required fields")
            task_id, title, source_name = item["id"], item["title"], item["source"]
            if not isinstance(task_id, str) or not task_id.strip() or task_id in seen_task_ids:
                raise ValueError("Task IDs must be non-empty and unique across all batches")
            if not isinstance(title, str) or not title.strip():
                raise ValueError(f"Missing title for {task_id}")
            if not isinstance(source_name, str) or not source_name.strip():
                raise ValueError(f"Missing source path for {task_id}")
            seen_task_ids.add(task_id)
            stage = item["stage"]
            if not isinstance(stage, str) or stage not in {"script", "ready_for_review"}:
                raise ValueError(f"Unsupported stage for {task_id}")
            if item["publish_authorized"] is not False or item["external_actions"] is not False:
                raise ValueError(f"External action gate must remain closed for {task_id}")
            duration = item["durationSeconds"]
            if isinstance(duration, bool) or not isinstance(duration, int) or not 10 <= duration <= 30:
                raise ValueError(f"Short duration must be between 10 and 30 seconds for {task_id}")
            source = (root_dir / source_name).resolve()
            if root_dir.resolve() not in source.parents or not source.is_file():
                raise ValueError(f"Missing or unsafe source package for {task_id}")
            content_review = inspect_script(source, title)
            next_step = (
                "owner_editorial_review_then_render"
                if content_review["passed"] else "complete_missing_script_sections"
            )
            tasks.append({
                "id": task_id,
                "title": title,
                "duration_seconds": duration,
                "stage": stage,
                "next_step": next_step,
                "source_exists": True,
                "structural_content_review": content_review,
                "publish_authorized": False,
                "external_actions": False,
            })

    research_records = []
    if research_path.is_file():
        data = load_json(research_path)
        if not isinstance(data, list):
            raise ValueError("Research output must be a list")
        for record in data:
            if not isinstance(record, dict):
                raise ValueError("Each research record must be an object")
            research_records.append({
                "title": str(record.get("title", "")),
                "url": str(record.get("url", "")),
                "fetch_ok": record.get("fetch_ok") is True,
                "checked_at_utc": str(record.get("checked_at_utc", "")),
                "excerpt": str(record.get("excerpt", ""))[:650],
                "error": str(record.get("error", ""))[:180],
            })

    structurally_complete = sum(1 for task in tasks if task["structural_content_review"]["passed"])
    report = {
        "worker": "REGI_SUPERVISED_BACKGROUND_WORKER",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "mode": "internal_only_no_ai_no_secrets",
        "batch_ids": batch_ids,
        "content_tasks": tasks,
        "public_research": {
            "sources_checked": len(research_records),
            "sources_available": sum(1 for row in research_records if row["fetch_ok"]),
            "records": research_records,
        },
        "owner_gates": {
            "publishing": "blocked_until_explicit_owner_approval",
            "external_contact": "blocked",
            "spending": "blocked",
            "account_creation_or_applications": "blocked",
        },
        "summary": {
            "batches_checked": len(batch_ids),
            "shorts_checked": len(tasks),
            "scripts_structurally_complete": structurally_complete,
            "scripts_missing_sections": len(tasks) - structurally_complete,
            "videos_rendered": 0,
            "videos_published": 0,
            "revenue_generated": 0,
        },
    }
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "regi-background-worker.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    lines = [
        "# REGI — Informe del trabajador supervisado", "",
        f"- Generado (UTC): {report['generated_at_utc']}",
        "- Modo: tareas internas; sin IA, secretos, gastos ni acciones externas.",
        f"- Lotes revisados: {len(batch_ids)}",
        f"- Guiones comprobados: {len(tasks)}",
        f"- Estructura completa: {structurally_complete}",
        f"- Guiones con secciones pendientes: {len(tasks) - structurally_complete}",
        "- La comprobación estructural no certifica exactitud factual, licencias ni calidad editorial.",
        "- Vídeos renderizados: 0",
        "- Publicaciones: 0", "",
        "## Cola de producción",
    ]
    for task in tasks:
        checks = task["structural_content_review"]["checks"]
        missing = [name for name, passed in checks.items() if not passed]
        lines += [
            f"### {task['id']} — {task['title']}",
            f"- Duración objetivo: {task['duration_seconds']} s",
            f"- Estado del lote: {task['stage']}",
            f"- Control estructural: {task['structural_content_review']['status']}",
            f"- Siguiente paso: {task['next_step']}",
            f"- Secciones pendientes: {', '.join(missing) if missing else 'ninguna'}",
            "",
        ]
    lines += [
        "## Investigación pública",
        f"- Fuentes disponibles: {report['public_research']['sources_available']}/{len(research_records)}",
        "- Los extractos son señales para revisión; no confirman vacantes, elegibilidad ni pagos.", "",
        "## Límites de autorización",
        "- Publicar, contactar, gastar, crear cuentas o solicitar trabajos sigue bloqueado.",
        "- No se han generado ingresos ni se garantiza monetización.", "",
    ]
    (out_dir / "regi-background-worker.md").write_text("\n".join(lines), encoding="utf-8")
    return report


def main() -> int:
    report = build_report()
    print(f"REGI background worker: {len(report['content_tasks'])} scripts checked across {len(report['batch_ids'])} batches")
    print(f"Structurally complete: {report['summary']['scripts_structurally_complete']}; missing sections: {report['summary']['scripts_missing_sections']}")
    print(f"Public sources available: {report['public_research']['sources_available']}/{report['public_research']['sources_checked']}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"Worker blocked safely: {exc}", file=sys.stderr)
        raise SystemExit(1)
