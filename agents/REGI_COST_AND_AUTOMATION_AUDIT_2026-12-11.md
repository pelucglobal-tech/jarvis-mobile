# REGI — Auditoría de costes y automatización
Fecha de actualización: 2026-12-11  
Ámbito: GitHub Actions, ciclo de investigación, Worker Gemini y monitor audiovisual.

## Estado actual verificado en el repositorio

1. El repositorio `pelucglobal-tech/jarvis-mobile` aparece como público.
2. El workflow `.github/workflows/regi-nightly-research.yml` está habilitado, pero su único disparador actual es `workflow_dispatch`. No contiene `schedule` ni `push`; por tanto, no se ejecuta automáticamente por horario.
3. Si se ejecuta manualmente en su versión actual, consulta fuentes oficiales y envía los extractos al Worker `regi-api` mediante `/api/ai/chat`, usando el secreto `REGI_OWNER_TOKEN`.
4. El Worker usa Gemini; por defecto, el código contempla `gemini-3.7-flash` y un fallback de modelo Gemini. No hay fallback a otro proveedor.
5. La presencia de `GEMINI_API_KEY` no demuestra que el proyecto esté en nivel gratuito, que tenga cuota disponible o que no exista facturación.
6. El workflow `.github/workflows/regi-video-feed-monitor.yml` está configurado para ejecución manual, consulta solo metadatos de feeds públicos de canales oficiales y no usa IA ni secretos.
7. El workflow `.github/workflows/regi-aula-digital-qa.yml` está configurado para ejecución manual, con permisos de solo lectura y comprobaciones locales sin dependencias externas.
8. Se ha añadido `.github/workflows/regi-safe-public-source-research.yml`: ejecución manual, lista fija de fuentes públicas, sin IA, sin secretos y con artefactos de siete días.
9. Ningún workflow nuevo se ha ejecutado en esta actualización; los artefactos y los resultados de red no se han probado.
10. No se ha ejecutado en esta revisión ninguno de esos workflows. No se han consumido créditos Gemini.

## Coste y límites

- Los runners estándar de GitHub Actions en repositorios públicos tienen condiciones gratuitas según la documentación oficial; almacenamiento y límites de artefactos deben seguir vigilándose.
- El monitor y QA no llaman a proveedores de IA.
- El ciclo de investigación Gemini puede generar consumo o estar sujeto a facturación si se ejecuta manualmente. No debe ejecutarse hasta que el propietario confirme expresamente el nivel de facturación y el presupuesto aplicable.
- No se puede certificar desde el repositorio el estado de facturación de Google AI Studio ni el saldo/cuota del proyecto.

## Recomendación operativa

Mantener el ciclo Gemini manual y sin ejecuciones hasta verificar el coste real. Para una autonomía progresiva, separar:
1. recopilación automática de fuentes públicas sin IA ni secretos;
2. análisis y clasificación local determinista cuando sea posible;
3. análisis con IA solo tras verificar coste cero y recibir autorización;
4. acciones externas siempre bloqueadas hasta autorización expresa.

No reactivar un horario automático ni añadir nuevos servicios facturables sin confirmación del propietario.

## No realizado

- No se ha iniciado sesión en Google AI Studio.
- No se han leído ni expuesto secretos.
- No se han ejecutado llamadas de prueba a Gemini.
- No se ha modificado ni desplegado `cloudflare/worker.js`.
- No se ha ejecutado ningún workflow en esta actualización.
- No se ha publicado contenido ni contactado con terceros.
