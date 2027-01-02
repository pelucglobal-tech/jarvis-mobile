# REGI-031 — producción offline de un entregable audiovisual revisable

Base 7c65c48d89d43373e5a69f66a98ad193d71b3902. D02/D12/D15/D20/D27/D28/D37/D40: piloto de generación real del paquete interno, no publicación ni agente autónomo persistente.

Se conservan los originales. Se utiliza la propuesta revisada AULA-025, el SRT mejorado AULA-026 y el original AULA-027. Dos observaciones de A010 se corrigen en copias: AULA-026 pasa de una afirmación categórica sobre proveedores a una recomendación de comprobar controles; AULA-027 distingue compartir datos con un proveedor de IA de publicarlos. Se refluye exclusivamente el bloque afectado, conservando el resto de la narración y los intervalos exteriores. Cada archivo de entrada está anclado por SHA256; si cambia, detener y revisar antes de permitir otro contenido.

El productor `scripts/regi031_aula_bundle.py` genera realmente un ZIP de tres guiones y tres SRT, manifiesto y LEEME. 93 bloques, 198 cues, cero incidencias de legibilidad y alineación de texto/timeline; no sincronía con locución real. El ZIP se nombra por hash, evita sobrescrituras, y repetir el mismo trabajo no duplica el fichero.

Primera ejecución: created=true, 23088 bytes, 3 lecciones, 2 correcciones, SHA256 5d07860b8472a638a3d312b5cd8a07006b38a69dfeb3ec039b7b5be08111470a. Reejecución: created=false, mismo hash. Material listo únicamente para revisión humana. Sin vídeo ni audio; no es el kit comercial de 9,90 EUR.

```sh
mkdir -p <directorio-de-revision-local>
python scripts/regi031_aula_bundle.py --output-dir <directorio-de-revision-local>
(cd scripts && python -m unittest -v test_regi031_aula_bundle)
```

10/10 pruebas nuevas, incluidas integridad, reejecución sin duplicados, fuente modificada, enlaces simbólicos, permiso cerrado y archivos originales intactos. Total 869 pruebas locales (222 app, 128 Worker/MCP, 484 Python, 10 D1, 25 guardia offline). CI independiente prueba y produce el paquete dos veces. El ciclo programado de Nexo puede llamar al productor limitado únicamente con la candidata verificada; no crear duplicados ni autorizar comercialización. Derechos, comprobación de fuentes, escucha y aprobación editorial siguen pendientes. Coste, IA y acciones externas de esta ejecución: 0. No producción.
