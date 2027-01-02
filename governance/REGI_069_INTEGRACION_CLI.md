# REGI-069 — integración offline de capacidades 061–066

Fecha 2027-01-02. Rama independiente work/chatgpt/REGI-069 desde `42ce78e35ce8ba4776a0dbf3c83ceb350917b003` (base de solo lectura). No fusiona en la candidata ni altera archivos existentes. 21 archivos nuevos originales de REGI-061–066 se incorporan byte a byte; dependencias REGI-026/033 ya existentes se conservan. `REGI_069_ORIGENES.json` documenta los 21 blobs y tres dependencias, commit de origen, SHA-1 de Git y SHA-256 del contenido; verificación de los 24 archivos antes y después de calcular. No es firma criptográfica del manifiesto.

## Uso reproducible (Python 3.12.16 POSIX, biblioteca estándar)

```sh
python scripts/regi069_cli.py --demo-request > request-fixture.json
python scripts/regi069_cli.py --request request-fixture.json --output resultado-nuevo
python scripts/regi069_cli.py --verify-output resultado-nuevo
# O usar corpus conservado y autorizado (no alterar fichas):
python scripts/regi069_cli.py --request request-fixture.json --corpus /ruta/local/corpus --output resultado-otro
```

El directorio de salida debe ser nuevo y controlado. La entrada es una instantánea JSON etiquetada FICTIONAL_INTERNAL_WORK con propuestas sintéticas, estimaciones explícitas por ID propuesto, límites de capacidad editables y 1–8 consultas. El CLI consulta el corpus REGI-033 existente o lo materializa en un temporal con fecha UTC vigente. Una fecha histórica explícita via `--as-of` se etiqueta como referencia, no revalida fuentes ni permite afirmar vigencia actual. Si fuentes caducan, usar una copia materializada mientras estaban vigentes para evaluar caducidad; no alterar fechas para aparentar vigencia. No introducir datos personales ni secretos.

Usa el priorizador 064, adaptador 066 (máximo cuatro propuestas distintas en su orden, estimaciones explícitas para cada una), capacidad 063, búsqueda 061 y experimentos 065. No acepta trabajos no propuestos, no deriva duraciones/valores reales ni reserva. Guarda siete artefactos (entrada, orígenes, cola, capacidad entrada/salida, conocimiento, experimentos) con manifiesto, índice 062 y marcador `status.json` escrito al final de las comprobaciones. La verificación examina los hashes posteriores; si el manifiesto o marcador se sustituyen juntos no demuestra autenticidad histórica. No publicar los resultados de entradas reales. No se toca el corpus.

## Regresión completa del conjunto incorporado y dependencias

```sh
snap=$(mktemp -d)
# El comando exige directorio nuevo, crear hijo:
python scripts/regi069_cli.py --prepare-snapshots "$snap/copias"
REGI066_SNAPSHOTS="$snap/copias" PYTHONPATH=scripts PYTHONDONTWRITEBYTECODE=1 python -m unittest -v \
  test_regi026_knowledge_queue test_regi033_review_cards \
  test_regi061_knowledge_search test_regi062_inventory test_regi063_capacity \
  test_regi064_queue test_regi065_experiments test_regi066_interop test_regi069_cli
```

**203/203 pruebas locales superadas:** 39 pruebas existentes de dependencias REGI-026/033, 148 regresiones de 061–066 y 16 nuevas del CLI (orígenes, corpus solo lectura, consultas, caducidad, falta de estimaciones, coste desconocido, entrada inválida, salida existente intacta, manipulación y ausencia, duplicación de claves, snapshots y determinismo).
Se ejecutaron sobre la copia local exacta de estos archivos de las ramas y de las dependencias de la candidata. No se ejecutó el resto de la suite global de la candidata, CI remota ni aceptación de hardware.

**Demo real local:** 3 consultas (1, 1, 0 coincidencias); 2 propuestas LEARN/DOC, 2 unidades ficticias LEARN planificadas, DOC pendiente; cinco experimentos sintéticos, cero acciones reservadas/ejecutadas; siete artefactos COINCIDE, índice idéntico al revalidar, aprobación NO_EVALUADA. SHA-256 del manifiesto de esa ejecución `7346bfb42dc428c3ed7c05380072435176bfef7b97372c6da126f064f5ed18a8`; índice `43f8c86b4755f964376109e58954d33582138bd918158af13a8be1e75e8d9379`. Fechas UTC reales de generación; valores hipotéticos, no capacidad real.

## Límites / siguiente paso

No enlaza interfaz ni planificador productivos, no activa agentes, no mide cuotas ni usa IA. La integridad es física, no aprobación, autoría autenticada o seguridad ante procesos hostiles modificando carpetas. El CLI usa un directorio nuevo sin sobrescribir entradas; en fallo de escritura puede quedar un directorio incompleto sin marcador, que no debe tratarse como resultado válido. Revisar cambios con Nexo y repetir suite de integración y regresión global en una rama autorizada distinta antes de propuesta de incorporación. Cero coste externo, no producción, publicación comercial, cuenta ni red externa.
