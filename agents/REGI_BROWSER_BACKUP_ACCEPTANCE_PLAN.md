# REGI — Plan de aceptación de restauración en navegador desechable

**Estado:** VERIFICADO en Chromium aislado (15/15, 31/12/2026); no producción ni dispositivos físicos.
**Aplicación:** candidata v0.8.76, SHA 11eea96c6c6bba169e845e94478d6251ef112eca, sin desplegar producción. Integra la línea de restauración previa.
**Datos:** únicamente JSON ficticio. Nunca usar el perfil personal ni una copia real del propietario.

## Condición previa

No realizar la prueba sobre producción. Servir exactamente el SHA candidato revisado en entorno temporal, con los archivos:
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

## Resultado y límites (31/12/2026)

- [REGI-002, ChatGPT: 10/10 fases](https://github.com/pelucglobal-tech/jarvis-mobile/actions/runs/52933194678) en candidato anterior, incluido traslado manual de ida y vuelta.
- [REGI-016, Nexo: 15/15 fases y CI correcto](https://github.com/pelucglobal-tech/jarvis-mobile/actions/runs/52934016867/job/163883554429) en v0.8.76: conserva las fases previas y añade schema ausente/no válido/futuro, campos sensibles anidados, fallo parcial y escritura silenciosa con rollback verificado, y rollback no verificable con aviso crítico y sin recarga. Chromium 151.0.7922.34, datos ficticios, cero solicitudes externas de la app y cero errores de página.
- Reproducir con el harness `scripts/qa_regi002_browser_restore.py` y Chromium/Playwright en entorno aislado. No usar perfil personal.
- Solo `backup_restore_verified` acreditado en candidata. Cuota de cuenta, inferencia real y aceptación física Android-PC permanecen bloqueadas. No se prueba D1, sincronización cloud ni funcionamiento offline de service worker.
- No fusionar a main ni desplegar automáticamente al completar pruebas.
