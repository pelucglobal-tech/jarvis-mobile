# REGI-030 — informe documental de una ejecución real acotada

Base de revisión: ada5da6370f2e643f6c37b33f0f0f2df127df18f.
Se revisó la entrega independiente de ChatGPT (REGI_informe_documental_offline.zip). Manifest SHA256 correcto, 7/7 pruebas originales reproducidas, ejemplo de salida idéntico. El prototipo resume estados declarados por una entrada ficticia; sus estados no prueban una ejecución. Se conserva el paquete original aparte.

Nueva implementación `scripts/regi030_cycle_document.py` ejecuta el ciclo fijo local, valida las 28 operaciones y 10 revisiones con el reconciliador REGI-029, los hashes y límites, y genera una tabla de las 42 filas. No admite una entrada JSON de estados arbitrarios ni sobrescribe documentos. Solo muestra identificadores fijos y recuentos, no texto libre ni datos privados. La referencia de commit aportada es una etiqueta, no autentica por sí sola el checkout. No toma decisiones ni convierte un paquete preparado en ejecución.

```sh
python scripts/regi030_cycle_document.py --reference <SHA> --output <archivo-nuevo.md>
(cd scripts && python -m unittest -v test_regi030_cycle_document)
```

Ejecución local real: 28/28 operaciones (15 repositorio, 13 fixture), 10/10 revisiones, 25 departamentos con enlaces a evidencia de repositorio, 22 paquetes preparados no ejecutados, 42 filas, 0 permisos persistentes, inferencias, gastos y acciones externas. La salida presenta estos límites.

12/12 nuevas pruebas (reporte real, manipulación de evidencias/estado/permisos, referencia y salida), 474/474 Python, 222 Node app, 128 Cloudflare/MCP, 10 D1 y 25 guardia offline Node: 859 locales. CI independiente incorpora tanto la prueba como la generación del documento; no produce publicación. Aceptación física, derechos, cuota real e inferencia siguen pendientes; la versión de interfaz no cambia.
