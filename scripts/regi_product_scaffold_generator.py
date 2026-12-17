#!/usr/bin/env python3
"""Generate safe, review-pending product draft scaffolds from an owner-prepared CSV."""
from __future__ import annotations
import argparse
import csv
import json
import os
import re
import shutil
import tempfile
from pathlib import Path

FIELDS = {"slug", "title", "audience", "problem", "outcome", "format", "source_notes"}
SLUG = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")

def load_ideas(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames is None or not FIELDS.issubset(set(reader.fieldnames)):
            raise ValueError("invalid_idea_csv_schema")
        rows=[]
        seen=set()
        for line, raw in enumerate(reader, start=2):
            row={key:(raw.get(key) or "").strip() for key in FIELDS}
            if not all(row.values()):
                raise ValueError(f"empty_required_field_line_{line}")
            if not SLUG.fullmatch(row["slug"]):
                raise ValueError(f"invalid_slug_line_{line}")
            if row["slug"] in seen:
                raise ValueError(f"duplicate_slug_line_{line}")
            if len(row["title"]) > 120 or len(row["source_notes"]) > 2000:
                raise ValueError(f"field_too_long_line_{line}")
            seen.add(row["slug"])
            rows.append(row)
    if not rows:
        raise ValueError("empty_idea_csv")
    return rows

def render_files(row: dict[str, str]) -> dict[str, str]:
    title=row["title"]
    return {
      "README.md": f"# {title}\n\nEstado: BORRADOR · REVISIÓN HUMANA PENDIENTE.\n\nEste paquete se ha generado desde una ficha de idea; no contiene validación de demanda ni autorización comercial.\n",
      "FICHA_PRODUCTO.md": f"# Ficha de producto: {title}\n\n- Público previsto: {row['audience']}\n- Problema que se pretende abordar: {row['problem']}\n- Resultado esperado (hipótesis): {row['outcome']}\n- Formato previsto: {row['format']}\n- Fuentes/notas aportadas: {row['source_notes']}\n\n## Validación pendiente\n\n- [ ] Comprobar que el problema existe y que el público lo reconoce.\n- [ ] Revisar exactitud, utilidad, fuentes y derechos.\n- [ ] Probar comprensión y accesibilidad.\n- [ ] Confirmar costes, comisiones y obligaciones aplicables.\n- [ ] Decisión expresa del propietario.\n",
      "GUIA_BORRADOR.md": f"# {title}\n\n> Estructura inicial automática. Completar con contenido original, verificado y revisado.\n\n## 1. Introducción\n\n- A quién va dirigido: {row['audience']}\n- Necesidad que aborda: {row['problem']}\n\n## 2. Resultado de aprendizaje o uso\n\n{row['outcome']}\n\n## 3. Pasos o módulos\n\nDesarrollar aquí pasos concretos, ejemplos propios y límites. No inventar fuentes ni resultados.\n\n## 4. Ejercicio práctico\n\nAñadir una actividad verificable y una solución explicada.\n\n## 5. Revisión y siguientes pasos\n\nIncluir criterios para comprobar el resultado y cuándo pedir ayuda humana.\n",
      "MUESTRA_BORRADOR.md": f"# Muestra de {title}\n\nEsta muestra es un esquema preliminar, no un recurso comercial terminado.\n\n## Qué encontrarás\n\n{row['outcome']}\n\n## Ejemplo breve\n\n[Crear un ejemplo original y comprobarlo antes de completar.]\n\n## Próximo paso\n\n[Indicar qué incluye la guía completa solo cuando esté terminado y verificado.]\n",
      "REVISION_CALIDAD.md": "# Lista de revisión de calidad\n\n- [ ] El contenido es original y útil.\n- [ ] Las afirmaciones están verificadas y las fuentes registradas.\n- [ ] No hay datos personales, secretos ni credenciales.\n- [ ] Los derechos de texto, imagen y marca están comprobados.\n- [ ] El lenguaje es claro y accesible en móvil.\n- [ ] La muestra coincide con el producto completo.\n- [ ] Se han probado enlaces, archivos y ejemplos.\n- [ ] El propietario ha revisado el paquete.\n- [ ] Autorización expresa de publicación (no preseleccionada).\n",
    }

def generate_scaffolds(ideas_csv: Path, output_dir: Path) -> dict:
    rows=load_ideas(Path(ideas_csv)); output_dir=Path(output_dir)
    if output_dir.exists():
        raise ValueError("output_exists_no_overwrite")
    output_dir.parent.mkdir(parents=True, exist_ok=True)
    stage=Path(tempfile.mkdtemp(prefix=f".{output_dir.name}.staging-",dir=output_dir.parent))
    try:
        for row in rows:
            folder=stage/row["slug"]
            folder.mkdir()
            for name, content in render_files(row).items():
                (folder/name).write_text(content,encoding="utf-8")
        manifest={
          "status":"borradores_generados_revision_humana_pendiente",
          "products":[{"slug":r["slug"],"title":r["title"],"files":sorted(render_files(r))} for r in rows],
          "products_created":len(rows),
          "owner_approval_required":True,
          "automatic_content_completion":False,
          "publication_authorized":False,
          "spending_authorized":False,
          "external_actions_performed":False
        }
        (stage/"GENERACION.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
        if output_dir.exists():
            raise ValueError("output_appeared_during_generation")
        os.replace(stage,output_dir)
        return manifest
    finally:
        if stage.exists():
            shutil.rmtree(stage)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ideas_csv"); parser.add_argument("output_dir")
    args=parser.parse_args()
    result=generate_scaffolds(Path(args.ideas_csv),Path(args.output_dir))
    print(f"{result['products_created']} borradores estructurados; sin publicación ni acciones externas.")

if __name__=="__main__":
    main()
