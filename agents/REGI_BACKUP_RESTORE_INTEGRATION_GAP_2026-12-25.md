# REGI — Auditoría de integración de backup y restauración

**Fecha:** 25 de diciembre de 2026  
**Estado:** hallazgo confirmado por inspección estática del código; integración de restauración pendiente.  
**Coste:** 0 € · **Datos reales modificados:** ninguno.

## Hallazgo

Se inspeccionaron estos archivos de la rama `main`:

- `preview/v0835/regi-cloud-sync-snapshot.js` — SHA `960aba8ee2a5b3d325c007bd27fc8e7786b9f9be`.
- `preview/v0835/test-regi-cloud-sync-snapshot.js` — SHA `f192b2fdf884f75c6f176138f7763e4baf1cea06`.
- `preview/v0835/regi-cloud-sync-ui.js` — SHA `7fd2e967da7d50c2c9bc3b779980892134ac748d`.
- `preview/v0835/index.html` (rama `main`).

### Lo que sí está implementado

1. El módulo snapshot permite construir y validar copias de categorías permitidas.
2. El helper `restoreSnapshot` exige confirmación literal, allowlist exacta y selección coincidente.
3. Hace snapshot previo de los valores seleccionados y trata de revertir escrituras parciales.
4. El test aislado cubre confirmación, selección exacta, restauración selectiva, datos sensibles, rollback y fallo del rollback.
5. La UI de sincronización añade un selector de archivo y un botón **Verificar copia seleccionada**. Esa ruta valida el archivo, pero no restaura los datos.

### Lo que sigue sin estar integrado

- En `regi-cloud-sync-ui.js` no se encontró una llamada a `restoreSnapshot`; la interfaz de nube permite exportar y verificar, no aplicar esa copia.
- El importador principal `importBackup()` de `index.html` es una ruta distinta: valida categorías y preferencias, pide confirmación y escribe en localStorage.
- En el bloque de rollback de `importBackup()`, los errores al restaurar valores previos se capturan y se ignoran. Por tanto, la interfaz no puede asegurar que el rollback haya tenido éxito si el almacenamiento vuelve a fallar.
- No se ha ejecutado una aceptación en perfil de navegador aislado con la UI real.

## Decisión de calidad

**No marcar `backup_restore_verified` como PASS.** Las 15 pruebas del helper aislado son válidas para ese módulo, pero no prueban la ruta de importación usada por la interfaz ni la restauración real del navegador.

## Plan de cierre, en orden seguro

1. Definir un único contrato de backup versionado para la UI principal y la UI de sincronización; no mezclar formatos silenciosamente.
2. Extraer la aplicación de copia local a un módulo pequeño y comprobable: validar el archivo completo antes de escribir, allowlist explícita de datos y preferencias, excluir token y perfil del dispositivo.
3. Antes de escribir, guardar un snapshot de todas las claves que se van a reemplazar y verificar que se puede leer.
4. Si falla una escritura, intentar rollback y verificar cada clave restaurada. Si rollback falla, mostrar un estado crítico explícito y no afirmar que los datos anteriores se conservaron.
5. Añadir pruebas deterministas para formato inválido, categoría desconocida, preferencias no permitidas, token/perfil, escritura parcial, rollback correcto, rollback fallido y restauración selectiva.
6. Ejecutar integración en un perfil de navegador desechable con datos ficticios; comparar antes/después y confirmar que las categorías no seleccionadas permanecen intactas.
7. Solo después de revisión de calidad, registrar evidencia reproducible y reconsiderar el gate.

## Límites

- No ejecutar pruebas de restauración sobre el perfil real del propietario.
- No cambiar datos reales ni habilitar restauración desde la UI en esta fase.
- No marcar el gate como superado por pruebas unitarias del helper.
- No se requiere facturación, servicios externos ni inferencia IA.
