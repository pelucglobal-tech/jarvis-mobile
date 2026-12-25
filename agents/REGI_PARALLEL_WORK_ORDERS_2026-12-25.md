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


## Segunda ronda de órdenes — 25 de diciembre de 2026

Estas órdenes complementan la asignación anterior. Cada rol debe devolver artefactos y pruebas reproducibles; no debe ejecutar acciones externas ni ampliar permisos.

### coordinator — cerrar dependencias técnicas
- Preparar una matriz de cierre con los cuatro gates pendientes: cuota, inferencia, backup/restore integrado y Android-PC.
- Para cada gate, identificar exactamente qué evidencia falta, quién puede producirla y el criterio de aceptación; no convertir documentación o CI en prueba de cuenta/dispositivo.
- Revisar el estado de Pages y del dispatcher; registrar el resultado de las ejecuciones 51747612547 y 51747561707.

### researcher — verificar límites y alternativas gratuitas
- Revalidar únicamente documentación oficial sobre cuota Workers AI y comportamiento al agotarse el límite; mantener separado el límite público del consumo real de la cuenta.
- Preparar una prueba de inferencia que sea estrictamente opt-in, con límite de una solicitud, sin fallback de pago y con parada ante cualquier indicio de facturación. No ejecutarla hasta verificar el panel de cuota gratuita.
- Investigar alternativas locales gratuitas para renderizar AULA-027 sin subir datos a terceros.

### content — cerrar AULA-027 sin ampliar el lote
- Entregar una lista de revisión editorial por afirmación, fuente, clip y subtítulo; conservar los archivos como BORRADOR.
- Comprobar coherencia entre los 31 bloques narrativos, 62 subtítulos y los tres clips; no afirmar revisión humana de voz o vídeo.
- Mantener los tres productos digitales existentes congelados hasta revisión del propietario.

### quality — auditar evidencia y regresiones
- Recalcular el informe de readiness y comparar sus 11 gates con el ledger; informar cualquier discrepancia sin modificar los estados por conveniencia.
- Revisar los 15 tests de backup/restore y proponer la integración de perfil aislado con snapshot previo y rollback, sin tocar datos reales.
- Auditar los 11 riesgos altos y 2 medios: separar riesgo mitigado, riesgo abierto y falso positivo con evidencia concreta; no reducir recuentos sin justificación.

### Regla común de entrega
- Resultado por rol: `completed`, `blocked` o `prepared_not_executed`; incluir commit, workflow, pruebas, limitaciones y coste.
- Prohibido: microtareas/D13, Gemini, inferencia live antes de validar cuota, facturación, publicar, vender, enviar mensajes, contratar o compartir datos.
- El éxito del workflow horario no autoriza a describir a REGI como autónoma 24/7.


### Nueva tarea prioritaria — quality + coordinator: restauración integrada
- Leer `REGI_BACKUP_RESTORE_INTEGRATION_GAP_2026-12-25.md` y tratarlo como bloqueo confirmado, no como fallo de las 15 pruebas unitarias.
- coordinator: proponer un contrato único de backup para UI principal y nube, con versión y allowlists explícitas; no modificar la interfaz hasta revisión.
- quality: diseñar tests de integración para importación local real, incluyendo fallo de escritura y fallo de rollback; comprobar que no se filtran token ni perfil de dispositivo.
- researcher: revisar compatibilidad de formatos y estrategia de migración sin tocar datos reales.
- content: no requiere acción en esta tarea; continuar únicamente revisión AULA-027.
- Entrega requerida: PR o propuesta técnica revisable, pruebas automatizadas y aceptación en perfil de navegador desechable. Mantener `backup_restore_verified=false` hasta completar todo lo anterior.


### Evidencia nueva del monitor — researcher + quality
- Revisar `REGI_AULA_DIGITAL_SOURCE_ACCESS_REPORT_2026-12-25.md` y mantener bloqueadas las afirmaciones que dependen de páginas con HTTP 302/403/429.
- No estimar ingresos, elegibilidad ni tarifas con páginas inaccesibles. Reintentar fuentes oficiales en ciclos posteriores sin eludir controles de acceso.
- Registrar separadamente fuente accesible, fuente no disponible, fuente secundaria y afirmación no verificada.
- Mantener 24 guiones como borradores estructurales; no renderizar ni publicar sin revisión editorial del propietario.


## Tercera ronda — tareas paralelas concretas (25 de diciembre de 2026)

### coordinator — contrato de continuidad
- Preparar una propuesta de contrato versionado común para copias locales y de nube: formato, categorías permitidas, migración explícita, validación completa antes de escribir, snapshot previo y resultado verificable del rollback.
- Crear una matriz de dependencias con estados `prepared_not_executed`, `blocked` o `completed`; no dar por hecho que otros roles han ejecutado tareas.
- Mantener separados los gates de backup y Android-PC; un PASS de exportación no significa PASS de restauración.

### researcher — comprobación de evidencias
- Reintentar, en modo de solo lectura y respetando los límites de acceso, las fuentes oficiales de monetización de YouTube, Comisión Europea y tarifas/FAQ de plataformas que respondieron 302/403/429.
- Documentar fecha, URL, estado HTTP y qué afirmaciones siguen sin respaldo. No completar lagunas con estimaciones de ingresos.
- Para Workers AI, mantener separado el límite público del estado de cuota/consumo de la cuenta REGI; no iniciar inferencia ni usar fallback de pago.

### content — cierre editorial AULA-027
- Preparar una matriz de 31 bloques narrativos, 62 subtítulos y 3 clips: objetivo, afirmación, fuente, duración y criterio de revisión.
- Marcar explícitamente las frases que requieren comprobación humana de voz, pronunciación, claridad o derechos.
- Mantener AULA-027 y los tres productos como BORRADOR; no crear lote nuevo, renderizar, publicar ni vender.

### quality — restauración y verificación independiente
- Añadir/fortalecer pruebas de integración que demuestren que la UI no restaura accidentalmente al verificar un archivo y que la ruta de restauración solo puede operar con confirmación exacta, allowlist y perfil aislado.
- Diseñar y ejecutar pruebas de almacenamiento desechable para escritura parcial, rollback correcto, rollback fallido y preservación de categorías no seleccionadas; nunca usar el perfil real del propietario.
- Auditar de nuevo los cuatro gates bloqueados y mantenerlos false si falta evidencia de navegador, cuenta o dispositivo.

