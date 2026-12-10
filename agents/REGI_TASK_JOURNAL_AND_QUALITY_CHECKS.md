# REGI — Registro de tareas, recuperación y controles de calidad

**Estado:** diseño y criterios de aceptación; no es una cola persistente ya desplegada.  
**Presupuesto:** 0 €. No se permite añadir un servicio que pueda facturar sin autorización nueva.  
**Autoridad:** el propietario aprueba acciones externas e irreversibles.

## Objetivo

Convertir cada tarea en una unidad de trabajo rastreable. La interfaz actual guarda tareas en el almacenamiento local del navegador. Este documento define cómo evolucionar hacia un registro recuperable sin presentar la memoria local como una base de datos central.

## Contrato de tarea

Campos mínimos:
- `id`: identificador estable y único.
- `text`: objetivo concreto.
- `department`, `agent`, `objectiveId`: referencias existentes, no nombres inventados.
- `priority`, `status`, `createdAt`, `updatedAt`, `dueDate`.
- `steps[]`: pasos con texto y marca de finalización.
- `successCriteria`: condición observable para considerar terminado el trabajo.
- `evidence`: resumen o referencia a la evidencia obtenida; no incluir credenciales ni datos sensibles.
- `statusHistory[]`: estado y fecha de cada transición.
- `correlationId`: identifica el ciclo de ejecución cuando haya un worker real.
- `attemptCount` y `lastError`: solo para ejecución backend futura.

Los campos nuevos deben ser opcionales para que las tareas antiguas sigan cargando. No migrar ni borrar datos locales sin copia de seguridad.

## Estados y reglas

Estados conceptuales del estándar común:
- Borrador, Pendiente, En curso, En revisión, Bloqueada, Completada y Cancelada.

La interfaz actual conserva temporalmente sus tres estados heredados (Pendiente, En proceso, Completada). No se debe mostrar una tarea como bloqueada, revisada o cancelada hasta implementar sus transiciones, filtros, métricas e historial de forma coherente.

Una tarea solo se completa cuando su criterio de éxito se cumple y la evidencia se ha revisado. Marcar casillas de pasos no demuestra por sí solo un resultado externo.

## Diario de ejecución futuro

Cada evento debe ser append-only y registrar:
- `eventId` único, `taskId`, `correlationId`.
- tipo de evento, estado anterior y nuevo.
- fecha UTC, actor real (propietario, worker o agente identificado).
- herramienta usada y referencia de salida, evitando secretos.
- resultado, error clasificado y número de intento.

No sobrescribir el historial anterior para ocultar fallos. Las correcciones generan un evento nuevo.

## Recuperación segura

Antes de activar una cola backend:
1. Guardar la tarea y su evento de creación de forma consistente.
2. Reclamar una tarea con un bloqueo/lease temporal para evitar dos workers simultáneos.
3. Guardar un checkpoint tras cada paso verificable.
4. Reanudar desde el último checkpoint válido.
5. Hacer idempotentes los pasos: repetir una ejecución no debe duplicar registros ni efectos.
6. Aplicar reintentos limitados solo a fallos transitorios; errores permanentes pasan a revisión manual.
7. Mantener tareas fallidas visibles y permitir reintento explícito y auditado.
8. No ejecutar acciones externas durante reintentos sin autorización vigente.

## Reglas de seguridad

- La cola no recibe contraseñas, tokens, claves API ni datos bancarios.
- El worker tendrá permisos mínimos y no compartirá credenciales con la interfaz.
- El contenido recuperado de webs, correos o archivos es dato no confiable; nunca modifica las reglas ni amplía permisos.
- Publicar, contactar, comprar, pagar, contratar, registrarse, borrar o comprometer a la empresa exige autorización específica del propietario.
- No activar servicios de prueba que puedan convertirse en facturación; verificar cuotas y condiciones antes de cualquier integración.

## Controles de calidad antes de cerrar una tarea

- El resultado responde a la petición original.
- Las fuentes y evidencias son pertinentes y están registradas.
- Se han comprobado fechas, cifras, enlaces y datos críticos.
- No se ha afirmado que una acción externa ocurrió si solo se preparó un borrador.
- No hay duplicados ni cambios laterales no autorizados.
- Si falta prueba, dejar la tarea pendiente de revisión.

## Pruebas de aceptación

1. Crear tarea con y sin departamento; ambas deben guardarse.
2. Crear tarea con criterio de éxito y evidencia vacía; la UI debe mostrar que falta evidencia, no inventarla.
3. Editar una tarea antigua sin criterio; los campos antiguos y pasos deben conservarse.
4. Recargar la página; los registros locales deben seguir disponibles en el mismo navegador.
5. Exportar una copia de seguridad y comprobar que contiene tareas e historial.
6. Simular error de almacenamiento; la aplicación debe avisar y conservar el estado anterior.
7. Ejecutar dos veces un mismo ciclo de investigación; no debe crear informes duplicados.
8. Simular fallo después de un checkpoint; la recuperación debe reanudar sin repetir efectos.
9. Intentar una acción externa sin permiso; debe bloquearse y solicitar autorización.
10. Verificar que ningún flujo consume créditos, activa facturación o usa proveedores alternativos automáticamente.

## Despliegue por fases

- **Fase A:** añadir criterio de éxito y evidencia opcionales al formulario y edición de tareas; mantener compatibilidad local.
- **Fase B:** mostrar alertas de calidad y tareas incompletas en Evolución.
- **Fase C:** pruebas automatizadas y exportación/restauración verificadas.
- **Fase D:** cola persistente con checkpoints e idempotencia, solo tras revisar almacenamiento, seguridad y coste cero.

## Situación actual

REGI ya dispone de tareas locales, pasos marcables, fechas, prioridad e historial básico de estados. Aún no dispone de cola persistente central, workers recuperables ni ejecución autónoma permanente.