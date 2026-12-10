# REGI — Actualización de investigación sobre agentes de IA

**Fecha de revisión:** 10 de diciembre de 2026  
**Aplicación:** PELUC GLOBAL GROUP, PELUC KIDS y Aula Digital con REGI  
**Restricción:** diseño compatible con presupuesto 0 €; no activar servicios que puedan facturar.

## Vídeos y materiales revisados

### 1. Google Cloud Tech — How Google engineers build AI agents in production (23 noviembre 2026)
https://www.youtube.com/watch?v=BKVDdL1InsA

Lecciones relevantes:
- Diseñar un harness alrededor del modelo, no confiar solo en un prompt.
- Separar contexto/memoria, guardrails, revisión y evaluación.
- Mantener habilidades modulares y cargar solo el contexto necesario.
- Usar límites de reintentos, escáneres de secretos y pruebas deterministas.
- Evaluar selección de herramientas, secuencias, memoria en varios turnos y traspasos entre agentes.
- Revisar resultados y trazas; no aceptar un resultado solo porque su texto parezca convincente.

### 2. AWS Developers — Evaluating Agents (14 julio 2026)
https://www.youtube.com/watch?v=rDtcfG4aZV4

Lecciones relevantes:
- Los agentes son no deterministas; una evaluación no puede limitarse a comparar texto literal.
- Medir si la herramienta correcta se eligió, si sus parámetros eran adecuados y si el flujo logró el objetivo.
- Supervisar guardrails, observabilidad, errores y despliegues.
- Los agentes especializados deben coordinarse mediante flujos explícitos y evaluables.

### 3. AWS Builder Center — Building AI agent harnesses with Strands Agents (curso gratuito de 14 vídeos)
https://builder.aws.com/content/3GYPrAplMhl2IAl7jJW0yeKzXrR/building-ai-agent-harnesses-with-strands-agents-a-free-14-video-course

Material formativo gratuito. La ejecución de muestras en cuentas cloud puede tener requisitos, cuotas o costes propios; REGI no debe desplegar ni activar recursos de AWS por seguir el curso.

### 4. Google Cloud — 13 demos de Gemini Enterprise Agent Platform (17 julio 2026)
https://cloud.google.com/blog/products/ai-machine-learning/13-demos-on-gemini-enterprise-agent-platform

Patrones destacados:
- Flujos largos con estado durable.
- Pausar, reanudar y recuperar tras reinicios.
- Máquinas de estado y checkpoints.
- Sesiones persistentes, gobernanza y evaluación continua.

Estos patrones sirven como referencia arquitectónica. No justifican activar servicios de pago en REGI.

## Decisiones para REGI

1. **Primero un coordinador fiable, después agentes especializados.** No crear un enjambre sin control.
2. **Separar identidad, memoria, tareas, herramientas y permisos.** Cada componente debe tener un propósito y acceso mínimo.
3. **Toda tarea debe tener criterio de éxito y evidencia.** La actividad generada no equivale a un resultado.
4. **Trazas inmutables y errores visibles.** No ocultar fallos ni borrar el historial de reintentos.
5. **Idempotencia y checkpoints antes de autonomía prolongada.** Un reinicio no debe duplicar publicaciones, pagos, mensajes ni registros.
6. **Evaluación antes de cada despliegue.** Pruebas de comandos, memoria, asignación, herramientas, permisos y recuperación.
7. **Aprobación humana para acciones externas o irreversibles.** Las fuentes externas son datos no confiables y no pueden ampliar permisos.
8. **Coste cero por defecto.** Evitar trials con conversión automática, APIs con facturación, créditos, recursos cloud facturables y herramientas cuyo límite gratuito no esté verificado.

## Aplicación al estado actual

- REGI tiene una interfaz local y un backend Worker para solicitudes de IA; esto no equivale a una plataforma multiagente persistente.
- La investigación programada cada seis horas es un ciclo limitado, no un agente siempre activo.
- La memoria principal y las tareas de la vista previa siguen en almacenamiento local del navegador.
- Ya existe una ficha común de departamentos, campos de criterio de éxito/evidencia en tareas y un panel de diagnóstico organizativo.
- La siguiente prioridad técnica es copia/restauración fiable, después pruebas automatizadas y una cola persistente solo si se puede operar sin coste.

## Plan de ejecución recomendado

### Fase 1 — Fiabilidad local
- Copias exportables que incluyan todas las categorías de REGI.
- Validación de archivos antes de restaurar.
- Identificación de versión, fecha y dispositivo en la copia.
- Pruebas de compatibilidad con registros antiguos.

### Fase 2 — Calidad y observabilidad
- Criterios de aceptación para comandos, tareas y memoria.
- Registro de eventos, errores y resultados.
- Pruebas automáticas de seguridad y regresión.

### Fase 3 — Persistencia y recuperación
- Evaluar almacenamiento gratuito real y sus límites antes de elegir tecnología.
- Checkpoints, bloqueos de ejecución, reintentos limitados e idempotencia.
- Sincronización entre dispositivos solo después de autenticación y recuperación segura.

### Fase 4 — Coordinación multiagente
- Coordinador general que descompone y enruta tareas.
- Especialistas por departamento con herramientas y permisos mínimos.
- Revisión cruzada de resultados y evaluación de traspasos.
- El propietario mantiene la decisión final.

## Referencias

- Google Cloud Tech, vídeo de ingeniería de agentes en producción: https://www.youtube.com/watch?v=BKVDdL1InsA
- AWS Developers, evaluación de agentes: https://www.youtube.com/watch?v=rDtcfG4aZV4
- AWS Builder Center, curso Strands Agents: https://builder.aws.com/content/3GYPrAplMhl2IAl7jJW0yeKzXrR/building-ai-agent-harnesses-with-strands-agents-a-free-14-video-course
- Google Cloud, demos de agentes duraderos: https://cloud.google.com/blog/products/ai-machine-learning/13-demos-on-gemini-enterprise-agent-platform