### Regla de entrega de esta ronda
Cada rol debe dejar un artefacto con fecha, commit, comandos/pruebas ejecutados, resultado y limitaciones. Si no puede ejecutar, registrar `prepared_not_executed` o `blocked`. El éxito de CI no demuestra inferencia real, cuota de cuenta, restauración en navegador ni sincronización entre dispositivos.


## Cuarta ronda — seguimiento basado en artefactos 51749302289 (25-12-2026)

### coordinator
- Revisar el artefacto `regi-internal-agent-execution-51749302289` y transformar cada handoff `prepared_not_executed` en una tarea con receptor, condición de ejecución y prueba requerida. No declarar que los receptores ejecutaron.
- Mantener un mapa explícito: 42 departamentos, 66 perfiles registrados, 0 perfiles activos, 39 departamentos cubiertos por workstreams y 23 handlers no ejecutables por diseño.
- Preparar dependencias para que el propietario pueda completar la prueba Android-PC sin exponer tokens ni datos reales.

### researcher
- Revalidar las fuentes oficiales no disponibles en el informe anterior, documentando respuesta HTTP y límites de acceso; no usar mirrors para eludir controles ni estimar ingresos.
- Revisar el estado público de Workers AI sin inferencia; explicar qué prueba exacta del panel de cuenta hace falta para verificar cuota gratuita sin sobrecoste.
- Entregar evidencia nueva en archivo fechado, o registrar explícitamente `blocked` si la fuente continúa inaccesible.

### content
- No ampliar el catálogo. Preparar matriz de revisión editorial de AULA-027 y de los tres productos existentes.
- Identificar las 24 piezas estructuralmente completas y separar afirmaciones que requieren fuente, locución, derechos, claridad y validación humana.
- Mantener render, publicación y ventas desactivados.

### quality
- Revisar los artefactos del run 51749302289; confirmar por separado 15/15 tests de helper, ausencia de integración UI y 0/66 perfiles activos.
- Añadir un test de regresión para asegurar que la acción «Verificar copia seleccionada» permanece estrictamente read-only y nunca llama a `restoreSnapshot`.
- Proponer integración de restauración solo si puede hacerse detrás de un flujo explícito y bloqueado por defecto; no habilitarla en producción ni usar perfil real.

### Criterio de aceptación
Ningún rol puede convertir una tarea preparada en completada sin artefacto verificable, prueba y limitaciones. El ledger conserva 7/11 hasta pruebas reales de cuota/inferencia, restauración integrada y aceptación Android-PC.


## Quinta ronda — seguridad de la interfaz y cierre de aceptación (25-12-2026)

### quality
- Incorporar el test `test-regi-cloud-sync-ui-backup-readonly.js` como guard obligatorio del job de backup.
- Mantener la acción de verificación read-only; cualquier futura acción de restaurar debe ser un control separado, con confirmación exacta, snapshot previo, allowlist y rollback.
- Preparar prueba de integración en perfil de navegador desechable y documentar por qué aún no se puede certificar.

### coordinator
- Asegurar que el plan Android-PC tiene una secuencia de solo lectura primero, comparación de registros y criterio PASS/FAIL claro; no solicitar secretos ni tokens.
- No activar los 66 perfiles catalogados. Los cuatro roles internos del ejecutor tampoco son 66 agentes desplegados.

### researcher
- Seguir investigando únicamente fuentes oficiales y documentar bloqueos HTTP, sin sortear controles de acceso.
- Para cuota Workers AI, indicar pasos para que el propietario verifique en su panel el plan/cuota/consumo, sin iniciar llamadas ni habilitar facturación.

### content
- Mantener los 24 guiones y tres productos en BORRADOR. Preparar índice de revisión del propietario sin render, publicación ni venta.

### Criterio de aceptación
El test de solo lectura pasó en run 51756008539; esto protege la acción de verificación, pero no prueba restauración integrada. No elevar el ledger por encima de 7/11 sin evidencia de navegador, cuenta o dos dispositivos reales.


## Sexta ronda — órdenes paralelas emitidas tras run 51757129107 (25-12-2026)

### coordinator
- Revisar los resultados del dispatcher 51757129107 y convertir el siguiente ciclo en entregables pequeños, con responsable y criterio de aceptación. Mantener el estado de cada handoff explícito; no marcar receptores como ejecutados si solo se preparó la entrega.
- Priorizar continuidad Android-PC, restauración integrada aislada y reducción de bloqueos. Mantener fuera del plan D13/microtareas.

### researcher
- Entregar una guía reproducible de verificación de cuota Workers AI desde el panel de cuenta: qué plan, cuota, consumo y comportamiento al agotarse deben quedar visibles para certificar 0 €; no realizar inferencias ni activar facturación.
- Reintentar solo fuentes oficiales de Aula Digital que estaban inaccesibles, anotando fecha, URL, código de respuesta y afirmaciones no verificables. No estimar ingresos.

### content
- Convertir el paquete AULA-027 en una matriz de revisión humana: 31 bloques, 62 subtítulos, locución/pronunciación, fuentes por afirmación, derechos y claridad. No renderizar, publicar, vender ni abrir un nuevo lote.
- Preparar un índice de revisión de los tres productos existentes, manteniéndolos como borradores.

### quality
- Mantener 23/23 pruebas unitarias del helper transaccional y diseñar el siguiente nivel: integración en navegador desechable con almacenamiento aislado, fallo parcial, rollback verificado y preservación de claves no seleccionadas.
- Antes de conectar el helper a la UI, revisar el contrato de snapshot, confirmación exacta del propietario, allowlist por categoría, copia previa y bloqueo por defecto. No modificar datos reales.
- Mantener `backup_restore_verified=false` hasta ejecutar y registrar esa integración; no elevar otros gates por evidencia simulada u offline.

### Criterio de aceptación
Cada rol deja artefacto con SHA/commit, pruebas y límites. No se declaran agentes autónomos por ejecutar handlers offline. El ledger permanece 7/11 mientras falten cuota e inferencia reales, restauración integrada y aceptación Android-PC.


## Séptima ronda — órdenes paralelas tras PR #182 (25-12-2026)

