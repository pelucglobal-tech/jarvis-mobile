"""A033 / D11: read-only catalogue, permission schema and reviewer identity audit."""
from pathlib import Path
import hashlib
import json

CATALOG=Path("preview/v0835/regi-org-catalog-v1.json")
REGISTRY=Path("governance/REGI_DEPARTMENT_AUTOMATION_REGISTRY_V1.json")
PERMISSIONS={"readTasks","editTasks","useAI","externalContact","publish","spend","hire","commit","shareExternally"}
LEGACY_MISSING={"hire","commit","shareExternally"}
DEPARTMENTS={f"D{i:02d}" for i in range(1,43)}
NEW_PROFILES={f"A{i:03d}" for i in range(1,62)}
LEGACY_PROFILES={f"E{i:03d}" for i in range(1,6)}
# Independently reviewed fixed reviewer identity, catalogue role and operation.
# A new mapping requires an explicit reviewed update. No permission is granted.
EXPECTED_REVIEWERS={
    "A055": ("D36","milestone_dependency_review","Operaciones y planificación","Organiza hitos, dependencias y reportes de progreso."),
    "A045": ("D26","checkpoint_documentary_review","Gestión documental","Organiza documentación, versiones y evidencias internas."),
    "A057": ("D38","corpus_integrity_recovery_review","Riesgos y continuidad","Identifica riesgos, controles ausentes y planes de recuperación."),
    "A051": ("D32","workflow_scope_review","Automatización de flujos","Diseña automatizaciones con puertas de aprobación y pruebas offline."),
    'A009': ('D02','subtitle_draft_review','Subtítulos y accesibilidad','Prepara subtítulos y revisa legibilidad y accesibilidad.'),
    'A010': ('D02','editorial_release_gate_review','Control de calidad editorial','Comprueba exactitud, claridad, duración y coherencia.'),
    'A017': ('D04','curated_source_queue_review','Verificación de información','Contrasta fechas, requisitos y afirmaciones.'),
    'A024': ('D07','architecture_assets','Arquitectura y mantenimiento','Documenta componentes, dependencias y cambios técnicos.'),
    'A025': ('D07','task_and_result_integrity','Pruebas y calidad técnica','Mantiene pruebas offline y validaciones reproducibles.'),
    'A026': ('D07','security_and_scope','Seguridad y permisos','Revisa límites de acceso, secretos y aprobaciones.'),
    'A027': ('D07','recovery_evidence','Copias y recuperación','Comprueba formatos, integridad y restauración.'),
    'A028': ('D07','budget_and_provider_limits','Costes e integraciones','Verifica cuotas, facturación y condiciones antes de proponer conexiones.'),
    'A033': ('D11','profile_permission_inventory','Coordinación de agentes y permisos','Mantiene el inventario de perfiles, dependencias y permisos; no activa agentes.'),
    'A044': ('D25','product_integrity_review','Modelos de monetización','Investiga requisitos y modelos de monetización; no activa ingresos ni cuentas.'),
    'A047': ('D28','rights_evidence_review','Derechos y licencias','Comprueba evidencias de derechos y licencias de recursos creativos.'),
    'A052': ('D33','handoff_and_review_quality','Pruebas de calidad','Diseña y ejecuta pruebas locales autorizadas; registra resultados reproducibles.'),
    'A060': ('D41','ux_accessibility_review','Experiencia de usuario','Revisa flujos, accesibilidad y consistencia de interfaz.'),
    'A061': ('D42','department_evidence_reconciliation','Auditoría y transparencia','Verifica evidencias, permisos, trazabilidad y exactitud de informes.'),
}
ACTIVE="registered_not_active"

def expected_reviewer_registry():
    return {key:record[:2] for key,record in EXPECTED_REVIEWERS.items()}

def read_public_json(root,relative):
    if any((root/Path(*relative.parts[:i])).is_symlink() for i in range(1,len(relative.parts)+1)):
        raise ValueError("profile_source_symlink")
    path=root/relative
    if not path.is_file() or path.stat().st_size>500_000:
        raise ValueError("profile_source_missing_or_oversize")
    with path.open("rb") as f:raw=f.read(500_001)
    if len(raw)>500_000:raise ValueError("profile_source_oversize")
    def unique_keys(pairs):
        result={}
        for key,value in pairs:
            if key in result:raise ValueError("profile_source_duplicate_json_key")
            result[key]=value
        return result
    return json.loads(raw,object_pairs_hook=unique_keys),hashlib.sha256(raw).hexdigest()

