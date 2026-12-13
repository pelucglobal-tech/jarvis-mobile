# REGI — arquitectura objetivo para superar asistentes generalistas en el trabajo de PELUC GLOBAL GROUP

Fecha: 2026-12-13
Estado: diseño técnico; no desplegado ni conectado a servicios nuevos.

## 1. Objetivo realista

REGI no debe prometer ser superior a todos los modelos generalistas en conocimiento o razonamiento. Debe aspirar a ser mejor para las operaciones concretas de PELUC GLOBAL GROUP: continuidad del proyecto, control del propietario, producción por lotes, trazabilidad, coordinación y cumplimiento de la política de coste cero.

La ventaja buscada es el sistema completo, no afirmar que un modelo aislado sea más inteligente.

## 2. Diagnóstico de la base actual

Capacidades presentes en el repositorio:
- Pasarela backend de Gemini con autenticación del propietario y proveedores alternativos bloqueados.
- Cola local de tareas con estados, historial, límites y aprobación de tareas externas.
- Planificador determinista que analiza dependencias, prioridades, fechas, objetivos y disponibilidad explícita de agentes.
- Revisión de subtareas y pipeline de producción secuencial.
- Monitor de fuentes públicas allowlisted, sin IA ni secretos, con pruebas offline y artefactos.
- Validación de lotes de vídeo con acciones externas y publicación bloqueadas por defecto.

Limitaciones actuales:
- La cola y buena parte de la memoria viven en localStorage del navegador; no se sincronizan entre dispositivos.
- Los agentes aprobados son registros de configuración, no procesos autónomos activos.
- La investigación pública no equivale a navegación general ni análisis semántico con IA.
- No hay comunicación directa agente-a-agente implementada.
- La clave de Gemini configurada no demuestra cuota gratuita, y el backend no puede garantizar coste cero si el proyecto del proveedor tiene facturación habilitada.
- Los flujos de QA y producción requieren ejecución comprobada; un workflow definido no prueba que se haya ejecutado.

## 3. Arquitectura objetivo por capas

### A. Interfaz móvil primero
- Mantener la vista previa compatible con el móvil actual.
- Separar interfaz, lógica de negocio y persistencia.
- Permitir trabajar sin conexión para consultar y preparar tareas.
- Mostrar claramente sincronización, última copia, estado del motor y errores.

### B. Núcleo determinista de REGI
- Un único registro canónico de tareas, objetivos, departamentos, agentes, decisiones y autorizaciones.
- Validación de esquema y migraciones versionadas.
- Identificadores estables e idempotencia para evitar duplicados.
- Planificador determinista separado de la IA.
- La IA propone; el núcleo valida permisos y reglas antes de aceptar propuestas.

### C. Motor de trabajos duraderos
Cada trabajo debe tener:
- ID, propietario, objetivo, estado, prioridad y fecha.
- Pasos con entradas/salidas explícitas.
- Checkpoint después de cada paso.
- Reintentos limitados y espera progresiva.
- Idempotencia y protección contra ejecución duplicada.
- Registro de evidencia, errores, consumo y resultado.
- Pausa y reanudación después de una aprobación humana.

La opción técnica a estudiar para una futura fase Cloudflare es Agents SDK + Durable Objects + Workflows. La documentación oficial diferencia agentes persistentes de workflows duraderos con reintentos y aprobación humana. No desplegar ni crear Durable Objects, bases de datos o workflows de Cloudflare hasta verificar el plan, límites, facturación y autorización del propietario.

### D. Registro de herramientas con permisos
Cada herramienta debe declarar:
- Nombre, finalidad, proveedor y URL de destino.
- Coste conocido, cuota y método de facturación.
- Datos que lee y escribe.
- Permisos requeridos.
- Si solo consulta, prepara borradores o ejecuta acciones.
- Pruebas y estado de disponibilidad.

Estados mínimos: disabled, read_only, draft_only, approval_required, enabled_limited.
Ninguna herramienta obtiene permisos por el mero hecho de estar conectada.

### E. Motor de IA intercambiable y protegido
- Adaptador independiente del proveedor.
- Proveedor desactivado por defecto hasta verificar cuota y coste cero.
- Sin fallback automático a servicios distintos.
- Límite de longitud, tiempo, frecuencia y salida.
- Registro de modelo, fecha, latencia y coste cuando el proveedor lo permita.
- Modo sin IA: reglas locales, plantillas y validadores.
- No guardar conversaciones en el proveedor cuando exista una opción verificable para no hacerlo.

