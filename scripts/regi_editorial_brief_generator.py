#!/usr/bin/env python3
"""Generate review-ready editorial briefs from a CSV. Never publishes or contacts anyone."""
import argparse
import csv
import re
from pathlib import Path

REQUIRED = ("dia", "pilar", "idea", "audiencia", "objetivo", "fuentes")
FORBIDDEN = ("contraseña", "password", "token", "api_key", "tarjeta bancaria")
SAFE_NAME = re.compile(r"^[a-zA-Z0-9_-]+$")


def clean(value):
    value = str(value or "").strip()
    if any(term in value.lower() for term in FORBIDDEN):
        raise ValueError("El CSV parece contener credenciales o datos financieros sensibles")
    return value


def build_brief(row):
    missing = [field for field in REQUIRED if not str(row.get(field, "")).strip()]
    if missing:
        raise ValueError("Faltan campos obligatorios: " + ", ".join(missing))
    day = clean(row["dia"])
    if not day.isdigit() or not 1 <= int(day) <= 366:
        raise ValueError("dia debe ser un número entre 1 y 366")
    values = {field: clean(row[field]) for field in REQUIRED}
    return f"""# Brief editorial · Día {day}

**Estado:** borrador automático pendiente de revisión humana  
**Pilar:** {values['pilar']}  
**Audiencia:** {values['audiencia']}  
**Objetivo:** {values['objetivo']}

## Idea
{values['idea']}

## Estructura propuesta
1. Contexto: presenta la necesidad sin exagerarla.
2. Explicación: desarrolla la idea con información comprobable.
3. Ejemplo: añade un ejemplo verificable o identifícalo claramente como hipotético.
4. Límites: indica qué no cubre la pieza y qué debe comprobar el lector.
5. Cierre: propone un siguiente paso útil, sin presión ni promesas.

## Fuentes que deben verificarse
{values['fuentes']}

## Revisión obligatoria
- [ ] Verificar afirmaciones, enlaces y fecha de las fuentes.
- [ ] Comprobar originalidad y derechos de texto, imagen, audio y música.
- [ ] Eliminar datos personales, secretos y credenciales.
- [ ] Revisar exactitud, accesibilidad y utilidad.
- [ ] Confirmar que no hay testimonios, resultados ni cifras inventados.
- [ ] Obtener aprobación expresa del propietario para el canal y la publicación.

**Límite:** este archivo es solo un borrador. No programa, publica, envía ni autoriza acciones externas.
"""


def generate(source, destination):
    destination = Path(destination)
    destination.mkdir(parents=True, exist_ok=True)
    created = []
    with Path(source).open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        missing = set(REQUIRED) - set(reader.fieldnames or [])
        if missing:
            raise ValueError("Faltan columnas: " + ", ".join(sorted(missing)))
        for row in reader:
            day = clean(row["dia"])
            if not day.isdigit() or not 1 <= int(day) <= 366:
                raise ValueError("dia debe ser un número entre 1 y 366")
            name = f"dia-{int(day):03d}"
            if not SAFE_NAME.fullmatch(name):
                raise ValueError("Nombre de archivo no válido")
            target = destination / f"{name}.md"
            if target.exists():
                raise ValueError(f"El archivo ya existe y no se sobrescribirá: {target.name}")
            target.write_text(build_brief(row), encoding="utf-8")
            created.append(target.name)
    return created


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("entrada", help="CSV con ideas editoriales")
    parser.add_argument("salida", help="Carpeta destino nueva o existente")
    args = parser.parse_args()
    files = generate(args.entrada, args.salida)
    print(f"Generados {len(files)} briefs en borrador. No se ha publicado ni enviado contenido.")


if __name__ == "__main__":
    main()
