# REGI-046 — A047 / D28: inventario de evidencias de derechos

Base candidata: e3215ce1a86f48ef3e35bd38ea2237c9dd330c81 (árbol 80299adc33db954f6e693394b67c9875776a8bcf; copia local 623b475). Trabajo determinista y acotado, sin red, coste, secretos, IA o cambios de permisos.

El revisor lee 12 documentos públicos versionados del kit práctico y de la producción audiovisual de Aula Digital. Los SHA-256 son una referencia exacta; cualquier cambio (incluso marcar una casilla de licencia como comprobada), documento ausente, archivo excesivo, ilegible o enlace simbólico bloquea la comprobación. Las declaraciones de originalidad en el texto y las instrucciones de producción no prueban autoría ni licencia. Se comprueba expresamente que los controles de derechos de las fichas y los tres pilotos permanezcan pendientes.

La operación REGI-INT-018 sigue siendo una **prueba de datos ficticios**: declara assets_original_or_licensed dentro de la fixture y detecta ausencia de registro de licencias y derechos musicales. No se convierte en evidencia del producto. Se valida su estructura y bloqueo; las afirmaciones inesperadas no se aceptan como permisos.

## Entregable de evidencias pendientes

- AD001: 6 categorías — texto/plantillas, ejemplos y fragmentos, imágenes/logos/diseño, tipografías, música y paquete final. Cada fila pide prueba específica y distingue recursos condicionales de una declaración de originalidad.
- Pilotos audiovisuales públicos: 5 categorías — recursos visuales y clips, voz, tipografías, música, guion/subtítulos/fuentes. La ausencia de música se declara para el render inicial, no se acredita para el MP4 final.

Las 11 filas se conservan con publicación bloqueada y derechos no verificados. Los estados de categorías no afirman que el material exista: si un recurso no está incluido debe documentarse su ausencia al cotejar el inventario final. El revisor no abre el paquete privado AD001 ni vídeos finales, no decide validez jurídica y no habilita ventas, IVA, pasarela ni cuenta. Una revisión superada solo acredita inventario y gates correctos.

## Validación de esta entrega

- `python scripts/regi_internal_executor.py`: 28/28 operaciones y 12/12 revisores; A047 6/6 comprobaciones, 12 documentos y 11 categorías pendientes. SHA-256 de salida A047: cd2b5926c9a0637b8bc21fbae7d18f5e3bc3a9ca9d6c5ced824d6cce9534c0e2.
- `python scripts/regi030_cycle_document.py --reference e3215ce1a86f48ef3e35bd38ea2237c9dd330c81 --output /tmp/regi046-cycle-document.md`: documento interno con 12 revisiones y A047/D28, 0 agentes persistentes.
- Desde scripts, `python -m unittest discover -v`: 501/501 pruebas. Adversariales: casilla marcada, fuente desaparecida o enlazada, nueva afirmación sin revisión, evidencias ficticias adulteradas.
