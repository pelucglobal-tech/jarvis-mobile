# REGI — Matriz de preparación para autonomía supervisada
**Fecha:** 2026-12-11  
**Estado:** plan operativo; no activa por sí mismo nuevos horarios, servicios ni permisos.

## Objetivo
Que REGI pueda preparar trabajo útil sin que el propietario tenga que estar conectado, manteniendo el control del propietario, la trazabilidad y el presupuesto inicial de 0 €.

## Capacidades y estado real

| Capacidad | Estado actual | Qué falta |
|---|---|---|
| Guardar tareas, conocimiento y decisiones localmente | Disponible en la vista previa v0.8.35 | Verificar publicación de cambios y probar restauración en dispositivo |
| Exportar e importar copia JSON | Implementado en la vista previa | Prueba manual en móvil y conservar copia externa segura |
| Recopilar metadatos de vídeos oficiales | Script y workflow manual preparados | Ejecutar workflow y revisar artefacto |
| Revisar materiales de Aula Digital | QA estático y workflow manual preparados | Ejecutar QA |
| Investigar oportunidades con Gemini | Workflow manual | Confirmar nivel de facturación y cuota antes de ejecutar |
| Trabajar en segundo plano con horario | No activo | Aprobación expresa y flujo no facturable verificado |
| Coordinar agentes independientes | No implementado como agentes autónomos persistentes | Diseñar cola, asignación, estado, bloqueos y registro |
| Sincronizar memoria entre dispositivos | No disponible | Backend autenticado, almacenamiento y reglas de recuperación |
| Generar y exportar MP4 | No verificado | Ordenador, motor local y prueba de render |
| Publicar, contactar o gastar | Bloqueado por política | Solo autorización expresa para cada acción |

## Qué puede preparar REGI sin pedir permiso cada vez
- Revisar y organizar archivos del repositorio dentro de las rutas de desarrollo autorizadas.
- Crear borradores, guiones, informes, listas de tareas y propuestas internas.
- Analizar materiales que ya están autorizados y registrar sus fuentes.
- Ejecutar comprobaciones locales o de solo lectura que no usen IA de pago ni creen servicios.
- Señalar fallos, riesgos, dependencias y decisiones que necesita el propietario.
- Preparar una cola de trabajo priorizada para la siguiente sesión.

## Qué permanece bloqueado
- Gastos, compras, suscripciones, tarjetas, créditos, cuotas de pago y servicios con overage.
- Envíos, publicaciones, mensajes, contacto con terceros y compartir datos.
- Solicitudes de empleo, registros de cuentas, aceptación de términos y compromisos.
- Crear recursos Cloudflare, bases de datos, secretos o nuevos proveedores.
- Ejecutar el workflow Gemini mientras no esté confirmado el coste cero.
- Cambiar `index.html` raíz o desplegar el Worker sin autorización expresa.

## Arquitectura mínima para autonomía real
1. **Cola persistente:** tareas con ID, prioridad, fecha, estado, propietario y dependencias.
2. **Planificador:** selecciona solo tareas de la lista permitida y respeta límites de ejecución.
3. **Ejecutor aislado:** permisos mínimos, sin secretos cuando no sean imprescindibles y sin acceso a acciones externas.
4. **Registro de actividad:** inicio, fin, resultado, fuentes, errores y consumo estimado.
5. **Memoria controlada:** separar memoria de trabajo, conocimiento verificado y decisiones del propietario.
6. **Puerta de autorización:** cualquier acción externa o con coste queda en espera hasta aprobación.
7. **Recuperación:** exportación, copia de seguridad, validación y restauración probada.

## Hitos propuestos
- **Hito 1 — Fiabilidad local:** probar copia y restauración, QA de contenido y registro de errores.
- **Hito 2 — Trabajo sin IA:** tareas de lectura, clasificación, informes y validaciones en workflows sin secretos.
- **Hito 3 — Memoria sincronizada:** solo después de aprobar almacenamiento, seguridad y coste.
- **Hito 4 — IA supervisada:** verificar nivel gratuito real, límites y facturación antes de reactivar análisis Gemini.
- **Hito 5 — Agentes:** crear agentes como tareas especializadas con permisos acotados, no como identidades con autoridad independiente.

## Criterio de autonomía
REGI puede trabajar sola en tareas internas, reversibles y previamente autorizadas. No puede decidir que una acción externa, irreversible o con coste queda autorizada por el mero hecho de formar parte de un objetivo general.
