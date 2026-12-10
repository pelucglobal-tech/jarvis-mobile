# REGI — actualización de investigación sobre agentes (10 diciembre 2026)

## Material revisado

1. **Google Cloud Tech — How Google engineers build AI agents in production (23 noviembre 2026)**  
   https://www.youtube.com/watch?v=BKVDdL1InsA  
   Lecciones: memoria persistente y contexto modular; guardrails deterministas; revisión humana y técnica; evaluación de uso de herramientas, memoria entre turnos y traspasos entre agentes. La descripción también destaca límites de reintentos, protección de secretos y pruebas de trayectorias no deterministas.

2. **Google Cloud Tech — Why Your AI Agent Fails in Production (30 septiembre 2026)**  
   https://www.youtube.com/watch?v=wPdoZRbvaF4  
   Lecciones: registrar trazas de varios turnos, evaluar herramientas y secuencias de llamadas, combinar comprobaciones deterministas con evaluación cualitativa y medir latencia y coste.

3. **AI Engineer — Building Reliable AI Agents with Durable Execution (14 septiembre 2026)**  
   https://www.artificial-intelligence.video/videos/reliable-ai-agents-durable-execution/  
   Lecciones: checkpoints duraderos, recuperación tras fallos, aislamiento de sesiones, cancelación y pausa segura mientras se espera aprobación humana. Es una arquitectura de referencia; no implica que debamos instalar su infraestructura.

4. **AWS Builder Center — Building AI agent harnesses with Strands Agents (15 julio 2026)**  
   https://builder.aws.com/content/3GYPrAplMhl2IAl7jJW0yeKzXrR/building-ai-agent-harnesses-with-strands-agents-a-free-14-video-course  
   Curso gratuito de 14 vídeos sobre ciclos de agente, coordinación, evaluación y despliegue. Los ejemplos que usan servicios cloud deben revisarse por separado: el curso gratuito no garantiza que ejecutar recursos en una cuenta cloud sea gratis.

## Decisiones para REGI

- Separar **planificación**, **ejecución**, **memoria**, **herramientas** y **evaluación**. No mezclar una recomendación del modelo con una autorización.
- Guardar un punto de control con fecha, estado, avance y siguiente paso. Un reintento no debe duplicar compras, publicaciones, mensajes ni otros efectos externos.
- Limitar reintentos y registrar fallos; no repetir indefinidamente una llamada que falla.
- Pausar las acciones que requieran aprobación y reanudarlas solo después de una autorización explícita del propietario.
- Evaluar resultados y llamadas a herramientas, no solo la redacción de la respuesta.
- Mantener claves y credenciales fuera de los registros y del navegador visible.
- Introducir herramientas una a una, con permisos mínimos y pruebas aisladas.

## Mejora implementada en el prototipo

En `preview/v0835/index.html` se añade una bitácora local por tarea:
- Registrar qué avance se completó.
- Registrar el siguiente paso para retomar.
- Guardar fecha y estado de la tarea en cada punto de control.
- Consultar el historial de puntos de control.
- Limitar la bitácora a los últimos 100 registros por tarea.

Esta bitácora es manual y local al navegador. No es una cola de ejecución duradera, no sincroniza dispositivos y no hace que un agente trabaje en segundo plano. La recuperación automática de procesos requiere un backend y almacenamiento duradero que aún no están implementados.

## Fases recomendadas

1. **Ahora:** bitácora manual, diagnóstico de integridad, exportación y restauración local.
2. **Siguiente:** pruebas automatizadas de esquema y migración; validación de que una tarea puede exportarse e importarse sin perder sus puntos de control.
3. **Después:** cola de tareas en servidor con identificadores idempotentes, checkpoints, límites de reintentos, cancelación y registro de eventos.
4. **Más adelante:** herramientas por agente con permisos mínimos, sandbox y aprobación humana antes de cualquier efecto externo.

## Regla económica y de autorización

Presupuesto inicial: **0 €**. Priorizar código propio, herramientas locales y planes gratuitos verificados. No instalar servicios, consumir créditos, habilitar facturación, iniciar pruebas que puedan convertirse en suscripciones ni crear recursos cloud potencialmente facturables sin verificar sus límites y sin autorización expresa. No publicar, comprar, contactar, contratar ni aceptar compromisos sin autorización explícita del propietario.

## Fuentes de referencia

- Google Cloud Tech, vídeo 23-11-2026: https://www.youtube.com/watch?v=BKVDdL1InsA
- Google Cloud Tech, vídeo 30-09-2026: https://www.youtube.com/watch?v=wPdoZRbvaF4
- AI Engineer, vídeo 14-09-2026: https://www.artificial-intelligence.video/videos/reliable-ai-agents-durable-execution/
- AWS Builder Center, curso 15-07-2026: https://builder.aws.com/content/3GYPrAplMhl2IAl7jJW0yeKzXrR/building-ai-agent-harnesses-with-strands-agents-a-free-14-video-course
