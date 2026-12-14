# REGI — QA del piloto Aula Digital con subtítulos incrustados V3
Fecha: 2026-12-14
Workflow: https://github.com/pelucglobal-tech/jarvis-mobile/actions/runs/49283915895
Commit: 10919e1e0859b2bd763066b0c58498a4da5c33ee
Artefacto: 16749248962
SHA-256 del ZIP: 2f9e272a0a9aef784149a8f2a0e5bcf7aeabbbfa2fd001133b459ebf5030870c
Caduca: 2026-12-28T12:15:57Z

## Cambios V3
- Subtítulos en español incrustados en la imagen del MP4, además del archivo SRT.
- Se retiró el texto de locución estático de las tarjetas para evitar duplicar el subtítulo.
- Tamaño y posición del subtítulo ajustados para móvil.
- Se mantiene voz sintética eSpeak NG y limitador de audio.

## Validación
GitHub Actions finalizó en `success`. Se descargó el ZIP y se verificaron localmente los cuatro MP4 y cuatro SRT.

| ID | Duración | Resolución | Audio pico |
|---|---:|---|---:|
| AULA-018-S | 19,86 s | 720x1280 | -1,85 dBFS |
| AULA-021-S | 22,18 s | 720x1280 | -1,86 dBFS |
| AULA-023-S | 22,79 s | 720x1280 | -1,87 dBFS |
| AULA-024-S | 23,44 s | 720x1280 | -1,87 dBFS |

Cada MP4 tiene pista de vídeo y audio, los SRT contienen cuatro cues temporizados y el manifiesto mantiene `publishing_authorized=false` y `external_actions=false`. Se extrajo un fotograma de muestra para comprobar que el subtítulo incrustado queda visible y no duplica el texto fijo anterior.

## Pendiente de revisión humana
- Escuchar las cuatro locuciones; la prueba técnica no certifica naturalidad ni pronunciación.
- Revisar legibilidad y sincronización en móvil real.
- Revisar precisión editorial y derechos de recursos (los gráficos son originales del generador).
- La animación sigue siendo movimiento suave sobre ilustraciones, no una demo de pantalla real.

## Autorización
Los cuatro archivos son borradores. No se conectó OAuth de YouTube y no se publicó nada. Publicación y acciones externas continúan desactivadas.
