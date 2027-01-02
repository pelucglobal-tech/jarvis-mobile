# REGI-058 — QA local de legibilidad móvil de documentos educativos

Estado: **verificado en fixtures sintéticos**, no aceptado como accesibilidad del producto.
Fecha de ejecución: 2027-01-02. Base candidata: `eea532406aafce4b07b090f2361858c09446282f`.
Rama aislada: `work/chatgpt/REGI-058`.

## Alcance

Herramienta independiente para revisar PDF y TXT UTF-8 locales autorizados, sin modificar el original ni transferir información. No se repite la auditoría documental REGI-050; no se ha utilizado el kit comercial, ni datos reales, ni contenido privado. Los fixtures se generan temporalmente con el propio código de pruebas y se eliminan al terminar.

- Estima el tamaño nominal de los caracteres ajustando el ancho completo de la página a viewports CSS de 320, 360 y 412 px. Umbral interno configurable (14 px por defecto, no es un requisito normativo). Informe por página con mínimo, cantidad y porcentaje de caracteres no espaciales útiles por debajo del umbral.
- Detecta texto extraíble ausente, cajas de caracteres que exceden el área visible, texto completamente transparente cuando el extractor lo informa, caracteres de sustitución y geometría inválida. Normaliza rotación.
- Rechaza archivos no PDF, cifrados, reparados o ilegibles; límites de entrada 16 MiB, 80 páginas y 100 000 caracteres no espaciales extraídos por página. No constituyen sandbox de seguridad del analizador.
- TXT UTF-8: señales de líneas y tokens largos (necesitan ajuste de línea o corte), texto vacío y caracteres de control; estimación monoespaciada 16 CSS px, 9,6 CSS px/celda, tabulador de 4 columnas, caracteres anchos Unicode estimados. Límites 2 MiB / 20 000 líneas.
- Informe JSON con medidas y avisos, sin texto ni nombres/rutas de archivos. Lectura exclusivamente local: no dependencia de APIs ni red.

## Reproducción

Entorno probado: Python 3.12.16; PyMuPDF 1.26.6 (ya instalado, sin instalar dependencias).
En un entorno aislado que ya disponga de esas herramientas:

```bash
python -m unittest discover -s scripts -p test_regi058_mobile_pdf_qa.py -v
python scripts/regi058_mobile_pdf_qa.py /ruta/local/fixture.pdf
python scripts/regi058_mobile_pdf_qa.py /ruta/local/fixture.pdf --viewport 320 --viewport 360 --min-css-px 14
python scripts/regi058_mobile_pdf_qa.py /ruta/local/fixture.txt --format txt
```

Códigos de salida: 0 = indicadores evaluados superados; 1 = requiere revisión; 2 = entrada inválida. El 0 **no autoriza una publicación**, certificación o cambio en el original. Usar únicamente archivos autorizados y de confianza en un proceso local aislado.

## Evidencia reproducible

`Ran 28 tests ... OK`: 28/28 pruebas unitarias/integración locales (20 PDF, 8 TXT).

| Fixture sintético | Resultado comprobado |
| --- | --- |
| Página 320 pt, letra nominal 18 pt | 18 CSS px estimados a 320 de ancho, pasa los indicadores |
| Página 600 pt, letra 18 pt | 9,6 CSS px a 320 de ancho, revisión requerida |
| Página 320 pt, letra 9 pt | 100 % de caracteres útiles debajo del umbral a 320 |
| Página girada 90° (ancho mostrado 640 pt) | 9 CSS px a 320 y 0 caracteres fuera de caja |
| Texto parcialmente fuera de página y recorte | Se avisa exceso de caja |
| Página sin texto extraíble y texto completamente recortado u oculto | Se exige revisión |
| PDF con varias páginas | Se detecta qué página debe revisarse |
| PDF inválido, cifrado, límites de entrada y parámetros incorrectos | Se rechazan sin generar informe de aprobación |
| Informe de texto marcador ficticio | No incluye el texto ni el nombre; SHA-256 del archivo original permanece igual |
| CLI | Verificados códigos 0, 1 y 2 |
| TXT líneas breves, largas, y token de 50 caracteres | Pasa en breve; requiere revisión por ajuste o corte en largas |
| TXT caracteres de control, UTF-8 inválido, límites | Advierte controles; entrada inválida por codificación o límites |
| TXT texto marcador ficticio | Informe y CLI no incluyen texto/nombre, SHA-256 sin cambios |

## Límites / siguiente paso

No mide contraste efectivo, orden de lectura semántico, etiquetas/roles, alt text, tablas accesibles, reflujo, ampliación, botones táctiles, TalkBack ni VoiceOver. Tampoco detecta siempre texto omitido de la extracción, texto bajo otros objetos, todos los tipos de recorte/ocultación, OCR erróneo, etiquetas erróneas o fuentes sin representación fiel. El ajuste a ancho supone disponible todo el viewport; el visor real puede usar menos espacio, márgenes y otras opciones. En TXT, la anchura real depende de fuente, tamaño, márgenes y configuración de ajuste del visor; ancho Unicode de grafemas complejos/emoji no es exacto. El parámetro de tamaño mínimo se aplica solo al PDF. Son indicadores conservadores de revisión y no equivalen a cumplimiento WCAG, PDF/UA ni aceptación física. Pendiente aplicar a copia de un PDF autorizado y hacer lectura/revisión humana con Android y lector de pantalla reales si Pedro lo autoriza.

Sin ejecutar CI remota, sin instalar ni activar ningún servicio de pago, sin publicar, sin facturación, costes operativos asumidos 0 €. No se tocó producción, candidato, kit ni reservas de Nexo.
