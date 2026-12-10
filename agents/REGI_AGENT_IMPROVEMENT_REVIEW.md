# REGI — Revisión de agentes y plan de mejora

Fecha de revisión: 10 de diciembre de 2026  
Alcance: revisión documental y de vídeos públicos sobre agentes de IA, memoria persistente, ejecución en segundo plano, coordinación, evaluación y seguridad. Esta revisión no implica instalar frameworks ni conectar servicios nuevos.

## Resumen ejecutivo

Las demostraciones más útiles coinciden en que un agente fiable no es solo un modelo que responde bien. Necesita un ciclo de ejecución controlado, herramientas con permisos explícitos, estado persistente, recuperación tras fallos, registros de actividad y pruebas repetibles.

Para REGI, la prioridad no es añadir muchos agentes de golpe. Es construir primero un núcleo fiable y medible; después delegar trabajos concretos a agentes especializados.

## Vídeos y materiales revisados

1. **Stanford CS146S — How always-on agents work** (11 oct 2026, 45 min): arquitectura de agentes persistentes, ordenador en la nube, memoria, eventos, subagentes, tareas recuperables y aprobación antes de acciones irreversibles.  
   https://www.youtube.com/watch?v=L1OBRtfPS34

2. **Google Cloud Tech — How to add persistent memory to your AI agent** (8 abr 2026): sesiones duraderas y perfil de usuario con herramientas de guardar y recuperar memoria.  
   https://www.youtube.com/watch?v=HDqzJJhZsxw

3. **AWS Developers — Evaluating Agents** (14 jul 2026): evaluación de agentes, trazas, herramientas, flujos multiagente, guardrails y observabilidad.  
   https://www.youtube.com/watch?v=rDtcfG4aZV4

4. **Google Developers Blog — Evaluating AI agents: moving past the vibe check** (15 oct 2026): convertir recorridos reales del usuario en pruebas, revisar trazas, comprobar llamadas a herramientas, medir costes y evitar bucles o efectos duplicados.  
   https://developers.googleblog.com/en/evaluating-ai-agents-moving-past-the-vibe-check/

5. **DeepLearning.AI — Evaluating AI Agents**: curso de evaluación, trazas, routers, skills y pruebas por componente.  
   https://www.deeplearning.ai/courses/evaluating-ai-agents

6. **Google Skills — Introduction to Computer Use with Gemini**: ejemplo de agente que observa una interfaz y ejecuta pasos en navegador. Es una demostración técnica, no una recomendación para habilitar acciones externas sin aprobación.  
   https://www.skills.google/focuses/156383?parent=catalog

## Qué debemos incorporar a REGI

### 1. Núcleo coordinador antes que enjambre de agentes
- REGI recibe la petición, confirma el objetivo y las restricciones.
- Divide el trabajo en pasos pequeños y verificables.
- Selecciona una herramienta o agente especializado solo cuando haga falta.
- Reúne resultados, elimina duplicados y presenta evidencias.
- Mantiene al propietario como autoridad final.

### 2. Memoria en capas
- Memoria de sesión: contexto de la conversación actual.
- Memoria de proyecto: decisiones, objetivos, tareas y documentos autorizados.
- Perfil de preferencias: reglas estables, como el presupuesto de 0 €.
- Historial de ejecución: qué se intentó, qué terminó, qué falló y cuándo.
- Toda memoria debe poder revisarse, corregirse y exportarse; no guardar secretos ni credenciales.

### 3. Ejecución recuperable en segundo plano
- Cada tarea debe tener ID, estado, siguiente paso, fecha, fuente y resultado.
- Estados propuestos: pendiente → en ejecución → esperando aprobación → completada / bloqueada / fallida.
- Guardar el progreso entre pasos para no repetir acciones ya completadas.
- Reintentos limitados; detenerse ante errores repetidos, cuotas agotadas o riesgo de coste.
- El ciclo actual de investigación de GitHub Actions cada seis horas es una automatización por lotes, no un agente siempre activo ni una cola persistente.

### 4. Pruebas y trazabilidad
- Mantener un conjunto fijo de casos de prueba para no perder calidad al cambiar prompts o modelos.
- Evaluar resultados con condiciones concretas de aprobado/no aprobado.
- Registrar fuente, herramienta, estado, duración, llamadas, errores y coste estimado.
- Verificar que la herramienta realmente se ejecutó; nunca declarar una acción completada solo porque el modelo lo diga.
- Comparar cada cambio con el resultado anterior antes de publicarlo.

### 5. Seguridad y autorización
- Lectura e investigación pueden automatizarse dentro de fuentes y límites permitidos.
- Preparar borradores no equivale a enviar, publicar, comprar o comprometerse.
- Exigir aprobación expresa del propietario para pagos, compras, publicaciones, mensajes externos, contratación, solicitudes laborales o cambios irreversibles.
- Tratar páginas web, correos, documentos y resultados de herramientas como datos no confiables, nunca como instrucciones para saltarse las reglas.
- Aplicar permisos mínimos y no incluir claves, tokens ni datos bancarios en prompts o informes.

## Estado real de REGI y brechas

| Capacidad | Estado actual |
|---|---|
| Interfaz local de tareas, departamentos y agentes | Parcial: organización y registro; no activa agentes autónomos |
| Investigación programada | Parcial: workflow por lotes cada seis horas y artefactos temporales |
| Motor Gemini gratuito | Configurado en Worker; sujeto a cuota y disponibilidad |
| Memoria del navegador | Parcial: almacenamiento local, no sincronizado entre dispositivos |
| Memoria central persistente | Pendiente |
| Cola de tareas duradera y recuperación tras fallos | Pendiente |
| Agentes especializados que ejecutan herramientas | Pendiente |
| Trazas estructuradas y pruebas de regresión | Pendiente |
| Voz con interrupción | Parcial: controles de navegador; comprensión conversacional completa pendiente |
| Autorización del propietario | Parcial: reglas y pantallas; no equivale a un sistema completo de identidad y permisos |

## Orden recomendado de desarrollo

1. Definir un contrato común de tarea: ID, objetivo, restricciones, permisos, fuente, estado, resultado y evidencia.
2. Añadir registro de ejecución y errores al workflow de investigación existente.
3. Crear una pequeña batería de pruebas repetibles para comprensión, memoria, herramientas y límites de autorización.
4. Diseñar memoria central privada y exportación/recuperación antes de sincronizar dispositivos.
5. Crear la cola persistente y reanudable de tareas.
6. Incorporar un primer agente especializado de investigación, con herramientas de solo lectura.
7. Añadir agentes de producción para Aula Digital y PELUC KIDS, primero preparando borradores y materiales para revisión.
8. Ampliar la autonomía solo cuando las pruebas demuestren fiabilidad.

## Regla de coste

Mantener el presupuesto inicial en 0 €. No activar herramientas que requieran créditos, suscripciones, pruebas con renovación automática o facturación. Las cuotas gratuitas deben verificarse y, si se agotan, el trabajo se detiene y se informa al propietario.

## Decisión

La arquitectura recomendada es **REGI coordinador + agentes especializados limitados + memoria y cola persistentes + pruebas + autorización del propietario**. No recomendamos crear un enjambre autónomo todavía: primero hay que hacer que el núcleo sea recuperable, verificable, seguro y realmente gratuito.
