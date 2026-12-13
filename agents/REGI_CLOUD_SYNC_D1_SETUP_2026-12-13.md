# REGI — Sincronización compartida D1: estado y activación segura

Fecha: 2026-12-13

## Qué queda preparado
- Endpoint autenticado del propietario: `GET/PUT /api/sync/state`.
- Binding esperado: `REGI_DB`.
- Esquema SQL: `cloudflare/d1-regi-sync-schema.sql`.
- Control de concurrencia por revisión (`expectedRevision`) para evitar sobrescrituras silenciosas.
- Bloqueo de campos que parezcan contraseñas, tokens, credenciales, claves API o autorización.
- Límite de payload: 200 KiB.
- Sin binding D1, el endpoint responde `503 cloud_sync_not_configured`; no crea recursos ni guarda datos.

## Activación pendiente
1. Confirmar que la cuenta Cloudflare del proyecto está en Workers Free.
2. En Cloudflare, crear una base D1 llamada `regi-shared-state`.
3. Ejecutar el SQL de `cloudflare/d1-regi-sync-schema.sql`.
4. Añadir el binding `REGI_DB` al Worker `regi-api`, apuntando a esa base.
5. Verificar que la base está creada y el binding asociado; luego probar GET/PUT con el token del propietario desde el dispositivo del propietario.
6. Solo después integrar el cliente de sincronización con la copia de seguridad local. La copia local debe mantenerse como respaldo y no ser reemplazada por un error de red.

## Coste y límites (verificados en documentación oficial consultada el 2026-12-13)
- Cloudflare D1 está disponible en Workers Free.
- Workers Free incluye hasta 10 bases D1 por cuenta, 5 millones de filas leídas al día, 100.000 filas escritas al día y 5 GB de almacenamiento total compartido.
- D1 está disponible en Workers Free y Workers Paid. Una única base `regi-shared-state` cabe dentro de la cuota gratuita de 10 bases si la cuenta está realmente en Workers Free y no ha agotado esa cuota.
- En Workers Free, superar los límites diarios detiene las consultas hasta el reinicio a las 00:00 UTC; Cloudflare no las convierte automáticamente en consumo de pago. Al alcanzar el límite de almacenamiento, no se podrán añadir datos ni crear/modificar estructuras hasta liberar espacio.
- En Workers Paid se incluyen 100.000 bases; cada base adicional cuesta 0,10 USD/mes incluso vacía. No activar ese plan ni aceptar ese coste.
- Al exceder los límites diarios Free, las consultas dejan de funcionar hasta el reinicio diario; no se convierten automáticamente en uso de pago.
- Workers Free tiene 100.000 solicitudes al día. Al alcanzar el límite, las solicitudes dejan de funcionar; no se debe cambiar a Workers Paid.
- La documentación oficial confirma que D1 tiene cuota Workers Free, pero no se ha comprobado el plan real, la cuota de bases disponible ni el estado de facturación de la cuenta del proyecto. Antes de crear la base, verificar en el panel que la cuenta está en Workers Free, que quedan bases gratuitas disponibles y que no existe un plan de pago activo.
- No introducir tarjeta, activar Workers Paid, aumentar límites ni aceptar cargos. Si el panel solicita upgrade o forma de pago para continuar, detener el proceso.

Fuentes oficiales:
- https://developers.cloudflare.com/d1/platform/pricing/
- https://developers.cloudflare.com/workers/platform/limits/
- https://developers.cloudflare.com/workers/platform/pricing/

## Estado de la interfaz (actualización 2026-12-13)\n- La vista previa `preview/v0835` ya permite seleccionar categorías permitidas y generar una vista previa local validada.\n- La vista previa no hace `fetch`, no sube datos y no lee categorías no seleccionadas.\n- El cliente de sincronización sigue sin conectarse a la interfaz; no activar `pull`/`push` hasta tener D1 y binding probados.\n\n## Seguridad y límites
- No se sincronizan secretos, tokens de propietario, contraseñas ni claves API.
- Solo se expone el endpoint al propietario autenticado.
- No se crean cuentas, no se publican contenidos, no se contacta con terceros y no se realizan compras.
- El endpoint no está conectado todavía a la interfaz REGI; esta fase solo prepara y prueba el backend.
- No es todavía memoria multi-dispositivo activa. Se requiere crear D1 y enlazar el binding manualmente.
