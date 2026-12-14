# REGI — Verificación de audio de 24 Shorts (14-12-2026)

## Resultado
La ejecución `49278451089` del workflow **REGI - Render Aula Digital Shorts** terminó con éxito. Los seis lotes y la verificación/paquetizado agregado finalizaron en `success`.

- Commit probado: `6379068b146e9ac31c564eb669a4d45720679601`.
- Artefacto de revisión: `regi-aula-digital-shorts-drafts-49278451089` (24 MP4 y 24 SRT).
- Resolución comprobada: 720 × 1280 en los 24 vídeos.
- Audio presente: 24/24.
- Duraciones comprobadas: 20–24 segundos.
- Pico de audio medido con FFmpeg astats: mínimo -1.93 dBFS; máximo -1.59 dBFS; media -1.85 dBFS.
- Los 24/24 vídeos cumplen el margen exigido de pico máximo ≤ -1.0 dBFS.

## Cambios técnicos incluidos
- Limitador de locución añadido al proceso de generación.
- Codificación AAC ajustada a 128 kb/s.
- QA automatizada mide el pico de audio y falla si supera -1.0 dBFS.

## Límites de esta verificación
- El control es técnico y automatizado; no sustituye escuchar individualmente las 24 locuciones.
- No certifica derechos/licencias de todos los recursos audiovisuales.
- La revisión visual anterior fue una inspección de fotogramas representativos; conviene mejorar el formato con demostraciones visuales reales.
- No se ha conectado OAuth de YouTube ni se ha publicado ningún vídeo.
- `publishing_authorized=false` y `external_actions=false`: se mantienen cerradas las acciones externas y la publicación requiere autorización expresa del propietario.

## Próximo paso recomendado
Escucha y revisión editorial humana de los 24 borradores, resolver derechos de recursos, y producir un piloto con demostraciones visuales antes de rehacer el lote completo.
