# REGI-028 — Revisor acotado de vigencia de entregables externos

Base de revisión: candidata b298befce12206159248aeaf6049d40a6119293e (árbol local 9a460afb3d3e2ce40c9c1b4010f46134c14d3203). Paquete de ChatGPT REGI_revisor_vigencia.zip SHA-256 235696561f8d6b2c7f2ebbca761b1a53bb1186aa3c073c5019e6ef3e6b9942c8. Cinco archivos de texto (reviewer.py, test_reviewer.py, evidence.txt, README.md, SHA256SUMS) inspeccionados; los cuatro hashes declarados coinciden. 8/8 pruebas originales reproducidas con fixtures. No se modificó el paquete original.

El prototipo comprueba una fecha declarada de 7 días y una pareja de SHA declarados iguales, pero no vincula el perfil, los bytes del archivo, el informe, el manifiesto o una huella previamente registrada a esa declaración. No es acreditación de CI, derechos ni aceptación.

## Alcance no duplicado

REGI-026 ya controla ingreso del archivo mediante catálogo, commit confirmado por llamante y SHA-256 de archivo e informe; módulo de conocimiento comprueba vigencia de fuentes; gate de autonomía controla 11 condiciones con su propia ventana de 30 días; seis revisores por perfil verifican resultados del ciclo. REGI-028 reutiliza REGI-026 para reexaminar un **entregable externo previamente registrado**, con máximo 7 días desde la revisión estructural previa y bloqueo si cambian commit, bytes, manifiesto o catálogo. No cambia políticas de los otros módulos ni activa revisores persistentes.

- Captura propuesta de recibo de una revisión estructural; huella SHA-256 de JSON canónico, no firma. Estado pending_independent_anchor.
- Reexamen exige huella del recibo previamente acreditada por canal independiente/autorizado. Reejecuta control REGI-026 sobre entradas actuales y compara commit, archivo, informe de pruebas, manifiesto y catálogo. Cambio de catálogo completo bloquea conservadoramente y requiere nueva revisión.
- Reloj UTC y sello ISO 8601 UTC, no futuro ni edad superior a siete días. Producción usa fecha UTC actual; reloj inyectado exclusivamente para pruebas.
- Esquemas y alcance cerrados, sin cambios de permisos. Salida blocked o human_review_required; nunca ejecuta, publica, concede permisos ni acredita derechos/CI/aceptación.

## Uso reproducible

Los argumentos de entrada se limitan a archivos previamente autorizados. Para proponer el recibo (sin anclarlo):

    python scripts/regi028_review_freshness.py --prepare --record manifiesto.json --artifact archivo --test-report informe --catalog preview/v0835/regi-org-catalog-v1.json --confirmed-source-commit SHA_COMPROBADO

No ejecutar con valores marcador. Guardar solo el objeto receipt de la salida como recibo.json tras examen, manteniendo el original. Independientemente registrar su candidate_receipt_sha256 en el canal autorizado, sin datos privados en repositorio público. No confiar ciegamente en el valor que acompañe al propio archivo.

Para el reexamen:

    python scripts/regi028_review_freshness.py --record manifiesto.json --artifact archivo --test-report informe --catalog preview/v0835/regi-org-catalog-v1.json --confirmed-source-commit SHA_COMPROBADO --receipt recibo.json --expected-receipt-sha256 HUELLA_INDEPENDIENTE

Salida 0 solo coherencia para revisión humana o recibo propuesto; 2 deniega. El CLI no guarda recibos ni toca registros. La huella solo vincula datos a un registro confiable si ese registro se comprobó externamente; no demuestra que las declaraciones previas sean verdaderas, ni corresponde a un test de CI real.

Pruebas: 19/19 unitarias/CLI sobre fixtures (incluyen fechas límite, futuro, deriva de SHA/archivo/informe/metadatos/catálogo, manifiesto rechazado, reloj no UTC, alteración de recibo, D13, alcance y ausencia de mutaciones). El CLI se prueba preparando y reexaminando un recibo ficticio, sin afirmar anchor real. Reproducir: `cd scripts && python -m unittest -v test_regi028_review_freshness.py`. No se ejecutó sobre recibos de terceros anclados: no se dispone de ellos. Sin producción, coste, inferencia ni red.
