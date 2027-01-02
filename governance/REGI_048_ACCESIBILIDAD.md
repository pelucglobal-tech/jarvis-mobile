# REGI-048 — A060 / D41: revisión estática de experiencia de usuario

Base candidata d46bf238df149310e90b5ddc83148f5059186750; árbol 195bee6ae4855e64e6dd3fc47691d225e4b253c8, copia local 2201997. Sin red, navegador, IA, secretos, permisos o cambios en la interfaz.

A060 realiza 12 comprobaciones deterministas sobre el código real versionado: 26 destinos de navegación con botones nativos únicos, texto/semántica y secciones destino; 3 botones de modo de sede, estado inicial aria-pressed, 8 botones de navegación por planta y grupos etiquetados; imagen estática con alt y recurso local, canvas etiquetado y estado de carga; catálogo 42 IDs y nombres únicos; marcadores del código de directorio (select nativo, etiqueta, opciones por ID/nombre del catálogo, aviso aria-live, importación local); marcadores del cargador para selección de vista y alternativa al fallo 3D, activos WebP presentes, scripts correctamente enlazados. Se rechazan archivos ausentes, excesivos o enlaces simbólicos en rutas de fuente, controles ocultos o duplicados y catálogo incoherente.

Se registran SHA-256 de las cuatro fuentes inspeccionadas como evidencia descriptiva del ciclo, no huellas de aprobación fijas. El análisis no depende de versión, material, iluminación o texto de capturas concretos; las imágenes de fallback se detectan a partir de las rutas locales declaradas en cargador. El análisis de JS verifica marcadores de código, no ejecuta JavaScript ni demuestra funcionamiento del directorio en navegador.

REGI-INT-017 se mantiene prueba **sintética** bloqueada por falta de contraste y alt en sus datos ficticios. El hallazgo de alt en la imagen real de sede no convierte la fixture en aceptación. Pendientes: contraste y zoom reales, foco y recorrido de teclado, lectores de pantalla/anuncios, dispositivos físicos y fallo WebGL real. No se afirma conformidad WCAG ni autorización de publicación.

## Pruebas

- CLI `python scripts/regi_internal_executor.py`: 28/28 operaciones, 13/13 revisores, A060 12/12 verificaciones estáticas, 42 departamentos y 0 agentes persistentes. SHA256 de salida A060: 8ee37e0b962bbc5b037f868d4706bbd905921418a3691459a2b253fcc83261e7.
- CLI `python scripts/regi030_cycle_document.py --reference d46bf238df149310e90b5ddc83148f5059186750 --output /tmp/regi048-cycle-final.md`: 13 revisiones reconciliadas con A060/D41.
- Desde scripts, `python -m unittest discover -v`: 508/508. Adversariales: navegación y destinos duplicados, control oculto/deshabilitado, alt vacío, activo de fallback ausente, ID de catálogo duplicado, etiqueta de directorio comentada y fixture adulterada. Un cambio de texto informativo no invalida las comprobaciones semánticas.
