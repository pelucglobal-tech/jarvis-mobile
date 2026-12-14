# REGI — Investigación sobre automatización multiagente y formación en vídeo
Fecha de consulta: 2026-12-14

## Fuentes de vídeo consultadas

1. **n8n — Quick Start Tutorial: Build Your First AI Agent [2026]**
   https://www.youtube.com/watch?v=guakeds6uku
   Curso breve oficial para comprender flujos, ingesta, agentes, pruebas y revisión de ejecuciones.
2. **Leon van Zyl — n8n AI Agent Tutorial | Building Multi Agent Workflows**
   https://www.youtube.com/watch?v=o2Pubq36Pao
   Explica supervisor y agentes especializados, memoria, herramientas y traspasos. Publicado en 2025.
3. **Jonas Keil — Build your first AI agent in n8n in 22 minutes**
   https://www.youtube.com/watch?v=HHX4XnVSOu8
   Introduce guardrails y un agente de correo. La descripción incluye alojamiento promocionado de pago; no adoptar ese hosting.
4. **freeCodeCamp — Create Scalable AI Automations with n8n**
   https://www.freecodecamp.org/news/create-scalable-ai-automations-with-n8n/
   Curso de octubre de 2026 sobre APIs, orquestación, memoria, errores y aprobación humana.

## Documentación técnica consultada

- GitHub Actions — eventos y programación: https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows
- GitHub Actions — sintaxis, permisos mínimos: https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax
- Cloudflare Workers — Cron Triggers: https://developers.cloudflare.com/workers/configuration/cron-triggers/
- Microsoft Azure Architecture Center — patrones de orquestación multiagente: https://learn.microsoft.com/en-us/azure/architecture/ai-ml/guide/ai-agent-design-patterns/
- LangGraph — flujos jerárquicos, memoria y human-in-the-loop: https://www.langchain.com/langgraph

## Conclusiones aplicadas a REGI

- Usar REGI como supervisor; los departamentos son especialistas con contratos de entrada/salida y permisos propios.
- Separar planificador, ejecutor y verificador. Un resultado no se marca completado sin evidencia.
- Usar una cola persistente con idempotencia, límites de reintentos, cancelación y auditoría antes de habilitar agentes ejecutores.
- Mantener la aprobación humana para publicación, contacto, compras, contratación y compromisos.
- No instalar n8n Cloud ni contratar hosting: los tutoriales muestran conceptos, pero algunos dependen de infraestructura de pago. n8n autoalojado también necesita una máquina disponible, mantenimiento y seguridad; no garantiza coste cero en un servidor 24/7.
- GitHub Actions puede ejecutar flujos programados en UTC en la rama predeterminada. En repositorios públicos, los horarios pueden desactivarse tras 60 días sin actividad; se debe revisar su estado.
- Cloudflare Cron Triggers pueden ejecutar Workers por horario UTC, pero solo se habilitarán cuando se verifiquen binding, límites y facturación del plan.
- El nuevo dispatcher de REGI realiza auditoría diaria de los 42 departamentos. No llama a IA, no usa secretos, no modifica datos del propietario y no convierte perfiles inactivos en agentes autónomos.

## Limitaciones

La investigación no demuestra que todos los departamentos estén automatizados de extremo a extremo. El dispatcher audita el catálogo y las rutas disponibles; los pipelines existentes solo cubren partes concretas de investigación, QA y producción de Aula Digital. Los departamentos marcados como manuales, bloqueados o pendientes de integración siguen sin ejecución autónoma.
