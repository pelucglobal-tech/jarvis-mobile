# REGI — investigación y mejora editorial (10-12-2026, E)

## YouTube y documentación revisados
1. Google Cloud Tech, “How Google engineers build AI agents in production (complete roadmap)”, 23-11-2026: https://www.youtube.com/watch?v=BKVDdL1InsA
   - Capítulos revisados: memoria/contexto (1:33), guardrails deterministas (2:45), revisión (3:03), evaluación (3:38), límites de reintentos y seguridad (12:12), evaluación de herramientas y handoffs (21:40–26:12).
2. Dr. Maryam Miradi, “End-to-End Agentic AI System Design in 20min: My 14-Layer Stack for Production AI Agents”, 13-09-2026: https://www.youtube.com/watch?v=D6QlZuz67LA
   - Capítulos revisados: requisitos, orquestación, límites de agentes, memoria, autoridad, ejecución, recuperación, evaluación, observabilidad y aprendizaje controlado.
3. AI Engineer, “Building Reliable AI Agents with Durable Execution”, 14-09-2026: https://www.artificial-intelligence.video/videos/reliable-ai-agents-durable-execution/
   - Descripción y capítulos: estado persistente, recuperación, cancelación, sesiones aisladas y pausas para aprobación humana.
4. YouTube Help — calidad infantil y familiar: https://support.google.com/youtube/answer/10774223
5. YouTube Help — políticas de monetización: https://support.google.com/youtube/answer/1311392
6. YouTube Help — sistema de recomendaciones: https://support.google.com/youtube/answer/16533387
7. YouTube Help — momentos clave de retención: https://support.google.com/youtube/answer/9314415
8. YouTube Help — divulgación de contenido sintético realista: https://support.google.com/youtube/answer/14328491
9. OpenAI Developers — evaluación de flujos de agentes: https://developers.openai.com/api/docs/guides/agent-evals

La revisión de vídeos se basa en páginas, descripciones y capítulos publicados; no afirmo haber reproducido íntegramente los vídeos.

## Hallazgos aplicados
- La recomendación de YouTube se orienta a la satisfacción de cada audiencia, no a una fórmula universal. Calidad sostenible y respuesta del público son más importantes que publicar mucho.
- La retención puede inspeccionarse en YouTube Analytics; la introducción debe corresponder al título y miniatura, y los momentos fuertes pueden inspirar nuevos contenidos.
- En contenido infantil, YouTube destaca aprendizaje auténtico, creatividad, historias completas y seguridad; desaconseja narrativas confusas, engañosamente educativas y producción repetitiva.
- La IA que genera escenas realistas o altera de forma significativa acontecimientos/personas puede requerir divulgación; la mera ayuda para guion, ideas o miniaturas no es automáticamente el mismo caso.
- Para REGI, evaluar trazas y acciones intermedias, no solo el texto final; convertir errores observados en pruebas repetibles.
- Para tareas largas, diseñar estado persistente, checkpoints, recuperación idempotente, cancelación y pausas explícitas para autorización humana.

## Cambio de prototipo
En `preview/v0835/index.html`, se amplió la lista de calidad por marca:
- Aula Digital: comprobar que los primeros segundos expliquen el beneficio, cada escena aporte un paso y el cierre proponga una acción útil.
- PELUC KIDS: comprobar principio/desarrollo/resolución, ritmo apropiado sin estímulos engañosos y coherencia de título/miniatura con el contenido.
Las listas son locales, manuales y no autorizan publicación.

## Siguiente diseño técnico
1. Cola durable: estados explícitos, IDs idempotentes, checkpoints, reintentos limitados y cancelación.
2. Memoria: separar memoria del proyecto, estado de tarea y datos personales; permisos de lectura por agente.
3. Evaluación: casos de prueba fijos para exactitud, herramientas, autorización, recuperación, privacidad y coste.
4. Observabilidad: registro de eventos sin secretos, errores y resultados verificables.
5. Supervisión: pausar antes de publicar, comprar, enviar mensajes, contratar o comprometer a la empresa.

## Límites
- El cambio se guardó en GitHub y se comprobó la sintaxis JavaScript de forma estática.
- No se ha confirmado despliegue de GitHub Pages ni prueba en móvil.
- No se ha implementado cola durable, telemetría real ni agentes autónomos persistentes.
- No se conectaron canales ni se publicó contenido.
- Presupuesto inicial: 0 €. Evitar servicios facturables, créditos y suscripciones.