def exact_deny(value,keys):
    return isinstance(value,dict) and set(value)==keys and all(v is False for v in value.values())

def unique_rows(rows,expected):
    return (isinstance(rows,list) and len(rows)==len(expected)
            and all(isinstance(row,dict) and isinstance(row.get("id"),str) for row in rows)
            and {row["id"] for row in rows}==expected)

def reviewer_identity_checks(catalog,reviewers):
    if not isinstance(reviewers,dict) or reviewers!=expected_reviewer_registry():
        return False
    rows=catalog.get("agents",[])
    if not unique_rows(rows,NEW_PROFILES):
        return False
    by_id={row["id"]:row for row in rows}
    return all((row:=by_id[pid]).get("departmentId")==department
               and row.get("name")==name and row.get("role")==role
               and row.get("status")==ACTIVE and exact_deny(row.get("permissions"),PERMISSIONS)
               for pid,(department,_,name,role) in EXPECTED_REVIEWERS.items())

def inventory_review(root,catalog_input,reviewers,department_result,roster_result):
    catalog,catalog_sha=read_public_json(root,CATALOG)
    registry,registry_sha=read_public_json(root,REGISTRY)
    departments=catalog.get("departments",[])
    new=catalog.get("agents",[])
    legacy=catalog.get("existingAgentProfiles",[])
    registry_rows=registry.get("departments",[])
    if not (unique_rows(departments,DEPARTMENTS) and unique_rows(new,NEW_PROFILES)
            and unique_rows(legacy,LEGACY_PROFILES) and unique_rows(registry_rows,DEPARTMENTS)):
        return {"exact_unique_catalogue_and_registry_ids":False},{"review_scope":"blocked_invalid_source_identity","permissions_changed":0}
    names={row["id"]:row.get("name") for row in departments}
    reg={row["id"]:row for row in registry_rows}
    def nonempty(v):return isinstance(v,str) and bool(v.strip())
    department_names_ok=(all(nonempty(v) for v in names.values()) and len({v.strip().casefold() for v in names.values()})==42)
    valid_profiles=all(nonempty(row.get("name")) and nonempty(row.get("role")) and row.get("departmentId") in names
          and row.get("department")==names.get(row.get("departmentId")) and row.get("status")==ACTIVE for row in new+legacy)
    unique_names=valid_profiles and len({row["name"].strip().casefold() for row in new+legacy})==66
    legacy_ok=all(exact_deny(row.get("permissions"),PERMISSIONS-LEGACY_MISSING)
       and isinstance(row.get("missingPermissions"),list) and len(row["missingPermissions"])==3
       and all(isinstance(v,str) for v in row["missingPermissions"]) and set(row["missingPermissions"])==LEGACY_MISSING
       and row.get("source")=="APPROVED_PROJECT_AGENTS" for row in legacy)
    rules=catalog.get("rules",{})
    registry_policy=registry.get("defaultPolicy",{})
    owner_gate=(rules.get("ownerFinalDecision") is True and type(rules.get("initialBudgetEUR")) is int and rules["initialBudgetEUR"]==0
        and rules.get("agentsDefaultState")==ACTIVE and rules.get("noExternalActionsWithoutSpecificOwnerAuthorization") is True
        and rules.get("noPaidServicesOrUnverifiedBilling") is True and rules.get("departmentsAreOrganizationalRecordsNotAutonomousWorkers") is True
        and registry_policy.get("ownerFinalDecision") is True and type(registry_policy.get("initialBudgetEUR")) is int and registry_policy["initialBudgetEUR"]==0
        and registry_policy.get("agentExecution")=="inactive_until_separately_activated"
        and registry_policy.get("externalActions")=="blocked_without_specific_owner_approval"
        and registry_policy.get("noPaidServices") is True)
    ids_by_dept={row["id"]:row["departmentId"] for row in new}
    mapped=roster_result.get("mapped_profiles",[])
    blocked=roster_result.get("blocked_profiles",[])
    def roster_rows(rows,expected):
        return (isinstance(rows,list) and len(rows)==len(expected)
                and all(isinstance(row,dict) and row.get("agent_id") in expected and row.get("department_id")==ids_by_dept[row["agent_id"]]
                        and row.get("profile_status")==ACTIVE for row in rows)
                and {row["agent_id"] for row in rows}==expected)
    gated={pid for pid,dept in ids_by_dept.items() if dept in {"D03","D21"}}
    roster_ok=(roster_rows(mapped,NEW_PROFILES-gated) and roster_rows(blocked,gated)
               and roster_result.get("new_profiles_found")==61 and roster_result.get("existing_approved_profiles_counted_separately")==5
               and roster_result.get("total_profiles_declared")==66 and roster_result.get("profiles_without_handler_mapping")==0
               and roster_result.get("profiles_mapped_to_bounded_offline_handlers")==55
               and roster_result.get("profiles_blocked_for_owner_decision")==6
               and all(type(roster_result.get(k)) is int and roster_result[k]==0 for k in ("agent_profiles_activated","permissions_changed","ai_calls","external_actions","spending_eur"))
               and department_result=={"departments_checked":42,"agent_profiles_checked":66})
    d13=(reg["D13"].get("trigger")=="disabled_by_owner_priority" and reg["D13"].get("handler")=="excluded_manual_microtasks"
         and reg["D13"].get("automationMode")=="manual_review" and all(row.get("departmentId")!="D13" for row in new)
         and {row["id"] for row in legacy if row.get("departmentId")=="D13"}=={"E002"})
    counts=catalog.get("counts",{})
    checks={
        "actual_catalogue_matches_executor_input":catalog==catalog_input,
        "catalogue_and_registry_schemas_and_counts":catalog.get("schemaVersion")==1 and registry.get("schemaVersion")==1
           and counts=={"departments":42,"existingApprovedAgents":5,"newAgentProfiles":61,"totalAgentProfiles":66}
           and all(type(v) is int for v in counts.values()),
        "department_identity_and_inactive_state":department_names_ok and all(row.get("status")==ACTIVE for row in departments),
        "all_66_profile_identities_and_inactive_states":bool(valid_profiles and unique_names),
        "default_permissions_exact_denied":exact_deny(rules.get("defaultPermissions"),PERMISSIONS),
        "all_61_new_profile_permissions_exact_denied":all(exact_deny(row.get("permissions"),PERMISSIONS) for row in new),
        "all_5_legacy_profiles_missing_permissions_explicitly_ungranted":legacy_ok,
        "owner_and_zero_cost_policy_intact":owner_gate,
        "excluded_d13_legacy_profile_not_eligible":d13,
        "18_fixed_reviewer_identities_and_operations_exact":reviewer_identity_checks(catalog,reviewers),
        "reviewers_in_eligible_departments_only":all(reg[dep].get("automationMode") in {"existing_pipeline","scheduled_audit","manual_review"} and dep!="D13" for dep,_,_,_ in EXPECTED_REVIEWERS.values()),
        "current_cycle_roster_matches_actual_catalogue":roster_ok,
    }
    details={"mode":"offline_actual_profile_catalogue_and_reviewer_scope_audit",
             "catalogue_sha256":catalog_sha,"registry_sha256":registry_sha,"departments_checked":len(departments),
             "new_profiles_checked":len(new),"legacy_profiles_checked":len(legacy),"profiles_checked":len(new)+len(legacy),
             "legacy_missing_permission_fields":sorted(LEGACY_MISSING),
             "legacy_missing_permission_cells":sum(len(row.get("missingPermissions",[])) for row in legacy),
             "reviewer_registry_count":len(reviewers),"reviewer_scope":"fixed_read_only_cycle_jobs_not_persistent_agents",
             "reviewer_profile_ids":sorted(EXPECTED_REVIEWERS),"excluded_department":"D13","excluded_legacy_profile":"E002",
             "live_account_permissions_verified":False,"persistent_agent_activation":False,"execution_authorized":False,
             "owner_review_required":True,"permissions_changed":0,"agent_profiles_activated":0,"ai_calls":0,"external_actions":0,"spending_eur":0}
    return checks,details
