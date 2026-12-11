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

## Prototipo de monitor creado

Archivo: [scripts/regi_video_monitor.py](../scripts/regi_video_monitor.py)

- Consulta únicamente los tres identificadores de canal de la lista aprobada.
- Usa Python estándar; no requiere paquetes, API key, cuenta ni llamada a un modelo de IA.
- Solo lee metadatos públicos: ID, título, enlace, fecha y descripción disponible.
- Limita cada respuesta a 1 MB y cada petición a 18 segundos.
- Escribe un informe Markdown y un JSON; si un feed falla, registra el error y no intenta sortear el bloqueo.
- Incluye una prueba local sin conexión: `python3 scripts/regi_video_monitor.py --self-test`.
- Ejecución de consulta real: `python3 scripts/regi_video_monitor.py`.
- No está conectado a un horario ni se ha ejecutado contra YouTube desde GitHub Actions.

**Precaución sobre los feeds:** el endpoint público de YouTube no tiene una garantía de disponibilidad documentada de forma clara. Hay fuentes técnicas recientes que describen el formato Atom, pero también informes contradictorios sobre su disponibilidad. Por eso el monitor es de mejor esfuerzo y debe validar la respuesta antes de dar por buena una fuente. No usa proxies ni métodos alternativos para eludir errores.

## Coste y automatización

El repositorio está marcado como **público** en GitHub. La documentación oficial de GitHub indica que los runners estándar alojados por GitHub son gratuitos e ilimitados en repositorios públicos; el almacenamiento de artefactos tiene límites separados. Esto no hace gratuitas las llamadas a Gemini ni a otros proveedores externos.

El workflow anterior de investigación sigue teniendo un horario cada seis horas y llama al Worker Gemini. No se ha cambiado ni ampliado en este paso. Antes de mantener esa llamada periódica hay que confirmar el nivel gratuito y la facturación de la clave Gemini; de lo contrario, no se puede garantizar el requisito de coste cero.



## Ejecución manual disponible

Se ha añadido el workflow `.github/workflows/regi-video-feed-monitor.yml`, visible en [GitHub Actions](https://github.com/pelucglobal-tech/jarvis-mobile/actions/workflows/regi-video-feed-monitor.yml).

- Solo se ejecuta cuando el propietario lo inicia manualmente (`workflow_dispatch`).
- Comprueba primero el parser sin conexión y después consulta los tres feeds aprobados.
- No usa claves, secretos, Gemini, servicios de terceros de pago ni programación recurrente.
- Conserva el informe como artefacto durante siete días.
- Si un feed falla, deja constancia del error; no utiliza proxies ni intenta eludir restricciones.

La ejecución real todavía no se ha lanzado. El monitor no se considera operativo hasta que una ejecución manual termine correctamente y se inspeccione el artefacto.
