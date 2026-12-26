# REGI — Cola de decisiones del propietario

## Objetivo

Consolidar informes ya generados por REGI en una sola cola ordenada para revisión humana. Puede combinar el informe de 42 departamentos, la auditoría de riesgos y la auditoría de coordinación.

## Formato de entrada

El JSON de entrada contiene uno o varios bloques:
- \`department_report\`: informe del dispatcher con \`generated_at_utc\` y \`departments\`.
- \`risk_report\`: informe de riesgos con \`generated_at_utc\` y \`risks\`.
- \`coordination_report\`: auditoría de coordinación con \`generated_at_utc\`, \`valid\`, \`tasks\` y \`department_load\`.

Cada informe debe incluir una fecha ISO 8601 con zona horaria. Los informes de más de siete días, con fecha futura o sin fecha válida quedan marcados para actualización; el umbral se puede cambiar entre 1 y 90 días.

## Salida

La cola normaliza bloqueos de propietario, integraciones pendientes, revisiones manuales, riesgos, tareas vencidas, dependencias, duplicados potenciales y sobrecargas. Deduplica por identificador estable cuando varias fuentes reportan el mismo riesgo. Ordena por prioridad y señala cuándo se requiere decisión del propietario.

## Ejemplo

Consulta `examples/regi-owner-decision-queue-input.example.json` para ver cómo combinar tres informes ficticios en una misma entrada.

## Ejecución

\`\`\`bash
python scripts/regi_owner_decision_queue.py input.json --output output/regi-owner-decision-queue.json
python -m unittest scripts.test_regi_owner_decision_queue -v
\`\`\`

## Seguridad

La cola es asesoramiento y preparación para revisión. No aprueba, asigna, ejecuta, cambia permisos, activa agentes, publica, contacta ni gasta. \`execution_authorized\` siempre es false. Los informes de entrada deben proceder de exportaciones autorizadas y no contener credenciales ni datos personales innecesarios.