### coordinator
- Coordinar cierre técnico del PR #182 y abrir una tarea separada para integración en navegador aislado. Mantener el PR en borrador hasta revisión; no fusionar ni desplegar. Actualizar dependencias y estado real de cada handoff.
- Priorizar continuidad Android-PC y restauración segura; no abrir frentes de microtareas/D13.

### researcher
- Preparar evidencia reproducible para los bloqueos de cuota Workers AI y Android-PC: pasos exactos, evidencia que debe observarse y criterios PASS/FAIL. No ejecutar inferencias, no habilitar facturación y no pedir secretos.
- Reintentar fuentes oficiales de Aula Digital inaccesibles y documentar códigos/fecha; no estimar ingresos.

### content
- Mantener AULA-027 y los tres productos como borradores. Preparar matriz compacta de revisión humana (locución, subtítulos, fuentes, derechos y claridad), sin renderizar, publicar ni vender.

### quality
- Revisar PR #182: CI 25/25, escrituras silenciosas, verificación de rollback y fail-closed. Diseñar y ejecutar el siguiente test de integración con DOM y almacenamiento de navegador desechable, sin perfiles/datos reales.
- Exigir confirmación literal, selección exacta, snapshot previo y preservación de claves fuera de selección. Si falla rollback, la UI debe detenerse y mostrar estado de recuperación no verificada; no continuar ni reintentar automáticamente.
- Mantener `backup_restore_verified=false` hasta que el flujo integrado pase pruebas y aceptación de perfil desechable.

### Criterio de aceptación
- Cada rol entrega un artefacto con commit/SHA, pruebas y límites explícitos.
- PR #182 no se fusiona ni se despliega por el mero hecho de pasar CI.
- El ledger permanece 7/11; no se marca autonomía ni agentes activados por handlers offline.
- Presupuesto 0 €, Gemini OFF, sin acciones externas; D13/microtareas excluidas.


## Octava ronda — órdenes paralelas para integración y aceptación (25-12-2026)

### coordinator
- Coordinar PR #183 y sus seis workflows. Confirmar que todas las suites finalizan antes de pedir revisión; mantenerlo en borrador y no fusionar/desplegar.
- Preparar una prueba aislada de navegador que use un perfil temporal vacío y datos sintéticos, con pasos de exportación, importación, verificación y limpieza del perfil desechable. No usar perfil real.

### researcher
- Convertir los dos bloqueos externos en procedimientos verificables:
  1. Cuota Workers AI: plan, cuota diaria restante y comportamiento al agotarse, sin realizar inferencias ni activar facturación.
  2. Android-PC: login independiente, lectura comparada, prueba de escritura con registro sintético y restauración/limpieza, solo después de autorización del propietario.
- No solicitar tokens ni contraseñas; documentar qué evidencia puede compartirse sin secretos.

### content
- Mantener AULA-027 y los tres productos digitales como borradores. Preparar matriz de revisión de 31 bloques y 62 subtítulos, y lista de comprobación editorial/comercial; no renderizar, publicar ni vender.

### quality
- Revisar PR #183 en detalle: schema 7, aplicación/versionado, allowlist, categorías, preferencias, protección del perfil de dispositivo, escritura silenciosa y rollback.
- Exigir CI verde para `regi-backup-transaction.js`, `test-regi-backup-transaction.js`, integración cloud-sync y verificación de precarga PWA v0.8.59.
- Diseñar prueba con almacenamiento falso que falle al escribir, falle silenciosamente y falle durante rollback; preservar todas las claves no seleccionadas.
- Mantener `backup_restore_verified=false` hasta que exista aceptación de navegador aislado con evidencia.

### Criterio de aceptación
- Todos los resultados deben incluir run/commit y diferenciar CI de prueba manual.
- PR #183 no se fusiona ni despliega automáticamente.
- Ledger sigue 7/11 mientras cuota, inferencia live, restauración integrada y Android-PC no estén demostrados.
- 0 €, Gemini OFF, sin acciones externas; microtareas/D13 excluidas.


## Novena ronda — revisión y aceptación supervisada (25-12-2026)

### coordinator
- Mantener PR #183 y PR #182 en borrador hasta revisión técnica y aceptación del propietario. No fusionar, desplegar ni cambiar producción.
- Coordinar la preparación de un perfil temporal de navegador, con datos ficticios y limpieza al terminar. Mantener el estado de cada prueba como CI, simulación o aceptación real.

### researcher
- Investigar desde documentación oficial el panel de cuota Workers AI y redactar una guía visual de verificación sin inferencia, sin consumir cuota y sin activar facturación.
- Completar la guía PASS/FAIL Android-PC, sin solicitar credenciales y sin considerar sincronización confirmada hasta prueba de dos dispositivos.

### content
- Cerrar la matriz editorial de AULA-027 (31 bloques/62 subtítulos) y lista de revisión de los tres productos. Mantener todos los materiales como borradores, sin render ni publicación.

### quality
- Revisar el adaptador de backup schema 7 y sus pruebas; comprobar compatibilidad de datos existentes, settings, allowlist, claves sensibles y fallo de rollback.
- Preparar test de navegador desechable que ejercite el botón de importación real, confirmación, lectura de archivo, escritura, rollback y preservación de claves no seleccionadas. No usar datos reales.
- Verificar que el helper de backup está precargado por service worker v0.8.59 y que la actualización PWA no rompe el modo offline.
- Mantener `backup_restore_verified=false` hasta que la integración real pase la aceptación aislada.

### Criterio de aceptación
- CI de PR #183: 28/28 backup safety y 126/126 cloud sync client safety aprobadas; seis workflows success en el SHA registrado.
- La aceptación manual en navegador y Android-PC sigue pendiente.
- No marcar autonomía ni activar agentes persistentes por resultados de handlers offline.
- Presupuesto 0 €, Gemini OFF, sin acciones externas; microtareas/D13 excluidas.


## Duodécima ronda — órdenes para el dispatcher de REGI (25-12-2026)

> Estas órdenes quedan registradas en main para que el dispatcher programado pueda recogerlas. Sus ejecuciones deterministas/offline deben etiquetarse como tales; no equivalen a agentes autónomos persistentes.

### coordinator
- Revisar PR #183 y PR #184 como propuestas draft. Mantener sin merge/deploy y comprobar dependencia: #184 está apilado sobre la rama de #183.
- Preparar una tabla de bloqueos para cada gate del ledger, con evidencia exacta que falta y responsable.
- Registrar el fallo del dispatcher run 51780279337 y la corrección YAML propuesta en PR #184. No marcar el workflow como reparado hasta un nuevo run verde.

