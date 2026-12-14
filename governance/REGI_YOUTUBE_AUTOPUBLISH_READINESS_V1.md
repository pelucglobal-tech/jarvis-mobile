# REGI — Preparación para publicación automática en YouTube

Fecha de revisión: 2026-12-14

## Estado verificado

- El workflow `.github/workflows/regi-render-aula-shorts.yml` genera tres lotes de borradores verticales, ejecuta QA y guarda los resultados como artefacto durante 7 días.
- Se ejecuta semanalmente los lunes a las 08:35 UTC y también ante cambios relevantes o ejecución manual.
- El workflow no contiene autenticación de YouTube, no llama a la API de YouTube y no publica.
- No existe actualmente un workflow `regi-publish-youtube.yml` ni un publicador `regi-youtube-publisher.js` en las rutas revisadas.
- La publicación externa permanece bloqueada hasta autorización expresa del propietario.

## Etapas para activar la publicación

### Etapa 1 — Producción automática (parcialmente disponible)
1. Preparar guion, título, descripción, etiquetas y subtítulos.
2. Renderizar vídeo y comprobar duración, resolución, audio, subtítulos y existencia del archivo.
3. Guardar paquete de revisión y evidencia de QA.
4. Verificar licencias y derechos de cada recurso visual/audio.
5. Marcar cada pieza como `ready_for_owner_review`; nunca publicarla desde este flujo.

### Etapa 2 — Conexión segura a YouTube (pendiente)
1. El propietario inicia OAuth 2.0 y concede únicamente el alcance `youtube.upload`.
2. El token de actualización se guarda como secreto protegido, nunca en el repositorio, frontend, artefactos o logs.
3. Comprobar canal autenticado y confirmar que es el canal correcto.
4. Probar primero una carga `private` o `unlisted`, con aprobación expresa.
5. Comprobar resultado, metadatos y eliminación/corrección de la prueba si el propietario lo solicita.

La API oficial requiere OAuth 2.0 para insertar vídeos. La clave API por sí sola no concede permiso de publicación.

### Etapa 3 — Publicación programada (bloqueada hasta autorización)
1. Exigir una autorización explícita y registrada para activar publicación automática en el canal seleccionado.
2. Definir frecuencia, franjas horarias, categorías, privacidad inicial y límites máximos.
3. Mantener revisión humana para contenidos infantiles, afirmaciones sensibles, licencias dudosas y cualquier contenido con riesgo.
4. Usar idempotencia para evitar subir dos veces la misma pieza.
5. Por defecto, no publicar si faltan evidencias, hay errores de QA, no hay autorización vigente o el canal autenticado no coincide.
6. Registrar ID del vídeo, fecha, título, estado y enlace tras cada publicación.
7. Incorporar un interruptor de parada inmediata y un modo solo borradores.

## Reglas de seguridad y coste

- Presupuesto inicial: 0 €. No contratar servicios ni habilitar recursos de pago.
- La cuota de YouTube Data API es una cuota técnica, no un coste monetario por sí misma; consultar los límites vigentes del proyecto antes de operar.
- No guardar claves OAuth en el código, en el navegador público ni en artefactos descargables.
- El workflow actual de render no debe recibir secretos de YouTube.
- No publicar automáticamente contenido PELUC KIDS hasta que el propietario apruebe público objetivo, criterios editoriales y controles de protección infantil.
- No asumir que una cuenta, canal o permiso está conectado hasta comprobarlo mediante OAuth.

## Criterio para declarar “publicación automática activa”

Solo se declarará activa después de completar y verificar:
- OAuth autorizado por el propietario.
- Canal correcto identificado.
- Prueba de carga aprobada.
- Calendario y límites confirmados por el propietario.
- Guardas de QA, derechos, idempotencia y parada probadas.
- Autorización explícita de publicación automática registrada.

Hasta entonces, REGI puede producir borradores y paquetes listos para revisión, pero no publicar.
