#!/usr/bin/env python3
"""Build a dependency-aware work queue; groups independent tasks but never executes them."""
import argparse
import csv
from pathlib import Path

REQUIRED = ("id", "tarea", "depende_de")
FIELDS = ("id", "tarea", "depende_de", "bloque_paralelo", "estado", "motivo")


def parse_dependencies(value):
    return [part.strip() for part in (value or "").split(";") if part.strip()]


def schedule(rows):
    tasks = {}
    for row in rows:
        task_id = str(row.get("id", "")).strip()
        title = str(row.get("tarea", "")).strip()
        if not task_id or not title:
            raise ValueError("Cada tarea necesita id y descripción")
        if task_id in tasks:
            raise ValueError("ID de tarea duplicado: " + task_id)
        dependencies = parse_dependencies(row.get("depende_de", ""))
        if task_id in dependencies:
            raise ValueError("Una tarea no puede depender de sí misma: " + task_id)
        if len(dependencies) != len(set(dependencies)):
            raise ValueError("Dependencias duplicadas en: " + task_id)
        tasks[task_id] = {"id": task_id, "tarea": title, "depende_de": dependencies}

    for task_id, task in tasks.items():
        missing = sorted(set(task["depende_de"]) - tasks.keys())
        if missing:
            raise ValueError(f"Dependencia desconocida en {task_id}: {', '.join(missing)}")

    remaining = set(tasks)
    completed = set()
    waves = []
    while remaining:
        ready = sorted(task_id for task_id in remaining
                       if set(tasks[task_id]["depende_de"]) <= completed)
        if not ready:
            raise ValueError("Se detectó un ciclo entre dependencias")
        waves.append(ready)
        completed.update(ready)
        remaining.difference_update(ready)

    result = []
    for wave_number, task_ids in enumerate(waves, start=1):
        for task_id in task_ids:
            task = tasks[task_id]
            result.append({
                "id": task_id,
                "tarea": task["tarea"],
                "depende_de": ";".join(task["depende_de"]),
                "bloque_paralelo": wave_number,
                "estado": "pendiente_revision_propietario",
                "motivo": "Agrupación lógica por dependencias; no ejecutada ni aprobada",
            })
    return result


def build_queue(source, destination):
    source, destination = Path(source), Path(destination)
    if destination.exists():
        raise ValueError("La cola ya existe; no se sobrescribirá")
    with source.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        missing = set(REQUIRED) - set(reader.fieldnames or [])
        if missing:
            raise ValueError("Faltan columnas: " + ", ".join(sorted(missing)))
        result = schedule(list(reader))
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(result)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("entrada", help="CSV: id,tarea,depende_de (IDs separados por punto y coma)")
    parser.add_argument("salida", help="Ruta nueva para la cola CSV")
    args = parser.parse_args()
    rows = build_queue(args.entrada, args.salida)
    waves = len({row["bloque_paralelo"] for row in rows})
    print(f"Cola preparada: {len(rows)} tareas en {waves} bloques. Nada se ha ejecutado.")


if __name__ == "__main__":
    main()