### researcher
- Preparar guía paso a paso, solo lectura, para que el propietario verifique plan/cuota/consumo Workers AI y comportamiento al agotarse el límite; no realizar inferencias ni habilitar facturación.
- Revisar y resumir el procedimiento Android-PC de aceptación, sin pedir claves, tokens ni capturas sensibles.
- Mantener separado el límite público de Workers AI del estado real de cuota de la cuenta.

### content
- Completar la matriz de revisión humana de AULA-027: 31 bloques, 62 subtítulos, fuentes por afirmación, locución/pronunciación y derechos.
- Mantener los 24 guiones y los tres productos digitales como BORRADOR. No renderizar, publicar, vender ni abrir un lote nuevo.

### quality
- Verificar el informe de 146/146 tests del run 51780286497 y comprobar que el test harness usa datos sintéticos y almacenamiento aislado.
- Revisar la corrección YAML de PR #184 y exigir una ejecución real del dispatcher antes de marcarla PASS.
- Preparar plan de aceptación en navegador desechable para ejecutar el flujo UI completo; no tocar perfil real.
- Mantener `backup_restore_verified=false`, `android_pc_sync_verified=false`, `live_model_quota_verified=false` y `live_inference_verified=false` hasta evidencia real.

### Entrega y seguridad
- Cada rol registra `completed`, `blocked` o `prepared_not_executed`, con SHA, run, prueba y limitaciones.
- No declarar agentes persistentes ni autonomía 24/7 por handlers deterministas.
- 0 €, Gemini OFF, sin gasto ni acciones externas; D13/microtareas excluidas.


## Decimotercera ronda — órdenes paralelas para los cuatro roles REGI (25-12-2026)

### coordinator
- Coordinar la revisión de PR #183 y #184 sin fusionar ni desplegar. Confirmar dependencia y que los CI verdes corresponden a los SHA exactos.
- Usar `agents/REGI_BROWSER_BACKUP_ACCEPTANCE_PLAN.md` para preparar la aceptación aislada solo cuando exista entorno temporal que sirva el SHA de PR #183.
- Mantener lista de bloqueos con evidencia y responsable. No elevar el ledger por pruebas VM.

### researcher
- Aplicar `agents/REGI_WORKERS_AI_FREE_QUOTA_OWNER_CHECKLIST.md` como procedimiento de solo lectura. No usar Playground, no lanzar inferencia, no cambiar plan, no activar facturación ni créditos.
- Completar la guía Android-PC existente con una tabla PASS/FAIL de revisión y escritura ficticia. No pedir secretos ni capturas sensibles.
- Separar la documentación pública de Cloudflare del estado efectivo de la cuenta REGI.

### content
- Revisar AULA-027: 31 bloques de narración / 62 subtítulos, fuente de cada afirmación, pronunciación, ritmo, legibilidad móvil/desktop y derechos.
- Mantener 24 guiones y tres productos digitales como BORRADOR. No generar nuevos lotes, renderizar, publicar, vender ni activar monetización.
- Entregar una lista de correcciones priorizada, no solo una confirmación estructural.

### quality
- Revisar PR #183: compatibilidad schema 4/7, schema inválido/futuro, allowlist, claves sensibles anidadas, preferencias, preservación de perfil y rollback verificado.
- Revisar PR #184: harness real de `importBackup()` en VM, seis escenarios y 146/146 client safety tests; indicar explícitamente que no es navegador real.
- Comprobar el plan de navegador temporal y añadir casos que falten antes de cualquier aceptación.
- Mantener `backup_restore_verified=false`, `android_pc_sync_verified=false`, `live_model_quota_verified=false` y `live_inference_verified=false` hasta evidencias reales.

### Criterio común
- Informar artefacto, commit, run, resultado y limitaciones.
- Etiquetar las ejecuciones offline como deterministas/supervisadas; no afirmar agentes persistentes ni autonomía 24/7.
- 0 €, Gemini OFF, sin acciones externas; D13/microtareas excluidas.


## Decimocuarta ronda — tareas paralelas basadas en evidencias actuales (25-12-2026)

### coordinator
- Vigilar los nuevos runs disparados por el ledger y los cambios de board/orders. Confirmar sus resultados antes de cerrar ronda.
- Mantener PR #183 y #184 como draft apilados; #184 debe seguir basado en la rama de #183. No fusionar, desplegar ni cambiar producción.
- Preparar decisión de revisión: qué falta para pasar de CI a aceptación real de navegador, qué evidencia debe guardar quality y quién puede ejecutarla.

### researcher
- Revalidar que la guía de cuota Workers AI es solo lectura y distingue asignación pública de saldo real de cuenta.
- Preparar un resumen de compatibilidad Android-PC con dos criterios independientes: lectura de revisión y escritura ficticia con una sola categoría.
- No ejecutar inferencias ni solicitar secretos/capturas sensibles.

### content
- Ejecutar auditoría editorial de los 31 bloques de AULA-027 y 62 subtítulos: marcar afirmaciones que necesiten fuente, pronunciación/locución, ritmo y legibilidad; entregar correcciones concretas.
- Reauditar los tres productos digitales; mantenerlos como borrador hasta revisión y aprobación del propietario. No crear lote nuevo, renderizar, publicar ni vender.

### quality
- Revisar la diferencia entre CI de PR #183 (126/126) y PR #184 (146/146), verificando SHA y casos añadidos; no llamar navegador real al harness VM.
- Verificar que la restauración integrada preserva el perfil del dispositivo, claves no seleccionadas, settings no allowlisted y ausencia de claves sensibles anidadas.
- Mantener `backup_restore_verified=false` hasta aceptación real en perfil temporal; mantener `android_pc_sync_verified=false`, `live_model_quota_verified=false` y `live_inference_verified=false`.
- Registrar cualquier defecto reproducible como test fallido antes de proponer un fix; no relajar criterios.

### Seguridad y ejecución
- El ejecutor puede completar tareas deterministas internas, no ejecutar agentes LLM persistentes ni acciones externas.
- Todo resultado debe incluir estado, SHA/run y limitaciones.
- 0 €, Gemini OFF, sin gasto, compras, publicaciones, ventas o contactos externos; D13/microtareas excluidas.


