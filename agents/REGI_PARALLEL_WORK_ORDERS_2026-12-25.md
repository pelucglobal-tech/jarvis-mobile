# REGI · Orden de trabajo paralelo supervisado

**Fecha:** 25 de diciembre de 2026  
**Objetivo:** cerrar evidencias y preparar la revisión del propietario, sin ampliar permisos.  
**Presupuesto:** 0 € · **Publicación/ventas/contactos/compras:** prohibidos sin aprobación expresa.  
**Fuera de alcance:** microtareas y D13.

## Asignación por rol

### coordinator — Integración y desbloqueos
- Mantener tablero único con responsable, dependencia, versión, criterio PASS/FAIL y evidencia.
- Coordinar en paralelo: sincronización Android-PC, recuperación de copias, revisión AULA-027 y gates de autonomía.
- No marcar autonomía por éxito de CI ni por conteo de tareas internas.
- Entregar al propietario solo las pruebas que requieren sus dispositivos o confirmación.

### researcher — Evidencia externa y de cuenta
- Usar primero documentación oficial; registrar URL y fecha.
- AULA-027: contrastar anonimización, seudonimización, minimización, terceros y metadatos con AEPD.
- Workers AI: separar asignación pública de 10.000 Neurons/día en Workers Free del estado de la cuenta REGI; no declarar cuota disponible sin panel.
- No usar tokens, cookies, claves ni datos de facturación.

### content — Cierre AULA-027
- Corregir únicamente afirmaciones que no tengan respaldo; conservar la lección como BORRADOR.
- Revisar objetivo, ejercicio, solución, glosario, tres clips y 31 subtítulos.
- No abrir una unidad nueva hasta cerrar esta revisión; no locutar/renderizar/publicar/vender sin aprobación.

### quality — Revisión independiente
- Comparar cada afirmación con la fuente citada y comprobar que la huella del archivo coincide con lo revisado.
- Validar los 62 subtítulos de 5 segundos, máximo dos líneas de 42 caracteres: orden, tiempos de 10 segundos, ausencia de huecos/solapes y texto exacto.
- Revisar privacidad, derechos, accesibilidad y claridad.
- Distinguir prueba determinista, revisión editorial, prueba simulada y prueba real.

## Trabajo técnico en paralelo

1. **Android-PC:** seguir `REGI_ANDROID_PC_ACCEPTANCE_CHECKLIST.md`; primero solo lectura y comparación. Escritura únicamente con copia previa y un registro ficticio en una sola categoría.
2. **Backup/restore:** hoy solo exportación y verificación read-only están implementadas. Diseñar restauración aislada con allowlist, confirmación explícita, snapshot previo, rollback y test en storage simulado; no habilitar UI ni tocar datos reales hasta revisión de seguridad.
3. **Autonomía:** mantener ledger 7/11 mientras los cuatro gates pendientes carezcan de evidencia. Documentación pública no convierte cuota/inferencia en PASS.
4. **Aula Digital:** cerrar AULA-027 y los tres productos existentes en revisión; no crear lote nuevo.

## Criterios de cierre
- Cada resultado incluye commit/versión, fecha, pruebas ejecutadas y limitaciones.
- Un fallo detiene la tarea; no hay reintentos de escritura automáticos.
- No se activa inferencia real, Gemini, facturación, permisos, agentes persistentes ni acciones externas.
- Solo el propietario puede realizar la aceptación manual Android-PC y aprobar contenido.
