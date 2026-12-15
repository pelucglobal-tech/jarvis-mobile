# REGI MOBILE v0.8.36

Fecha: 15-12-2026

## Cambios
- La interfaz identifica la API de REGI como conectada y pendiente de validación desde el dispositivo del propietario.
- El pie de página distingue la disponibilidad del backend Gemini/nube de la validación real en el navegador móvil.
- La raíz del sitio redirige a `preview/v0835/index.html`, que conserva el directorio técnico existente para no romper rutas ni datos locales.
- Se actualiza el procedimiento de recuperación para registrar el despliegue confirmado del Worker, la prueba real de Gemini, la prueba reversible D1 y 90 pruebas automáticas correctas.

## Validación confirmada
- Worker Cloudflare `regi-api`: despliegue correcto en GitHub Actions `49636800675`.
- API health: HTTP 200.
- Autenticación: lectura privada sin credenciales devuelve 401; lectura autenticada D1 correcta.
- Gemini: una petición real de prueba devuelve texto; el contenido se mantiene fuera de los registros.
- D1: escritura/lectura temporal en categoría de prueba y restauración de la instantánea original correctas.
- Pruebas automáticas combinadas: 90 correctas, 0 fallidas.

## Pendiente
- La publicación de GitHub Pages está en curso para el commit de esta versión.
- El propietario debe comprobar en Android la sesión de propietario y la conexión desde REGI > Mi acceso / Conexiones / Hablar.
- No se ha validado aún recuperación real entre dos dispositivos.
- No hay agentes autónomos activos, vídeo renderizado, contenido publicado ni ingresos generados.

## Seguridad
No se amplían permisos. REGI no puede gastar, comprar, publicar, contactar externamente, crear cuentas, solicitar trabajos ni aceptar compromisos sin autorización expresa del propietario.