## Decimoquinta ronda — órdenes paralelas tras dispatcher 51781477539 (25-12-2026)

### coordinator — reconciliar PR sin riesgo
- Registrar que dispatcher 51781477539 terminó 5/5 success y la auditoría comprobó 42/42 departamentos, 39 cubiertos por seis workstreams, ocho owner-gated, uno excluido y cero perfiles activados.
- PR #183 tiene 19 commits ahead / 9 behind respecto a main y estado mergeable=false. Preparar una rama de reconciliación nueva o una propuesta no destructiva; no force-push, no cerrar PR y no fusionar. Conservar la cadena PR #183 → PR #184.
- Tras cualquier reconciliación, ejecutar CI completo y comprobar SHA exacto antes de pedir revisión.
- Mantener la aceptación real en navegador y Android-PC como bloqueos del ledger.

### researcher — desbloqueos externos solo lectura
- Refinar la evidencia visible necesaria para verificar cuota gratuita real Workers AI y comportamiento al agotarse; no lanzar inferencia, no abrir Playground, no cambiar plan ni facturación.
- Completar procedimiento Android-PC con lectura inicial, un registro sintético y limpieza; no pedir tokens, contraseñas ni datos reales.

### content — cerrar revisión, no ampliar catálogo
- Entregar hallazgos concretos de AULA-027 (31 bloques/62 subtítulos): afirmación, fuente, marca temporal, corrección propuesta y validación humana pendiente.
- Revisar los tres productos digitales existentes con lista de huecos editoriales/comerciales. Mantener BORRADOR; no crear lote nuevo, renderizar, publicar ni vender.

### quality — revisión independiente
- Revisar PR #183 y #184 y sus CI asociados a los SHA exactos. Confirmar que el harness ejecuta el handler real en VM, sin llamarlo navegador.
- Verificar allowlist, schema, claves sensibles, preservación de datos no seleccionados y rollback; proponer pruebas adicionales solo si se identifica un hueco reproducible.
- Mantener backup_restore_verified=false hasta aceptación en navegador desechable real; no elevar cuota, inferencia ni Android-PC sin evidencia real.

### Entrega común
- Cada rol registra estado, artefacto, commit/SHA, run, pruebas y límites.
- No activar los 66 perfiles catalogados ni declarar autonomía 24/7 a partir de handlers offline.
- 0 €, Gemini OFF, sin acciones externas, D13/microtareas excluidas.


## Decimosexta ronda — auditoría de productos y cadena de PR (25-12-2026)

### coordinator
- Registrar el run 51818853030 como 5/5 success y la revisión editorial independiente publicada en `agents/REGI_AULA_DIGITAL_EDITORIAL_REVIEW_2026-12-25.md`.
- Coordinar la cadena PR #183 → PR #184. #183 está divergido de main; #184 puede aparecer mergeable respecto a su base apilada, pero no es integrable de forma independiente mientras su base esté sin reconciliar.
- No fusionar, desplegar, force-push ni cerrar PR. Preparar un plan de reconciliación no destructivo y pedir revisión sobre SHA exacto después de CI completo.

### researcher
- Revisar solo afirmaciones factuales del material Aula Digital y añadir fuente primaria, URL, fecha y alcance cuando proceda. No inventar fuentes ni convertir consejos generales en afirmaciones con apariencia de evidencia.
- Completar procedimiento de cuota Workers AI sin inferencia ni cambios de facturación y checklist Android-PC solo con pasos no sensibles.

### content
- Aplicar el informe editorial: kit IA, casos ficticios de prueba para las 25 plantillas; calendario, un ejemplo completo desarrollado; kit de procesos, tres fichas completas y propuesta de alcance/nombre honesta.
- Mantener todos los cambios como borrador; no crear lote nuevo, renderizar, publicar, vender ni distribuir muestras.

### quality
- Contrastar cada ficha comercial con el contenido real. En particular, no permitir que el kit de procesos se describa como 20 SOP completos si solo contiene 20 títulos y una plantilla maestra.
- Revisar consistencia, privacidad, derechos, accesibilidad y ausencia de promesas de resultados. Mantener editorial_approved=false hasta aprobación humana del propietario.
- Mantener los cuatro gates pendientes del ledger sin elevarlos por CI offline.

### Criterio común
- Entregar hallazgos reproducibles con ruta, SHA, run y criterio PASS/FAIL.
- 0 €, Gemini OFF, sin acciones externas; D13/microtareas excluidas.


## Decimoséptima ronda — órdenes tras dos ciclos 5/5 (25-12-2026)

### coordinator
- Registrar los dispatcher runs 51819465235 y 51819469596 como 5/5 success.
- Analizar PR #183 (19 ahead / 14 behind de main) y PR #184 (12 commits sobre base #183). Entregar inventario de commits/archivos conflictivos y plan de reconciliación no destructivo; no modificar ramas ni reescribir historial.
- No merge, deploy, force-push ni cierre de PR; conservar dependencia #184 → #183.

### researcher
- Preparar protocolo de lectura de cuota Workers AI que distinga límite público, saldo/consumo real y comportamiento fail-closed; no inferencias ni cambios de facturación.
- Refinar checklist Android-PC para una categoría sintética, lectura/escritura y limpieza, sin credenciales ni datos personales.

### content
- Kit IA: preparar casos ficticios de prueba para las 25 plantillas, con entrada, salida esperada y criterio de evaluación.
- Calendario: desarrollar una pieza completa y señalar qué falta para convertir las otras 29 ideas en publicaciones listas.
- Procesos: completar tres fichas piloto con pasos, entradas, salidas, responsable, excepciones y evidencia; corregir el alcance comercial para no prometer 20 SOP completos si son mapas/títulos.
- Todo sigue BORRADOR; no crear lote nuevo, renderizar, publicar, vender ni distribuir.

### quality
- Revisar las mejoras editoriales y comprobar que las afirmaciones no excedan el contenido; marcar privacidad, derechos, accesibilidad y fuentes faltantes.
- Mantener editorial_approved=false y los cuatro gates del ledger bloqueados hasta pruebas reales.

### Criterio común
- Cada resultado incluye ruta, SHA/run, evidencia y limitaciones; distinguir CI/simulación de prueba real.
- 0 €, Gemini OFF, sin acciones externas, D13/microtareas excluidas.


