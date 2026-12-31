# REGI-007 — Piloto audiovisual original de Aula Digital

Fecha: 31/12/2026. Rama independiente: `work/chatgpt/REGI-007`, base candidata `676f55dda3e80b06d4432822188b8e77665a74c8`. D16, D17, D18, D19, D20, D40. No se modifica la rama candidata ni se publica.

**Entregable real para revisión:** vídeo vertical MP4 «Protege tu original antes de editar», 27,958 s, 671 fotogramas, H.264 / yuv420p 720×1280 a 24 fps, AAC mono 48 kHz, subtítulos españoles incrustados y SRT por separado. El binario y el SRT se entregan privadamente al propietario; el repositorio conserva únicamente fuentes originales, SRT y resultados de pruebas. No se incluye información privada ni activos comerciales de AD001.

**Estado:** PREPARADO para revisión; video técnico verificado 12/12 y 7/7 pruebas unitarias. Locución de referencia sintética provisional, no aprobada como locución española natural. No se certifica inteligibilidad o calidad editorial final.

## Contenido y valor

El original se conserva y se trabaja en una copia etiquetada como revisión; se abre y comprueba la copia; si falla, se vuelve al original. El vídeo incluye una advertencia visible: una copia local no sustituye un respaldo externo. No promete recuperación infalible ni resultados de ingresos. Es una pieza de educación digital distinta del tutorial AD001 de organización de listas y del último lote 025–028 de IA. Ejemplo ficticio de archivos, sin datos reales, nombres comerciales, promesas o llamadas a plataformas.

El test `test_example_copy_preserves_original` ejecuta la práctica sobre dos ficheros ficticios dentro de un directorio temporal, comprueba los datos distintos de la revisión y el SHA-256 intacto del original. No es una prueba de recuperación de REGI-002.

## Procedencia, derechos y seguridad editorial

| Activo | Procedencia / evidencia |
|---|---|
| Guion, textos, fonemas y subtítulos | Escritos específicamente para este piloto con datos ficticios, incluidos en `aula-digital/regi007/pilot.json`; sin fragmentos de terceros. |
| Composición y gráficos de documentos, candados, flechas y marcadores | Dibujo procedural original mediante Pillow en `scripts/regi007_render.py`. No se importaron imágenes de terceros. |
| Tipografía | DejaVu Sans y DejaVu Sans Bold del sistema; evidencia local `/usr/share/doc/fonts-dejavu-core/copyright` (Bitstream Vera y modificaciones DejaVu de dominio público). Solo texto rasterizado; no se redistribuyen archivos de fuente. |
| Audio | Voz local `libflite_cmu_us_slt.so.1` (Flite SLT); documentos de licencia en `/usr/share/doc/libflite1/copyright`; se usa síntesis basada en fonemas aproximados del castellano, no clonación ni audio copiado. Idioma nativo de voz: inglés estadounidense. La pista se emplea exclusivamente como ensayo de voz/tiempos y queda pendiente de reemplazo y revisión humana; no se presenta como voz nativa aprobada. |
| Música, efectos y grabaciones de terceros | Ninguno. |
| Herramientas | Python 3, Pillow 13.0.0, FFmpeg 7.1.6, libflite local. Licencia de FFmpeg: `/usr/share/doc/ffmpeg/copyright`. No se empaquetan binarios ni bibliotecas. |

No se comprueba autorización de publicación ni se aprueba automáticamente ningún derecho para fines comerciales. Antes de producir la versión apta para publicación, revisar la voz, comprobar licencias de herramientas/activos y aprobar editorialmente el contenido con el propietario. No se necesita nueva compra para ejecutar la receta local.

## Reproducción offline

Requisitos: Python con Pillow, FFmpeg y FFprobe, fuentes DejaVu instaladas. Para la **misma modalidad provisional** se requiere libflite y su voz SLT. Desde la raíz:

```sh
python scripts/regi007_render.py --voice flite-probe --output output/regi007
python scripts/regi007_qa.py --video output/regi007/REGI007_Piloto_Copia_Original.mp4 --srt output/regi007/REGI007_Piloto_Copia_Original.srt --report output/regi007/qa.json
python -m unittest discover -s scripts -p 'regi007_test.py' -v
```

Para sustituir la pista de ensayo por una locución sintética en castellano usando el motor libre ya utilizado en los lotes previos, instalar localmente el paquete gratuito eSpeak NG (si no está instalado) y ejecutar `python scripts/regi007_render.py --voice espeak --output output/regi007-es` con las mismas comprobaciones. En el entorno de trabajo eSpeak NG no estaba disponible y la instalación del paquete carecía de permisos; esta ruta queda preparada, no ejecutada. Si su duración supera el espacio de alguna escena, el render falla en lugar de recortar una palabra. Revisar la duración/voz y la sincronía antes de publicar. No se realizó ninguna compra, llamada de IA externa ni acceso de cuenta. Un hash de salida no se promete idéntico entre versiones de herramientas; la receta y los criterios son reproducibles.

## Resultados

- 7/7 pruebas unitarias: política de no publicación, acciones externas y música inválida bloqueadas, densidad de subtítulos, timestamps, cinco escenas renderizables y demostración sobre copia ficticia.
- 12/12 verificaciones técnicas del MP4 final: formato y resolución, AAC mono 48 kHz, sin overlay doble, 671 fotogramas, duración 27,958333 s, cinco captions exactos, no solapados, alineados a la duración, densidad legible, audio presente en todas las escenas, pico −3,02 dBFS y decodificación completa. El primer render tenía pico demasiado alto, corregido antes de guardar. RMS de escenas entre −24,17 y −22,71 dBFS.
- Inspección visual del fotograma representativo de cada una de las cinco escenas en la exportación final: textos íntegros, ilustraciones coincidentes, margen legible, orden y contraste consistentes. Audio comprobado técnicamente; no fue posible escucharlo en este entorno. Falta revisión humana de pronunciación, claridad y rasgos de voz.
- SHA-256 del MP4 final: `6600bac1aecc6d770c30fe02f9d6b51e93bf8a7bf33abee1a0cffb4e712adda6` (482362 bytes). Detalle: `aula-digital/regi007/qa_result.json`; manifiesto de render: `aula-digital/regi007/render_manifest.json`.

## Siguiente paso

Reemplazar o aprobar explícitamente una locución castellana inteligible; repetir QA técnico, escuchar íntegramente la nueva pista, revisar derechos/editorial y pedir autorización separada para cualquier publicación. No presentar este vídeo como publicado, monetizado o prueba de ventas. Nexo puede revisar el código en esta rama sin fusionarlo automáticamente. Presupuesto adicional 0 €.
