# REGI — Aceptación manual Android-PC y continuidad de copias

**Estado:** procedimiento preparado; aceptación real pendiente.  
**Coste:** 0 €. **Acciones externas:** ninguna. **Datos de prueba:** únicamente ficticios y no sensibles.

## 1. Sincronización Android-PC (lectura)

1. En PC, abrir la URL oficial de REGI y comprobar que la página carga sin errores.
2. En la sección de memoria/nube, iniciar sesión con la clave permanente solo en el campo privado de REGI. No copiarla a chats, capturas ni documentos.
3. Pulsar **Actualizar nube** y anotar la revisión mostrada.
4. En Android, abrir REGI en el navegador/app y repetir el inicio de sesión de forma independiente. Las sesiones son por dispositivo/pestaña.
5. Pulsar **Actualizar nube**. La revisión debe coincidir con la de PC.
6. En ambos dispositivos, usar **Comparar memoria local y nube**. La comparación debe ser de solo lectura y no debe aplicar registros automáticamente.
7. Cerrar y volver a abrir cada dispositivo. Verificar que la sesión temporal se recupera o solicita login sin exponer la clave permanente.

**PASS de lectura:** ambos dispositivos muestran la misma revisión; las dos sesiones se autentican independientemente; no aparecen errores; ninguna descarga modifica el almacenamiento local.

## 2. Sincronización Android-PC (escritura controlada)

> Solo realizar después del PASS de lectura y tras guardar una copia local. La subida reemplaza por completo las categorías seleccionadas; no seleccionar varias categorías para esta prueba.

1. En el dispositivo de prueba, descargar una copia local de la categoría de prueba elegida.
2. Crear un único registro ficticio con identificador REGI-SYNC-ACCEPTANCE-YYYYMMDD; no incluir datos personales.
3. Seleccionar exclusivamente esa categoría y revisar la vista previa.
4. Confirmar la subida solo si la pantalla indica claramente la categoría y el propietario acepta el reemplazo completo.
5. En el otro dispositivo, pulsar **Actualizar nube** y comprobar que aparece el mismo registro.
6. Confirmar que no se han modificado categorías no seleccionadas y que la revisión avanzó exactamente una unidad.
7. Conservar la copia de seguridad y retirar el registro de prueba manualmente solo después de comprobar el resultado.

**PASS de escritura:** el registro ficticio aparece en ambos dispositivos, revisión coherente, sin duplicados, sin cambios colaterales y sin conflicto silencioso. Registrar fecha, dispositivos, revisión inicial/final.

**FAIL / detener:** cualquier revisión inesperada, categoría distinta, error de autenticación, duplicado, pérdida de datos o diferencia no explicada. No reintentar automáticamente; actualizar, comparar y conservar la copia.

## 3. Copia de seguridad local y restauración

La rama de trabajo fix/backup-restore-transaction-2026-12-28 incorpora una propuesta de restauración local en la interfaz. **Está en una PR borrador, todavía no fusionada ni desplegada**; por tanto, no está disponible en la versión publicada de REGI.

La propuesta incluye validación del formato y esquema, límite de archivo de 5 MB, lista permitida de categorías, confirmación explícita del propietario y restauración transaccional con rollback. La restauración es solo local: no sube datos a la nube ni cambia otras categorías.

### Exportar y verificar
1. Elegir solo las categorías necesarias y generar la copia local.
2. Guardarla fuera del dispositivo en un lugar privado; puede contener información personal.
3. Seleccionar el archivo con **Verificar copia seleccionada**.
4. Confirmar el mensaje de copia válida y que no se ha restaurado, subido ni modificado ningún dato.

### Aceptación de restauración (solo tras fusionar/desplegar y en perfil desechable)
1. Crear un perfil de prueba aislado y registrar valores ficticios iniciales.
2. Exportar una categoría ficticia y cambiar su valor en el perfil de prueba.
3. Seleccionar la copia y confirmar que la pantalla identifica exactamente las categorías que serán reemplazadas.
4. Confirmar la restauración y verificar que solo se recupera la categoría seleccionada.
5. Comprobar que categorías no seleccionadas, sesión privada y perfil del dispositivo permanecen intactos.
6. Probar por separado un JSON inválido y una copia superior a 5 MB; ambos deben rechazarse sin cambios.
7. Ejecutar el test de fallo de escritura/rollback en el entorno automatizado; no provocar fallos artificiales en un perfil real.
8. Conservar el informe de pruebas y eliminar el perfil desechable al terminar.

**PASS de restauración:** recuperación exacta de las categorías elegidas, ninguna modificación colateral y rollback probado. No ejecutar sobre el perfil real hasta completar la aceptación aislada.

## 4. Registro de evidencia para el ledger

Completar únicamente tras realizar la prueba:

- Fecha/hora y zona:
- REGI versión/commit:
- PC: navegador y resultado:
- Android: navegador y resultado:
- Revisión inicial / final:
- Lectura Android-PC: PASS / FAIL:
- Escritura controlada: PASS / FAIL / NO REALIZADA:
- Exportación/verificación: PASS / FAIL:
- Restauración aislada: PASS / FAIL / NO REALIZADA:
- Incidencias y evidencia no sensible:

No marcar los controles android_pc_sync_verified ni backup_restore_verified como verificados hasta completar sus criterios. No adjuntar tokens, datos personales ni capturas que los expongan.
