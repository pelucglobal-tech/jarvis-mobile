# REGI · Plan de aceptación de sincronización Android–PC
**Fecha:** 26-12-2026 · **Estado:** plan de prueba; sincronización no declarada completa.

## Preparación segura
- Usar dos dispositivos del propietario y una sesión/perfil de prueba desechable.
- Crear una copia exportada antes de probar; no usar la única copia.
- Emplear registros ficticios sin nombres, teléfonos, claves ni datos de clientes.
- Confirmar que ambos dispositivos muestran la misma cuenta/identidad de propietario sin copiar tokens entre chats.
- No activar facturación ni proveedores de IA.

## Casos de prueba
| ID | Prueba | Acción | Aprobación |
|---|---|---|---|
| SYNC-01 | Escritura desde Android | Crear registro ficticio con ID único | API confirma persistencia y revisión nueva |
| SYNC-02 | Lectura en PC | Abrir sesión autorizada y solicitar estado | Aparece el mismo ID y contenido |
| SYNC-03 | Escritura desde PC | Modificar campo no sensible | Nueva revisión confirmada |
| SYNC-04 | Lectura en Android | Recargar/actualizar | Se ve la revisión nueva |
| SYNC-05 | Conflicto | Editar el mismo registro en ambos lados | Conflicto explícito; no se pierde silenciosamente una versión |
| SYNC-06 | Reintento | Simular desconexión y reintentar | Operación idempotente; sin duplicados |
| SYNC-07 | Sesión expirada | Repetir lectura sin sesión válida | 401/403; no filtra datos |
| SYNC-08 | Restauración | Importar copia ficticia en perfil aislado | Allowlist, verificación y rollback correctos |
| SYNC-09 | Exportación | Exportar y comprobar archivo | Formato legible; campos sensibles excluidos |
| SYNC-10 | Recuperación | Volver al estado previo de prueba | Integridad comprobada |

## Evidencia a conservar
Fecha/hora, versión app, navegador, sistema operativo, ID ficticio, revisión antes/después, resultado HTTP sin tokens, captura sin información personal y resultado de cada caso.

## Criterios de aceptación
- 10/10 casos aprobados o bloqueos documentados.
- Cero pérdida silenciosa, cero duplicados tras reintento.
- Cero exposición de credenciales o datos privados.
- Backup y restore probados en perfil desechable.
- El propietario confirma Android y PC.

## Bloqueos actuales conocidos
PR #192 continúa abierta; CI sintético no sustituye prueba de navegador real. La aceptación Android-PC requiere ambos dispositivos. No se debe cambiar `backup_restore_verified` ni afirmar sync completa hasta cerrar las pruebas.
