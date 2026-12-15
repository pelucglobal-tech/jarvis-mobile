# REGI — Informe de avance de autonomía supervisada
**Fecha:** 2026-12-15  
**Repositorio:** `pelucglobal-tech/jarvis-mobile`

## Cambio más reciente
El workflow `REGI - Supervised Cloud Worker` ahora ejecuta las pruebas de control de calidad de vídeo junto con las pruebas del trabajador, la recogida de fuentes públicas permitidas y el procesamiento interno de borradores.

Se añadieron pruebas automáticas para:
- aceptar nombres de archivo seguros y rechazar traversal y rutas absolutas;
- validar subtítulos SRT no vacíos;
- rechazar subtítulos solapados o que excedan la duración del vídeo;
- comprobar la lectura del pico de audio y rechazar audio silencioso.

## Ejecución verificada
- Run: https://github.com/pelucglobal-tech/jarvis-mobile/actions/runs/49438304175
- Resultado: **success**.
- Pasos verificados: pruebas offline, investigación de fuentes públicas permitidas, procesamiento de la cola y guardado del informe.
- Artefacto: `regi-background-work-49438304175` (retención de 7 días, hasta 2026-12-22).
- No se renderizaron vídeos, no se publicó contenido y no se generaron ingresos.

## Arquitectura y límites que siguen vigentes
- La cola de tareas del navegador es local; no es un ejecutor backend persistente.
- La cola secundaria `regi_task_queue_v1` no sustituye al almacén original `peluc_jarvis_tasks_v03`; no debe hacerse migración masiva sin copia, vista previa, prueba idempotente y rollback.
- El worker programado ejecuta comprobaciones internas y prepara informes; no es un agente general con razonamiento autónomo continuo.
- No hay autorización para publicar, contactar, comprar, contratar, crear cuentas, solicitar trabajos o compartir datos externamente.
- No activar servicios que puedan facturar; el presupuesto objetivo continúa siendo 0 €.

## Nueva capacidad implementada y validada\nSe incorporó `scripts/regi_internal_executor.py`, con una lista cerrada de dos operaciones internas: auditoría departamental y revisión de la cola de producción educativa. Ambas se ejecutan en paralelo con un máximo de dos workers, generan eventos en un diario JSONL y resumen por ciclo. Se rechazan comandos arbitrarios, campos extra, IDs duplicados y operaciones no permitidas. Las pruebas incluyen concurrencia real y manejo seguro de fallos.\n\nLa ejecución `49438917657` terminó con resultado `success`: pruebas, recogida de fuentes permitidas, revisión de lotes, ejecución de las dos tareas internas y subida del artefacto `regi-background-work-49438917657` (retención hasta el 22-12-2026).\n\n
## Nueva auditoría de cobertura de agentes
El informe departamental ahora incluye el número de perfiles nuevos registrados por departamento, un resumen de cuántos departamentos tienen perfiles asignados y cuántos no, y rechaza referencias a departamentos inexistentes. También exige que el mapa de permisos por defecto contenga exactamente las nueve capacidades protegidas, todas desactivadas; no basta con que los permisos presentes estén a false.

La cobertura de agentes continúa siendo parcial: hay 28 perfiles nuevos enumerados y cinco perfiles existentes declarados sin detalle individual. La ejecución 49439230190 confirmó que los 28 perfiles están repartidos entre solo seis departamentos; 36 departamentos carecen de perfiles nuevos enumerados. D12 Canales automatizados y D13 Trabajos online, dos prioridades operativas, no tienen perfiles nuevos asignados. No se inventan los cinco nombres ni se les atribuyen permisos. Informe: [cobertura por departamento](regi-agent-coverage-2026-12-15.md).

## Checkpoints de ejecución verificados\nLa ejecución `49439446800` terminó con `success`. El artefacto `regi-background-work-49439446800` contiene cuatro eventos del diario: `started` para ambas tareas paralelas y después `completed` para ambas. El resumen confirma 2/2 tareas completadas, 42 departamentos auditados, 28 perfiles nuevos comprobados, seis lotes y 24 guiones revisados, cero acciones externas, cero llamadas de IA y 0 € de gasto. El diario queda guardado en el artefacto temporal de siete días; todavía no es almacenamiento persistente entre ejecuciones.\n\n## Próxima fase técnica
1. Añadir checkpoints recuperables y una cola persistente con control de concurrencia e idempotencia entre ejecuciones.
2. Probar reanudación, duplicados, timeout y errores permanentes sin activar efectos externos.
3. Mantener el ejecutor desactivado para cualquier efecto externo y sin migrar la cola local.
4. Diseñar la prueba de escritura D1 de una categoría no sensible por separado; requiere aprobación explícita del propietario antes de modificar datos compartidos.
5. Completar el inventario nominal de los cinco perfiles existentes declarados en el catálogo, ya que el registro actual no los enumera individualmente.

Este informe describe una mejora real y limitada; no declara REGI autónoma 24/7 ni que sus 42 departamentos tengan agentes activos.
