# REGI-022 — Revisión editorial y accesibilidad de tres lecciones públicas

Base candidata de la revisión: `b298befce12206159248aeaf6049d40a6119293e`; árbol local cotejado: `9a460afb3d3e2ce40c9c1b4010f46134c14d3203`. Alcance limitado a los seis archivos MD/SRT de AULA-025, AULA-026 y AULA-027 en `products/aula-digital/lecciones/`; no se toca el kit privado de 9,90 €, la ficha de venta ni REGI-019. Se conservan todos los originales. Ejecución offline, sin IA externa, sin secretos, sin coste y sin publicación.

## Hallazgos medidos en los originales

Los 93 bloques de guion de las tres lecciones coinciden, palabra y ventana por ventana, con sus 124 subtítulos originales. Los tests previos de estructura también pasan (10/10). Eso no mide la legibilidad ni la sincronía con una locución real.

Objetivos internos conservadores de accesibilidad para preparar borradores: máximo dos líneas, 42 caracteres por línea, 17 caracteres/segundo, exposición 1–7 s. No se presentan como certificación de plataforma ni de norma legal.

| Lección | Cues | Cues con incidencia | Línea más larga | CPS máximo | Propuesta |
|---|---:|---:|---:|---:|---|
| AULA-025 | 31 | 31 | 70 | 17,5 | 30/31 cues redivisibles; cue 4 bloqueado por densidad |
| AULA-026 | 31 | 31 | 168 | 16,8 | 69 cues alternativos; sin incidencias respecto al objetivo |
| AULA-027 | 62 | 0 | 42 | 17,0 | Mantener reflujo intacto |

AULA-025 contiene 19 cues de tres líneas. AULA-026 muestra párrafos enteros en una sola línea; es un problema de lectura especialmente en móvil. Ambas usan 31 ventanas de diez segundos. AULA-027 ya está mejor segmentada. En total, 62 cues de dos lecciones necesitan revisión.

`REGI_022_AULA026_PROPUESTA.srt` es un borrador separado generado por el validador: 69 cues, 00:00:00–00:05:10, máximo 42 caracteres/línea, máximo 16,69 CPS, texto de narración y cada ventana de 10 s idénticos respecto del guion. SHA-256 `91fa0bec8b449c06093fe9c91239fba496bd258fd80a5a59a869ff354d192ba2`. Las subdivisiones son proporcionales al texto, no sincronía medida de locución. La propuesta no sustituye automáticamente el SRT original: los tests originales esperan 31 cues, deben adaptarse a comprobación de correspondencia por bloque tras aceptar la versión y medir el audio real.

El cue 4 de AULA-025 (00:30–00:40) contiene 175 caracteres en 10 s. Dividirlo sin cambiar el texto no debe disfrazar la densidad eliminando espacios entre cues. Se bloquea toda propuesta automática de sustitución hasta que se acorte editorialmente o se mida una nueva duración narrada.

## Propuestas de redacción puntuales (no aplicadas)

1. **AULA-025 MD línea 36, cue 4:** Contexto es la información necesaria para entender la situación. Ejemplo: «Preparo una explicación para quien nunca ha utilizado una hoja de cálculo». El texto tiene 150 caracteres (15 CPS sobre la ventana original), frente a 175. Mantiene el ejemplo y la definición; ajustar el SRT y medir la voz al aceptar.
2. **AULA-025 MD línea 45, bloque 7:** sustituir «Límites aclara» por «Los límites aclaran». Corrige concordancia verbal sin cambiar el concepto.
3. **AULA-026 MD línea 111, bloque 29:** «Prefiere servicios con permisos claros, historial de actividad, confirmaciones para acciones importantes y una forma de detener al agente». Sustituye una afirmación categórica («Los proveedores también deben ofrecer...») por una recomendación didáctica concreta; no implica que todos deban cumplir legalmente esa lista.
4. **AULA-027 MD línea 33, bloque 2 y SRT cues 3–4:** «Un nombre, un teléfono, una dirección o un documento identificable pueden revelar quién es una persona. No hace falta introducir esos datos en la IA para pedir ayuda». Evita que el principiante confunda no publicar con poder subir datos a una herramienta de IA privada.

Las cuatro propuestas necesitan aplicación simultánea al guion y subtítulos, recalcular metadatos de palabras y ritmo, y repetir tests y revisión humana; no se ha alterado ningún MD/SRT de origen.

## Fuentes, derechos y seguridad editorial

Se encontraron 2, 2 y 4 referencias HTTPS únicas respectivamente en las secciones de fuentes. Son referencias declaradas, no fuentes verificadas en esta ejecución; enlaces y relación exacta afirmación–fuente deben comprobarse contra documentos primarios antes de publicar (incluidas las referencias de privacidad y delegación). Las tres listas editoriales mantienen revisión humana de derechos pendiente. No se certifica originalidad, permisos de tipografías, locución, gráficos, licencias, ni accesibilidad audiovisual efectiva.

El validador comprueba que las puertas de publicación y venta permanezcan cerradas y que los límites de coste y revisión sigan en los metadatos. La salida se limita a hechos locales y propuestas de revisión, nunca aprobación editorial, activación comercial, difusión ni ejecución de terceros.

## Reproducción

Desde raíz del repositorio:

```sh
python scripts/regi022_lesson_review.py
python -m unittest discover -s scripts -p 'test_regi022_lesson_review.py' -v
python scripts/regi022_lesson_review.py --proposal AULA-026
# AULA-025 devuelve estado bloqueado y código 2 mientras el cue 4 no encaje
python scripts/regi022_lesson_review.py --proposal AULA-025
```

15/15 tests específicos (11 fixtures en memoria y cuatro comprobaciones sobre lecciones reales); 10/10 tests estructurales originales de Aula-025/026/027. Se puede consultar el informe determinista `REGI_022_EVIDENCIA.json`; incluye hashes SHA-256 de las seis entradas públicas y los cues concretos. Los cuatro tests sobre materiales reales comprueban alcance, coincidencia de narración, metadatos fail-closed, propuestas y reproducibilidad, no inferencia de IA.

**Estado:** verificado como revisión técnica/editorial acotada y borrador de subtítulos de AULA-026. Continúan pendientes la escucha y sincronía con audio, verificación de fuentes y derechos, aplicación editorial de las propuestas y autorización de cualquier publicación.

## Borrador separado adicional de AULA-025

Nexo aplicó únicamente las dos propuestas puntuales de AULA-025 al borrador independiente `REGI_022_AULA025_PROPUESTA.md` y generó `REGI_022_AULA025_PROPUESTA.srt`: 661 palabras, 67 cues, todas las ventanas conservadas, máximo 42 caracteres por línea, ninguna incidencia del objetivo interno. SHA256 SRT 3110f954a2d4bd22199877333a231f2092e59138fa0c167c527f87481f937300. Original intacto y derechos/revisión editorial/locución/publicación pendientes. La prueba adicional del borrador eleva las comprobaciones específicas a 16/16, cinco sobre materiales reales/borradores, once fixtures.
