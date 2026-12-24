# REGI Task Queue Integration Design

Date: 2026-12-13
Status: manual per-task linking is implemented and deployed to the preview; automated tests pass; Android validation, bulk migration, and execution remain disabled.

## Current architecture confirmed

- The preview UI stores its task records under `peluc_jarvis_tasks_v03` (the `KEYS.tasks` entry in `preview/v0835/index.html`).
- The UI task record includes fields such as `id`, `text`, `department`, `agent`, `priority`, `status`, `steps`, `successCriteria`, `evidence`, `dueDate`, `objectiveId`, `createdAt`, `updatedAt`, and `statusHistory`.
- Its existing local queue uses `queueState` values `ready`, `paused`, and `cancelled`, plus `queueUpdatedAt` and `executionLog`.
- The separate module `regi-task-queue.js` stores a second task list under `regi_task_queue_v1`, with a stricter execution-state model.

## Main risk

Connecting both stores as independent task sources would create duplicate tasks and inconsistent status. A bulk migration could also lose UI-only fields, alter task order, or accidentally treat an old task as externally approved.

## Safe integration direction

1. Keep `peluc_jarvis_tasks_v03` as the sole source of truth for task content until a tested migration is designed.
2. Do not copy all UI tasks into `regi_task_queue_v1` automatically.
3. Treat legacy tasks as planning records only. Never infer approval from `queueState: "ready"`; it only means locally prepared.
4. If a future adapter is added, map task identity and metadata without discarding existing fields. Preserve `steps`, `successCriteria`, `evidence`, `dueDate`, `objectiveId`, `statusHistory`, and `executionLog`.
5. Require an explicit owner action for every external action. A legacy task must default to internal/planning-only unless the owner explicitly classifies and approves it.
6. Make migration idempotent, produce a preview/count of records before writing, back up both stores, and support rollback.
7. Do not add a background executor. The queue is an organizer until a separately reviewed, authorized execution service exists.

## Acceptance checks before implementation

- Existing task count and IDs are unchanged after adapter initialization.
- No task is duplicated when initialization runs more than once.
- All existing UI fields survive a round-trip.
- `ready` never becomes an execution approval.
- External work cannot be claimed without explicit approval.
- Storage failure leaves the original task data intact.
- Tests cover empty, populated, malformed, quota-full, and rollback cases.

## Current outcome

An explicit per-task link action and a read-only supervised queue panel are implemented in `preview/v0835/index.html`. The original task store remains the sole source of truth for task content; no bulk migration or task rewrite occurs. Duplicate source IDs are rejected. The queue module is loaded before the preview app script.

The automated Node.js test workflow passed, including syntax validation and expanded tests for legacy records and the 100-task limit (run `49105361586`). GitHub Pages rebuilt successfully after the integration changes (run `49105390321`, deployment build 327). This confirms publication of the preview build, not functional testing on the owner's Android device.

The current adapter copies the task title, success criteria, evidence text, department, source ID, source status, and priority into the secondary queue. It does not yet preserve every source field (notably the full step list, due date, objective ID, and agent assignment). This is an explicit limitation: the secondary queue must not be treated as a complete replacement for the original task record. A future adapter should preserve and test these fields before any migration is considered.

No background executor, cross-device synchronization, AI call, or external action was added. Android visual/functional testing remains pending.

## Actualización de arquitectura — 2026-12-24

El diseño original sigue siendo válido para la cola local de la interfaz, pero el Worker ya dispone de una cola persistente D1 independiente (`regi_jobs`) y un ciclo programado. No deben confundirse ambos almacenes:

- `peluc_jarvis_tasks_v03` sigue siendo la fuente de verdad de las tareas creadas en la interfaz.
- El adaptador de enlace manual de la UI no migra automáticamente todas las tareas ni copia todos los campos.
- `regi_jobs` es una cola cloud separada, con revisiones, aprobación por ámbito y bitácora append-only.
- El ciclo programado procesa como máximo dos tareas internas por ejecución y usa exclusivamente `offline_rules`; no realiza llamadas a proveedores IA ni acciones externas.
- La ejecución manual de agentes es una ruta distinta y puede usar Workers AI solo cuando el Worker confirma las condiciones de configuración gratuita. Las pruebas automatizadas no equivalen a una inferencia live.
- El despliegue de API y migración D1 quedó confirmado en la ejecución `51675040359` (24-12-2026), con resultado `success`.

### Trabajo pendiente para unir los flujos sin pérdida

1. Diseñar un adaptador idempotente desde tareas UI a `regi_jobs`, preservando todos los campos originales y el ID de origen.
2. Definir recuperación de trabajos `running` interrumpidos, con contador de intentos, política de idempotencia y eventos auditables.
3. Probar conflictos de revisión y sincronización Android/PC con dos dispositivos reales.
4. Mantener las tareas externas bloqueadas y las tareas internas como borradores revisables; la aprobación nunca debe equivaler por sí sola a ejecutar una acción externa.

**Estado:** cola cloud persistente y ciclo programado desplegados; integración completa de la cola UI con la cola cloud y recuperación de interrupciones todavía pendientes. No declarar el sistema autónomo 24/7.
