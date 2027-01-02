# REGI-070 — tablero offline de resultados por departamento

**VERIFICADO en generación y pruebas locales**, no publicado, no panel vivo. Base candidata `42ce78e35ce8ba4776a0dbf3c83ceb350917b003`; rama independiente `work/chatgpt/REGI-070`. No altera sede, runtime, permisos o flujos Nexo. Sin CI remoto, cuentas, agentes, IA ni gastos.

## Qué entrega

- `scripts/regi070_dashboard.py`: CLI Python estándar, convierte siete archivos JSON locales en HTML estático autónomo. Admite las salidas directas de REGI-061/062/063/064/065/066 o salidas agrupadas del CLI REGI-069 (estado opcional, cotejado con el hash exacto del índice).
- `scripts/regi070_fixture.json`: fixture de regresión extraído de las salidas locales objetivamente producidas 061–066; catálogo reducido a ID/nombre/estado público, no copia agentes. La serialización del fixture no conserva los bytes de los siete archivos fuente; se etiquetan sus propios hashes al abrirlo.
- `scripts/test_regi070_dashboard.py`: 38 tests, sin dependencias.

La vista separa (1) mediciones de archivos y referencias curadas, (2) propuestas y simulaciones, (3) bloqueos declarados de cola de prueba y (4) actividad real: sin telemetría y cero acciones/ejecuciones/reservas **declaradas por estas salidas**, no prueba de inactividad fuera del ensayo. Los 42 departamentos constan en catálogo; D13 explícitamente excluido. Únicamente atribuye referencias/experimentos si la salida contiene el departamento. Las herramientas de ámbito transversal se rotulan como relacionadas, no como tareas ejecutadas. El resto de áreas carece de datos explícitamente atribuidos: no rellena actividad ni perfiles.

HTML de lectura semántica, enlaces internos, tablas con cabecera/caption, salto al contenido, CSS adaptable y sin JavaScript, formularios, recursos externos ni red; política CSP restrictiva. Las cadenas de entrada se escapan; no se muestran datos de cuentas, rutas de archivos ni identificadores privados. El contenido debe proceder de fuentes locales autorizadas y no sensibles. La comprobación de estructura, recuentos, estados y hashes no autentica el productor o la veracidad del JSON. El resultado no concede aprobación.

## Reproducción offline

Desde raíz de esta rama, Python 3.12.16 probado:

```bash
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=scripts python -m unittest discover -s scripts -p 'test_regi070_*.py' -v
dest=$(mktemp -d)
python - "$dest" <<'PY'
import json, sys
from pathlib import Path
src=json.loads(Path("scripts/regi070_fixture.json").read_text())
for name, data in src.items():
    (Path(sys.argv[1])/(name+".json")).write_text(json.dumps(data,ensure_ascii=False),encoding="utf-8")
PY
python scripts/regi070_dashboard.py \
  --catalog "$dest/catalog.json" --knowledge "$dest/knowledge.json" \
  --inventory "$dest/inventory.json" --capacity "$dest/capacity.json" \
  --queue "$dest/queue.json" --experiments "$dest/experiments.json" \
  --interop "$dest/interop.json" --output "$dest/tablero.html"
```

Abrir localmente el HTML sin conexión. Para resultados más recientes, pasar el catálogo público de la candidata, los cinco informes JSON generados por el CLI de REGI-069 y resultado de ensayo 066 (véanse sus propios procedimientos ya registrados). Ejemplo relativo a un directorio con las salidas locales autorizadas:

```bash
python scripts/regi070_dashboard.py \
  --catalog /ruta/local/catalog.json \
  --knowledge /ruta/cli/knowledge.json --inventory /ruta/cli/index.json \
  --capacity /ruta/cli/capacity.json --queue /ruta/cli/queue.json \
  --experiments /ruta/cli/experiments.json --status /ruta/cli/status.json \
  --interop /ruta/ensayo066/result.json --output /ruta/nueva/tablero.html
```

