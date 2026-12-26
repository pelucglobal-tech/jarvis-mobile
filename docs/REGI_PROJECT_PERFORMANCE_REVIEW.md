# REGI — Revisión del rendimiento de proyectos

Este módulo compara registros que el propietario o un proceso autorizado ya haya preparado. No extrae datos de cuentas, bancos, plataformas ni servicios externos.

## Ejecución local

Desde la raíz del repositorio:

\`\`\`bash
python scripts/regi_project_performance.py examples/regi-project-performance-input.example.json
\`\`\`

Para guardar el informe:

\`\`\`bash
python scripts/regi_project_performance.py input.json --output output/regi-project-performance-report.json
\`\`\`

El fichero de ejemplo contiene datos ficticios. Sustitúyelos por datos reales y verificables antes de tomar decisiones.

## Campos por proyecto

| Campo | Tipo | Regla |
|---|---|---|
| \`project_id\` | texto | Identificador único |
| \`name\` | texto | Nombre del proyecto |
| \`target_units\` | número | Objetivo mayor que cero |
| \`actual_units\` | número | Resultado observado, no una previsión |
| \`budget_eur\` | número | Presupuesto aprobado expresado en EUR |
| \`spent_eur\` | número | Gasto real registrado en EUR |
| \`hours_spent\` | número | Horas realmente invertidas |
| \`start_date\`, \`due_date\` | \`YYYY-MM-DD\` | Fechas reales y válidas |
| \`outcome_verified\` | booleano | Debe ser \`true\` solo si hay evidencia revisada |
| \`evidence_url\` | URL HTTPS | Fuente de evidencia, sin credenciales ni parámetros secretos |
| \`evidence_checked_at\` | \`YYYY-MM-DD\` | Fecha de verificación; evidencia de más de 30 días se considera antigua |

Todos los importes de este módulo se expresan en EUR. No introduzcas cantidades en otra moneda sin conversión documentada y aprobada. No incluyas contraseñas, tokens, datos bancarios ni información personal.

## Señales del informe

- \`blocked\`: faltan datos válidos o hay fechas/valores imposibles.
- \`over_budget\`: el gasto supera el presupuesto registrado.
- \`needs_evidence\`: la evidencia de resultados falta, no es HTTPS o tiene más de 30 días.
- \`behind_schedule\`: el avance está más de 15 puntos porcentuales por detrás del tiempo transcurrido.
- \`ahead_of_schedule\`: el avance está más de 20 puntos por delante del tiempo transcurrido.
- \`on_track\`: no se detecta ninguna de las condiciones anteriores.

El porcentaje de avance es \`actual_units / target_units\`. La desviación de calendario compara ese porcentaje con el tiempo transcurrido entre inicio y vencimiento. Coste por unidad y horas por unidad son métricas descriptivas, no predicciones.

## Límites

El informe es una ayuda para revisar, no una orden. No inicia, pausa, financia, contrata, publica, contacta ni cambia el alcance de ningún proyecto. No valida por sí mismo la veracidad de una fuente; solo registra si la evidencia suministrada cumple las reglas técnicas. El propietario conserva todas las decisiones.
