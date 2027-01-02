"""A044 / D25: local integrity review of the public draft portfolio only."""
from pathlib import Path
import hashlib
import re
import csv
import io

BASE = Path("products/aula-digital")
KIT = "kit-practico-ia-v1/"
# Exact reference snapshot from candidate tree 5299ec8 (REGI-044 base).
# Changed assets require a fresh human review before updating these hashes.
BASELINES = {
    'README.md': "ec893a2f7cbeba055863ff36c84580eb5e15c4374d5afe914e40375ca222fc82",
    'kit-practico-ia-v1/CASOS_DE_PRUEBA_25_PLANTILLAS.md': "daba276b8611648a4173478d714eb31dc0d8626186511469696d51c220893427",
    'kit-practico-ia-v1/COMPARATIVA_DISTRIBUCION_0_EURO_2026-12-25.md': "54b30e45cdb6c9e7c38b133f8d3b4d704449f462da2bbdcbd8603b78ced7bd7e",
    'kit-practico-ia-v1/CONTENIDO_LANZAMIENTO_BORRADOR.md': "5b93dc2ed3103a1db35cbd9741900b99a3341d64891b09867b22e0a968158599",
    'kit-practico-ia-v1/FICHA_PRODUCTO_Y_VALIDACION.md': "0662c7abce693405cfb701b07d0de938d12fac4032cf23e0ddc8af044422aa9e",
    'kit-practico-ia-v1/FICHA_VENTA_BORRADOR.md': "f8c8f96d376b32f841b56942d9901d9da9b3dd5fb5a1515453042b32e48f87bf",
    'kit-practico-ia-v1/GUIA_25_PLANTILLAS.md': "521781c7c6690748e30f4c55854371153f657f04e79702e0edd49b855fe3cf9d",
    'kit-practico-ia-v1/MUESTRA_GRATUITA_5_PLANTILLAS.md': "b3d43c0a2e79eddc924c8f6d483408316ef4e02527eb881191c42048dc2e28d9",
    'kit-practico-ia-v1/README.md': "d655b15fd10d2d2bb9b94eeb680229c73bcb76bb381b53092a609dd229d35225",
    'kit-practico-ia-v1/TEXTO_FICHA_VENTA_BORRADOR.md': "8dd57ad841ac8a7b8072ee63fa7c0745c89243177f3f5d312256a24a94675f54",
    'kit-calendario-editorial-30-dias/FICHA_PRODUCTO.md': "1e21e47554a131164e0e6f58098ce4b8da86e0aef313bf13b1328b678a539ab0",
    'kit-calendario-editorial-30-dias/GUIA_CALENDARIO_30_DIAS.md': "365ddbcb719bb89b2d09da54dfdfddaf2b234064655cbc4c2a0edf21c5841539",
    'kit-calendario-editorial-30-dias/IDEAS_EJEMPLO.csv': "46bc83914a8906caffa0cd358acd38e8ee4d4d56df8fa733e1367e9417b32e48",
    'kit-calendario-editorial-30-dias/MUESTRA_7_IDEAS.md': "c0efb1443791f1c9aa9613d84cbc2feb38d12e304781b2aa4c4d15d38a887910",
    'kit-procesos-pequenos-negocios/FICHA_PRODUCTO.md': "30ab59953f56041d4e3886a82cf356952db25e145ca2a682b978637bcc83f975",
    'kit-procesos-pequenos-negocios/GUIA_20_PROCEDIMIENTOS_BORRADOR.md': "65cd6988641e97e56c76228bd47d45e7cb47d45b6812764ce67016d556325f80",
    'kit-procesos-pequenos-negocios/GUIA_20_PROCESOS.md': "061e6c86b69c1126df3b58fa30228c89fa36f6123838a97737831fa50ee11e4f",
    'kit-procesos-pequenos-negocios/MATRIZ_PRIORIZACION_AUTOMATIZACION.csv': "450f5a1d9587fbc0bc1905c89f951ac9e45451b9e89d98b8cf775ae230d3992d",
    'kit-procesos-pequenos-negocios/MUESTRA_5_PROCESOS.md': "60341e4339b8cea793f5377f6720872917361d383fdaebf10c4e74504d97874c",
}
# Adapted sample prompts, not verbatim copies: each mapping was compared
# against the exact pinned guide/sample text during REGI-044 review.
SAMPLE_TO_GUIDE = {1: 1, 2: 6, 3: 11, 4: 17, 5: 18}
PORTFOLIO = {
    "kit-practico-ia-v1": (
        "GUIA_25_PLANTILLAS.md", "MUESTRA_GRATUITA_5_PLANTILLAS.md", "FICHA_PRODUCTO_Y_VALIDACION.md"),
    "kit-calendario-editorial-30-dias": (
        "GUIA_CALENDARIO_30_DIAS.md", "MUESTRA_7_IDEAS.md", "FICHA_PRODUCTO.md"),
    "kit-procesos-pequenos-negocios": (
        "GUIA_20_PROCESOS.md", "MUESTRA_5_PROCESOS.md", "FICHA_PRODUCTO.md"),
}

