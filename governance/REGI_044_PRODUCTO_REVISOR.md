# REGI-044 — A044 / D25, integridad de borradores comerciales

Base candidata: c25e8137a04edd433bc5ec9e5aed63145dd282e0 (árbol 5299ec8…, copia local dfe83a4). Presupuesto 0 €; solo lectura de archivos versionados públicos, sin IA, red o credenciales.

A044 («Modelos de monetización») ejecuta un trabajo determinista por ciclo interno completo, después de las 28 operaciones. Comprueba los 19 archivos de referencia de los tres recursos, su SHA-256, límites de lectura, legibilidad; rechaza cambios, faltantes o enlaces simbólicos en rutas permitidas. Las huellas corresponden a esta versión exacta: una modificación legítima requiere una nueva revisión, no actualizar automáticamente las huellas. No lee rutas de archivos proporcionadas por usuarios.

La comprobación cuenta 25 instrucciones numeradas y diferentes, 25 casos preparados (NO ejecutados en un asistente), y 5 muestras numeradas. Las muestras son adaptaciones, no reproducciones literales; correspondencia cotejada manualmente para las huellas de referencia:

| Muestra | Guía | Correspondencia |
|---|---|---|
| 1 | 1 | Ordenar tareas, dependencias, tiempo estimado |
| 2 | 6 | Mejorar claridad sin cambiar hechos |
| 3 | 11 | Plan de aprendizaje y progreso observable |
| 4 | 17 | Investigación inicial con evidencia, URL y fecha |
| 5 | 18 | Comparación de alternativas, criterios y datos desconocidos |

La coincidencia de huellas es requisito para conservar esta correspondencia. También se reconcilian enlaces del catálogo, presencia de filas de CSV y resultado actual de la operación REGI-INT-023 (portfolio), y se verifican bloqueos de publicación/ventas y presupuesto. El resultado se incorpora al resumen de ejecución con inicio/fin, entradas y hash, sin modificar permisos ni declarar agente persistente.

Prueba local real: `python scripts/regi_internal_executor.py` — 28/28 operaciones y 11/11 revisores deterministas, A044 9/9 comprobaciones, 19/19 archivos de referencia coincidentes; 51 pruebas específicas de revisión, ejecutor y producto correctas.

**Límites:** solo borradores públicos en el repositorio, no acreditan el ZIP privado AD001, ficha definitiva de 9,90 €, derechos, IVA, checkout, cuenta, demanda ni ventas; no se realiza inferencia ni se autoriza publicación. No se altera el catálogo de permisos.
