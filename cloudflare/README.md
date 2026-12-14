# REGI API — Cloudflare Worker

## Estado real del servicio

El Worker desplegado es una pasarela **solo Gemini** con autenticación del propietario. No es un sistema multiagente autónomo ni una memoria sincronizada completa.

Endpoints implementados en `cloudflare/worker.js`:

- `GET /api/health`: comprueba que el Worker responde.
- `GET /api/ai/status`: requiere token del propietario e informa de si Gemini está configurado; no garantiza cuota ni disponibilidad.
- `POST /api/ai/chat`: requiere token del propietario y acepta únicamente `provider: "gemini"`.
- `GET /api/sync/state` y `PUT /api/sync/state`: requieren autenticación y un binding D1 llamado `REGI_DB`.
- `GET /api/google/status`: informa que Drive y Sheets no están conectados.

CORS permite únicamente el origen `https://pelucglobal-tech.github.io`.

## Coste y credenciales

- El repositorio mantiene la política de presupuesto inicial de 0 €.
- No añadir proveedores, hosting, bases de datos ni servicios de pago sin autorización específica.
- La API de Gemini puede tener cuotas gratuitas y límites sujetos a la cuenta y al proveedor. Antes de usarla, el propietario debe comprobar el plan, la cuota disponible y las condiciones vigentes. Una clave API no demuestra que las llamadas sean gratuitas.
- `REGI_OWNER_TOKEN` y `GEMINI_API_KEY` deben guardarse como secretos de Cloudflare, nunca en el frontend, el repositorio ni los informes.
- No pegar tokens, contraseñas ni claves en el chat.

## Sincronización D1 — pendiente de vinculación

El código de sincronización ya existe, y el esquema está en `cloudflare/d1-regi-sync-schema.sql`. Sin embargo, `cloudflare/wrangler.toml` debe declarar un binding llamado `REGI_DB` asociado a una base D1, y esa base debe contener la tabla `regi_sync_state`.

Mientras falte ese binding, la ruta de sincronización responde con `503 cloud_sync_not_configured`. Por tanto, **no se debe presentar la memoria como sincronizada entre dispositivos**.

Antes de habilitarla:

1. Comprobar el plan y los límites actuales de Cloudflare, sin seleccionar opciones de pago.
2. Verificar si ya existe una base D1 para REGI; no crear duplicados.
3. Confirmar expresamente el nombre de la base y su identificador.
4. Vincularla con el binding `REGI_DB` y aplicar el SQL de este repositorio.
5. Probar lectura, escritura, conflicto de revisión y rechazo de campos sensibles.
6. Confirmar que no se guardan credenciales ni datos sensibles en el estado sincronizado.

No ejecutar esos pasos si implican contratar un servicio o aceptar cargos.

## Despliegue

El flujo `.github/workflows/deploy-regi-worker.yml` despliega el Worker mediante Wrangler. Utiliza el secreto `CLOUDFLARE_API_TOKEN`; no mostrar ni registrar su valor.

Tras un despliegue, comprobar:

- `https://regi-api.pelucglobal.workers.dev/api/health`
- `https://regi-api.pelucglobal.workers.dev/api/google/status`
- `/api/sync/state` debe devolver un estado coherente con la configuración D1; un 401 sin token es esperado y un 503 indica que la base no está vinculada.

## Límites permanentes

- El propietario conserva la decisión final.
- Sin autorización específica no se compra, gasta, publica, contacta, contrata, acepta compromisos ni comparte información externamente.
- Los perfiles de agentes permanecen inactivos hasta recibir permisos concretos.
- El Worker no realiza acciones externas por cuenta propia.
- Google Drive/Sheets, memoria multi-dispositivo, cola cloud persistente y orquestación multiagente siguen pendientes de integración y verificación.
