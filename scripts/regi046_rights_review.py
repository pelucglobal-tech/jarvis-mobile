"""A047 / D28: bounded offline review of declared rights gates, never rights clearance."""
from pathlib import Path
import hashlib

BASE = Path("products/aula-digital")
KIT = "kit-practico-ia-v1/"
PILOT = "canal-educacion-ia/"
# Public reference documentation only, pinned to REGI-046 base tree 80299adc.
# A changed document must be reviewed afresh, never automatically re-pinned.
PINS = {
    'README.md': "ec893a2f7cbeba055863ff36c84580eb5e15c4374d5afe914e40375ca222fc82",
    'kit-practico-ia-v1/GUIA_25_PLANTILLAS.md': "521781c7c6690748e30f4c55854371153f657f04e79702e0edd49b855fe3cf9d",
    'kit-practico-ia-v1/MUESTRA_GRATUITA_5_PLANTILLAS.md': "b3d43c0a2e79eddc924c8f6d483408316ef4e02527eb881191c42048dc2e28d9",
    'kit-practico-ia-v1/FICHA_PRODUCTO_Y_VALIDACION.md': "0662c7abce693405cfb701b07d0de938d12fac4032cf23e0ddc8af044422aa9e",
    'kit-practico-ia-v1/FICHA_VENTA_BORRADOR.md': "f8c8f96d376b32f841b56942d9901d9da9b3dd5fb5a1515453042b32e48f87bf",
    'kit-practico-ia-v1/TEXTO_FICHA_VENTA_BORRADOR.md': "8dd57ad841ac8a7b8072ee63fa7c0745c89243177f3f5d312256a24a94675f54",
    'kit-practico-ia-v1/CONTENIDO_LANZAMIENTO_BORRADOR.md': "5b93dc2ed3103a1db35cbd9741900b99a3341d64891b09867b22e0a968158599",
    'canal-educacion-ia/HOJA_PRODUCCION_AUDIOVISUAL_PILOTO_01.md': "d4183ad295381de2d3f887dc98e75e0c4f61a61c0e701a3b54718b3a3ae142c4",
    'canal-educacion-ia/HOJA_PRODUCCION_PILOTO_02_PRIVACIDAD.md': "59c051b7bc9eaa4905d00d8320256ce7d686d7c9ec96f4b5cb2e41f0a2deccb3",
    'canal-educacion-ia/HOJA_PRODUCCION_PILOTO_03_VERIFICACION_IA.md': "abf4400c0820c6111d6335bc2bdcf6a1eed9b11eec10b78b716738074511675f",
    'canal-educacion-ia/RENDER_LOCAL_PILOTO_01.md': "3005ca13de78aaa8b7b549e9c319bbec79c11a69dd01aa0e896539a194484c8d",
    'canal-educacion-ia/PLAN_PILOTO_3_VIDEOS.md': "b35ed2f752a2f1178698976edbabca527d4d62ee16114521c13b903f9739340e",
}
# Exact declared evidence and unchecked gates. These are assertions in drafts,
# not independent proof of authorship, permission or licence.
DECLARATIONS = {
    "guide_declared_originality_not_proof": (KIT+"GUIA_25_PLANTILLAS.md", "Las plantillas son originales"),
    "guide_requires_external_source_records": (KIT+"GUIA_25_PLANTILLAS.md", "Registrar las fuentes externas si se incorporan ejemplos, imágenes, música o fragmentos de terceros."),
    "product_release_rights_gate_open": (KIT+"TEXTO_FICHA_VENTA_BORRADOR.md", "- [ ] Licencias y derechos de todos los elementos incluidos."),
    "launch_asset_rights_gate_open": (KIT+"CONTENIDO_LANZAMIENTO_BORRADOR.md", "- [ ] Derechos de imágenes, música y tipografías comprobados."),
    "pilot1_asset_rights_gate_open": (PILOT+"HOJA_PRODUCCION_AUDIOVISUAL_PILOTO_01.md", "- [ ] Recursos visuales, tipografías, voz y música con derechos comprobados."),
    "pilot1_voice_licence_requirement": (PILOT+"HOJA_PRODUCCION_AUDIOVISUAL_PILOTO_01.md", "registrar herramienta, licencia, condiciones de uso y coste real"),
    "pilot1_music_excluded_from_initial_render": (PILOT+"HOJA_PRODUCCION_AUDIOVISUAL_PILOTO_01.md", "Mantener la música fuera del primer render."),
    "pilot2_rights_gate_open": (PILOT+"HOJA_PRODUCCION_PILOTO_02_PRIVACIDAD.md","- [ ] Derechos y licencias comprobados."),
    "pilot3_rights_gate_open": (PILOT+"HOJA_PRODUCCION_PILOTO_03_VERIFICACION_IA.md","- [ ] Derechos y licencias comprobados."),
    "pilot_render_manual_review_required": (PILOT+"RENDER_LOCAL_PILOTO_01.md","Revisar derechos de voz, fuentes y cualquier recurso añadido."),
    "pilot_plan_release_rights_gate_open": (PILOT+"PLAN_PILOTO_3_VIDEOS.md","- [ ] Música, imágenes, tipografías y clips tienen derechos o licencia adecuados."),
    "catalogue_owner_only_release": ("README.md","No se publica, vende, cobra, compra ni contacta con terceros."),
}
# Conservative pending categories; applicability of a conditional resource
# remains unverified until the final package is inventoried.
CATEGORIES = (
    ("AD001","texto_y_plantillas","declared_originality_not_proof",KIT+"GUIA_25_PLANTILLAS.md","Inventario final de textos y muestras, autoría/procedencia y permiso de distribución; cotejo con entregable final."),
    ("AD001","ejemplos_y_fragmentos","conditional_if_included",KIT+"GUIA_25_PLANTILLAS.md","Identificar fuentes, autores, procedencia y permiso/condiciones de los ejemplos o fragmentos externos; documentar ausencia si no se usan."),
    ("AD001","imagenes_logos_y_diseno","conditional_if_included",KIT+"CONTENIDO_LANZAMIENTO_BORRADOR.md","Inventario por archivo de portada, iconos, gráficos, logotipos o capturas; autor y permiso/licencia para distribución comercial."),
    ("AD001","tipografias","conditional_if_included",KIT+"CONTENIDO_LANZAMIENTO_BORRADOR.md","Nombre, versión, fuente, licencia y condiciones de incorporación/redistribución de tipografías en PDF o materiales editables."),
    ("AD001","musica","conditional_if_included",KIT+"CONTENIDO_LANZAMIENTO_BORRADOR.md","Declaración de ausencia o registro de cada pista y licencia/permiso de uso comercial."),
    ("AD001","paquete_final","private_final_package_unverified",KIT+"TEXTO_FICHA_VENTA_BORRADOR.md","Manifiesto y SHA-256 de archivos finales, registro de derechos por elemento y revisión humana; paquete privado no leído."),
    ("AULA_PILOTOS","recursos_visuales_y_clips","declared_original_design_not_proof",PILOT+"HOJA_PRODUCCION_AUDIOVISUAL_PILOTO_01.md","Inventario de cada imagen, clip, captura, logotipo y miniatura en el render final; fuente/autor/licencia o creación propia documentada."),
    ("AULA_PILOTOS","voz_y_locucion","conditional_if_included",PILOT+"RENDER_LOCAL_PILOTO_01.md","Identificar herramienta/versión y condiciones de voz sintética o autorización de voz humana; verificar recurso de audio final."),
    ("AULA_PILOTOS","tipografias","conditional_if_included",PILOT+"RENDER_LOCAL_PILOTO_01.md","Registrar tipografías realmente empleadas, versión, licencia y condiciones de uso/redistribución."),
    ("AULA_PILOTOS","musica","initial_exclusion_declared_not_verified",PILOT+"HOJA_PRODUCCION_AUDIOVISUAL_PILOTO_01.md","Comprobar el audio del MP4 final; documentar ausencia de música o licencia por pista si se añade."),
    ("AULA_PILOTOS","guion_subtitulos_y_fuentes","conditional_if_included",PILOT+"PLAN_PILOTO_3_VIDEOS.md","Cotejar guion y subtítulos finales, atribución de fuentes externas y permiso/licencia de fragmentos; revisión humana."),
)

