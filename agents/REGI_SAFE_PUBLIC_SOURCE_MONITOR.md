# REGI — Monitor de fuentes públicas sin IA
**Estado:** programado cada seis horas (UTC) y disponible también en modo manual.

## Qué hace
- Consulta una lista fija de nueve páginas públicas de plataformas y proveedores de proyectos.
- Extrae fragmentos breves con términos relacionados con país, idioma, elegibilidad, proyectos y pagos.
- Guarda un informe Markdown y un JSON con URL, fecha, resultado y extracto.
- Limita cada descarga a 700 KB y cada conexión a 15 segundos.
- Ejecuta primero pruebas offline de extracción y redirecciones; si fallan, no inicia la recopilación web.
- Registra si una respuesta fue truncada por el límite de tamaño.

## Qué no hace
- No llama a Gemini ni a ningún otro proveedor de IA.
- No usa claves, tokens, cookies, login ni datos personales.
- No crea cuentas, no solicita empleos, no envía mensajes y no publica.
- No confirma por sí solo que una vacante esté abierta, que el usuario sea elegible o que un pago esté garantizado.
- Solo sigue redirecciones HTTPS que permanezcan en el mismo host de la fuente inicial; bloquea redirecciones a otros hosts.

## Ejecución
Workflow: `.github/workflows/regi-safe-public-source-research.yml`  
Script: `scripts/regi_safe_source_research.py`  
Pruebas offline: `scripts/test_regi_safe_source_research.py`

El workflow conserva `workflow_dispatch` y añade el horario `23 */6 * * *` (cada seis horas, UTC). La activación fue autorizada expresamente por el propietario. GitHub Actions puede retrasar el inicio de ejecuciones programadas; el horario no garantiza el minuto exacto. La modificación del horario no ejecutó manualmente el workflow ni verificó todavía una primera recopilación.

El workflow tiene permisos `contents: read`, no declara secretos y conserva los informes como artefactos durante siete días. El runner consulta páginas públicas; no usa IA ni claves API.

## Interpretación responsable
Los extractos son pistas para revisión, no recomendaciones definitivas. Antes de considerar una plataforma se deben verificar país admitido, idioma requerido, edad, método de pago, comisiones, condiciones y posibles costes en la fuente original.
