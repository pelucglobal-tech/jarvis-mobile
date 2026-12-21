# REGI — Procedimiento seguro de recuperación de memoria en la nube

Estado (17-12-2026): API desplegada y autenticación, Gemini y escritura/lectura reversible de D1 verificados por GitHub Actions. La sesión desde la interfaz del propietario y la recuperación entre dos dispositivos reales siguen pendientes.

## Objetivo

Permitir que el propietario revise una copia de memoria de REGI antes de incorporarla a otro dispositivo, evitando sobrescrituras silenciosas.

## Salvaguardas implementadas

- La descarga autenticada devuelve una instantánea versionada y validada; no escribe en `localStorage`.
- El propietario debe seleccionar expresamente las categorías que quiere copiar.
- Las categorías financieras, credenciales, perfiles de dispositivo y claves de propietario quedan fuera de la instantánea permitida.
- Los datos desconocidos, campos sensibles, valores de categoría incorrectos y copias superiores a 200 KB se rechazan.
- Las subidas se basan en una revisión esperada. Si otra sesión modifica la nube antes de la escritura, el servidor debe rechazar la revisión obsoleta; no se debe reintentar a ciegas.
- Existe una función de preparación de restauración que construye, en memoria, una copia de seguridad local y un plan con las categorías seleccionadas de la nube. Valida ambas copias, rechaza categorías ausentes y no aplica cambios (`writesPerformed: 0`).
- La interfaz solicita confirmación explícita antes de subir y conserva las categorías no seleccionadas.
- La API entrega sesiones temporales de propietario con caducidad máxima de 15 minutos. La clave permanente no debe pegarse en chats, incidencias ni archivos.

## Procedimiento para un dispositivo nuevo

1. Abrir REGI desde el dispositivo nuevo y comprobar que la interfaz publicada corresponde al commit esperado.
2. Iniciar sesión con la clave privada del propietario únicamente en el formulario de REGI. No pegarla en chats, incidencias ni archivos.
3. Descargar la instantánea y revisar la revisión, fecha y categorías mostradas.
4. Comparar manualmente los datos con el dispositivo de origen. Si hay diferencias, detenerse y conservar ambas copias.
5. No aplicar automáticamente una descarga a los datos locales. La versión actual solo presenta la copia para revisión.
6. Si se necesita una copia hacia la nube, seleccionar únicamente las categorías necesarias, revisar la confirmación y subir. Una respuesta de conflicto requiere volver a descargar y revisar antes de decidir.
7. Cerrar la sesión al terminar; la sesión temporal caduca como máximo a los 15 minutos y se elimina al salir de la página.

## Estado de validación y despliegue (17-12-2026)

- GitHub Actions ejecución `50105887494` (run #98), commit `375ca92ff3b56250763b48cfb32da0d3663b0977`: despliegue del Worker `regi-api` completado con Wrangler 4.173.1; todos los pasos finalizaron con éxito.
- Comprobación pública de salud: HTTP 200.
- Ruta de sincronización sin credenciales: HTTP 401, como corresponde.
- El secreto de autenticación del propietario se configuró y la lectura autenticada de producción D1 devolvió HTTP 200 con revisión y esquema válidos.
- La comprobación de configuración Gemini autenticada fue correcta.
- La prueba real de Gemini respondió con texto; el contenido de la respuesta se suprimió de los registros.
- La prueba temporal de escritura/lectura en la categoría no sensible `tasks` fue correcta. El workflow restauró la instantánea original y retiró la marca temporal tras comprobar que la revisión no había cambiado concurrentemente.
- La interfaz `preview/v0835/index.html` contiene el panel «Memoria privada en la nube» y carga los módulos de sesión, sincronización y comparación.
- Esta ejecución demuestra que el backend y las credenciales de servidor funcionan; no demuestra todavía que el propietario haya iniciado sesión desde la interfaz en su móvil ni que la recuperación entre dos dispositivos esté completa.

## Comprobaciones pendientes antes de declarar recuperación multi-dispositivo operativa

- Confirmar desde el móvil del propietario que la página publicada abre correctamente e iniciar sesión en «Memoria privada en la nube» con la clave permanente, introducida únicamente en REGI. No compartir la clave en el chat.
- Validar la lectura y la sesión temporal desde dos dispositivos reales del propietario.
- Probar el conflicto de revisión con dos sesiones/dispositivos.
- Conectar el plan de restauración a una interfaz de revisión del propietario y probar la escritura local con copia de seguridad recuperable, confirmación explícita y rollback; nunca fusionar o sobrescribir datos locales automáticamente.
- Confirmar el despliegue de GitHub Pages para el commit que contiene la versión revisada.

## Límites

La prueba de Gemini confirma que el backend puede procesar una solicitud real; no convierte a REGI en un agente autónomo permanente. El procedimiento no activa agentes autónomos, no publica contenido, no contacta a terceros ni realiza gastos. Los agentes siguen inactivos hasta que se implementen y autoricen por separado. La restauración automática local y la recuperación multi-dispositivo completa siguen pendientes.

## Estado de despliegue más reciente (16-12-2026)

> Esta sección prevalece sobre cualquier estado anterior de despliegue descrito arriba.

- El workflow más reciente de despliegue de REGI API, ejecución GitHub Actions `49659551686` (intento 8; commit `375ca92ff3b56250763b48cfb32da0d3663b0977`), superó las pruebas de cliente de sincronización, snapshots, workflow, API gates y esquema de cola SQLite.
- La migración aditiva de la cola durable D1 falló con `Authentication error [code: 10000]` al llamar a la API de importación D1 de Cloudflare.
- Por ese fallo, en esa ejecución se omitieron el despliegue del Worker, los smoke tests posteriores, la verificación de secretos y la prueba real Gemini + lectura/escritura D1.
- Por tanto, la ejecución anterior exitosa citada en la sección histórica no acredita que el código de este último commit esté desplegado. El estado actual de este intento es **bloqueado por autenticación/permisos del token Cloudflare**; no se debe declarar completada la migración ni el despliegue hasta repetir y verificar el workflow completo.
- Próximo paso: crear un API token de Cloudflare limitado a la cuenta REGI, con permisos mínimos D1 Edit y Workers Scripts Edit, guardarlo directamente como secreto GitHub Actions `CLOUDFLARE_API_TOKEN` y volver a ejecutar el workflow. Nunca pegar el token en el chat, commits, incidencias ni registros.
- Tras un despliegue correcto, verificar health, rechazo 401 sin credenciales, sesión temporal del propietario, lectura/escritura de prueba en una categoría no sensible y restauración de la instantánea original antes de declarar el backend operativo.

Este bloqueo de autenticación no demuestra un defecto en el esquema SQL. Tampoco autoriza a saltarse la migración, desactivar los controles o desplegar parcialmente.

