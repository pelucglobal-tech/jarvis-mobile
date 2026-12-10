# REGI — Revisión de agentes y continuidad de tareas (2026-12-10)

## Resumen ejecutivo

Esta revisión incorpora prácticas de ingeniería de agentes de producción a la hoja de ruta de REGI. La conclusión principal es que la autonomía fiable depende de estado verificable, permisos externos al prompt, trazabilidad, pruebas y límites de coste; no basta con un modelo que redacte bien.

## Material revisado

1. **Google Cloud Tech — How Google engineers build AI agents in production (23-11-2026)**  
   https://www.youtube.com/watch?v=BKVDdL1InsA  
   Cuatro capas: Learn (contexto y memoria), Guard (controles deterministas), Review (revisión humana y técnica) y Score (evaluación de herramientas, recorridos no deterministas, memoria multi-turno y traspasos entre agentes).

2. **Google Cloud Tech — Why Your AI Agent Fails in Production (And How to Catch It) (30-09-2026)**  
   https://www.youtube.com/watch?v=wPdoZRbvaF4  
   Recomienda trazas de ejecución, estándares abiertos de observabilidad, evaluadores deterministas junto con rúbricas, y medir calidad, latencia y coste.

3. **AWS — Building a Production AI Agent: A Six-Pillar Walkthrough (02-09-2026)**  
   https://aws.amazon.com/blogs/industries/building-a-production-ai-agent-on-aws-a-six-pillar-walkthrough/  
   Seis pilares: construir, probar, ejecutar, proteger, observar y gobernar. Los servicios AWS pueden generar costes; se usa como referencia arquitectónica, no como propuesta de despliegue.

4. **AWS Well-Architected — Agentic AI Lens (10-06-2026)**  
   https://docs.aws.amazon.com/wellarchitected/latest/agentic-ai-lens/  
   Autonomía acotada, supervisión humana proporcional al riesgo, permisos mínimos, trazabilidad y evaluación continua.

5. **Diseño de agentes para tareas largas (septiembre de 2026)**  
   https://blog.gopenai.com/designing-a-reliable-ai-agent-for-long-running-tasks-0e794d0a2bc6  
   Estado de trabajo persistente, eventos append-only, checkpoints, reintentos seguros, cancelación y pasos pequeños verificables. Es una referencia técnica secundaria, no una dependencia recomendada.

## Cambios añadidos al prototipo REGI

En `preview/v0835/index.html`, dentro de cada tarjeta de tarea, se incorporan dos acciones:

- **Copiar resumen para REGI**: prepara un traspaso legible con estado, prioridad, departamento, agente, objetivo, fecha, criterio de éxito, evidencia, pasos y los últimos cinco puntos de control. Incluye una instrucción para que el siguiente asistente proponga un paso seguro sin declarar trabajo no verificado como terminado ni realizar acciones externas.
- **Exportar tarea JSON**: descarga un archivo local con la ficha completa, historial de ejecución y resumen de reanudación. Permite conservar o trasladar una tarea fuera del almacenamiento local del navegador.

La exportación es manual, no sincroniza datos y no envía información a ningún servidor. El contenido exportado puede incluir información interna; debe guardarse y compartirse con cuidado.

## Requisitos de arquitectura para la siguiente etapa

1. Separar memoria de usuario, conocimiento documental, contexto temporal y estado de ejecución.
2. Mantener bitácora append-only y checkpoints con fecha, estado, evidencia y próximo paso.
3. Diseñar una cola durable con identificadores idempotentes para evitar repetir efectos al reintentar.
4. Clasificar herramientas: lectura, cambios reversibles y acciones externas/irreversibles.
5. Exigir aprobación expresa y vigente antes de publicar, enviar, comprar, contratar, borrar o asumir compromisos.
6. Aplicar límites deterministas de reintentos, tiempo, tamaño de salida y coste.
7. Crear pruebas de aceptación para selección de herramientas, entradas, secuencia, recuperación, memoria multi-turno y cumplimiento de permisos.
8. Registrar resultados y errores sin guardar secretos ni credenciales.

## Aplicación a PELUC GLOBAL GROUP

- **PELUC KIDS** y **Aula Digital con REGI** siguen siendo líneas independientes.
- Antes de automatizar producción, definir plantillas, flujo editorial, control de calidad y aprobación humana.
- No activar publicación automática ni conectar servicios de pago.
- Para producción audiovisual, seguir priorizando herramientas locales/open-source y verificar sus requisitos antes de instalar o ejecutar.
- Los ejemplos de AWS, Google Cloud u otros servicios comerciales no se despliegan mientras no exista una opción gratuita verificable sin riesgo de facturación.

## Límites actuales

- La bitácora y las tareas continúan almacenadas localmente en el navegador.
- Copiar/exportar es una acción manual; no crea sincronización entre dispositivos.
- No se ha implementado todavía una cola durable, agentes con herramientas reales ni recuperación automática en segundo plano.
- El prototipo no genera ni publica vídeos por sí solo.
- La regla de presupuesto permanece en 0 €: sin compras, créditos, suscripciones ni cargos automáticos.
