# REGI — Addendum de investigación pública: enfoque IA-first de Tomás Navas
Fecha de consulta: 2026-12-14
Fuente pública: https://es.linkedin.com/posts/tomasnavas_clonar-un-saas-con-ia-ya-es-f%C3%A1cil-lo-que-activity-7536884555606320-LNly
Estado: análisis de una publicación pública indexada; no es una revisión completa de Instagram.

## Evidencia observada
En una publicación pública atribuida a Tomás Navas se describe un experimento llamado “Unsaascribe”: reconstruir una herramienta SaaS con su agente Pana. El ejemplo mencionado es un clon funcional de Typeform, al que después se le replantea la experiencia porque un panel tradicional de diseño y ajustes deja de ser necesario cuando la interacción principal puede ser conversar con el agente. La publicación resume el aprendizaje como cuestionar qué partes de una herramienta existían por limitaciones previas a la IA.

No se extrapola que todos sus productos funcionen así ni que el enfoque sea universalmente superior.

## Aplicación prudente a REGI
### Lo que sí conviene simplificar
- Inicio: una entrada conversacional visible para pedir tareas y consultar estado.
- Acciones frecuentes: botones/atajos para estado, tareas, informes y aprobaciones.
- Respuestas: mostrar el resultado y la siguiente decisión necesaria, sin obligar a navegar por muchas pantallas.
- Creación: permitir que el propietario describa un objetivo en lenguaje natural y que REGI prepare un borrador de plan.

### Lo que no se debe eliminar
- Centro de autorizaciones.
- Historial y auditoría.
- Seguridad, permisos y gestión de credenciales.
- Estado real de integraciones.
- Revisión humana de publicaciones y compromisos externos.
- Indicadores que distingan simulación, borrador, ejecución real y error.

## Decisión de producto
Adoptar una interfaz “conversación primero, controles visibles cuando importan”:
1. La conversación es la puerta principal.
2. Las tarjetas muestran resultados verificables y acciones pendientes.
3. Las operaciones sensibles siempre exigen una aprobación explícita.
4. Cada agente declara sus permisos y herramientas; no se le otorgan permisos implícitos por recibir una instrucción en lenguaje natural.
5. La UI no debe ocultar incertidumbre ni simular integraciones no conectadas.

## Experimento recomendado
Prototipar una pantalla inicial con:
- Caja “¿Qué necesitas que prepare REGI?”
- Estado del sistema: IA, nube, Drive, YouTube y sincronización.
- Tres tarjetas: tareas pendientes, borradores para revisar y aprobaciones requeridas.
- Acceso fijo a historial, seguridad y gobierno.

Medir tiempo para completar 3 tareas comunes frente a la navegación actual. No retirar pantallas existentes hasta probar la alternativa.

## Límites
- Esta idea procede de una publicación pública indexada, no de una entrevista ni de acceso a sistemas privados.
- No se ha contactado con el autor.
- No copiar código, marca, textos promocionales ni diseño propietario.
- Sin cambios de publicación externa; `publishing_authorized=false`, `external_actions=false`.
