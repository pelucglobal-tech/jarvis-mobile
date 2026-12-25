# REGI — Plan de aceptación de restauración en navegador desechable

**Estado:** preparado; no ejecutado.  
**Aplicación:** PR #183 + PR #184 (borradores; aún no desplegados).  
**Datos:** únicamente JSON ficticio. Nunca usar el perfil personal ni una copia real del propietario.

## Condición previa

No realizar la prueba sobre producción. Antes debe existir un entorno temporal que sirva exactamente el SHA revisado de PR #183, con los archivos:
- `preview/v0835/index.html`
- `preview/v0835/regi-backup-transaction.js`
- `preview/v0835/sw.js`

Bloquear service workers/caché previa o utilizar un perfil temporal vacío para evitar mezclar versiones.

## Casos de aceptación

1. **Perfil limpio:** confirmar que no existen datos REGI ni perfil personal; crear un perfil temporal de navegador.
2. **Copia válida:** cargar un JSON sintético schema 7 con una categoría ficticia y una preferencia permitida.
3. **Confirmación cancelada:** seleccionar el JSON, pulsar Importar y cancelar; comprobar que no cambia ninguna clave ni se recarga la página.
4. **Confirmación aceptada:** repetir con aceptación; comprobar los valores importados, que el perfil de dispositivo no cambia y que las claves no seleccionadas siguen intactas.
5. **Schema inválido/futuro:** probar schema ausente, no entero y versión 8; cada caso debe fallar antes de escribir.
6. **Clave sensible anidada:** incluir una propiedad ficticia `apiKey` o `token` en los datos; debe bloquearse antes de escribir.
7. **Fallo de escritura:** inyectar un almacenamiento de prueba que falle en la segunda escritura; verificar que todas las claves vuelven a sus valores previos.
8. **Escritura silenciosa:** inyectar una escritura que no almacene el valor solicitado; debe detectarse y revertirse.
9. **Rollback no verificable:** simular que falla también la reversión; mostrar el error crítico y no recargar.
10. **Cierre y limpieza:** guardar logs sin datos sensibles, cerrar el perfil temporal y eliminar únicamente el perfil temporal de prueba.

## Evidencia PASS

- SHA exacto servido y versión de PWA.
- Resultado de cada caso.
- Valores sintéticos antes/después.
- Confirmación de que el perfil de dispositivo y claves no seleccionadas no cambiaron.
- En los fallos, rollback comprobado o error crítico fail-closed.
- No se tocó producción ni el perfil personal.

## Bloqueos actuales

- PR #183 y #184 siguen en borrador y no están desplegados.
- Las pruebas actuales (23/23, 146/146 y harness VM) no equivalen a aceptación en navegador real.
- No se debe cambiar `backup_restore_verified` a true hasta completar este plan en un perfil desechable real.
- No fusionar ni desplegar automáticamente al completar pruebas.