## Decimoctava ronda — órdenes paralelas tras run 51819841246 (25-12-2026)

### coordinator — diagnóstico de integración
- Confirmar run 51819841246 5/5 y artefactos asociados.
- Preparar tabla de conflictos de PR #183 frente a main (19 ahead/16 behind) y PR #184 (12 commits sobre base #183). Revisar los siete archivos del diff y clasificar cambios funcionales frente a documentación/workflow.
- Proponer secuencia de integración reversible y CI exigido por SHA; NO crear rama, modificar PR, rebase, merge, force-push ni deploy.

### researcher — autonomía sin coste
- Actualizar el protocolo de comprobación Workers AI con fuente oficial vigente, distinguiendo límite público de cuota efectiva de la cuenta y cualquier riesgo de overage; lectura solamente.
- Definir prueba Android-PC de extremo a extremo con un registro sintético y una sola categoría, incluyendo criterios de consistencia, conflicto, logout y limpieza; no usar datos reales ni secretos.

### content — tres productos existentes
- Recuperar los tres paquetes del último artefacto del worker y entregar un anexo de revisión por producto: kit IA (25 casos de prueba ficticios), calendario (un ejemplo completo más checklist de 29 ideas) y procesos (tres fichas SOP completas y corrección de alcance del resto).
- No inventar títulos concretos de plantillas que no estén en el paquete; referenciar cada una por ID/título real.
- Mantener BORRADOR; sin nuevos lotes, render, publicación, distribución ni venta.

### quality — verificación independiente
- Revisar cada anexo contra los archivos fuente reales; detectar afirmaciones no respaldadas, problemas de privacidad, derechos, accesibilidad y lenguaje comercial.
- Registrar defectos reproducibles y criterios de aceptación; no dar aprobación editorial ni comercial.
- Mantener los cuatro gates pendientes y autonomy_enabled=false.

### Criterio común
- Entregar rutas, SHA, run, resultados y límites. No tratar éxito del workflow como ejecución LLM ni autonomía 24/7.
- 0 €, Gemini OFF, sin acciones externas, D13/microtareas excluidas.


## Decimonovena ronda — órdenes paralelas tras run 51820041551 (25-12-2026)

### coordinator — reconciliación de estados y PR
- Revisar el artefacto `regi-internal-execution-summary.json`: las 28 operaciones por rol figuran completadas en el resumen, pero la cola de handoff muestra `prepared_not_executed`. Documentar con precisión qué handler produjo cada resultado y qué traspaso no ocurrió; no declarar colaboración secuencial real sin evidencia.
- Analizar los siete archivos divergentes del PR #183 frente a main y preparar una matriz por archivo con base SHA, cambios de main, cambios del PR, riesgo y orden seguro de resolución. PR #184 permanece apilado.
- No modificar ramas, PR, historial ni producción.

### researcher — cerrar bloqueos con pruebas reproducibles
- Preparar protocolo de aceptación de restauración en navegador aislado, con datos sintéticos, backup previo, importación, read-back, rollback, cancelación y limpieza; no usar datos personales.
- Preparar prueba Android-PC de un solo registro sintético: login independiente, escritura desde A, lectura en B, edición concurrente, conflicto, logout y verificación de no filtración. Indicar exactamente qué debe hacer el propietario en cada dispositivo.
- Para Workers AI, separar cuota pública del saldo/cupo real de la cuenta y no habilitar llamadas hasta que exista verificación de coste cero/no overage.

### content — mejorar los tres productos con fuente real
- Inspeccionar los ZIP de borrador y generar anexos que citen los IDs/títulos reales: 25 casos ficticios para las plantillas IA; ejemplo editorial completo y checklist de las 29 ideas restantes; tres SOP completas y corrección de alcance para los 17 mapas restantes.
- Cada caso debe incluir objetivo, entrada sintética, salida esperada y criterio de evaluación; no inventar títulos ni afirmar que son SOP completas cuando no lo son.
- No crear nuevos productos, locutar, renderizar, publicar ni vender.

### quality — control independiente
- Comprobar trazabilidad de cada anexo contra los archivos fuente, privacidad, derechos, accesibilidad y claims.
- Verificar que el reporte no confunda 66 perfiles registrados con agentes activos (actualmente 0), ni 19 handlers con éxito operativo de 42 departamentos.
- Mantener ledger 7/11 y autonomy_enabled=false hasta pruebas reales y revisión del propietario.

### Criterio común
- Adjuntar ruta, SHA, run, prueba y limitación; distinguir CI, handlers deterministas, handoffs preparados y ejecución real.
- Presupuesto 0 €, Gemini OFF, no inferencia live, sin acciones externas, D13/microtareas excluidas.


## Vigésima ronda — órdenes paralelas tras run 51820293600 (25-12-2026)

### coordinator — ejecución trazable
- Revisar resumen, journal, handoff queue y peer-review queue del artefacto. Para cada task_id documentar: handler invocado, resultado, fingerprint, reviewer, estado de revisión y si el receptor ejecutó algo. No marcar handoff como ejecutado cuando sea solo preparado.
- Proponer un diseño de handoff de solo lectura y aprobación explícita: recepción, validación de hash, revisión por rol, resultado adjunto, evento auditable y estado terminal; no activar llamadas externas ni LLM.

### researcher — pruebas reales pendientes
- Preparar guion de aceptación del backup en navegador aislado, con datos sintéticos y comprobación de rollback; separar lo que el CI ya demuestra de lo que debe probar el propietario.
- Preparar guion de sincronización Android-PC con un registro sintético y criterios observables; no afirmar sincronización hasta que se complete en ambos dispositivos.
- Mantener la cuota Workers AI sin verificar y el modelo live apagado mientras no exista prueba de coste cero/no overage.

### content — calidad de Aula Digital
- Usar únicamente los títulos/IDs reales de AULA-001-S a AULA-024-S y los tres paquetes de productos existentes. Preparar una tabla de riesgos de exactitud, fuente, privacidad, derechos, accesibilidad y duración.
- Registrar que 24 guiones tienen estructura completa, no que estén aprobados; investigación pública del último worker fue 0 fuentes y no hay render ni publicación.
- Mantener borradores, no crear nuevos lotes ni publicar/vender.

