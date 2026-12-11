# REGI — Auditoría de costes y automatización
Fecha de revisión: 2026-12-11
Ámbito: GitHub Actions, monitor audiovisual y Worker Gemini.

## Hallazgos confirmados en el repositorio

1. El repositorio \`pelucglobal-tech/jarvis-mobile\` aparece como público.
2. El workflow \`.github/workflows/regi-nightly-research.yml\` está habilitado (\`state: active\`) y contiene el horario \`23 */6 * * *\` UTC. Esto equivale a cuatro ejecuciones programadas al día.
3. Ese workflow consulta fuentes web oficiales y después envía un prompt al endpoint \`/api/ai/chat\` del Worker \`regi-api\`, usando el secreto \`REGI_OWNER_TOKEN\`.
4. \`cloudflare/worker.js\` utiliza por defecto \`gemini-3.7-flash\` salvo que exista \`GEMINI_MODEL\` en el entorno. Si la petición falla por capacidad, timeout o determinados errores, intenta también \`gemini-3.5-flash-lite\`.
5. El Worker no cambia a otro proveedor de IA, pero sí puede realizar un segundo intento con otro modelo Gemini.
6. El workflow nuevo \`regi-video-feed-monitor.yml\` está habilitado y solo admite \`workflow_dispatch\`. No tiene horario automático, no usa secretos, no llama a IA y solo lee metadatos de feeds públicos.
7. El monitor guarda informes Markdown y JSON como artefacto con retención de siete días.
8. No se ha ejecutado el workflow audiovisual desde esta revisión. No se ha consumido crédito para probar Gemini ni se ha probado la disponibilidad real de los feeds.

## Verificación pública de precios

La documentación oficial de Google consultada el 11-12-2026 muestra \`gemini-3.7-flash\` y \`gemini-3.5-flash-lite\` con tokens de entrada y salida sin coste en el nivel gratuito. El acceso y los límites son restringidos y dependen del proyecto. La misma documentación diferencia el nivel gratuito del nivel de pago.

Referencias:
- https://ai.google.dev/gemini-api/docs/pricing
- https://ai.google.dev/gemini-api/docs/models

**Lo que no podemos verificar desde el repositorio:** si el proyecto Google asociado a la clave \`GEMINI_API_KEY\` está en nivel gratuito o tiene facturación activa, sus límites diarios actuales, consumo acumulado o configuración de recarga. Una clave presente no prueba que la cuenta sea gratuita ni que haya cuota disponible.

Por tanto, el código utiliza modelos que tienen una opción de nivel gratuito, pero no se puede certificar que las llamadas programadas actuales sean de coste cero sin revisar el proyecto en Google AI Studio. No se debe cambiar a modelos TTS o de generación de audio: son productos/modelos distintos y deben comprobarse por separado.

## GitHub Actions

La documentación oficial indica que los runners estándar alojados por GitHub son gratuitos en repositorios públicos. El almacenamiento de artefactos tiene límites separados; la retención del nuevo informe audiovisual se ha fijado en siete días y el volumen previsto es pequeño.

Referencia:
- https://docs.github.com/en/actions/concepts/billing-and-usage
- https://docs.github.com/en/actions/reference/runners/github-hosted-runners

## Recomendación pendiente de autorización

Para respetar estrictamente el presupuesto de 0 €, se recomienda dejar el workflow Gemini en modo manual (\`workflow_dispatch\`) hasta comprobar el nivel de facturación y la cuota real del proyecto. Esto requiere retirar el disparador \`schedule\`; no se ha hecho en esta revisión porque detendría el ciclo periódico existente y debe confirmarlo el propietario.

Mientras tanto, el monitor audiovisual está disponible en modo manual, sin IA ni secretos.

## No realizado

- No se ha iniciado sesión en Google AI Studio.
- No se han leído ni expuesto secretos.
- No se han ejecutado llamadas de prueba a Gemini.
- No se ha modificado ni desplegado \`cloudflare/worker.js\`.
- No se ha modificado el horario del workflow Gemini.
- No se ha publicado ningún vídeo ni contenido externo.