Salida 0 si se generó, 2 ante entrada inválida, archivo destino existente, estado de clase no compatible, contador incoherente o afirmación de ejecución real incompatible con el formato offline. No sobrescribe archivos. Límite 2 MB por entrada; reglas conservadoras y formatos 061–069 conocidos. No importa archivos de ejecución ni sigue referencias URL.

## Evidencia local, 2027-01-02

38/38 tests superados: 42 IDs/etiquetas, D13, separación de estados, panel sin scripts/recursos remotos, semántica básica, entradas malformadas, claves duplicadas, tipos, XSS escapado, límites, enlace simbólico, recuentos falsos, tareas bloqueadas, aprobación falsa, manifestación de ejecución/autoaplicación, consistencia de criterio y del estado 069, salida determinista y rechazo de sobrescritura.

**Construcción 1:** JSON locales de 061–066; consulta real D31 del corpus curado (45 fichas/26 departamentos, 1 resultado, no verificación externa); 9 bloqueos y 2 propuestas/1 aplazada de cola ficticia; capacidad hipotética 19 unidades; inventario 3 coincidentes/2 cambiados/1 ausente, 3 grupos de duplicados; ensayo 066 comprobó 9 snapshots y errores intencionados; 5 experimentos, 4 cumplen criterio ficticio, 1 no.

**Construcción 2:** entradas del CLI REGI-069 efectivamente ejecutado en esta ronda: 3 consultas (1+1+0 coincidencias), 2 unidades estimadas, 2 propuestas y 1 pendiente de cupo en el ensayo anterior, índice 7 coincidentes, 5 experimentos y estado coherente. Se conserva el ensayo 066 como informe separado. Cero ejecuciones/reservas declaradas, cuota no verificada, sin aprobación. HTML privado generado, 24.864 bytes, SHA-256 `d26c467872f38a651ee122a9eb60dcb97c974e2dabd840d3c01808673634e536`. No se copia el HTML privado a GitHub.

Hashes SHA-256 de las entradas reales del segundo tablero (estas referencias corresponden a archivos de proyecto no sensibles + fixtures):

| Entrada | SHA-256 |
| --- | --- |
| Catálogo público candidato | fc7d9cd83631a9ba814cb1f12d5bf7b73b0aca504c08a54a4a0ede0aca150e2b |
| Conocimiento 069 | b00342145bd531bdc6f993abb59637bccf1cfeece02b2828f759d81934d59f35 |
| Índice 069 | 43f8c86b4755f964376109e58954d33582138bd918158af13a8be1e75e8d9379 |
| Capacidad 069 | be1740b73ada1a82e3ab69d7172d9cba0d26c797cb8b7346a1ac500a6f853fae |
| Cola 069 | b0a31b7adc2a9c3ef189f877277c883d9d37156168046bca8a43d18f1f409b50 |
| Experimentos 069 | 8568cd64bdf670d66f305b4f35939083ed30122a3255992322765426d41a013c |
| Ensayo 066 | 50d73cd86047aafed90a6676839b3f080fc710e9e9ea6dcde7aaec359b4044e8 |
| Estado 069 | a43a99a91eee3fd937e6def1ded7595266d034c94baccefdf64733c776c04a9c |

### Límites y siguiente paso

El navegador Chromium local no dispone de su binario ejecutable; no se acreditó renderizado visual, TalkBack, aceptación Android/PC física ni WCAG. Se verificó estructura estática HTML, CSS adaptable declarada y pruebas de seguridad de contenido, no auditoría de accesibilidad completa. No se verificaron datos de cuentas, ingresos, autorizaciones ni actividad de agentes. Nexo puede reproducir con los archivos de salida exactos, revisar visualmente en navegador aislado y, solo tras revisión/permiso, decidir integración futura. Sin workflow, merge ni despliegue.
