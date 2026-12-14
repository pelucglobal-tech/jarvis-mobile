# REGI — Informe comparativo de aprendizaje para vídeo educativo corto
Fecha de consulta: 2026-12-14
Ámbito: Aula Digital (prioridad), proceso de producción de REGI.
Estado: investigación documental y evaluación preliminar; no se ha instalado software ni se ha publicado contenido.

## 1. Fuentes contrastadas

### A. YouTube — documentación oficial de descubrimiento de Shorts
Fuente: https://support.google.com/youtube/answer/11914225
Hallazgos publicados por YouTube:
- No se favorece un formato concreto; la clasificación considera rendimiento y personalización.
- Se consideran señales como elegir ver o ignorar, duración media y porcentaje medio visto.
- No existe una frecuencia mínima obligatoria de publicación; se recomienda identificar qué disfruta la audiencia y mantener un ritmo sostenible.
Aplicación REGI:
- No asumir que una plantilla visual, duración o frecuencia es "la fórmula del algoritmo".
- Registrar hook/viewed-vs-swiped, duración media y porcentaje visto cuando haya analíticas autorizadas.
- Evitar subir frecuencia a costa de claridad o revisión.
Límite: estas métricas no están disponibles todavía en el repositorio porque no hay canal conectado ni analíticas importadas.

### B. YouTube — entrevista con responsable de producto y creadora Jenny Hoyos
Fuente: https://blog.youtube/creator-and-artist-stories/youtube-shorts-deep-dive/
Publicado: 2025-01-28.
Observaciones: se enfatiza un gancho inmediato, una mini-historia concisa y el valor de una miniatura para identidad de canal, aunque su peso en el feed Shorts puede ser menor.
Aplicación REGI:
- Abrir con una pregunta, resultado o demostración visual real en el primer segundo.
- Un solo microaprendizaje por Short, con inicio, demostración y resultado.
- Mantener coherencia visual en la biblioteca, sin confundir identidad con copiar estilos ajenos.
Límite: es una entrevista y orientación editorial, no una garantía de resultados.

### C. YouTube — consejos de cinco creadores/estrategas de Shorts
Fuente: https://blog.youtube/creator-and-artist-stories/five-tips-to-master-shorts/
Publicado: 2025-08-04.
Observaciones: la historia propia y la autenticidad son más valiosas que una personalidad artificial; escuchar a la audiencia y adaptar el formato son parte del proceso.
Aplicación REGI:
- Usar ejemplos originales, cercanos y demostrables.
- Evitar inventar una personalidad o presentar el prototipo REGI como un sistema plenamente autónomo.
- Crear variantes pequeñas y evaluar antes de escalar.

### D. YouTube — convertir Shorts en visitas a contenido largo
Fuente: https://blog.youtube/creator-and-artist-stories/youtube-related-videos-traffic-guide/
Publicado: 2026-07-14.
Observaciones: la función Related Video permite enlazar un Short con un vídeo largo relacionado; el CTA debe prometer valor concreto y el vídeo de destino debe responder inmediatamente a la promesa.
Aplicación REGI:
- En una futura fase con canal autorizado, diseñar pares Short + tutorial largo.
- No usar CTA "ver guía completa" hasta que esa guía exista y esté publicada/aprobada.
- Mantener el Short útil por sí solo.

### E. TikTok for Business — guía oficial de creatividad
Fuente: https://ads.tiktok.com/business/en/guides/what-is-ad-creative-guide
Observaciones: identidad consistente, gancho rápido, historia que resuelva un problema, vídeo vertical y subtítulos; probar distintas versiones.
Aplicación REGI:
- Adaptar la estructura problema → demostración → resultado, con identidad original de PELUC.
- Subtítulos legibles y zonas seguras para controles de la plataforma.
- No copiar tendencias, música ni material de terceros sin comprobar derechos.
Límite: es una guía para creatividad publicitaria; sus recomendaciones no equivalen a reglas del algoritmo orgánico ni garantizan rendimiento.

## 2. Herramientas open source candidatas — solo evaluación, no instalación

