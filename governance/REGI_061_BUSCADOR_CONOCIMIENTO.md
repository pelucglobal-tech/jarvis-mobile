# REGI-061 — Buscador local de conocimiento REGI-033

**Estado:** verificado en corpus curado real del repositorio y pruebas adversariales locales.
**Base candidata:** `15402d3bb975a6d5b88d3078630e9ed794708b9c`.  
**Fecha de ejecución:** 2027-01-02 UTC. Python 3.12.16; biblioteca estándar y módulos REGI-026/033 existentes.
**Áreas:** D04 Investigación, D31 Memoria, D34 Formación (consulta por cualquiera de los departamentos elegibles). D13 excluido.

## Qué entrega

`scripts/regi061_knowledge_search.py` consulta una carpeta local dedicada de artefactos producidos por REGI-033. Usa palabras completas, normalización de mayúsculas y tildes, y exige coincidencia de todas las palabras significativas. Ranking determinista (título y afirmación pesan más; se pueden buscar conceptos en acción, aceptación, límites y autor). Agrupa múltiples fichas por evidencia, conserva los departamentos y las identidades de ficha. Opcionalmente filtra por departamento. No elabora respuestas nuevas ni interpreta semánticamente preguntas arbitrarias.

Cada resultado incluye título, autor, URL registrada, fecha observada, expiración UTC, estado `pending_review`, afirmación, limitación, acción propuesta y criterio de aceptación exactamente como figuran en las fichas; no significa que se ejecutó esa acción. Las fuentes permanecen **no verificadas externamente en esta ronda**; los registros son referencias, no licencias de reproducción. La búsqueda no concede permiso, no activa IA, no aplica fichas ni cambia memoria.

Antes de devolver resultados:
- Reconcilia los archivos y las fichas con identidades SHA-256 canónicas, formato, blob y contenido del corpus curado REGI-026, incluyendo rutas de cada departamento. Una afirmación inventada sigue siendo rechazada aunque se recalculen hashes.
- Rechaza duplicados, archivos desconocidos, enlaces simbólicos en rutas y archivos, tamaño excesivo, JSON con claves repetidas, banderas de ejecución y fecha de observación futura.
- Un subconjunto de departamentos se etiqueta `complete_corpus=false`; una carpeta vacía no es una búsqueda válida. Una búsqueda válida sin coincidencias retorna cero resultados.
- Por defecto excluye fichas caducadas. `--include-expired` devuelve referencias con marca explícita `expired_reference_only`, sin revalidar. Evaluación UTC actual por defecto; `--as-of` usa fecha de referencia explícita para reproducción.
- No escribe en la carpeta ni realiza solicitudes de red.

## Reproducción

Ejecutar desde raíz en una máquina POSIX con Python 3.10+ y los módulos del candidato, sin instalar dependencias:

```sh
python -m unittest discover -s scripts -p 'test_regi061_*.py' -v
destino=$(mktemp -d)
python scripts/regi033_review_cards.py "$destino"
python scripts/regi061_knowledge_search.py "$destino" "service worker" --department D31
python scripts/regi061_knowledge_search.py "$destino" "idioma HTML" --department D34
python scripts/regi061_knowledge_search.py "$destino" "licencia" --department D04
python scripts/regi061_knowledge_search.py "$destino" "xyznotfound"
python scripts/regi061_knowledge_search.py "$destino" "service worker" --as-of 2027-04-01
python scripts/regi061_knowledge_search.py "$destino" "service worker" --as-of 2027-04-01 --include-expired
```

Si se ejecuta después de caducar las fuentes, REGI-033 no permitirá materializar un corpus nuevo; conservar la copia local verificable creada mientras estaba vigente o ejecutar las pruebas (que fijan exclusivamente el reloj del productor al 02/01/2027) y revalidar fuentes conforme al protocolo. No usar fechas históricas para presentar conocimiento caducado como actual.

## Evidencia ejecutada

- Corpus real materializado a fecha UTC del entorno, **7 fuentes / 26 archivos / 45 fichas**, segunda materialización 26 reutilizados, 0 nuevos.
- **28/28 pruebas** `python -m unittest discover -s scripts -p 'test_regi061_*.py' -v`, incluyendo corpus real del código candidato, búsqueda, filtro, tildes, agrupación, ranking, cero resultados, caducidad inclusive y posterior, fechas futuras, entradas inválidas, cobertura parcial, huellas adulteradas, fuente y afirmación falsificadas con identidad recalculada, vencimiento prolongado, autorización falsificada, duplicados, límites, enlaces simbólicos y lectura sin modificación.
- Consultas representativas:

| Consulta | Departamento | Fecha evaluación | Coincidencias por evidencia |
|---|---|---|---:|
| service worker | D31 | 2027-01-02 UTC real | 1 (MDN; pending_review) |
| idioma HTML | D34 | 2027-01-02 UTC real | 1 (W3C; pending_review) |
| licencia | D04 | 2027-01-02 UTC real | 1 (GitHub Docs; pending_review) |
| prueba | todos | 2027-01-02 UTC real | 3 |
| xyznotfound | todos | 2027-01-02 UTC real | 0 |
| service worker | todos | 2027-04-01 simulada, exclusión normal | 0 (45 fichas caducadas) |
| service worker | todos | 2027-04-01 simulada, incluir caducadas | 1, referencia caducada |

La fecha de captura del corpus fue 2026-12-31; vence inclusive 2027-03-31.

## Límites / siguiente paso

Es búsqueda lexical, no síntesis, razonamiento, verificación web ni aprendizaje autónomo. Los resultados pueden tener coincidencias amplias por limitaciones y acciones propuestas; el campo `matched_fields` indica por qué coinciden. No es un buscador de documentos privados y no evalúa fuentes fuera de la colección curada. Se requiere una carpeta dedicada, no editable por procesos hostiles durante la lectura, y dependencias REGI-026/033 confiables; no constituye un sandbox general ni promete seguridad ante modificación concurrente del árbol o código importado. Las pruebas usan el corpus conocido del candidato y deben revisarse ante un cambio del mismo. No instalar servicios ni aplicar propuestas.

Siguiente paso: revisión independiente de Nexo y prueba de una interfaz local conectada solo a este módulo de lectura; antes de incluir nuevas fichas, curación de fuentes, licencia, vigencia y revisión humana; nunca autoaplicar. Sin CI remoto, gasto, producción, contactos, cuentas o publicación de datos privados.