def read_asset(root, name):
    rel = BASE / name
    # Fixed allowlist; never follow a symlink into credentials or outside checkout.
    for index in range(1, len(rel.parts)+1):
        if (root / Path(*rel.parts[:index])).is_symlink():
            return None, {"status": "blocked_symlink"}
    path = root / rel
    try:
        if not path.is_file() or path.stat().st_size > 250_000:
            return None, {"status": "blocked_missing_or_oversize"}
        with path.open("rb") as handle:
            raw = handle.read(250_001)
        if len(raw) > 250_000:
            return None, {"status": "blocked_missing_or_oversize"}
        text = raw.decode("utf-8")
    except (OSError, UnicodeError):
        return None, {"status": "blocked_unreadable"}
    actual = hashlib.sha256(raw).hexdigest()
    status = "matched_reference" if actual == BASELINES[name] else "blocked_changed"
    if not text.strip() or "\x00" in text:
        status = "blocked_invalid"
    return text if status == "matched_reference" else None, {"status": status, "sha256": actual}

def numbered(text, level):
    rows = re.findall(r"^"+level+r" (\d+)\. ([^\n]+)\n([^#]*?)(?=^#|\Z)", text or "", re.M | re.S)
    return [(int(n), title.strip(), body.strip()) for n, title, body in rows]

def product_review(root, portfolio_result):
    contents = {}
    evidence = {}
    for name in BASELINES:
        contents[name], evidence[name] = read_asset(root, name)
    guide_text = contents[KIT+"GUIA_25_PLANTILLAS.md"] or ""
    guide = numbered(guide_text.partition("## Bloque 1")[2], "###")
    sample = numbered(contents[KIT+"MUESTRA_GRATUITA_5_PLANTILLAS.md"], "###")
    cases = numbered(contents[KIT+"CASOS_DE_PRUEBA_25_PLANTILLAS.md"], "##")
    guide_ok = [r[0] for r in guide] == list(range(1,26)) and all(len(body)>70 and body.startswith(">") and (("[" in body and "]" in body) or (n==9 and "documento que te proporcionaré" in body)) for n,_,body in guide) and len({body for _,_,body in guide})==25
    sample_ok = [r[0] for r in sample] == list(range(1,6)) and all(len(body)>70 and "[" in body and "]" in body for _,_,body in sample) and len({body for _,_,body in sample})==5
    # Exact pins are required for correspondence; changed texts never inherit mapping.
    sample_mapping = [{"sample":i,"guide":j,"kind":"adapted_not_verbatim"}
                      for i,j in SAMPLE_TO_GUIDE.items()] if guide_ok and sample_ok else []
    cases_ok = [r[0] for r in cases] == list(range(1,26)) and all("Aprueba si:" in body and "Falla si:" in body and "Resultado: [ ] pasa · [ ] falla" in body for _,_,body in cases)
    catalogue = contents["README.md"] or ""
    expected_links = [f"{folder}/{name}" for folder,names in PORTFOLIO.items() for name in names] + [name for name in BASELINES if name.endswith(".csv")]
    catalogue_links_ok = all(f"`{name}`" in catalogue and contents.get(name) for name in expected_links)
    draft_gates = all(phrase in catalogue.casefold() for phrase in ("no están publicados","no se publica, vende","presupuesto inicial: 0 €","decisión final corresponde al propietario"))
    actual_missing = {folder:[name for name in names if contents.get(f"{folder}/{name}") is None] for folder,names in PORTFOLIO.items()}
    portfolio_ok = (portfolio_result.get("products_expected")==3 and portfolio_result.get("products_ready")==sum(not missing for missing in actual_missing.values())
                    and portfolio_result.get("missing_files")==actual_missing and portfolio_result.get("sales_enabled") is False
                    and portfolio_result.get("publishing_authorized") is False and portfolio_result.get("owner_review_required") is True
                    and type(portfolio_result.get("budget_eur")) is int and portfolio_result["budget_eur"]==0)
    csv_ok=True
    for name, text in contents.items():
        if name.endswith(".csv"):
            try:
                data=list(csv.reader(io.StringIO(text or ""), strict=True))
                csv_ok=csv_ok and len(data)>1 and len(data[0])>1
            except csv.Error:
                csv_ok=False
    checks = {
        "reference_assets_exact": all(row["status"]=="matched_reference" for row in evidence.values()),
        "guide_25_unique_numbered_templates": bool(guide_ok),
        "sample_5_unique_numbered_templates": bool(sample_ok),
        "sample_adaptations_match_pinned_reference": len(sample_mapping)==5,
        "cases_25_prepared_not_executed": bool(cases_ok),
        "catalogue_links_resolve": bool(catalogue_links_ok),
        "portfolio_csvs_have_rows": bool(csv_ok),
        "current_cycle_portfolio_evidence_reconciled": bool(portfolio_ok),
        "draft_owner_release_gates_present": bool(draft_gates),
    }
    details = {
        "mode":"public_repository_product_integrity_only", "products_checked":3,
        "reference_files_checked":len(evidence), "file_evidence":evidence,
        "guide_templates_count":len(guide), "sample_templates_count":len(sample),
        "sample_mapping": sample_mapping, "prepared_case_count":len(cases),
        "template_runtime_tests_executed":False,
        "rights_verified":False, "publication_authorized":False, "sales_enabled":False,
        "commercial_validation_verified":False,"owner_review_required":True,
        "market_demand_verified":False,"account_verified":False,"iva_verified":False,
        "checkout_verified":False,"pricing_verified":False,
        "limitations":"Public repository drafts only; private AD001 package, final pricing, rights, IVA, checkout, account and sales are not validated.",
        "ai_calls":0,"external_actions":0,"spending_eur":0,
    }
    return checks, details