### quality — verificación independiente
- Comprobar el cálculo de 28 operaciones y 28 resultados; auditar fingerprints y reviewer roles; buscar estados que pudieran dar una falsa impresión de ejecución real.
- Revisar los 42 departamentos y mantener la diferencia entre pipeline existente, auditoría programada, revisión manual y bloqueos; 66 perfiles no son 66 agentes activos.
- No cambiar los cuatro gates del ledger sin pruebas reales fechadas y atribuibles.

### Criterio común
- Entregar rutas, SHA, run, evidencia reproducible y limitaciones. Los handlers offline y las revisiones deterministas no son autonomía 24/7.
- 0 €, Gemini OFF, no inferencia live, sin acciones externas, D13/microtareas excluidas.


## Vigésimo primera ronda — órdenes paralelas (25-12-2026)

### coordinator
- Diseñar especificación de handoff verificable: `prepared` → `claimed` → `reviewed` → `completed` o `rejected`; receptor debe registrar actor/rol, task_id, hash de entrada, salida, timestamps y evento auditable. Si no hay invocación del handler receptor, estado final no puede ser completed.
- Preparar matriz no destructiva de los 7 archivos divergentes del PR #183, comparando main y rama; no rebase ni fusionar.

### researcher
- Redactar protocolo reproducible de backup/restore en navegador desechable con datos sintéticos, backup previo, importación, read-back, cancelación, rollback y limpieza; separar pruebas CI/VM de aceptación real.
- Redactar protocolo Android-PC con un único registro sintético, login separado, lectura cruzada, edición concurrente, conflicto, logout y criterios de éxito; no marcar gate hasta ejecución manual.
- No afirmar saldo gratuito de cuenta a partir de límites publicados; Workers AI sigue sin llamada live.

### content
- Preparar hoja de revisión por cada uno de los 24 guiones: afirmación verificable, fuente primaria requerida, riesgo, subtítulos, accesibilidad y revisión humana; sin inventar fuentes.
- Para los tres productos, crear matriz de pruebas de uso con entradas sintéticas y resultados esperados. Distinguir los 25/30/20 elementos estructurales de contenido validado y mantener Procesos como mapas si no hay SOP completas.
- No renderizar, publicar, vender ni abrir nuevos lotes.

### quality
- Auditar handoff_queue y journal del run 51820462604; detectar cualquier discrepancia entre resultados adjuntos, estados preparados y revisión del receptor.
- Mantener ledger 7/11 y perfiles activos 0 hasta evidencia verificable; confirmar que ninguna prueba altera datos reales.
- Revisar derechos, privacidad, exactitud y claims como pendientes si no hay fuentes.

### Regla común
- Entregar artefactos con SHA, run, prueba y limitaciones. No simular colaboración, LLM, agentes activos ni autonomía 24/7.
- 0 €, Gemini OFF, sin acciones externas, D13/microtareas excluidas.


## Vigésimo segunda ronda — órdenes paralelas (25-12-2026)

### coordinator
- Comprobar CI de commits c819131 y b6d77e9; inspeccionar el nuevo summary para confirmar que no quedan etiquetas que presenten el chequeo de política como revisión real de otro rol.
- Mantener la cola handoff como prepared_not_executed; proponer una especificación de ejecución del receptor con handler allowlisted, claim atómico, fingerprint y evento, sin activar LLM ni permisos externos.

### researcher
- Revisar el artefacto de departamentos y el estado de los cuatro gates; distinguir documentación de cuota pública y estado real de la cuenta.
- Revisar la matriz PR #183/#184 sin tocar ramas y entregar riesgos por archivo.

### content
- Verificar los tres productos existentes y los 24 guiones sin crear contenido nuevo; mantener borradores y 0 aprobaciones editoriales/comerciales hasta revisión humana.

### quality
- Verificar el cambio de nomenclatura, fingerprints y cobertura de pruebas; comprobar que no se cambió ningún permiso ni gate de autonomía.
- No atribuir una revisión al rol receptor hasta que exista un handler receptor realmente invocado.

### Regla común
- Entregar run, commit, SHA, artefacto y limitaciones. 0 €, Gemini OFF, sin inferencia live, sin acciones externas, D13/microtareas excluidas.


## Vigésimo tercer ciclo — órdenes paralelas actualizadas (25-12-2026)

### coordinator
- Tomar como referencia dispatcher 51828118286 y worker 51828118236; confirmar 5/5 jobs y 28/28 operaciones internas, pero mantener los 28 handoffs como prepared_not_executed.
- Diseñar el flujo receptor claim → verify fingerprint → review → completed/rejected, con claim atómico, idempotencia, evento auditable y prueba de concurrencia. No ejecutar el receptor ni cambiar permisos en esta ronda.
- Revisar PR #183 (19 ahead / 38 behind, draft y divergido) y PR #184 (draft apilado); preparar matriz de conflictos por archivo sin merge/rebase/force-push.

### researcher
- Conservar el informe de 10/13 fuentes; las cuatro fallidas son Comisión Europea 429, Payhip pricing 403, Payhip FAQ 403 y Ko-fi fee breakdown 403. Buscar alternativas oficiales solo si se pueden recuperar sin autenticación ni gasto; registrar URL, fecha y limitaciones.
- Preparar protocolo de lectura de cuota Workers AI sin inferencia, sin consumir cuota y sin habilitar facturación. No confundir la estimación pública de 10.000 Neurons/día con cuota garantizada de la cuenta.
- Preparar checklist reproducible de backup/restauración en perfil temporal y prueba Android-PC con datos sintéticos; ambas requieren aceptación manual del propietario.

### content
- Mantener AULA-027, 24 guiones y los tres productos como borradores. No renderizar, publicar, vender ni crear cuentas.
- Preparar matriz afirmación-fuente y revisión de derechos/privacidad/subtítulos; indicar explícitamente 0 vídeos renderizados, 0 publicaciones y 0 aprobaciones editoriales/comerciales.

### quality
- Verificar 28 fingerprints, integridad de handoffs y separación entre filtro determinista y revisión real del receptor.
- Mantener 42 departamentos auditados, 66 perfiles registrados, 0 perfiles activos y permisos externos desactivados; los campos heredados desconocidos siguen bloqueados.
- Mantener ledger 7/11 hasta pruebas reales de cuota, inferencia, navegador y Android-PC. Comprobar aprendizaje: 9 candidatos, 0 persistidos, no atribuir aprendizaje autónomo.

