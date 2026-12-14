# REGI — Informe de validación del piloto visual animado V2
Fecha: 2026-12-14
Workflow: https://github.com/pelucglobal-tech/jarvis-mobile/actions/runs/49282995468
Commit validado: d366e68f553f61b2bbb1abdd63c7e71d6eba0f54
Artefacto: regi-aula-digital-animated-visual-pilot (ID 16748996485)
Caducidad del artefacto: 2026-12-28T12:10:42Z

## Resultado
La ejecución de GitHub Actions terminó en `success`. Se descargó el ZIP y se inspeccionaron los cuatro MP4, los cuatro SRT y el manifiesto.

| ID | Duración | Resolución | Audio pico medido |
|---|---:|---|---:|
| AULA-018-S | 19,86 s | 720x1280 | -1,85 dBFS |
| AULA-021-S | 22,18 s | 720x1280 | -1,86 dBFS |
| AULA-023-S | 22,79 s | 720x1280 | -1,87 dBFS |
| AULA-024-S | 23,44 s | 720x1280 | -1,87 dBFS |

Cada vídeo contiene audio y cuatro cues SRT separados por saltos de línea reales. QA automático verifica:
- 4 MP4 y 4 SRT presentes.
- Resolución vertical 720x1280.
- Audio y duración entre 12 y 45 segundos.
- Pico de audio <= -1 dBFS.
- Cuatro cues SRT con estructura de tiempo.
- `publishing_authorized=false` y `external_actions=false`.

## Alcance de la revisión visual
Se generó una hoja de contacto con fotogramas de muestra de los cuatro vídeos. Los temas tienen ilustraciones vectoriales originales distintas (QR no escaneable, aviso de alerta, extensión y paisaje/imagen) con movimiento suave de zoom.

No son todavía escenas realistas ni demostraciones de interfaz real: la animación actual se limita a movimiento de cámara sobre tarjetas gráficas. Debe describirse como piloto visual animado, no como producción audiovisual final.

## Pendiente antes de publicar
- Escucha humana de las cuatro locuciones y comprobación de pronunciación, ritmo y naturalidad.
- Revisión humana de la sincronización de subtítulos.
- Revisar legibilidad en un móvil real.
- Mejorar la riqueza visual con escenas demostrativas, si se aprueba el estilo.
- Revisión editorial y factual del contenido.

## Seguridad y autorización
El manifiesto mantiene `publishing_authorized=false`, `external_actions=false` y `owner_review_required=true`. No se ha conectado OAuth de YouTube ni se ha publicado ningún vídeo.
