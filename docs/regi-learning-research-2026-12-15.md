# REGI — Investigación aplicada de aprendizaje y crecimiento
**Fecha:** 2026-12-15  
**Ámbito:** fuentes públicas de Instagram, YouTube y documentación web.  
**Objetivo:** convertir conocimiento externo en mejoras verificables para REGI y PELUC GLOBAL GROUP, manteniendo presupuesto inicial de 0 € y autorización final del propietario.

## 1. Alcance y límites de la investigación
Se consultaron páginas públicas y materiales de formación indexados de Meta/Instagram, YouTube, GitHub y documentación de seguridad de agentes. No se accedió a cuentas privadas, mensajes directos, contenido cerrado ni a la totalidad de perfiles o canales. Los tutoriales muestran posibilidades; cada herramienta, integración, cuota y coste debe verificarse antes de adoptarla.

## 2. Hallazgos que se pueden aplicar

### Instagram y Reels
Meta organiza sus recomendaciones para creadores alrededor de creación, interacción, alcance, monetización y normas. Sus materiales creativos aconsejan captar, mantener y recompensar la atención; priorizar contenido comprensible, entretenido y relacionado con las motivaciones de la audiencia; y diseñar en vertical 9:16.
- Fuente: https://about.fb.com/news/2024/10/best-practices-education-hub-creators-instagram/
- Fuente: https://www.facebook.com/business/learn/lessons/create-fb-ig-reels

**Aplicación REGI:** cada borrador vertical debe empezar con una pregunta, promesa concreta o demostración visual; explicar una sola idea; cerrar con una conclusión útil. No publicar automáticamente.

### YouTube: retención y aprendizaje por métricas
YouTube Studio permite estudiar la retención por momentos: introducciones, segmentos destacados, repeticiones y abandonos. También relaciona impresiones, CTR, duración media y fuentes de tráfico. La audiencia y los temas que consume pueden orientar próximos vídeos.
- Retención: https://support.google.com/youtube/answer/9314415
- Rendimiento del contenido: https://support.google.com/youtube/answer/12220281
- Audiencia: https://support.google.com/youtube/answer/9314416
- Tutorial oficial sobre títulos y miniaturas: https://www.youtube.com/watch?v=ubFTkoJkNX4
- Tutorial oficial sobre cambios en tiempo de visualización: https://www.youtube.com/watch?v=s0HWdnIU5RA

**Aplicación REGI:** cuando el canal tenga datos propios, registrar por vídeo título, tema, formato, duración, impresiones, CTR, retención inicial, duración media y suscriptores obtenidos. Comparar vídeos equivalentes; no optimizar por visualizaciones aisladas ni copiar contenido ajeno.

### Automatización y agentes
Los tutoriales públicos de n8n muestran patrones reutilizables: disparador → validación → transformación → decisión condicional → acción → registro; además de subflujos, integraciones y depuración.
- Curso/tutorial práctico con Gmail y hojas de cálculo: https://www.youtube.com/watch?v=n7QKqfz4-C0
- Curso introductorio de n8n y agentes: https://www.youtube.com/watch?v=grm-bzUJ1is
- Repositorio de material formativo y ejemplos: https://github.com/AsadullahShehbaz/AI-Automation-Course

**Aplicación REGI:** mantener las automatizaciones como flujos explícitos y comprobables. Antes de conectar nuevos servicios, confirmar que son realmente gratuitos para el uso previsto, que admiten la región y que no exigen alojamientos o claves de pago.

### Seguridad y autonomía acotada
Las recomendaciones recientes de seguridad para agentes insisten en identidad propia por agente, permisos mínimos, registro de acciones, revocación de accesos y aprobación humana en acciones de riesgo.
- Microsoft Learn: https://learn.microsoft.com/en-us/security/zero-trust/sfi/least-privilege-for-ai-agents
- Australian Cyber Security Centre: https://www.cyber.gov.au/sites/default/files/2026-11/Careful%20adoption%20of%20agentic%20AI%20services.pdf

**Aplicación REGI:** conservar las barreras existentes: sin autorización expresa no gastar, comprar, contratar, publicar, contactar externamente, aceptar compromisos ni compartir datos. Los agentes nuevos permanecen inactivos hasta ser definidos y autorizados.

### Producción de vídeo
Se encontró un catálogo comunitario de herramientas abiertas para subtítulos, recorte, reencuadre, doblaje y producción programática. Debe revisarse licencia, actividad y requisitos antes de incorporar cualquiera.
- Catálogo: https://github.com/sasateguh/awesome-ai-video-for-creators

**Aplicación REGI:** priorizar primero una cadena reproducible de guion → revisión factual/editorial → voz/subtítulos → montaje → control de calidad → aprobación del propietario. El render y la publicación no deben darse por existentes hasta que se prueben.

## 3. Plan de mejora priorizado
1. **Cerrar el inventario de agentes:** identificar y documentar los cinco agentes existentes declarados, sin inventar sus identidades; mantener los 28 perfiles nuevos como inactivos.
2. **Convertir borradores en producción verificable:** definir formato de guion, metadatos, lista de comprobación editorial y estado de cada pieza (idea, guion, revisión, render, aprobado, publicado).
3. **Añadir control de calidad de contenido:** comprobar exactitud, derechos de uso, fuentes, legibilidad de subtítulos, audio, relación de aspecto y adecuación a la audiencia.
4. **Medir el rendimiento:** incorporar métricas de YouTube/Instagram cuando existan datos autorizados; crear un informe de aprendizaje que recomiende experimentos, no que cambie políticas por sí solo.
5. **Automatizar por etapas:** probar cada flujo en modo lectura o simulación, añadir registros y pruebas, y solo después habilitar acciones de bajo riesgo expresamente aprobadas.
6. **Mantener el coste en cero:** no contratar VPS, planes cloud, API, licencias ni servicios de pago. Si una opción deja de ser gratuita o alcanza un límite, detener ese paso y pedir decisión.

## 4. Qué significa el estado actual
La investigación no conecta Instagram, YouTube ni servicios externos a REGI. Tampoco convierte por sí sola los agentes registrados en agentes activos. El worker programado existente genera informes y borradores internos; no renderiza ni publica vídeos ni genera ingresos. Las mejoras deben integrarse en el repositorio, probarse y verificarse mediante ejecuciones reales antes de describirlas como operativas.

## 5. Criterio permanente de aprendizaje
Para cada nueva fuente: guardar URL, fecha de consulta, idea extraída, fiabilidad, coste/licencia, riesgo, posible aplicación y prueba necesaria. Separar hechos oficiales, tutoriales de terceros y opiniones. No copiar guiones, vídeos, marcas ni recursos protegidos; aprender patrones y crear contenido original.
