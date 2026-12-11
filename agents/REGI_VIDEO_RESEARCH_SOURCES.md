# REGI — Fuentes oficiales de vídeos para I+D

Estado: lista curada para preparar el futuro monitor audiovisual. No activa un workflow ni descarga vídeos.

## Canales oficiales seleccionados

Los identificadores se han contrastado con páginas de canal verificadas o resultados del propio canal:

| Canal | Identificador | Página |
|---|---|---|
| Chrome for Developers | `UCnUYZLuoy1rq1aVMwx4aTzw` | https://www.youtube.com/@ChromeDevs |
| Cloudflare Developers | `UC3QIolTSR29ba4_u15vtEUQ` | https://www.youtube.com/@CloudflareDevelopers |
| GitHub | `UC7c3Kb6jYCRj4JOHHZTxKsQ` | https://www.youtube.com/@GitHub |

## Feed público candidato

Formato a validar antes de activar la extracción automática:

`https://www.youtube.com/feeds/videos.xml?channel_id=CHANNEL_ID`

La implementación debe probar cada feed desde un runner GitHub Actions y guardar solo metadatos públicos: identificador, título, URL, canal, fecha de publicación y descripción disponible. Si el feed no responde o cambia su formato, el ciclo debe registrar el fallo y continuar sin intentar eludir bloqueos.

No usar proxies CORS, scraping de páginas privadas, cookies, credenciales, automatización de inicio de sesión ni descargas masivas. No activar YouTube Data API hasta revisar el proyecto, la cuota disponible y cualquier requisito de facturación. La documentación oficial confirma que la API funciona con cuotas por método y que las operaciones consumen unidades; la búsqueda y otras llamadas tienen límites propios. No confundir cuota gratuita con saldo económico ni usarla sin aprobación.

## Temas de seguimiento

### REGI y desarrollo web móvil
- Progressive Web Apps, service workers, almacenamiento offline y IndexedDB.
- Accesibilidad, seguridad, privacidad y compatibilidad Android.
- Pruebas automáticas, control de versiones, GitHub Pages y Actions.

### Backend y automatización
- Cloudflare Workers, límites gratuitos, seguridad de API y gestión de secretos.
- Flujos programados, observabilidad, recuperación y permisos mínimos.
- Arquitecturas de agentes con herramientas acotadas, evaluación y trazabilidad.

### Producción de contenidos
- Automatización responsable de guiones, edición y control de calidad.
- Contenido infantil original, seguridad por edades y derechos de autor.
- Tutoriales de formación digital en español y producción sostenible a coste cero.

## Cola inicial de vídeos para revisar

Estos son candidatos visibles en los canales oficiales al preparar esta lista. La presencia en la cola no significa que REGI haya visto el vídeo ni verificado su contenido completo:

- Chrome for Developers: “How to build safer WebMCP tools for AI agents”.
- Chrome for Developers: “Debug WebMCP with Chrome DevTools”.
- Cloudflare Developers: “Your AI agent is a distributed system (Connect 2026)”.
- Cloudflare Developers: “MCP made it easy, and that's the problem (Connect 2026)”.
- GitHub: “How to use GitHub Actions”.
- GitHub: “Getting started with GitHub security”.

## Reglas para estudiar vídeos

1. Abrir la página pública y comprobar título, canal, fecha y descripción.
2. Si existe transcripción o subtítulo público accesible de forma permitida, resumir ideas técnicas; si no existe, no inventar un resumen.
3. Separar hechos del vídeo, interpretación y propuesta de aplicación a REGI.
4. Enlazar la marca de tiempo cuando pueda verificarse; nunca inventar minutos.
5. No descargar, volver a publicar ni reutilizar vídeos, música, imágenes o material protegido.
6. Registrar fecha de revisión y nivel de confianza.

## Automatización y coste

- Un futuro monitor puede consultar feeds públicos sin usar la API de YouTube, pero debe probarse primero y limitar peticiones.
- GitHub Actions consume minutos de ejecución; antes de activar una frecuencia programada hay que verificar la visibilidad del repositorio, cuota incluida y riesgo de cargos.
- El primer prototipo debe ser de solo lectura y generar un informe/artefacto privado; no modificar código ni memoria automáticamente.
- No usar Gemini ni otro modelo de pago para resumir. Si no hay un motor gratuito confirmado, dejar la ficha de vídeo pendiente de análisis humano.
- La automatización debe poder ejecutarse manualmente y detenerse sin pérdida de datos.

## Próximo paso técnico

Comprobar el acceso a los feeds desde el runner, validar la política de minutos del repositorio y crear un informe audiovisual de solo lectura. No activar cron ni añadir secretos hasta completar esas comprobaciones.
