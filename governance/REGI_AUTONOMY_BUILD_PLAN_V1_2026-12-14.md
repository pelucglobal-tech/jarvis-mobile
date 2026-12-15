# REGI — Plan de autonomía verificable V1
Fecha: 2026-12-14
Prioridad: máxima
Presupuesto objetivo: 0 EUR; ningún servicio de pago se activa.

## Estado técnico comprobado
- El Worker actual es una pasarela Gemini autenticada, no un agente autónomo.
- El binding D1 `REGI_DB` está configurado en `cloudflare/wrangler.toml`. Se verificó una lectura autenticada real de `GET /api/sync/state` (HTTP 200); aún falta probar una escritura autenticada desde la interfaz y la sincronización entre dos dispositivos.
- El trabajador programado de GitHub Actions ejecuta investigación pública limitada y validación de lotes; no llama a IA, no mantiene memoria persistente y no coordina agentes.
- El registro de 42 departamentos contiene perfiles y modos de operación, pero la mayoría no son agentes ejecutores.
- El propietario conserva la decisión final. Publicación, contacto, compras, contratación y compromisos externos permanecen bloqueados sin autorización específica.

## Aprendizaje técnico y fuentes revisadas
1. Google Cloud Tech, "How Google engineers build AI agents in production" (2026-11-23): contexto/memoria modular, guardrails deterministas, revisión y evaluación de acciones y handoffs multiagente.
2. Google for Developers, "How to build AI agents with memory" (2025-10-06): separar memoria temporal y persistente, extracción por lotes, recuperación contextual y consolidación.
3. Cloudflare Agents: agentes duraderos, recuperación, schedules, memoria y harnesses.
4. Cloudflare D1: plan Workers Free incluye 5 millones de filas leídas/día, 100.000 escritas/día y 5 GB de almacenamiento total.
5. Cloudflare Workers AI: asignación de 10.000 Neurons/día en Workers Free; al agotar la cuota, las inferencias deben detenerse. No elegir modelos que exijan Workers Paid.
6. Cloudflare Workers Free: 100.000 requests/día y límites de CPU. Workers Paid empieza en 5 USD/mes; no usarlo con el presupuesto actual.
7. Gemini Developer API: la tabla de precios distingue nivel gratuito y de pago; el uso del nivel gratuito puede estar sujeto a tratamiento de datos para mejorar productos. No enviar información empresarial sensible sin revisar condiciones y consentimiento.

## Arquitectura recomendada para la primera versión gratuita
- Cloudflare Worker: API autenticada, endpoints de salud, planificación y estado.
- Cloudflare D1: tareas, memoria resumida, decisiones, ejecuciones, auditoría y revisión; sin contraseñas ni tokens.
- Cron Triggers del Worker: despiertan el planificador periódicamente.
- Workers AI con binding `AI`: inferencia acotada dentro de la cuota gratuita diaria; hard stop al agotar cuota, sin fallback de pago.
- Motor de tareas: estados `queued`, `planned`, `running`, `needs_owner_approval`, `done`, `failed`; leases, límites de reintentos, idempotencia y dead-letter.
- Memoria: guardar solo hechos/procedimientos de larga duración con origen, fecha, confianza y caducidad; permitir corregirlos y borrar datos por solicitud.
- Herramientas: empezar por herramientas internas de lectura/escritura limitadas a repositorio y generación de borradores. Conectores externos en modo lectura primero.
- Evaluación: cada acción se mide por resultado verificable, no por el texto que el modelo afirma haber producido.

## Nota sobre agentes duraderos
Cloudflare Agents SDK usa Durable Objects para estado persistente, scheduling y recuperación. La tabla de precios actual indica que Durable Objects no está incluido en Workers Free y requiere Workers Paid para su uso facturable. Por ello, no se adopta esa vía en la versión 0 EUR; primero usar Worker + D1 + Cron, y reconsiderar Durable Objects solo si el propietario autoriza un presupuesto.

## Hitos de implementación
### Hito A — completado en repositorio
- Ampliar el trabajador supervisado para validar los seis lotes de Aula Digital (24 guiones), no solo los tres primeros.
- Exigir gates de publicación y acciones externas cerrados también a nivel de lote.
- Añadir prueba de rechazo de autorización batch-level.
- Ejecutar workflow y comprobar resultado verde y artifact.

### Hito B — pendiente de cuenta/configuración Cloudflare
- Crear cuenta Cloudflare del propietario (no se puede crear sin su intervención).
- Comprobar plan Workers Free y que no existe una D1 de REGI antes de crear nada.
- D1 `regi-memory` ya creada y vinculada como `REGI_DB`; no crear otra base de datos.
- Lectura autenticada real verificada. Pendiente: probar escritura autenticada desde la interfaz con una categoría no sensible y autorización expresa del propietario.
- Probar conflicto de revisión, reinicio, límites y sincronización entre dos dispositivos antes de declararla operativa.
- No habilitar inferencia de IA recurrente hasta verificar cuota, coste cero y tratamiento de datos del proveedor.

### Hito C — agente supervisor con IA
- Convertir el planificador en un bucle limitado: observar cola → recuperar memoria pertinente → planificar una tarea → seleccionar herramienta permitida → ejecutar → verificar → guardar resultado → detenerse o reencolar.
- Una tarea por ciclo inicialmente; máximo de reintentos y tiempo; no auto-modificar permisos, código productivo o reglas.
- La IA propone y razona; validadores deterministas autorizan o bloquean herramientas.
- Añadir evaluación de calidad y de selección de herramientas; no premiar solo respuestas convincentes.

### Hito D — agentes por departamento
- Activar primero tres agentes piloto: Coordinación REGI, Aula Digital e Investigación.
- Cada uno recibe solo las herramientas y carpetas que necesita.
- Medir éxito y fallos durante una semana antes de ampliar a otros departamentos.
- PELUC KIDS queda bloqueado hasta definir público objetivo y controles editoriales infantiles.

## Lo que no se debe declarar todavía
REGI no está terminada ni piensa/trabaja de forma autónoma general. No existe aún una memoria cloud conectada, un agente con IA que procese tareas de forma recurrente, ni coordinación multiagente desplegada. Los workflows actuales son automatizaciones acotadas.

## Criterios para declarar el primer agente supervisor activo
- Cuenta y plan Free confirmados; cero facturación habilitada.
- D1 vinculada y pruebas de persistencia superadas.
- Inferencia Workers AI verificada dentro de cuota gratuita.
- Ciclo de tarea ejecutado de extremo a extremo con trazas.
- Reintentos, límites, idempotencia y stop switch probados.
- Acciones externas bloqueadas y aprobación del propietario demostrada.
- Informe de ejecución verificable generado automáticamente.
