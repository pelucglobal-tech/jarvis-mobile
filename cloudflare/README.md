# REGI API — Cloudflare Worker

## Estado actual

El Worker implementa la pasarela multi-IA segura de REGI (v0.2.0):

- `GET /api/health`: estado y versión del servidor.
- `GET /api/ai/status`: indica qué secretos están configurados (no valida las claves).
- `POST /api/ai/chat`: consulta un único proveedor por petición: `openai`, `gemini` o `claude`.
- `GET /api/google/status`: Google Drive y Sheets siguen desconectados.
- CORS solo permite `https://pelucglobal-tech.github.io`.
- El chat requiere `Authorization: Bearer <REGI_OWNER_TOKEN>`.
- Las claves de proveedores solo se leen desde secretos de Cloudflare; nunca desde el navegador.

## Secretos necesarios en Cloudflare

En el Worker `regi-api`, abre **Settings → Variables and Secrets** y añade como secretos (no como variables públicas):

| Nombre | Obligatorio | Uso |
|---|---:|---|
| `REGI_OWNER_TOKEN` | Sí | Token privado de acceso de REGI, mínimo 32 caracteres aleatorios |
| `OPENAI_API_KEY` | No | Acceso a OpenAI Responses API |
| `GEMINI_API_KEY` | No | Acceso a Gemini Interactions API |
| `ANTHROPIC_API_KEY` | No | Acceso a Claude Messages API |

Modelos opcionales (variables normales, no claves):

- `OPENAI_MODEL` (por defecto `gpt-6.2-astra`)
- `GEMINI_MODEL` (por defecto `gemini-3.8-flash`)
- `ANTHROPIC_MODEL` (por defecto `claude-sonnet-5-5`)

No configures claves todavía si no has creado las cuentas/API keys y revisado los límites y precios. Las API de proveedores pueden generar cargos separados de las suscripciones de sus chats. REGI no debe enviar una solicitud a varios proveedores automáticamente: cada llamada es explícita y puede generar consumo.

## Despliegue

El flujo de GitHub Actions intenta desplegar `cloudflare/worker.js` con Wrangler. Si el flujo falla, abre el registro de la ejecución y corrige primero los permisos del token de Cloudflare. Como alternativa manual:

1. En Cloudflare, abre el Worker `regi-api`.
2. Abre **Edit code**.
3. Sustituye el código por el contenido completo de `worker.js`.
4. Pulsa **Deploy**.
5. Comprueba `https://regi-api.pelucglobal.workers.dev/api/health` y `/api/ai/status`.

## Seguridad y límites

- No pegues claves, contraseñas ni tokens en el chat ni en el código de la web.
- No guardes el token del propietario en localStorage ni en el frontend.
- No se permite ejecutar compras, pagos, publicaciones, mensajes, contrataciones ni compromisos.
- Cada proveedor se consulta individualmente; no hay todavía orquestación paralela ni memoria compartida.
- Google Drive/Sheets, sesiones de usuario y base de datos privada siguen pendientes.
- No cambiar el `index.html` de producción ni habilitar acciones externas sin autorización expresa.
