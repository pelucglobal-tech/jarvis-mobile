# REGI — Prueba de aceptación Android ↔ PC

**Estado:** protocolo preparado; prueba física pendiente del propietario.
**Objetivo:** comprobar acceso, lectura, comparación y sincronización sin confundir sesiones con datos compartidos.
**Coste:** 0 €. **Acciones externas:** ninguna.

## Reglas antes de empezar
- No pegar tokens, contraseñas ni capturas que muestren secretos en chats o incidencias.
- Usar únicamente la clave del propietario en el formulario privado de REGI.
- Iniciar sesión por separado en Android y PC: las sesiones son independientes y temporales.
- No pulsar Guardar/Subir hasta revisar la selección y confirmar expresamente.
- No importar ni restaurar copias durante esta prueba.
- Gemini permanece desactivado; no activar facturación ni servicios de pago.

## Secuencia de prueba

### A. Preparación
1. Actualizar REGI desde Internet en ambos dispositivos y abrir la sección de nube.
2. Confirmar que se muestra el estado de conexión y que no hay errores de módulos ausentes.
3. En Android, iniciar sesión con la clave del propietario. Comprobar que el campo se vacía después del intento.
4. En PC, repetir el inicio de sesión por separado.
5. Confirmar que cada dispositivo indica una sesión propia y que la nube muestra una revisión.

**PASS:** ambos dispositivos autentican por separado y muestran una revisión de nube.
**FAIL:** error de autenticación, sesión no renovable o módulos ausentes. Detenerse y guardar solo el mensaje de error sin secretos.

### B. Lectura sin cambios
1. En Android, pulsar Actualizar/Consultar nube.
2. En PC, repetir.
3. Comparar el número de revisión y la fecha de actualización.
4. Usar «Comparar memoria local y nube» con una categoría no sensible y comprobar que la operación indica modo de solo lectura.

**PASS:** ambos leen la revisión actual; la comparación no cambia datos.
**FAIL:** revisiones incoherentes, error de lectura o cualquier cambio local/cloud inesperado.

### C. Sincronización controlada
1. Crear en un solo dispositivo un registro de prueba sin datos personales, por ejemplo REGI-TEST-SYNC-AAAA-MM-DD.
2. Mantener el otro dispositivo sin cambios.
3. En el dispositivo de origen, seleccionar únicamente la categoría necesaria.
4. Revisar la confirmación: categorías, alcance y advertencia de reemplazo de la categoría seleccionada.
5. Solo si el propietario quiere realizar la prueba, confirmar el guardado.
6. En el segundo dispositivo, pulsar Actualizar/Consultar nube y comparar la categoría.
7. No asumir que la memoria local se aplica automáticamente: la descarga se presenta para revisión.

**PASS:** la revisión aumenta una unidad, el registro de prueba aparece en la nube y el otro dispositivo lo puede consultar sin sobrescribir datos locales.
**FAIL:** revisión inesperada, duplicados, pérdida de registros o datos aplicados sin aprobación. Detener y no repetir la escritura.

### D. Cierre y sesión
1. Cerrar sesión en ambos dispositivos.
2. Volver a abrir la sección y comprobar que ya no hay acceso autenticado.
3. Iniciar sesión de nuevo solo si se desea comprobar la recuperación de sesión.
4. Eliminar el registro de prueba únicamente mediante un procedimiento explícito y revisado; no improvisar borrados en producción.

## Registro mínimo del resultado
Anotar únicamente fecha/hora aproximadas, dispositivo y navegador, PASS/FAIL por etapa, número de revisión antes/después y mensaje de error saneado. No incluir tokens, IDs privados ni datos personales.

## Qué demuestra y qué no
- Un PASS demuestra que la ruta probada funcionó en esos dispositivos y en ese momento.
- No demuestra sincronización en tiempo real, aplicación automática de memoria, autonomía 24/7 ni disponibilidad permanente.
- No demuestra que Workers AI tenga cuota gratuita disponible.
- La ejecución programada en offline_rules no equivale a inferencia IA autónoma.

## Asignación de trabajo a REGI
- **Coordinator:** mantener la secuencia, registrar bloqueos y no marcar el hito como completado hasta tener evidencia de ambos dispositivos.
- **Researcher:** revisar autenticación, revisión optimista, límites de sesión y documentación oficial; separar hechos verificados de hipótesis.
- **Content:** preparar instrucciones breves para el propietario y mensajes de error comprensibles en español.
- **Quality:** revisar que ninguna prueba restaure datos, exponga secretos, active gastos o realice acciones externas; comprobar evidencias PASS/FAIL.

**Condición de cierre:** evidencia manual del propietario en Android y PC, sin secretos, con resultados de A–D. Hasta entonces el hito sigue PENDIENTE.