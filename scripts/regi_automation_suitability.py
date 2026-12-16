#!/usr/bin/env python3
"""Score automation candidates from a CSV. This tool never executes the tasks."""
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
        approved = str(row.get("aprobado_propietario_si_no", "no")).strip().lower()
        if approved == "si":
            classification = "candidata_a_piloto_interno_con_controles"
            reason = "Puntuación suficiente; aprobación registrada, piloto simulado"
        else:
            classification = "candidata_pendiente_aprobacion_propietario"
            reason = "Apta solo para revisión; falta aprobación del propietario"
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
    with Path(destination).open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=OUTPUT_FIELDS)
        writer.writeheader()
        writer.writerows(results)
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("entrada", help="CSV con la matriz de tareas")
    parser.add_argument("salida", help="Ruta del informe CSV a generar")
    args = parser.parse_args()
    results = assess_file(args.entrada, args.salida)
    print(f"Informe generado: {len(results)} tareas evaluadas. No se ha ejecutado ninguna tarea.")


if __name__ == "__main__":
    main()
