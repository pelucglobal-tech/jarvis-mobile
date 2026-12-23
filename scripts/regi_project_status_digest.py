#!/usr/bin/env python3
"""Read-only project status and risk reports for REGI; no network or external actions."""
from __future__ import annotations
import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG = "preview/v0835/regi-org-catalog-v1.json"
REGISTRY = "governance/REGI_DEPARTMENT_AUTOMATION_REGISTRY_V1.json"
BATCHES = [
 "video-production/aula-digital/SHORTS_BATCH_2026-12-13.json",
 "video-production/aula-digital/SHORTS_BATCH_2026-12-13-02.json",
 "video-production/aula-digital/SHORTS_BATCH_2026-12-13-03.json",
 "video-production/aula-digital/SHORTS_BATCH_2026-12-14-04.json",
 "video-production/aula-digital/SHORTS_BATCH_2026-12-14-05.json",
 "video-production/aula-digital/SHORTS_BATCH_2026-12-14-06.json",
]
KNOWN_FILES = {
 "worker": "scripts/regi_internal_executor.py",
 "department_audit": "scripts/regi_department_dispatcher.py",
 "evidence_audit": "scripts/regi_registry_evidence_audit.py",
 "project_status": "scripts/regi_project_status_digest.py",
 "risk_audit": "scripts/regi_project_status_digest.py",
}
def load(root: Path, relative: str):
    return json.loads((root / relative).read_text(encoding="utf-8"))

