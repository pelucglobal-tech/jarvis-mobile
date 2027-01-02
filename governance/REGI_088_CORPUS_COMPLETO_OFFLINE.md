# REGI-088 — Puerta de corpus completo y reproducción semántica

Base candidata local `4d93bc536f1d2f7e85fc7c85d70a8177e36e58d4`.

REGI-086 demostró que el lector original REGI-061 comprueba fichas
y paquetes individuales, pero acepta la ausencia de un paquete
departamental entero. La regresión reproduce esa conducta; no se
modifica REGI-061 ni ninguno de los 24 archivos fijados en REGI-069.
El manifiesto original sigue íntegro, SHA-256
`3dd2e10edd54c882a5189b4b01e611b24b980880dac7fdce99251897428c0de0`.

## Control aplicado

- `regi088_corpus_gate.py` reconstruye los nombres, identidades y bytes
  canónicos de cada paquete a partir de las fuentes curadas y su blob
  Git fijo. Valida cada fila en su propia fecha de observación para
  reconstrucción de identidad, no para declarar vigencia.
- El CLI REGI-069 rechaza nombres extra o ausentes, contenido mutado,
  rutas con traversal/enlaces, ficheros no regulares y enlaces duros,
  antes de generar resultados. Las búsquedas se ejecutan sobre una
  copia temporal privada exacta, y la entrada se revalida después.
  No se modifica la carpeta original. Una fecha UTC única gobierna
  cada ronda. Se conservan las semánticas `live_utc` y
  `explicit_reference_date` y la caducidad; una fecha futura explícita
  constituye simulación, no revalidación de fuentes.
- REGI-084 verifica además cada consulta registrada reproduciéndola
  desde el corpus exacto, su solicitud y fecha originales. Se rechazan
  recuentos/contenido inconsistentes aunque se hayan rehecho todos los
  hashes del manifiesto e índice local. El tablero rotula si la fecha
  es la declarada al generar o si es referencia explícita histórica;
  jamás acredita vigencia actual ni lectura externa.
- No se autentican autoría, reloj del productor, fuente externa ni
  aprobación mediante hashes. Un proceso hostil con acceso simultáneo
  de escritura al entorno local no queda neutralizado por completo.
  El lector REGI-061 usado por separado conserva su limitación original:
  la puerta opera únicamente en los puntos integrados 069/084.

## Reproducción

```sh
tmp=$(mktemp -d)
python scripts/regi069_cli.py --prepare-snapshots "$tmp/snapshot"
REGI066_SNAPSHOTS="$tmp/snapshot" PYTHONPATH=scripts python -m unittest -v \
  test_regi069_cli test_regi082_integration_safety test_regi084_dashboard \
  test_regi086_corpus_recovery test_regi088_corpus_gate
python scripts/regi084_dashboard.py --output "$tmp/tablero.html"
(cd scripts; REGI066_SNAPSHOTS="$tmp/snapshot" python -m unittest discover -p 'test_*.py')
```

Regresión Python global: 766/766; siete pruebas nuevas superadas, incluyen ausencia de paquete que el lector
original acepta, adición, corrupción, enlaces simbólicos/duros, FIFO,
traversal, distinción fecha explícita frente a UTC y manipulación
semántica con manifiesto re-hasheado. El ensayo A057 conserva su
recreación byte-idéntica, su detección de faltantes y corrupción y
sus restricciones de memoria real, dispositivo y nube.

Ejecución actual: 7 fuentes curadas, 26 paquetes, 45 fichas, 42
departamentos catalogados, 7 artefactos CLI coincidentes y consultas
1/1/0; 0 unidades ejecutadas/reservas. HTML privado de 25.291 bytes,
SHA-256 `ce6aee6888d6e8386268ed1b750cce0b339b36b84c193d7b0ffab89d24ddb945`.
El workflow de QA está limitado al push de la rama independiente,
permisos contents:read; no modifica workflows anteriores.

No se ejecuta IA, no se acredita cuota real, no se activa agente,
no se publica ni se toca memoria, runtime, producción o permisos.
