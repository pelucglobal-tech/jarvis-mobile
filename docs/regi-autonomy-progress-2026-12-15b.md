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

## Próxima fase técnica
1. Definir un contrato de ejecución backend con tareas internas permitidas, identidad de worker, límite de duración, checkpoint y diario append-only.
2. Implementar simulación/dry-run y pruebas de reanudación, duplicados, concurrencia, timeout y errores permanentes.
3. Mantener el ejecutor desactivado para cualquier efecto externo y sin migrar la cola local.
4. Diseñar la prueba de escritura D1 de una categoría no sensible por separado; requiere aprobación explícita del propietario antes de modificar datos compartidos.
5. Completar el inventario nominal de los cinco perfiles existentes declarados en el catálogo, ya que el registro actual no los enumera individualmente.

Este informe describe una mejora real y limitada; no declara REGI autónoma 24/7 ni que sus 42 departamentos tengan agentes activos.