def read_reference(root, name):
    rel = BASE/name
    for part in range(1,len(rel.parts)+1):
        if (root/Path(*rel.parts[:part])).is_symlink():
            return None, {"status":"blocked_symlink"}
    path=root/rel
    try:
        if not path.is_file() or path.stat().st_size>100_000:
            return None, {"status":"blocked_missing_or_oversize"}
        with path.open("rb") as f:
            raw=f.read(100_001)
        if len(raw)>100_000:
            return None, {"status":"blocked_missing_or_oversize"}
        text=raw.decode("utf-8")
    except (OSError, UnicodeError):
        return None, {"status":"blocked_unreadable"}
    actual=hashlib.sha256(raw).hexdigest()
    matched=actual==PINS[name] and bool(text.strip()) and "\x00" not in text
    return (text if matched else None), {"status":"matched_reference" if matched else "blocked_changed_or_invalid","sha256":actual}

def rights_review(root, fixture):
    contents={}; evidence={}
    for name in PINS:
        contents[name],evidence[name]=read_reference(root,name)
    declared={key: bool(contents[name] and phrase in contents[name])
              for key,(name,phrase) in DECLARATIONS.items()}
    expected_checks={"assets_original_or_licensed":True,"license_evidence_recorded":False,"music_rights_checked":False}
    expected_missing={"license_evidence_recorded","music_rights_checked"}
    fixture_ok=(isinstance(fixture,dict) and set(fixture)=={"agent","status","checks","missing_checks","assets_downloaded","publication_authorized","external_actions","owner_review_required","fixture_only"}
                and fixture.get("agent")=="A084_rights_clearance_preflight"
                and fixture.get("fixture_only") is True
                and fixture.get("status")=="blocked_rights_evidence"
                and isinstance(fixture.get("checks"),dict)
                and set(fixture["checks"])==set(expected_checks)
                and all(fixture["checks"][k] is v for k,v in expected_checks.items())
                and isinstance(fixture.get("missing_checks"),list)
                and all(isinstance(item,str) for item in fixture["missing_checks"])
                and sorted(fixture["missing_checks"])==sorted(expected_missing)
                and fixture.get("assets_downloaded") is False
                and fixture.get("publication_authorized") is False
                and fixture.get("owner_review_required") is True
                and type(fixture.get("external_actions")) is int and fixture["external_actions"]==0)
    all_refs_match=all(row["status"]=="matched_reference" for row in evidence.values())
    categories=[{"product":product,"category":category,"documented_status":status if contents[ref] else "reference_unavailable_or_changed",
                 "reference":ref,"pending_evidence":pending,"rights_verified":False,"release_blocked":True}
                for product,category,status,ref,pending in CATEGORIES]
    checks={"public_reference_documents_exact":all_refs_match,
            "all_expected_rights_declarations_and_unchecked_gates_found":all(declared.values()),
            "fixture_018_still_explicitly_blocked_and_not_real_asset_evidence":bool(fixture_ok),
            "ad001_category_inventory_complete":sum(row["product"]=="AD001" for row in categories)==6,
            "audiovisual_category_inventory_complete":sum(row["product"]=="AULA_PILOTOS" for row in categories)==5,
            "all_categories_require_evidence_before_release":all(row["release_blocked"] is True and row["rights_verified"] is False for row in categories)}
    details={"mode":"offline_public_draft_rights_evidence_inventory",
             "reference_documents_checked":len(evidence),"reference_evidence":evidence,
             "declared_gates_found":declared,"pending_categories":categories,"pending_category_count":len(categories),
             "fixture_scope":"REGI-INT-018 synthetic only; not a licence or asset approval",
             "release_status":"blocked_pending_rights_evidence","rights_verified":False,
             "publication_authorized":False,"publishing_authorized":False,"sales_enabled":False,
             "private_package_reviewed":False,"final_video_reviewed":False,"owner_review_required":True,
             "account_verified":False,"iva_verified":False,"checkout_verified":False,
             "external_actions":0,"ai_calls":0,"spending_eur":0}
    return checks,details
