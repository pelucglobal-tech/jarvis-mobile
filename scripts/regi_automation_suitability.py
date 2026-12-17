#!/usr/bin/env python3
"""Score automation candidates from CSV. It never authorizes or executes tasks."""
import argparse
import csv
from pathlib import Path

FIELDS = (
    "repeticion_1a5", "reglas_claras_1a5", "entrada_digital_1a5",
    "juicio_humano_1a5", "dato_sensible_1a5", "impacto_externo_1a5",
)
OUTPUT_FIELDS = ("proceso", "puntuacion", "clasificacion", "motivo")


def assess(row):
    values = {}
    for field in FIELDS:
        try:
            value = int(row[field])
        except (KeyError, TypeError, ValueError):
            raise ValueError(f"Valor no válido en {field}")
        if not 1 <= value <= 5:
            raise ValueError(f"{field} debe estar entre 1 y 5")
        values[field] = value

    score = (
        values["repeticion_1a5"] + values["reglas_claras_1a5"]
        + values["entrada_digital_1a5"] - values["juicio_humano_1a5"]
        - values["dato_sensible_1a5"] - values["impacto_externo_1a5"]
    )
    if (values["impacto_externo_1a5"] > 1
            or values["dato_sensible_1a5"] > 2
            or values["juicio_humano_1a5"] > 3):
        classification = "bloqueada_para_ejecucion_automatica"
        reason = "Riesgo externo, sensibilidad o juicio humano elevado"
    elif (score >= 8 and values["juicio_humano_1a5"] <= 2
          and values["dato_sensible_1a5"] <= 2
          and values["impacto_externo_1a5"] <= 1):
        classification = "candidata_pendiente_aprobacion_propietario"
        reason = "Puntuación suficiente; requiere aprobación independiente y piloto simulado"
    else:
        classification = "revision_humana_obligatoria"
        reason = "No alcanza los criterios conservadores"
    return {
        "proceso": str(row.get("proceso", "")).strip(),
        "puntuacion": score,
        "clasificacion": classification,
        "motivo": reason,
    }


def assess_file(source, destination):
    with Path(source).open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        missing = set(FIELDS) - set(reader.fieldnames or [])
        if missing:
            raise ValueError("Faltan columnas: " + ", ".join(sorted(missing)))
        results = [assess(row) for row in reader]

    output = Path(destination)
    try:
        handle = output.open("x", newline="", encoding="utf-8")
    except FileExistsError as exc:
        raise ValueError("El informe ya existe; no se sobrescribirá") from exc
    try:
        with handle:
            writer = csv.DictWriter(handle, fieldnames=OUTPUT_FIELDS)
            writer.writeheader()
            writer.writerows(results)
    except Exception:
        output.unlink(missing_ok=True)
        raise
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("entrada", help="CSV con la matriz de tareas")
    parser.add_argument("salida", help="Ruta nueva para el informe CSV")
    args = parser.parse_args()
    results = assess_file(args.entrada, args.salida)
    print(f"Informe generado: {len(results)} tareas evaluadas. No se ha autorizado ni ejecutado ninguna tarea.")


if __name__ == "__main__":
    main()
