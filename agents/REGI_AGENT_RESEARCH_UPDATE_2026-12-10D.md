# REGI — revisión técnica y de canales (10-12-2026, D)

## Fuentes de YouTube y web
- Google Cloud Tech, “How Google engineers build AI agents in production (complete roadmap)”, 23-11-2026: https://www.youtube.com/watch?v=BKVDdL1InsA
  - Capítulos clave: contexto/memoria y skills; guardrails deterministas; revisión de cambios; evaluación de uso de herramientas, memoria multi-turno y handoffs multiagente.
- Arize AI x Temporal, “How to Build Reliable Long-Running AI Agents”, 22-09-2026: https://www.youtube.com/watch?v=TAXglqzS7F0
  - Durabilidad de workflows, reanudación tras fallos, trazas de herramientas, evaluación y supervisión humana.
- AI Engineer, “From Vibes to Production: Evaluating and Shipping AI Agents That Work 101”, 05-10-2026: https://whobuilt.net/video/qZj7sqmidqA
  - Leer trazas y clasificar fallos antes de diseñar evaluadores.
- YouTube Help: buenas prácticas de contenido infantil y familiar: https://support.google.com/youtube/answer/10774223
- YouTube Help: políticas de monetización: https://support.google.com/youtube/answer/1311392
- YouTube Help: rendimiento y recomendaciones: https://support.google.com/youtube/answer/16559650
- HyperFrames, repositorio Apache-2.0: https://github.com/heygen-com/hyperframes

La revisión usa metadatos, descripciones, capítulos y documentación pública; no afirma haber reproducido íntegramente los vídeos.

## Cambios realizados
En `preview/v0835/index.html` se incorporó al Centro de evolución de REGI un marco transparente de evaluación:
1. Exactitud y fundamentación.
2. Selección y uso de herramientas.
3. Recuperación y prevención de acciones duplicadas.
4. Seguridad, coste cero y autorización.
5. Criterios de aceptación y evidencia.
6. Coste y eficiencia.

La regla crítica es que un fallo en seguridad, coste o autorización bloquea el trabajo aunque otras dimensiones sean buenas. Es un marco de evaluación manual/documental; todavía no mide agentes reales ni genera puntuaciones automáticas.

## Decisiones para producción
- PELUC KIDS: historias claras con principio, desarrollo y final; aprendizaje correcto; creatividad, curiosidad, hábitos positivos y seguridad emocional. Evitar contenido confuso, repetitivo, engañosamente educativo o excesivamente promocional.
- Aula Digital con REGI: abrir con la promesa que el vídeo cumple, demostrar el procedimiento, verificar fuentes, mostrar límites y cerrar con una acción práctica.
- Retención: alinear título/miniatura con el contenido, ir al valor en los primeros segundos y revisar analíticas cuando existan datos reales.
- HyperFrames es software abierto Apache-2.0 y puede evaluarse como opción local; no instalar ni ejecutar renders en cloud sin revisar dependencias y costes. No asumir que está instalado.

## Límites
- El cambio se guardó en GitHub. JavaScript estáticamente validado después del cambio.
- No se ha confirmado despliegue de Pages ni prueba en móvil.
- No se ha creado una cola persistente ni telemetría de agentes reales.
- Ningún canal se ha conectado ni publicado.
- Presupuesto inicial: 0 €. No usar créditos, suscripciones ni servicios facturables.
