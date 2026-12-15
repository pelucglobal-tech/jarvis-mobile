# REGI — Procedimiento seguro de recuperación de memoria en la nube

Estado: sincronización autenticada y API desplegada; recuperación real entre dos dispositivos todavía no validada.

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

## Estado de validación y despliegue (15-12-2026)

- GitHub Actions ejecución `49636800675`: despliegue del Worker `regi-api` completado con Wrangler 4.173.1.
- Comprobación pública de salud: HTTP 200.
- Ruta de sincronización sin credenciales: HTTP 401, como corresponde.
- Autenticación de propietario y lectura autenticada de D1: correctas.
- Comprobación de configuración Gemini: correcta; una conversación real de prueba respondió correctamente. El texto de respuesta se suprimió de los registros.
- Prueba temporal de escritura y lectura en la categoría no sensible `tasks`: correcta. La marca temporal se retiró y se restauró la instantánea original al confirmar que la revisión no había cambiado concurrentemente.
- Suite combinada: 90 pruebas correctas y 0 fallidas.
- La ejecución no demuestra todavía que la interfaz haya sido probada por el propietario en su móvil ni que la recuperación entre dos dispositivos esté completa.

## Comprobaciones pendientes antes de declarar recuperación multi-dispositivo operativa

- Confirmar desde el móvil del propietario que la página publicada abre correctamente, que la sesión de propietario se emite y que la comprobación Gemini funciona. No compartir la clave en el chat.
- Validar la lectura y la sesión temporal desde dos dispositivos reales del propietario.
- Probar el conflicto de revisión con dos sesiones/dispositivos.
- Conectar el plan de restauración a una interfaz de revisión del propietario y probar la escritura local con copia de seguridad recuperable, confirmación explícita y rollback; nunca fusionar o sobrescribir datos locales automáticamente.
- Confirmar el despliegue de GitHub Pages para el commit que contiene la versión revisada.

## Límites

La prueba de Gemini confirma que el backend puede procesar una solicitud real; no convierte a REGI en un agente autónomo permanente. El procedimiento no activa agentes autónomos, no publica contenido, no contacta a terceros ni realiza gastos. Los agentes siguen inactivos hasta que se implementen y autoricen por separado. La restauración automática local y la recuperación multi-dispositivo completa siguen pendientes.
