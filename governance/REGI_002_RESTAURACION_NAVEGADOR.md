# REGI-002 — Aceptación de restauración real en navegador aislado

Fecha: 31-12-2026. Responsable: ChatGPT. Departamentos: D31, D38, D33. Base candidata: `676f55dda3e80b06d4432822188b8e77665a74c8`, PR #202. Rama separada `work/chatgpt/REGI-002`. No se modifica la aplicación, la rama candidata, `main`, infraestructura ni datos reales. Presupuesto autorizado: 0 €.

## Resultado verificado: 10/10 fases en Chromium real

**VERIFICADO en la candidata aislada**, no en producción. [CI final 52933194678](https://github.com/pelucglobal-tech/jarvis-mobile/actions/runs/52933194678), [job 163880808777](https://github.com/pelucglobal-tech/jarvis-mobile/actions/runs/52933194678/job/163880808777). Conclusión GitHub: success. SHA ejecutado [96004ef24fe7502e4c86ed44eb781f6ca3ee5d12](https://github.com/pelucglobal-tech/jarvis-mobile/commit/96004ef24fe7502e4c86ed44eb781f6ca3ee5d12), Chromium 151.0.7922.34, Playwright 1.62.0. Log leído a las 08:42 UTC del 31/12/2026; fases entre 08:41:32 y 08:41:45 UTC.

| Fase | Acreditación real |
|---|---|
| 01 | Dos contextos Chromium aislados con identidades distintas, PC y emulación móvil. |
| 02 | Tareas, memoria, ajustes de voz y cadenas de sesión ficticias independientes creadas con la UI. |
| 03 | Descarga JSON real esquema 7 incluye tarea, memoria y voz; excluye los tokens ficticios. |
| 04 | Primera importación descarga respaldo del destino y muestra aviso; conserva tarea/memoria/voz/perfil. |
| 05 | Cancelar confirmación real preserva datos y token de la pestaña. |
| 06 | Reintento exige un segundo respaldo real antes de restaurar. |
| 07 | Confirmación y alerta de restauración recargan la app; contenido del origen restaurado, perfil destino intacto; clave de pestaña expira al recargar como documentado. |
| 08 | Segunda recarga conserva datos en localStorage y UI visible, origen sin cambios. |
| 09 | Transferencia manual de retorno de contexto móvil emulado a escritorio preserva identidad de origen. |
| 10 | Cero errores de página JavaScript no capturados en el flujo. |

Salida exacta del resumen de la prueba (no datos de cuenta):

```json
{"passed": 10, "failed": 0, "chromium": "151.0.7922.34", "network_requests_blocked": 0, "external_requests_allowed": 0, "physical_android_pc": false, "cloud_sync": false, "live_inference": false}
```

Durante el test la aplicación no intentó tráfico externo; las rutas externas se hubieran abortado. El runner solo descargó el runtime Playwright/navegador necesario para la ejecución. El flujo no llama a la API de REGI, no accede a D1, no usa cuentas ni modelos.

### Historial de prueba y límites

- Se obtuvieron 41 archivos de interfaz del SHA candidato por GitHub; los 41 blobs descargados localmente coincidieron byte por byte con sus SHA Git. Playwright local se importó correctamente; Chromium local no arrancó porque `/usr/lib/chromium/chromium` no estaba presente (wrapper sin ejecutable). Se cambió a runner estándar público de GitHub, no a producción.
- [Run 52932716373](https://github.com/pelucglobal-tech/jarvis-mobile/actions/runs/52932716373), 2 fases PASS: el harness usaba selector ambiguo de dos botones de exportación; se corrigió limitarlo a Seguridad.
- [Run 52932882974](https://github.com/pelucglobal-tech/jarvis-mobile/actions/runs/52932882974), 4 fases PASS: el harness inspeccionaba el diálogo antes de terminar el FileReader asíncrono; se añadió espera explícita de confirmación.
- [Run 52933028984](https://github.com/pelucglobal-tech/jarvis-mobile/actions/runs/52933028984), 3 fases PASS: se confirmó la misma carrera de tiempo también para el aviso inicial después de la descarga; se añadió espera explícita simultánea de descarga y aviso.
- El cuarto run terminó success con las 10 fases. Los tres fallos previos fueron del harness (selección/esperas), no se modificó la app. El helper Python para resolver la ruta de Chromium mostró un aviso de cierre de conexión Playwright y checkout@v4 mostró aviso de Node 20; el test posterior completó con navegador real, cero errores de página y exit code 0; no se atribuyen esos avisos a la app.
- Acredita recuperación real de navegador aislado, persistencia y traslado manual de ida/vuelta para datos ficticios. No acredita reinicio del proceso del navegador, dispositivo Android 9 físico, aceptación PC físico, instalación/voz de hardware, funcionamiento offline con service worker, sincronización cloud ni cuota/inferencia real. No cerrar REGI-003 ni gates de nube/autonomía por este resultado. Nexo debe revisar y registrar solo la evidencia de restauración aislada en el ledger según política; el resto permanece pendiente.
- Se usó exclusivamente el runner estándar de repositorio público, sin coste adicional autorizado ni cambios de plan; no se certifica factura de cuenta. No se abre PR ni se fusiona/despliega desde esta rama.

## Entregables ejecutables

- [`scripts/qa_regi002_browser_restore.py`](../scripts/qa_regi002_browser_restore.py): prueba automatizada de navegador Chromium real con dos contextos desechables distintos, viewport de PC y emulación móvil Pixel 5. Usa la interfaz real del candidato (`preview/v0835/index.html`) y no sustituye sus funciones por mocks. Los datos y las cadenas de clave son ficticios; no hay proveedor de IA, cuenta ni credencial de producción. El servidor escucha en loopback con puerto efímero y las rutas del navegador solo admiten esa misma dirección. Service workers bloqueados para evitar cachés ajenas a esta prueba. No prueba service worker/PWA offline.
- [`.github/workflows/regi002-isolated-browser-qa.yml`](../.github/workflows/regi002-isolated-browser-qa.yml): CI de un solo frente, `push` exclusivo de la rama y archivos especificados, permiso contents:read, ubuntu-latest estándar, timeout 10 minutos, Playwright fijado a 1.62.0, sin secretos, sin checkout persistente, sin publicación de artefactos ni despliegue. El navegador se instala en el runner; no se envían consultas de IA.

## Reproducción local (checkout aislado)

Con Chromium y Python Playwright ya instalados:

```sh
python scripts/qa_regi002_browser_restore.py --root . --chromium /usr/bin/chromium
```

La prueba crea un servidor temporal, descarga y carga archivos JSON reales, los verifica y limpia automáticamente; no requiere introducir ninguna clave del propietario. Cada `PASS` representa una fase completa del flujo real. La interfaz previa a la restauración registra la exportación de seguridad (actividad/fecha de copia) por diseño, por lo que la cancelación comprueba únicamente que no se cambian tarea, memoria, preferencias, identidad y clave de sesión ficticia.

## Aceptación física Android–PC, separada (REGI-003)

No probar con el perfil ni datos de producción. Usar una vista candidata aislada autorizada, con datos ficticios; si no está accesible en ambos dispositivos, mantener esta fase bloqueada. El propietario conserva control de la ejecución física; no enviar archivos de copia reales a servicios externos.

| Paso | Operación | Resultado esperado |
|---|---|---|
| 1 | En PC en perfil nuevo de navegador, abrir la vista candidata aislada; anotar versión y asignar nombre ficticio `QA-PC`. En Android 9 físico, perfil/navegador separado, abrir la misma candidata y nombrar `QA-ANDROID`. | Dos identificadores locales distintos. No iniciar sesión en nube. |
| 2 | En cada dispositivo crear una tarea y una nota de memoria identificables como prueba, y seleccionar dos perfiles de voz diferentes. | Ambos conjuntos locales son distinguibles. No usar datos personales. |
| 3 | En PC, Seguridad → Descargar copia de seguridad; conservar el JSON en carpeta privada temporal. | JSON abre correctamente, contiene tarea, memoria y preferencias; no guarda clave privada. |
| 4 | Transferir solo ese archivo ficticio mediante un canal local y privado entre dispositivos (p. ej. USB), sin subirlo a servicios externos. En Android, elegirlo en Seguridad → Importar copia. | La primera pulsación descarga copia propia del destino. Comprobar archivo real en Descargas antes de continuar. |
| 5 | Repetir y cancelar diálogo. Comprobar datos, preferencias e identificador Android anteriores, y la copia de seguridad. | No se reemplaza contenido; la actividad de descarga puede registrarse. |
| 6 | Repetir proceso completo: nueva copia de seguridad, verificar descarga, confirmar segunda pulsación. | Se restaura contenido del PC y se conserva la identidad Android; recarga; la clave de sesión debe reintroducirse solo si se requiere posteriormente. No activar IA. |
| 7 | Recargar y cerrar/reabrir la vista de prueba. Verificar lista de tareas, memoria y voz; realizar exportación de retorno a PC, con una segunda nota ficticia. | Contenido importado y persistente, perfiles distintos; retorno manual funcional. |
| 8 | En Android y PC revisar instalación PWA, micrófono, voz española, sede/fluidez y caché sin red en una ronda separada autorizada. | Registrar cada resultado real o incompatibilidad con versión de Chrome/Android; no inferirlos del test automatizado. |
| 9 | Conservar únicamente un registro de PASS/FAIL, fecha, versiones y modelo de dispositivo sin identificadores privados; eliminar al terminar los perfiles/archivos ficticios creados para la prueba si el propietario autoriza. | No publicación ni cambios en producción. |

**Interpretación:** incluso si pasa el navegador, este mecanismo es una exportación/importación manual; no es sincronización cloud bidireccional, conciliación concurrente ni PWA instalada. Ninguna puerta de autonomía debe marcarse activa por la mera existencia del script o del CI. Nexo integrará evidencia solo tras comprobar el resultado, y REGI-003 permanece pendiente de propietario/dispositivos físicos. No se toca el ledger de autonomía ni se ejecutan inferencias.
