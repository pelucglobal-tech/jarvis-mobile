#!/usr/bin/env python3
"""Prioritize production ideas from explicit ratings; creates a plan, never executes it."""
import argparse
import csv
from pathlib import Path

REQUIRED = ("id", "idea", "impacto", "reutilizacion", "esfuerzo", "riesgo")
FIELDS = ("id", "idea", "puntuacion", "prioridad", "estado", "motivo")
LABELS = ((15, "alta"), (9, "media"), (-11, "baja"))


def rate(row):
    values = {}
    for key in ("impacto", "reutilizacion", "esfuerzo", "riesgo"):
        try:
            values[key] = int(row[key])
        except (TypeError, ValueError):
            raise ValueError(f"{key} debe ser un entero entre 1 y 5")
        if not 1 <= values[key] <= 5:
            raise ValueError(f"{key} debe estar entre 1 y 5")
    if not str(row.get("id", "")).strip() or not str(row.get("idea", "")).strip():
        raise ValueError("id e idea son obligatorios")
    # Positive factors reward value and reuse; effort and risk reduce priority.
    score = 2 * values["impacto"] + 2 * values["reutilizacion"] - values["esfuerzo"] - 2 * values["riesgo"]
    priority = next(label for threshold, label in LABELS if score >= threshold)
    return score, priority


def build_plan(source, destination):
    source, destination = Path(source), Path(destination)
    rows = []
    seen = set()
    with source.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        missing = set(REQUIRED) - set(reader.fieldnames or [])
        if missing:
            raise ValueError("Faltan columnas: " + ", ".join(sorted(missing)))
        for row in reader:
            score, priority = rate(row)
            idea_key = " ".join(row["idea"].casefold().split())
            if idea_key in seen:
                raise ValueError("Idea duplicada detectada: " + row["id"])
            seen.add(idea_key)
            rows.append({"id": row["id"].strip(), "idea": row["idea"].strip(),
                         "puntuacion": score, "prioridad": priority,
                         "estado": "pendiente_revision",
                         "motivo": "Puntuación orientativa; requiere revisión del propietario"})
    rows.sort(key=lambda item: (-item["puntuacion"], item["id"]))
    destination.parent.mkdir(parents=True, exist_ok=True)
    if destination.exists():
        raise ValueError("El informe ya existe; no se sobrescribirá")
    with destination.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("entrada", help="CSV con puntuaciones explícitas 1-5")
    parser.add_argument("salida", help="Ruta nueva para el plan CSV")
    args = parser.parse_args()
    rows = build_plan(args.entrada, args.salida)
    print(f"Plan preparado: {len(rows)} ideas ordenadas. No se ha ejecutado ni publicado ninguna.")


if __name__ == "__main__":
    main()
