# REGI — Procedimiento seguro de recuperación de memoria en la nube

Estado: procedimiento documentado; recuperación real entre dispositivos todavía no validada.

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

## Procedimiento para un dispositivo nuevo

1. Abrir REGI desde el dispositivo nuevo y comprobar que la interfaz publicada corresponde al commit esperado.
2. Iniciar sesión con la clave privada del propietario únicamente en el formulario de REGI. No pegarla en chats, incidencias ni archivos.
3. Descargar la instantánea y revisar la revisión, fecha y categorías mostradas.
4. Comparar manualmente los datos con el dispositivo de origen. Si hay diferencias, detenerse y conservar ambas copias.
5. No aplicar automáticamente una descarga a los datos locales. La versión actual solo presenta la copia para revisión.
6. Si se necesita una copia hacia la nube, seleccionar únicamente las categorías necesarias, revisar la confirmación y subir. Una respuesta de conflicto requiere volver a descargar y revisar antes de decidir.
7. Cerrar la sesión al terminar; la sesión temporal caduca como máximo a los 15 minutos y se elimina al salir de la página.

## Estado de validación y despliegue (15-12-2026)

- La suite combinada de sincronización/API ejecutó 87 pruebas: 87 correctas y 0 fallidas en la ejecución de GitHub Actions 49612730566, antes del paso de despliegue.
- El despliegue del Worker no se completó: Cloudflare devolvió el error API `10013` al crear la nueva implementación de `regi-api`. Por ello, el código del Worker en el repositorio no debe considerarse publicado. El flujo detuvo los pasos posteriores de comprobación de salud, secretos y lectura autenticada D1.
- GitHub Pages sí publicó el procedimiento actualizado en la ejecución 49613182016. Esto no implica que el Worker se haya actualizado.

## Comprobaciones pendientes antes de declarar recuperación multi-dispositivo operativa

- Validar la lectura y la sesión temporal desde dos dispositivos reales del propietario.
- Con autorización expresa, probar una escritura real de una categoría de prueba no sensible y comprobar su revisión en D1.
- Probar el conflicto de revisión con dos sesiones/dispositivos.
- Conectar el plan de restauración a una interfaz de revisión del propietario y probar la escritura local con copia de seguridad recuperable, confirmación explícita y rollback; nunca fusionar o sobrescribir datos locales automáticamente.
- Confirmar el despliegue de GitHub Pages para el commit que contiene la versión revisada.

## Límites

Este procedimiento no activa agentes autónomos, no llama a Gemini, no publica contenido, no contacta a terceros ni realiza gastos. Una prueba unitaria o una lectura autenticada no equivale a una escritura real ni a una recuperación multi-dispositivo validada.