### F. Equipos multiagente supervisados
- REGI central distribuye subtareas a perfiles aprobados.
- Cada agente tiene misión, herramientas permitidas, entradas, entregables y permisos mínimos.
- Agentes inactivos no reciben trabajo.
- Los agentes pueden revisar resultados entre sí, pero no ampliar permisos.
- Un coordinador valida resultados, fuentes, duplicados y contradicciones.
- Cualquier acción externa se detiene en la puerta de aprobación del propietario.

### G. Memoria y sincronización
- Separar memoria del proyecto, memoria de decisiones, documentos y registro de actividad.
- Toda memoria debe incluir origen, fecha, confianza y posibilidad de corrección.
- Exportación e importación con validación y rollback.
- Sincronización entre dispositivos solo después de disponer de almacenamiento autenticado, cifrado, reglas de acceso y recuperación.
- No guardar secretos en la memoria del navegador ni en informes.

### H. Observabilidad y auditoría
- Panel con cola, bloqueos, reintentos, fallos y últimas ejecuciones.
- Historial inmutable de aprobaciones y acciones.
- Cada resultado distingue: hecho verificado, hipótesis, recomendación y acción pendiente.
- Informe de costes y cuota antes de habilitar un proveedor.
- Alertas solo ante fallos importantes, plazos o decisiones requeridas.

## 4. Puertas de seguridad permanentes

1. El propietario conserva la decisión final.
2. Cero gastos, suscripciones, pruebas con facturación o cargos potenciales sin autorización expresa.
3. No publicar, enviar mensajes, contactar, comprar, contratar, postularse ni aceptar compromisos sin autorización específica.
4. No exponer claves, tokens, credenciales ni datos personales.
5. No activar agentes solo por crearlos.
6. No convertir una recomendación generada por IA en una acción sin validación determinista.
7. Si el coste o el permiso no se pueden demostrar, la acción queda bloqueada.

## 5. Orden de implementación recomendado

### Fase 1 — fiable y sin coste externo
- Inventario de capacidades y permisos.
- Pruebas automáticas de cola, planificador, pipeline, subtareas y batch guard.
- Contrato común de tarea y resultado.
- Registro de evidencia y estado de ejecución.
- Informe de salud que no invoque modelos ni consuma APIs.
- Preparación de paquetes de Aula Digital por lotes.

### Fase 2 — memoria robusta
- Exportación validada, recuperación y detección de conflictos.
- Preparar interfaz de sincronización, pero no conectarla hasta aprobar almacenamiento y coste.
- Pruebas de migración de esquema y recuperación.

### Fase 3 — motor duradero
- Prototipo local con checkpoints, reintentos y pausas.
- Evaluar Cloudflare Durable Objects/Workflows con estimación de costes y límites oficiales.
- No crear recursos en cuenta real hasta aprobación.

### Fase 4 — IA y herramientas
- Confirmar primero tier gratuito real y facturación del proyecto.
- Implementar adaptador de proveedor con límites y kill switch.
- Habilitar solo lectura y borradores al inicio.
- Añadir herramientas una a una y con pruebas.

### Fase 5 — equipos y producción supervisada
- Activar solo agentes aprobados y con permisos mínimos.
- Distribuir trabajo interno.
- QA automático.
- Revisión del propietario antes de publicar o contactar.

## 6. Criterios para decir que REGI ha mejorado

- 100% de pruebas críticas de permisos superadas.
- Ninguna tarea externa comienza sin aprobación registrada.
- Ningún agente inactivo recibe asignaciones.
- Ningún proveedor no aprobado recibe llamadas.
- Reanudación desde checkpoint sin duplicar pasos.
- Recuperación de copia probada.
- Cada informe incluye fuentes y distingue incertidumbres.
- Cada ejecución muestra estado real y evidencia verificable.
- Coste real de cada servicio verificado antes de habilitarlo.

## 7. Referencias técnicas oficiales

- Cloudflare Agents runtime: https://developers.cloudflare.com/agents/runtime/
- Cloudflare Agents + Workflows: https://developers.cloudflare.com/agents/concepts/workflows/
- Cloudflare long-running agents: https://developers.cloudflare.com/agents/concepts/agentic-patterns/long-running-agents/
- GitHub Actions workflow runs: https://docs.github.com/en/actions/how-tos/manage-workflow-runs

## 8. Restricciones de este diseño

Este documento no crea infraestructura, no modifica el Worker, no llama a modelos, no cambia el HTML raíz de producción y no activa agentes. Es un plan de ingeniería para construir por etapas y verificar cada resultado.
