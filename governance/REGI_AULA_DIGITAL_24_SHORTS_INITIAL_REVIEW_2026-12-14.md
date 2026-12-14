# REGI — Revisión técnica y visual inicial de 24 Shorts de Aula Digital
Fecha: 2026-12-14
Ejecución revisada: https://github.com/pelucglobal-tech/jarvis-mobile/actions/runs/49277460171
Artefacto: `regi-aula-digital-shorts-drafts-49277460171` (24 Shorts)

## Alcance
Se descargó e inspeccionó el paquete de revisión generado por GitHub Actions. Se comprobaron los 24 MP4, sus 24 subtítulos SRT, metadatos de vídeo/audio, duración y sincronización temporal de los subtítulos. Se generó una hoja de contacto con tres fotogramas de muestra por vídeo (inicio, zona media y tramo final). Esto es una revisión técnica y visual inicial; no sustituye escuchar íntegramente cada locución ni la aprobación editorial humana.

## Resultado técnico
- 24/24 vídeos presentes.
- 24/24 vídeos en formato vertical 720 × 1280.
- Duraciones observadas: entre 20 y 24 segundos.
- 24/24 incluyen pista de audio.
- 24/24 incluyen archivo SRT asociado.
- No se detectaron subtítulos cuyo último cue exceda la duración del vídeo.
- Los 24 clips mantienen una plantilla gráfica coherente: fondo oscuro, paleta azul/verde, texto principal centrado y elementos de marca.

## Revisión visual inicial
La hoja de contacto confirma consistencia de formato y composición en los 24 vídeos. El enfoque es de tarjetas tipográficas animadas/estáticas, no de demostración práctica con capturas de pantalla o imágenes de apoyo. Es válido como primer prototipo de bajo coste, pero puede limitar retención y diferenciación en Shorts.

Mejoras recomendadas antes de publicar:
1. Introducir demostraciones visuales reales o mockups sencillos que ilustren cada consejo (sin datos personales ni marcas ajenas innecesarias).
2. Revisar legibilidad en pantalla móvil: tamaño de texto secundario, contraste y zona segura respecto a botones/subtítulos de YouTube.
3. Evitar que el texto en pantalla repita exactamente toda la locución; priorizar una idea breve y una demostración.
4. Escuchar cada locución completa para revisar pronunciación, pausas, volumen y naturalidad. La mera presencia de una pista de audio no certifica calidad de voz.
5. Comprobar licencia y procedencia de todos los recursos visuales y sonoros antes de publicar. Esta revisión no certifica derechos de terceros.

## Revisión editorial del contenido
Los 24 temas son adecuados para una línea inicial de alfabetización digital: fundamentos de IA, prompts, verificación de información, privacidad, seguridad de cuentas, copias de seguridad, Wi-Fi, QR, descargas, extensiones y detección de falsas alertas. Se identifican consejos prudentes y orientados a seguridad.

Puntos que requieren especial cuidado:
- El consejo sobre Wi-Fi público debe evitar sugerir que una conexión de confianza garantiza por sí sola la seguridad.
- Las recomendaciones de seguridad deben mantenerse generales y, cuando se mencionen funciones concretas, enlazarse a documentación oficial en la descripción final.
- Los vídeos sobre IA e imágenes deben distinguir entre señales de sospecha y pruebas concluyentes; una herramienta de detección no debe presentarse como infalible.

## Decisión y puertas de seguridad
Estado recomendado: `technical_qa_passed_owner_review_pending`.
- No equivale a aprobación editorial final.
- No se ha certificado la escucha humana de las 24 locuciones.
- No se ha certificado la licencia de cada recurso.
- `publishing_authorized=false`.
- `external_actions=false`.
- No se ha conectado OAuth de YouTube ni se ha publicado contenido.

## Próximos pasos
1. Revisar los 24 vídeos en móvil y escuchar las locuciones.
2. Mejorar un vídeo piloto con una demostración visual y comparar su claridad/retención con la plantilla actual.
3. Validar fuentes, derechos y metadatos finales.
4. Mantener publicación bloqueada hasta autorización expresa del propietario.
