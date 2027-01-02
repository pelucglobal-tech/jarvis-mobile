# REGI-026 — Verificación independiente de los paquetes remitidos por el propietario

Base candidata: d1675ebace19005cd7c6fdef74c27379de614da2 (PR 202 borrador).
Alcance autorizado: pruebas internas, sin producción, coste, inferencia real ni publicación comercial. Se preservan las ramas originales y las reservas de ChatGPT. Los paquetes privados no se adjuntan al repositorio público.

## Guardia REGI-017
- ZIP: 8/8 pruebas reproducidas offline, manifiesto íntegro. Rama original c43a94350582bed36147d17ba5cb4413d04462c2: 9/9 pruebas distintas reproducidas.
- Siete carencias reproducidas: reloj no finito cambiante, límite/expiración desmesurados, respuestas indefinidas, estado 429 de tipo texto, error anidado y despacho concurrente previo al bloqueo por cuota.
- Módulo independiente scripts/regi026_inference_guard.mjs: expiración breve, reloj monotónico validado, máximo tres llamadas simuladas, despacho serial, respuesta estricta y parada permanente al error; 25/25 regresiones reproducidas con binding ficticio.
- No se conecta a Worker ni a un proveedor, ni demuestra cuota real, persistencia de consumo o aprobación de la cuenta. Las condiciones de autonomía de cuota/inferencia siguen pendientes. No se toca configuración ni archivos de la reserva REGI-017.

## Locución REGI-019
- ZIP íntegro; WAV PCM mono 22.05 kHz, 28.000 s, cinco ventanas de locución concordantes con guion REGI-007; decodificación correcta, cero muestras recortadas.
- Revisión provisional del vídeo privado: se preservó el MP4 original y los 671 fotogramas decodificados (huellas MD5 idénticas), manteniendo gráficos/subtítulos; 720x1280, 24 fps, 27.958333 s. Nueva pista de voz AAC mono 48 kHz, pico decodificado -3.63 dBFS, cero recortes; locución presente en las cinco escenas, sin música añadida. SHA256 del render ee7175f40293aa8a3d18fc3617e9e83aacb6718cf98b92ae2e50b7c042e64eb4.
- Solo revisión privada, no publicación. Inteligibilidad auditiva humana, licencia del motor/voz y aprobación editorial/comercial siguen pendientes. No se subió audio o vídeo privado al repositorio.

## Conocimiento REGI-023 y REGI-006
- ZIP guardia 5/5 pruebas originales reproducidas; prototipo adicional 1/1 unittest con subcasos (no confundir con número de tests de la ronda).
- Carencias reproducidas: token sintético en ruta URL de dominio permitido, segmentos de ruta ambiguos, fechas compactas, TypeError en bytes y prototipo sin vinculación al corpus real.
- Se preserva el corpus público de REGI-006 (blob exacto 521e1b22127336dd3b1524613a373510df3e3e89). La reproducción histórica coincide con blob original de salida 2ab51e5c82e4a7648c8ff1a9f2098de7a5d9d7a1.
- Módulo aislado reforzado: 32/32 pruebas, 24 adaptadas y 8 regresiones. Evaluación real UTC 2026-12-31 con socket prohibido: 7 fuentes curadas, 26 departamentos, 45 propuestas pendientes de revisión, cero duplicados, rechazos, llamadas de proveedor o acciones externas. Caducidad 90 días, deduplicación, protección de secretos y JSON acotado. No recupera fuentes nuevas ni ejecuta propuestas automáticamente.
- No se cambia ejecutor ni reserva ajena.

## Control de entregables
- 7/7 pruebas originales reproducidas. Módulo endurecido 21/21: correspondencia departamento/perfil y permisos, SHA fuente confirmado por llamante, bytes de artefacto e informe, referencias de derechos y aceptación, recuento declarado de pruebas sin fallos, entrada acotada.
- Catálogo de candidata exacto probado con datos ficticios: 65 perfiles con revisión humana requerida y E002/D13 bloqueado; no son agentes activados ni entregables reales. Ninguna declaración de CI/derechos/aceptación queda acreditada solo por hashes. Véase REGI_026_DELIVERABLE_INTAKE_REVIEW.md.

## Resultado
Las 20 pruebas de la ronda aportada (8+5+7) se han reproducido independientemente. Las ampliaciones suman otras 78 comprobaciones enfocadas (25 Node y 53 Python). Los tres módulos quedan separados de la ejecución automática y no alteran producción, permisos, membresía, proveedores, facturación ni derechos. Las tres condiciones pendientes de autonomía se mantienen bloqueadas.