def project_status(root: Path = ROOT, out_dir: Path | None = None) -> dict:
    catalog, registry = load(root, CATALOG), load(root, REGISTRY)
    departments = catalog.get("departments", [])
    entries = registry.get("departments", [])
    if len(departments) != 42 or len(entries) != 42:
        raise ValueError("project_registry_must_contain_42_departments")
    modes = {}
    for row in entries:
        mode = row.get("automationMode", "unknown")
        modes[mode] = modes.get(mode, 0) + 1
    agents = catalog.get("agents", [])
    existing = catalog.get("existingAgentProfiles", [])
    batch_rows, shorts = [], 0
    for name in BATCHES:
        path = root / name
        if not path.is_file():
            batch_rows.append({"file": name, "status": "missing", "shorts": 0})
            continue
        data = json.loads(path.read_text(encoding="utf-8"))
        count = len(data.get("items", []))
        shorts += count
        batch_rows.append({"file": name, "status": "present", "shorts": count})
    report = {
      "worker": "REGI_PROJECT_STATUS_DIGEST",
      "generated_at_utc": datetime.now(timezone.utc).isoformat(),
      "mode": "read_only_repository_snapshot",
      "departments_registered": len(departments),
      "automation_modes": modes,
      "agent_profiles_registered": len(agents) + len(existing),
      "agent_profiles_active": 0,
      "content_batches": batch_rows,
      "content_batches_present": sum(x["status"] == "present" for x in batch_rows),
      "shorts_in_registered_batches": shorts,
      "implementation_files": {key: (root / value).is_file() for key, value in KNOWN_FILES.items()},
      "milestones": [
        {"id":"M1","name":"Catálogo y gobierno de 42 departamentos","status":"present"},
        {"id":"M2","name":"Auditorías internas y cola de borradores","status":"present"},
        {"id":"M3","name":"Memoria cloud multi-dispositivo","status":"backend_read_write_test_passed_cross_device_validation_pending"},
        {"id":"M4","name":"IA conversacional real","status":"provider_disabled_until_zero_cost_quota_verified_mobile_validation_pending"},
        {"id":"M5","name":"Agentes autónomos activos","status":"blocked_until_separate_authorization"},
        {"id":"M6","name":"Publicación/contacto y monetización","status":"blocked_until_explicit_owner_approval"}
      ],
      "external_actions": 0, "ai_calls": 0, "spending_eur": 0,
      "runtime_success_claimed": False
    }
    if out_dir:
        out_dir.mkdir(parents=True, exist_ok=True)
        (out_dir/"regi-project-status-digest.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
        lines=["# REGI — Resumen del estado del proyecto","",f"- Departamentos registrados: {len(departments)}/42",f"- Perfiles de agentes registrados: {len(agents)+len(existing)}; activos: 0",f"- Lotes de contenido presentes: {report['content_batches_present']}/{len(BATCHES)}",f"- Piezas incluidas en lotes: {shorts}","","## Hitos"]
        lines += [f"- {m['id']} · {m['name']}: {m['status']}" for m in report["milestones"]]
        lines += ["","Este resumen refleja archivos del repositorio; no demuestra servicios conectados ni ejecución en tiempo real.","Sin IA, gastos ni acciones externas."]
        (out_dir/"regi-project-status-digest.md").write_text("\n".join(lines)+"\n",encoding="utf-8")
    return report

def risk_audit(root: Path = ROOT, out_dir: Path | None = None) -> dict:
    catalog, registry = load(root, CATALOG), load(root, REGISTRY)
    entries = registry.get("departments", [])
    if len(entries) != 42:
        raise ValueError("risk_audit_registry_invalid")
    risks = []
    def add(risk_id, severity, title, detail, action):
        risks.append({"id":risk_id,"severity":severity,"title":title,"detail":detail,"required_action":action})
    for row in entries:
        mode, handler = row.get("automationMode"), row.get("handler","")
        if mode in {"integration_pending","blocked_integration"}:
            add("INTEGRATION-"+row["id"],"high","Integración pendiente: "+handler,row.get("scope",""),"Validar integración de solo lectura y permisos antes de habilitarla.")
        elif mode in {"blocked_owner_decision","blocked_owner_approval"}:
            add("OWNER-"+row["id"],"high","Decisión/autorización del propietario: "+handler,row.get("scope",""),"Esperar decisión expresa del propietario.")
    add("COST-001","high","Presupuesto inicial: 0 €","No hay autorización para contratar servicios ni usar alternativas de pago.","Mantener herramientas gratuitas y revisar costes antes de cualquier cambio.")
    add("AGENTS-001","high","Agentes registrados pero inactivos",f"{len(catalog.get('agents',[]))+len(catalog.get('existingAgentProfiles',[]))} perfiles declarados; no se activan automáticamente.","Activar solo perfiles concretos con permisos mínimos y autorización.")
    add("SYNC-001","high","Recuperación multi-dispositivo no validada","La lectura autenticada y una escritura/lectura temporal de D1 fueron comprobadas; se restauró la instantánea original. Falta validar dos dispositivos y recuperación local.","Probar dos dispositivos reales, conflicto de revisión y restauración local con copia de seguridad antes de declarar sincronización.")
    add("AI-001","medium","IA conversacional pendiente de validación móvil","Las llamadas al proveedor están desactivadas por la protección de coste cero. Una prueba histórica del backend no demuestra disponibilidad actual ni cuota gratuita; falta verificar el servicio y la experiencia móvil sin activar llamadas no autorizadas.","Mantener el proveedor desactivado hasta verificar explícitamente una cuota gratuita real y validar desde el móvil; no activar llamadas autónomas sin reglas y límites aprobados.")
    add("EXT-001","high","Acciones externas bloqueadas por política","Publicación, contacto, contratación, solicitudes y compras requieren aprobación específica.","Mantener bloqueos por defecto.")
    add("EVIDENCE-001","medium","Evidencia de repositorio no equivale a éxito operativo","Los archivos y disparadores no prueban ejecución correcta de cada proceso.","Consultar ejecuciones y artefactos de CI por proceso.")
    report = {"worker":"REGI_RISK_AND_BLOCKER_AUDIT","generated_at_utc":datetime.now(timezone.utc).isoformat(),"mode":"read_only_policy_and_registry_audit","risks":risks,"counts":{level:sum(r["severity"]==level for r in risks) for level in ("high","medium","low")},"external_actions":0,"ai_calls":0,"spending_eur":0,"secrets_read":False}
    if out_dir:
        out_dir.mkdir(parents=True,exist_ok=True)
        (out_dir/"regi-risk-blocker-audit.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
        lines=["# REGI — Auditoría de riesgos y bloqueos","",f"- Riesgos altos: {report['counts']['high']}",f"- Riesgos medios: {report['counts']['medium']}",f"- Riesgos bajos: {report['counts']['low']}",""]
        for item in risks:
            lines += [f"## {item['id']} · {item['title']} ({item['severity']})",item["detail"],"Acción: "+item["required_action"],""]
        lines += ["No se han leído secretos ni realizado acciones externas."]
        (out_dir/"regi-risk-blocker-audit.md").write_text("\n".join(lines)+"\n",encoding="utf-8")
    return report

if __name__ == "__main__":
    project_status(out_dir=ROOT/"output")
    risk_audit(out_dir=ROOT/"output")
    print("REGI project status and risk audits generated.")
