# REGI — Auditoría de coordinación entre departamentos

## Propósito

Este módulo analiza una exportación JSON de tareas y capacidades declaradas. Busca trabajo activo posiblemente duplicado, dependencias inexistentes o pendientes, ciclos, tareas vencidas, entregas sin responsable funcional y departamentos cuya carga estimada supera la capacidad declarada.

## Entrada

\`\`\`json
{
  "departments": [
    {"department_id": "D01", "name": "Investigación", "capacity_hours": 20}
  ],
  "tasks": [
    {
      "task_id": "T-001",
      "department_id": "D01",
      "title": "Revisar oportunidades",
      "status": "todo",
      "priority": "P1",
      "due_date": "2026-12-20",
      "estimated_hours": 3,
      "owner_role": "Responsable del departamento",
      "depends_on": []
    }
  ]
}
\`\`\`

Estados admitidos: \`todo\`, \`in_progress\`, \`blocked\`, \`done\`, \`cancelled\`. Prioridades: \`P1\`, \`P2\`, \`P3\`. La fecha debe ser una fecha real \`YYYY-MM-DD\`. La capacidad y las horas estimadas son números no negativos. Las tareas terminadas o canceladas no consumen capacidad activa.

## Señales

- Duplicado posible: títulos normalizados iguales entre tareas activas; requiere revisión humana, no se fusionan tareas automáticamente.
- Dependencia desconocida, incompleta, propia o cíclica: requiere corregir el grafo antes de coordinar.
- Vencida: tarea activa con fecha anterior al día del análisis.
- Entrega sin rol responsable: falta definir quién recibe o mantiene la tarea.
- Sobrecarga: suma de horas estimadas activas superior a la capacidad declarada del departamento.

## Ejecución

\`\`\`bash
python scripts/regi_department_coordination.py input.json --output output/coordination-review.json
python -m unittest scripts.test_regi_department_coordination -v
\`\`\`

## Seguridad y límites

La entrada debe ser preparada por una fuente autorizada. El módulo no consulta ni modifica la aplicación, no asigna tareas, no cambia prioridades o estados, no activa agentes, no ejecuta dependencias, no contacta a personas y no incurre en gastos. Sus alertas son propuestas para revisión del propietario. No introduzcas datos personales, secretos ni credenciales.
