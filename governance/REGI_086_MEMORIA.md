# REGI-086 — A057 / D38 Riesgos y continuidad: ensayo de recuperación de evidencias

Base candidata local 768918dbfd67e6174412070e02df7e35531a9704; remota 3ba7448b6925405a7f03c3e86ef2498f94a2ea41; árbol de9e262ce6c8414be72d14ab98e892ec5930264b. D31 permanece bloqueado por integración; A050 no forma parte del ejecutor. No se modifican catálogo, permisos, agentes persistentes, runtime, nube ni herramientas del flujo versionado de ChatGPT.

A057 se asocia a D38 (riesgos/continuidad, auditoría programada) y revisa el resultado actual de REGI-INT-005. Comprueba los 24 archivos de procedencia 069; genera el corpus real curado de 7 referencias y 45 fichas en 26 archivos, y ejecuta la fixture explícitamente ficticia de 069 (7 artefactos en manifiesto, 10 archivos contando metadatos). Las huellas se cotejan a partir de los bytes de esa misma ejecución. El flujo 066/084 usa 9 snapshots de fuentes acotadas cuya huella coteja el ejecutor existente, con entorno hijo restringido. No se hace consulta de red ni se aplican las fichas.

La prueba altera una ficha temporal y, **por separado en un corpus distinto**, elimina un bundle. También cambia knowledge.json y elimina experiments.json en la copia ficticia del CLI. El inventario detecta 1 ausente, 1 cambiado, 5 coincidentes; 084 se niega a renderizar esa cadena. La recuperación regenera desde fuentes versionadas en directorios nuevos y coteja exactamente (por nombre y SHA-256) corpus, diez archivos CLI e HTML del tablero; las copias dañadas quedan sin sobrescribir hasta eliminar el directorio desechable.

## Hallazgo de completitud y límite

El buscador anterior REGI-061 comprueba la estructura y bytes de los bundles presentes, pero en el ensayo aislado acepta que falte un bundle entero; su contador esperado no demuestra completitud. A057 comprueba además la totalidad de nombres y huellas contra la referencia fresca de este ensayo y rechaza esa ausencia. Se conserva 061 sin editar (forma parte de la procedencia fijada); **069/061 por sí solos aún no aplican el gate independiente de A057**. La remediación del consumidor fuera de este ensayo es una tarea posterior, no se declara resuelta aquí. Las huellas prueban identidad de bytes respecto de una referencia local, no autenticación, firma, autoría, derechos o veracidad externa.

No es restauración real de archivos del usuario, D1, memoria productiva ni aceptación Android-PC; 0 escrituras cloud, inferencia, gastos y acciones externas. No se crean agentes persistentes ni se autorizan ejecuciones de fichas.

## Validación local

- CLI completo: 28/28 operaciones y 16/16 revisores; A057 15/15 comprobaciones. SHA256 de salida A057: 67cc3c9cbab90d9cc92c4925c5b12cc38872ceb056769fc6e4f663e85eb124cc.
- CLI documental: 16 revisiones reconciliadas (A057/D38), sin publicación. SHA256 del informe temporal: 4e61f35bf38d41577f602ec9a43a6c9b0821f3b12cb1986e46943253b4cdc294.
- Full Python con snapshots 069, desde scripts: 759/759. Pruebas adversariales: directorio no autorizado, fichero ausente/sobrante/enlazado, ausencia independiente de bundle, evidencia CLI alterada y resultado de riesgos inválido. A033 conserva gate de departamentos elegibles, y rechaza A050/D31 como revisor en el registro actual.

Esta entrega es un ensayo offline de regeneración a partir de referencias conocidas, no una copia de seguridad operativa de la memoria real.