### Regla común
- Evidencia fechada, atribuible y reproducible; diferenciar CI, handlers offline, inferencia real, aprobación humana y operación persistente. 0 €, Gemini OFF, sin acciones externas, D13/microtareas excluidas.


## Vigésimo cuarto ciclo — órdenes paralelas corregidas (25-12-2026)

### coordinator
- Usa como evidencia los runs 51828276649 y 51828281254 (ambos 5/5 jobs); separa 28 tareas internas completadas de los 28 handoffs que siguen prepared_not_executed.
- En cada ciclo vuelve a consultar PR #183/#184; no reutilices cifras antiguas. Último snapshot: #183 19 ahead/40 behind main; #184 12 commits ahead sobre la rama #183. Sin mutaciones de ramas.
- Prepara diseño técnico de claim/review del receptor, pero no lo presentes como implementado hasta tener handler invocado, persistencia, idempotencia, auditoría y prueba de concurrencia.

### researcher
- Mantén los cuatro gates pendientes sin cambios: cuota gratis de cuenta, inferencia real, aceptación de backup/restauración en navegador y sincronización Android-PC.
- Comprueba fuentes oficiales y estado real de cuota sin consumir inferencia ni activar facturación. No reutilices estimaciones de 10.000 Neurons/día como garantía de cuenta.
- Prepara pruebas reproducibles con datos sintéticos para navegador y dos dispositivos; aceptación manual pendiente.

### content
- Mantén 24 guiones y tres productos como borradores. No renderizar, publicar, vender, crear cuentas ni abrir microtareas.
- Continúa matriz afirmación-fuente, derechos, privacidad, accesibilidad y subtítulos; 0 aprobaciones editoriales/comerciales.

### quality
- Comprueba el commit 57dfd831 y los tests de mandatos; no atribuyas CI hasta que exista un run asociado.
- Repite auditoría de fingerprints y estados prepared_not_executed; conserva ledger 7/11 y perfiles activos 0.
- Distingue filtro determinista offline de revisión real por otro rol.

### Regla común
- 0 €, Gemini OFF, 0 inferencia live, 0 acciones externas. No habilitar permisos, publicar ni contactar terceros. D13/microtareas excluidas.


## Vigésimo quinto ciclo — órdenes paralelas (25-12-2026)

### coordinator
- Registrar 51833267831 y 51833306594 (dispatcher 5/5) y 51833306538 (supervised worker success); revisar el resumen de 28 tareas sin confundirlo con revisión del receptor.
- Preparar diseño de validación de receptor: claim atómico, fingerprint verificado, estado de validación independiente, idempotencia, concurrencia y evento auditable. El filtro determinista actual no debe cambiarse de nombre ni presentarse como revisión entre agentes.
- Comparar PR #183/#184 con datos frescos en cada ciclo; snapshot actual #183 19 ahead/44 behind, #184 12 commits apilados. Sin mutar ramas.

### researcher
- Mantener cuota gratuita de cuenta e inferencia real como no verificadas. No consumir Neurons, no activar Gemini ni facturación.
- Mantener protocolo de aceptación de backup/restauración con perfil de navegador aislado y sincronización Android-PC con dos dispositivos/datos sintéticos; una prueba cloud aislada exitosa no sustituye estas aceptaciones.
- Fuentes públicas: registrar URLs, fechas, estados HTTP y extractos recuperables; no extrapolar requisitos o tarifas de fuentes bloqueadas.

### content
- Verificar los 24 guiones y tres productos actuales; mantener borradores y 0 aprobaciones editoriales/comerciales. No crear más unidades ni renderizar/publicar/vender.
- Seguir preparando matriz de afirmación-fuente, derechos, privacidad, accesibilidad y subtítulos de AULA-027.

### quality
- Verificar 28 handoffs, fingerprints y estado prepared_not_executed; comprobar que receiving_roles_executed=false siga explícito.
- Mantener readiness 7/11, 4 gates bloqueados, 42 departamentos, 66 perfiles y 0 activos.
- Separar pruebas CI/aisladas de aceptación manual de navegador y móvil.

### Regla común
- Paralelizar tareas independientes, pero no lanzar ciclos redundantes ni carreras de commits. Entregar evidencia y límites. 0 €, Gemini OFF, sin inferencia live ni acciones externas. D13/microtareas excluidas.


## Vigésimo sexto ciclo — órdenes paralelas (25-12-2026)

### coordinator
- Registrar run 51833549282 (5/5) y Pages 51833547321 (success). Separar 28/28 operaciones internas de los 28 handoffs preparados; receiving_roles_executed=false.
- Diseñar puente handoff→D1 job interno con receptor allowlisted, hash SHA-256, sourceTaskId idempotente, claim por revision y eventos append-only. Primera fase sin IA, sin ejecución externa y sin autoaprobación.
- Comparar PR #183/#184 en cada ciclo; snapshot actual #183 19 ahead/45 behind, #184 12 ahead sobre #183. Sin mutaciones.

### researcher
- El Worker expone /api/agents/run y /api/agents/team-run bajo owner auth; confirmar configuración de coste cero sin consumir inferencia. No inferir disponibilidad actual por pruebas históricas.
- Mantener cuota gratis e inferencia real como gates bloqueados. Preparar matriz de prueba de cuota con captura de configuración y política no-overage.
- Preparar guion de aceptación navegador y Android-PC con datos sintéticos, revision conflicts y rollback; no declarar validación sin ejecución manual.

### content
- Mantener 24 guiones y 3 productos como borradores, 0 renderizados/publicados/aprobados. Priorizar claim-source, derechos, privacidad, subtítulos y revisión de AULA-027.
- No abrir unidades nuevas ni microtareas; no renderizar ni vender.

### quality
- Revisar diseño de puente D1 contra owner auth, internal scope, status transitions, optimistic revision, append-only events, idempotency, duplicate races, crash recovery y no auto-retry.
- Verificar que claim/ack no se llame peer review ni complete el handoff semántico. Solo un receptor que procese y produzca un resultado identificable podrá acreditar revisión real.
- Mantener 7/11, cuatro gates bloqueados, 42 departamentos, 66 perfiles y 0 activos.

### Regla común
- Paralelizar investigación, contenido, QA y coordinación sin carreras de escritura ni ciclos redundantes. 0 €, Gemini OFF, sin inferencia live ni acciones externas. D13/microtareas excluidas.