### Cut/Storm — MIT
Fuente: https://github.com/vorniches/cutstorm
- Editor local/self-hosted con transcripción Whisper, edición de subtítulos y render FFmpeg.
- Promete mantener medios dentro del entorno propio y no depender de APIs externas.
- Estado del repositorio y compatibilidad real deben revisarse antes de integrar.
Valor potencial: estudiar editor visual y corrección de subtítulos local.
Riesgos: despliegue Docker, recursos del servidor, mantenimiento, seguridad del importador/descargador y carga sobre infraestructura. No es automáticamente apto para el Worker Cloudflare ni para el móvil.

### Open Edit — Apache-2.0
Fuente: https://github.com/veedstudio/open-edit
- Pipeline de edición asistida por agente para subtítulos, motion graphics, slides y render.
- Requiere entorno de escritorio y agente CLI (según README consultado).
Valor potencial: estudiar composición por escenas y pipeline editable.
Riesgos: requisitos locales, dependencias, modelo/agente externo y coste/consumo no determinados. No instalar en Actions ni ejecutar scripts remotos sin auditoría.

### CapRocket — licencia por confirmar en archivo LICENSE
Fuente: https://github.com/medhachim/CapRocket
- Editor desktop Windows con FFmpeg, subtítulos locales y efectos.
Valor potencial: referencia de experiencia de edición y controles.
Riesgos: orientado a Windows, no es un servicio web/worker; no integrar antes de comprobar licencia y dependencias.

Decisión: no instalar ninguna herramienta en el pipeline actual. Mantener el render FFmpeg existente y probar ideas de composición de forma aislada y gratuita. Las descripciones de repositorios son afirmaciones de sus autores, no auditorías de seguridad.

## 3. Conclusiones que sí pueden adoptarse
1. Gancho claro en el primer segundo, ligado al resultado que el vídeo realmente entrega.
2. Una sola tarea útil por vídeo, con demostración o ejemplo original.
3. Subtítulos legibles y encuadrados dentro de una zona segura; probarlos en móvil.
4. CTA solo cuando el recurso o siguiente vídeo existe.
5. Medir elección de ver, duración media y porcentaje visto si se conectan analíticas con permiso.
6. No existe una duración universal ni una cadencia obligatoria demostrada por estas fuentes.
7. No convertir una guía de anuncios en ley del contenido orgánico.
8. No imitar a un creador: extraer principios generales, contrastarlos y crear una ejecución propia.

## 4. Experimento recomendado para Aula Digital
Crear un piloto de tres piezas sobre la misma habilidad, sin publicarlas:
- Versión A: tarjetas animadas actuales.
- Versión B: grabación de pantalla propia con pasos numerados y voz.
- Versión C: demostración + breve cara/presentador autorizado o narración, sin imitar a nadie.
Controlar tema, precisión, CTA y duración lo más posible. Evaluar manualmente:
- ¿Se entiende el beneficio en el primer segundo?
- ¿La demostración prueba la afirmación?
- ¿Se puede seguir sin audio?
- ¿La voz es clara y natural?
- ¿El texto queda fuera de las zonas de interfaz?
- ¿Hay derechos/licencias verificables para cada recurso?
No elegir ganador por intuición. Cuando exista publicación autorizada y analítica, comparar viewed-vs-swiped, average view duration, average percentage viewed, guardados y comentarios útiles.

## 5. Qué no se ha hecho
- No se ha revisado el archivo completo de ningún perfil social ni todos sus vídeos.
- No se han importado comentarios privados ni datos personales de audiencia.
- No se ha conectado canal YouTube ni se han obtenido analíticas.
- No se han instalado las herramientas candidatas.
- No se ha publicado ni programado contenido.
- No se ha gastado dinero ni habilitado servicios de pago.

## 6. Salvaguardas
La publicación, contacto externo, compra, contratación, compromisos y compartición de datos siguen bloqueados sin autorización específica del propietario. PELUC KIDS mantiene revisión editorial y de seguridad separada.
