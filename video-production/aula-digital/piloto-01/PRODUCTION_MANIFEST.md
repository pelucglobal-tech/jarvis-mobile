# Aula Digital — Piloto 01 · Manifest de producción
**ID:** AD-001  
**Estado:** PREPRODUCCIÓN / pendiente de QA y aprobación del propietario  
**Versión:** 0.2  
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

## Estado de sincronización y QA
- La vista previa contiene tres escenas y diez subtítulos dinámicos.
- Los diez cues de la vista previa se han comparado con los diez cues del SRT y coinciden en texto y tiempos según la revisión estática realizada.
- El validador estático y las pruebas unitarias offline están preparados en el repositorio.
- **No se han ejecutado todavía** el validador ni el workflow de GitHub Actions; no declarar QA aprobado hasta revisar una ejecución real.
- La vista previa HTML no equivale a un vídeo MP4 exportado.

## Decisiones técnicas
- Composición HTML/CSS/JavaScript autocontenida.
- No carga imágenes, fuentes, scripts ni audio desde terceros.
- El audio se mantiene opcional. Si no se verifica una solución local gratuita, la primera versión será muda y subtitulada.
- La exportación final debe tener 1920×1080 y 25 o 30 fps, tras verificar la compatibilidad del motor local.
- HyperFrames/FFmpeg y el render local no están instalados ni verificados en el entorno del propietario.

## Puertas de aprobación
1. El propietario revisa y aprueba guion, storyboard y subtítulos.
2. Verificar coste cero y licencias de todas las herramientas.
3. Ejecutar QA automatizado y revisar el artefacto.
4. Preparar un render local de prueba y realizar control técnico.
5. Revisión final del propietario.
6. Autorización expresa e independiente antes de publicar.

## Registro de ejecución
- Vista previa HTML: PREPARADA.
- Sincronización de diez subtítulos con SRT: REVISIÓN ESTÁTICA COMPLETADA.
- QA automatizado: SCRIPT Y WORKFLOW PREPARADOS; NO EJECUTADOS.
- Render MP4: NO REALIZADO.
- Audio: NO GENERADO.
- Publicación: NO AUTORIZADA.
