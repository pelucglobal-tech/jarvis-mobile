# REGI — Plan de prueba de copia y restauración
**Estado:** procedimiento preparado; no ejecutado sobre datos reales.
**Objetivo:** comprobar que una copia local puede recuperarse sin exponer credenciales ni sobrescribir datos accidentalmente.

## Límites de seguridad
- Trabajar únicamente con datos ficticios o una copia de prueba creada expresamente.
- No pedir, mostrar, registrar ni copiar tokens, claves API, contraseñas, cookies o datos bancarios.
- No importar una copia sobre el perfil real del propietario durante una prueba.
- No sincronizar con servicios externos ni crear recursos Cloudflare.
- La restauración siempre requiere confirmación explícita del propietario.
- Si no se puede aislar el perfil de prueba, detener la prueba.

## Preparación
1. Confirmar la versión del esquema de exportación e importación.
2. Revisar la lista permitida de categorías y ajustes exportables.
3. Confirmar que el token del propietario y el perfil privado del dispositivo quedan excluidos.
4. Crear un conjunto ficticio con una tarea, un departamento, un agente y una nota de conocimiento sin datos personales.
5. Exportar el conjunto ficticio a un archivo JSON de prueba.

## Pruebas necesarias
| ID | Prueba | Resultado esperado |
|---|---|---|
| BK-01 | Exportar datos ficticios | JSON válido con versión de esquema |
| BK-02 | Revisar campos sensibles | Ninguna clave, token o perfil de dispositivo |
| BK-03 | Importar en perfil aislado | Se recuperan solo categorías permitidas |
| BK-04 | Importar versión anterior compatible | Migración controlada o rechazo claro |
| BK-05 | JSON malformado | Rechazo sin cambios parciales |
| BK-06 | Categoría o ajuste no permitido | Rechazo o descarte seguro según contrato documentado |
| BK-07 | Simular fallo durante importación | Rollback completo |
| BK-08 | Cancelar confirmación | No se modifica ningún dato |
| BK-09 | Repetir importación | Resultado determinista, sin duplicados inesperados |

## Evidencias que debe guardar el informe
- Fecha y versión de la aplicación.
- Versión de esquema.
- Pruebas realizadas y resultado PASS/FAIL.
- Número de categorías restauradas, nunca sus datos sensibles.
- Confirmación de exclusión de secretos.
- Incidencias y pasos para reproducirlas.

## Criterio de aceptación
No declarar la recuperación fiable hasta que todas las pruebas aplicables pasen en un perfil aislado, sin tocar datos reales. Si una prueba falla, conservar la copia original, detener la importación y documentar el error.

## Estado actual
La vista previa de REGI dispone de exportación/importación JSON con validación y rollback según la revisión de código previa. Este documento no demuestra que la restauración se haya probado. La ejecución queda pendiente de un entorno aislado y de verificación técnica.
