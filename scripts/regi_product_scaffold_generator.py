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
    audience=row["audience"]
    problem=row["problem"]
    outcome=row["outcome"]
    fmt=row["format"]
    notes=row["source_notes"]
    guide = f"""# {title}

> Borrador de trabajo generado automáticamente. Requiere revisión, ejemplos comprobados y validación humana antes de distribuirse.

## Objetivo y alcance

Esta guía está pensada para {audience}. Parte de esta necesidad descrita en la ficha: {problem}. El resultado que se desea facilitar es: {outcome}.

**Formato previsto:** {fmt}.

## Cómo utilizar esta guía

1. Lee un módulo cada vez y anota tu situación actual.
2. Adapta las actividades a tu contexto; no compartas datos privados en herramientas públicas.
3. Prueba los pasos con un caso pequeño y reversible.
4. Registra qué funcionó, qué no y qué necesita revisión.
5. No des por conseguido el resultado hasta comprobarlo con criterios observables.

## Módulo 1. Diagnóstico inicial

Describe cómo se manifiesta el problema en tu caso. Anota tres ejemplos recientes, qué consecuencias tienen y qué has probado hasta ahora. Separa hechos observables de suposiciones.

**Hoja de trabajo**
- Situación actual:
- Qué información o recursos ya tengo:
- Qué me falta:
- Qué no debo automatizar ni delegar:

## Módulo 2. Preparar un proceso sencillo

Divide el resultado deseado en acciones pequeñas. Para cada acción, identifica entrada, paso, resultado y comprobación.

| Acción | Entrada necesaria | Resultado esperado | Cómo comprobarlo |
|---|---|---|---|
| Definir el punto de partida | Situación actual | Objetivo concreto | ¿Se puede observar? |
| Ordenar los elementos | Lista de elementos | Estructura comprensible | ¿Falta algo importante? |
| Ejecutar una prueba pequeña | Un caso de bajo riesgo | Evidencia inicial | ¿Se puede repetir? |

Adapta esta tabla al tema real; no presupongas que todos los pasos son adecuados para todos los lectores.

## Módulo 3. Aplicación práctica

Elige un único caso pequeño relacionado con «{problem}». Escribe el resultado que buscas en una frase y realiza una prueba que puedas deshacer. Registra el tiempo empleado, las dificultades y el resultado observado.

**Plantilla de prueba**
- Caso elegido:
- Resultado que esperaba:
- Pasos realizados:
- Resultado observado:
- Diferencias respecto a lo esperado:
- Próximo ajuste:

## Módulo 4. Revisar y mejorar

Comprueba si el proceso es claro, repetible y proporcionado. Elimina pasos innecesarios, pero conserva las comprobaciones importantes. Si intervienen datos personales, dinero, compromisos o comunicación externa, detén la automatización y solicita autorización humana.

## Módulo 5. Mantener el resultado

Define quién revisa el proceso, cuándo se actualiza y cómo se recupera la versión anterior. Guarda solo la información necesaria y evita incluir credenciales o datos sensibles.

## Lista de comprobación final

- [ ] El objetivo es concreto y observable.
- [ ] Los pasos se entienden sin explicación adicional.
- [ ] La prueba se ha realizado en un caso de bajo riesgo.
- [ ] Los resultados se han comprobado, no supuesto.
- [ ] Se han revisado privacidad, accesibilidad y derechos.
- [ ] Las limitaciones y los casos que requieren ayuda humana están explicados.

## Notas y fuentes pendientes de verificación

Material aportado en la ficha: {notes}

Antes de cerrar esta guía, incorporar fuentes fiables cuando el contenido incluya afirmaciones factuales, comprobar su vigencia y registrar fecha de consulta. No inventar citas, estadísticas ni garantías.
"""
    sample = f"""# Muestra de {title}

> Extracto de demostración en borrador. Debe revisarse junto con la guía completa.

## ¿Qué problema intenta resolver?

La ficha identifica esta necesidad: {problem}. Esta muestra propone empezar por un caso pequeño, describir el punto de partida y decidir qué resultado sería útil.

## Ejercicio: define un primer paso

1. Escribe una situación concreta relacionada con tu objetivo.
2. Anota qué resultado esperas conseguir: {outcome}.
3. Divide el trabajo en tres acciones pequeñas.
4. Decide cómo comprobarás el resultado antes de repetir el proceso.

### Hoja rápida

| Pregunta | Tu respuesta |
|---|---|
| ¿Qué quiero mejorar? | |
| ¿Qué puedo probar primero? | |
| ¿Qué podría salir mal? | |
| ¿Cómo comprobaré el resultado? | |

## Qué incluye el borrador completo

La estructura de trabajo contiene diagnóstico, preparación del proceso, aplicación práctica, revisión y mantenimiento. El contenido específico, los ejemplos y las fuentes aún deben verificarse antes de presentar el producto como terminado.
"""
    return {
      "README.md": f"# {title}\\n\\nEstado: BORRADOR · REVISIÓN HUMANA PENDIENTE.\\n\\nPaquete de trabajo generado desde una ficha de idea. No acredita demanda, exactitud editorial ni autorización comercial.\\n",
      "FICHA_PRODUCTO.md": f"# Ficha de producto: {title}\\n\\n- Público previsto: {audience}\\n- Problema que se pretende abordar: {problem}\\n- Resultado esperado (hipótesis): {outcome}\\n- Formato previsto: {fmt}\\n- Fuentes/notas aportadas: {notes}\\n\\n## Validación pendiente\\n\\n- [ ] Comprobar que el problema existe y que el público lo reconoce.\\n- [ ] Revisar exactitud, utilidad, fuentes y derechos.\\n- [ ] Probar comprensión y accesibilidad.\\n- [ ] Confirmar costes, comisiones y obligaciones aplicables.\\n- [ ] Decisión expresa del propietario.\\n",
      "GUIA_BORRADOR.md": guide,
      "MUESTRA_BORRADOR.md": sample,
      "REVISION_CALIDAD.md": "# Lista de revisión de calidad\\n\\n- [ ] El contenido es original y útil.\\n- [ ] Las afirmaciones están verificadas y las fuentes registradas.\\n- [ ] No hay datos personales, secretos ni credenciales.\\n- [ ] Los derechos de texto, imagen y marca están comprobados.\\n- [ ] El lenguaje es claro y accesible en móvil.\\n- [ ] La muestra coincide con el producto completo.\\n- [ ] Se han probado enlaces, archivos y ejemplos.\\n- [ ] El propietario ha revisado el paquete.\\n- [ ] Autorización expresa de publicación (no preseleccionada).\\n",
      "PLAN_VALIDACION.md": f"""# Plan de validación interna: {title}\\n\\nEste plan permite revisar el borrador sin publicarlo, pagar herramientas ni contactar a terceros. No demuestra demanda comercial.\\n\\n## Hipótesis a comprobar\\n\\n- Público previsto: {audience}\\n- Necesidad descrita: {problem}\\n- Resultado esperado: {outcome}\\n\\n## Pruebas\\n\\n1. **Comprensión:** una persona revisora puede explicar el objetivo con sus propias palabras. Registrar dudas, no datos personales.\\n2. **Seguimiento:** completar un ejercicio de principio a fin y anotar cualquier instrucción ambigua.\\n3. **Consistencia:** comprobar que guía, muestra y ficha describen el mismo resultado y formato.\\n4. **Fuentes y derechos:** verificar cada afirmación factual, enlace, imagen y recurso externo; retirar lo que no pueda justificarse.\\n5. **Accesibilidad móvil:** revisar títulos, contraste, lectura, tablas y navegación desde pantalla pequeña.\\n\\n## Registro de resultados\\n\\n| Prueba | Resultado observado | Incidencias | Corrección propuesta |\\n|---|---|---|---|\\n| Comprensión | Pendiente | | |\\n| Seguimiento | Pendiente | | |\\n| Consistencia | Pendiente | | |\\n| Fuentes y derechos | Pendiente | | |\\n| Accesibilidad móvil | Pendiente | | |\\n\\n## Decisión\\n\\nEstado: PENDIENTE DE REVISIÓN HUMANA. No se autoriza publicación, gasto, contacto externo ni compromiso alguno.\\n""",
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
