# REGI API — Cloudflare Worker

## Estado actual

Este Worker es únicamente el arranque seguro de REGI (v0.1.0). Expone:

- `GET /` y `GET /api/health`: estado del servidor.
- `GET /api/google/status`: informa que Google todavía no está conectado.
- No acepta escrituras ni ejecuta acciones externas.
- CORS permite el origen de GitHub Pages de PELUC GLOBAL GROUP.

## Despliegue inicial

1. En Cloudflare, abre el Worker `regi-api`.
2. Abre **Edit code** (Editar código).
3. Sustituye el ejemplo Hello World por el contenido completo de `worker.js`.
4. Pulsa **Deploy**.
5. Comprueba `https://regi-api.pelucglobal.workers.dev/api/health`.

## Próximas fases (todavía no habilitadas)

1. Configurar el proyecto OAuth de Google y la pantalla de consentimiento.
2. Añadir autenticación exclusiva del propietario.
3. Guardar tokens OAuth cifrados y protegidos en el backend.
4. Implementar permisos mínimos para Drive y Sheets.
5. Añadir registro de auditoría y pruebas antes de habilitar operaciones.

No introduzcas contraseñas, secretos OAuth ni tokens en GitHub, en el código del navegador o en mensajes. Los secretos se añadirán únicamente en **Cloudflare Worker Settings → Variables and Secrets** cuando el flujo esté preparado.

No cambiar el `index.html` de producción ni habilitar acciones externas sin autorización expresa.