# REGI — Ejecutor interno acotado
**Fecha:** 2026-12-15  
**Estado:** implementado y validado en GitHub Actions (ejecución 49438917657, resultado success).

## Qué hace
El nuevo `scripts/regi_internal_executor.py` ejecuta únicamente dos operaciones registradas en código:
1. `department_audit`: genera el informe de auditoría de los 42 departamentos.
2. `content_queue_review`: vuelve a comprobar los lotes y borradores educativos.

Cada operación escribe primero un checkpoint `started` y después un evento `completed` o `failed` en el diario JSONL. Las escrituras concurrentes se serializan y cada evento se vacía al almacenamiento del runner (`flush/fsync`). Al final se guarda un resumen del ciclo. El diario es por ejecución y solo se conserva si el artefacto se sube correctamente; no equivale a persistencia duradera entre workflows.

## Barreras
- No acepta comandos, código, URL, credenciales ni parámetros arbitrarios.
- Rechaza operaciones no incluidas en la lista permitida, IDs duplicados y esquemas con campos extra.
- No dispone de handlers para publicar, contactar, comprar, contratar, crear cuentas, solicitar trabajos o modificar servicios externos.
- No llama a IA; no usa secretos; no gasta dinero.
- Si una operación falla, registra solo el tipo de error, no reintenta automáticamente y termina con error para revisión.

## Integración
El workflow supervisado ejecuta las pruebas del módulo y después llama al ejecutor. Las dos operaciones independientes del plan se ejecutan en paralelo (máximo dos workers), con salidas separadas y un diario consolidado al terminar. El artefacto conserva:
- `regi-internal-execution-journal.jsonl`
- `regi-internal-execution-summary.json`
- informes de auditoría departamental y revisión de contenido.

## Límites importantes
Esto es un ejecutor determinista de dos tareas internas, no un agente general ni una cola persistente con checkpoints entre ejecuciones. El diario vive en el artefacto de cada workflow y tiene retención limitada; no es memoria multi-dispositivo. Las tareas son seguras de repetir porque generan informes internos, pero todavía no existe una garantía general de idempotencia para operaciones arbitrarias.

## Validación
Las pruebas cubren rechazo de planes vacíos, operaciones no permitidas, IDs y operaciones duplicadas, campos extra, concurrencia real de las dos tareas, registro de éxito y registro seguro de fallos, incluidos los dos eventos de checkpoint por tarea. La ejecución 49438917657 completó correctamente pruebas, recogida de fuentes, revisión de lotes, las dos tareas internas y subida del artefacto `regi-background-work-49438917657` (retención hasta 2026-12-22).
