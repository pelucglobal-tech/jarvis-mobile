# Aula Digital — Piloto 01 · Manifest de producción
**ID:** AD-001  
**Estado:** PREPRODUCCIÓN / revisión pendiente  
**Versión:** 0.1  
**Duración objetivo:** 48 segundos  
**Formato objetivo:** 1920×1080, 16:9, español (España)

## Archivos fuente
- Vista previa HTML: `preview.html`
- Guion de narración: `../../AULA_DIGITAL_PILOTO_01_LOCUCION_Y_SUBTITULOS.md`
- Subtítulos SRT: `../../AULA_DIGITAL_PILOTO_01_BORRADOR.srt`
- Storyboard: `../aula-digital-piloto-01-storyboard.html`
- Guion narrativo inicial: `../../AULA_DIGITAL_PILOTO_01_GUION.md`

## Estructura de escenas
| Escena | Rango | Mensaje | Visual |
|---|---:|---|---|
| 1 | 00–12 s | Qué es la IA | Pregunta y red abstracta |
| 2 | 12–30 s | Usos cotidianos | Aprender, crear y organizar |
| 3 | 30–48 s | Uso responsable | Comprobar, proteger datos y decidir |

## Decisiones técnicas
- Composición HTML/CSS/JavaScript autocontenida.
- No carga imágenes, fuentes, scripts ni audio desde terceros.
- La vista previa se ejecuta en el navegador; no equivale a exportación MP4.
- El audio se mantiene opcional. Si no se verifica una solución local gratuita, la primera versión será muda y subtitulada.
- La exportación final debe tener 1920×1080 y 25 o 30 fps, tras verificar la compatibilidad del motor local.

## Diferencias por resolver antes de renderizar
- El texto de la vista previa es una versión abreviada; debe sincronizarse palabra por palabra con la locución aprobada.
- El SRT actual es borrador y debe revisarse con la duración real de la voz.
- No se ha comprobado todavía el render HyperFrames/FFmpeg.
- Falta revisar legibilidad en móvil y escritorio.

## Puertas de aprobación
1. Aprobación del guion y storyboard.
2. Verificación de coste cero y licencias de todas las herramientas.
3. Render local de prueba y control técnico.
4. Revisión final del propietario.
5. Autorización expresa e independiente antes de publicar.

## Registro de ejecución
- Render MP4: NO REALIZADO.
- Audio: NO GENERADO.
- QA automatizado: SCRIPT PREPARADO; workflow manual, aún no ejecutado.
- Publicación: NO AUTORIZADA.
