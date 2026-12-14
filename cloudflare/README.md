# REGI API — Cloudflare Worker

## Estado verificado (14 de diciembre de 2026)

El Worker desplegado es una pasarela limitada a Gemini con autenticación del propietario y una ruta de sincronización D1 protegida. **No es todavía un sistema multiagente autónomo ni la aplicación móvil está sincronizando automáticamente su estado.**

Infraestructura verificada:
- Base D1 `regi-memory` creada por el propietario en Cloudflare, región Western Europe.
- Tabla `regi_sync_state` y registro inicial creados; consulta `SELECT *` confirmó revision 0 y estado `{}`.
- `cloudflare/wrangler.toml` declara el binding `REGI_DB` con el ID de la base D1.
- Despliegue del Worker mediante GitHub Actions completado correctamente: https://github.com/pelucglobal-tech/jarvis-mobile/actions/runs/49308298400
- El workflow comprobó `GET /api/health` (HTTP 200) y que `GET /api/sync/state` sin token devuelve HTTP 401 `owner_authentication_required`.
- Las pruebas automatizadas cubren lectura/escritura simulada, autenticación, conflicto de revisión, límites de tamaño y rechazo de campos sensibles.

Pendiente de verificación:
- Una prueba autenticada de extremo a extremo contra la D1 real (GET y PUT con el secreto del propietario) no se ha ejecutado.
- La interfaz estática REGI todavía no tiene un flujo seguro de sesión/autenticación para consumir `/api/sync/state`; por tanto, no afirmar que la memoria se sincroniza entre dispositivos.
- No se ha comprobado desde un navegador del propietario que el endpoint de salud responda; el smoke test de GitHub sí lo comprobó durante el despliegue.

## Endpoints

- `GET /api/health`: comprueba que el Worker responde.
- `GET /api/ai/status`: requiere token del propietario e informa de si Gemini está configurado; no garantiza cuota ni disponibilidad.
- `POST /api/ai/chat`: requiere token del propietario y acepta únicamente `provider: "gemini"`.
- `POST /api/auth/session`: intercambia `REGI_OWNER_TOKEN` por una sesión HMAC temporal de 15 minutos. El token temporal se entrega una sola vez y debe mantenerse solo en memoria del navegador; no guardarlo en `localStorage`, archivos ni URL. La clave de firma se deriva del secreto del propietario y deja de validar si este se rota.\n- `GET /api/sync/state` y `PUT /api/sync/state`: aceptan el token de propietario para operaciones de mantenimiento o una sesión temporal y requieren binding D1 `REGI_DB`.
- `GET /api/google/status`: informa que Drive y Sheets no están conectados.

CORS permite únicamente el origen `https://pelucglobal-tech.github.io`.

## Coste y credenciales

- El repositorio mantiene la política de presupuesto inicial de 0 €.
- No añadir proveedores, hosting, bases de datos ni servicios de pago sin autorización específica.
- La API de Gemini puede tener cuotas gratuitas y límites sujetos a la cuenta y al proveedor. Antes de usarla, el propietario debe comprobar el plan, la cuota disponible y las condiciones vigentes. Una clave API no demuestra que las llamadas sean gratuitas.
- `REGI_OWNER_TOKEN` y `GEMINI_API_KEY` deben guardarse como secretos de Cloudflare/GitHub, nunca en el frontend, el repositorio ni los informes.
- No pegar tokens, contraseñas ni claves en el chat.
- No introducir el token de propietario en JavaScript público ni persistirlo en localStorage de una web estática. La integración de la interfaz requiere un mecanismo de sesión seguro, con autenticación del propietario y caducidad/revocación.

## Sincronización D1

La tabla `regi_sync_state` está creada y el binding `REGI_DB` está declarado en Wrangler. La API ofrece sesiones HMAC temporales de 15 minutos, mantiene autenticación obligatoria y aplica control de revisión optimista, tamaño máximo de 200 KiB y bloqueo de campos que parezcan credenciales. Las pruebas automatizadas de sesión y API usan D1 simulada; todavía no equivalen a una prueba autenticada contra la D1 real.

Antes de habilitar sincronización desde la aplicación:
1. Diseñar un mecanismo de autenticación de propietario que no exponga el token permanente al frontend público.
2. Ejecutar una prueba autenticada de lectura y escritura contra la D1 real usando secretos fuera del navegador y sin registrarlos.
3. Probar conflicto de revisión y rechazo de campos sensibles contra la base real.
4. Integrar la sincronización con la aplicación con confirmación de usuario, manejo de conflictos y modo local de respaldo.
5. Documentar recuperación y exportación de datos.

No afirmar que la memoria está sincronizada entre dispositivos hasta completar y verificar estos pasos.

## Límites permanentes

- El propietario conserva la decisión final.
- Sin autorización específica no se compra, gasta, publica, contacta, contrata, acepta compromisos ni comparte información externamente.
- Los perfiles de agentes permanecen inactivos hasta recibir permisos concretos.
- El Worker no realiza acciones externas por cuenta propia.
- Google Drive/Sheets OAuth, publicación, sincronización automática desde la app y orquestación multiagente siguen pendientes de integración y verificación.
