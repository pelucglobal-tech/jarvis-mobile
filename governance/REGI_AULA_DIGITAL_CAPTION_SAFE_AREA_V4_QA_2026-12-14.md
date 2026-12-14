# REGI — QA del piloto de subtítulos en zona segura V4
Fecha: 2026-12-14
Workflow: https://github.com/pelucglobal-tech/jarvis-mobile/actions/runs/49284803621
Commit: b2d68957c919c0ccfb23d2b5f5cd0051bcc9b687
Artefacto: 16750491651
SHA-256 del ZIP: eeed6c5e3dc8983b5f12746094505b74ca7cb967f061383f7affaef53f89e580
Caduca: 2026-12-28T12:20:52Z

## Resultado
GitHub Actions finalizó en `success`. Se descargó el artefacto y se inspeccionó un fotograma de cada vídeo. El subtítulo ahora queda en una zona inferior fija, centrado y por encima del pie de página, en lugar de cruzar la ilustración.

## Validación de los cuatro borradores
| ID | Duración | Resolución | Pico de audio |
|---|---:|---|---:|
| AULA-018-S | 19,86 s | 720x1280 | -1,85 dBFS |
| AULA-021-S | 22,18 s | 720x1280 | -1,86 dBFS |
| AULA-023-S | 22,79 s | 720x1280 | -1,87 dBFS |
| AULA-024-S | 23,44 s | 720x1280 | -1,87 dBFS |

Cada vídeo contiene audio y vídeo; cada SRT mantiene cuatro cues. El manifiesto declara `publishing_authorized=false`, `external_actions=false` y revisión del propietario obligatoria.

## Cambio técnico
- Se sustituyó el posicionamiento automático de subtítulos por archivos ASS temporales con coordenadas de 720x1280.
- Subtítulos centrados en x=360 y anclados en y=930, con líneas limitadas para móviles.
- Se conserva el SRT independiente para accesibilidad y edición.
- El audio sigue limitado; los picos medidos están por debajo de -1 dBFS.

## Límites
- Esta revisión verifica encuadre mediante fotogramas de muestra, no la escucha subjetiva de las locuciones.
- Sigue siendo animación de ilustraciones originales con zoom suave; no es una grabación de pantalla ni una demo de producto real.
- No se ha aprobado editorialmente ni publicado.
