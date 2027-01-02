# REGI-090 — ensayo supervisado de interrupción y recuperación

Base candidata local `f001934adce5db68bbbe6216a06432ff9656db8c`.
Entrega independiente ChatGPT `afba679944d9725c771b3282b3a7867087f1ec61`.
Se cotejan los cinco archivos exactos de esa rama; no se modifican.

| Archivo original | Git blob SHA-1 |
|---|---|
| governance/REGI_071_DEMO.json | 6157b17b06c4d5829676876949e8e42b27a6f0b1 |
| governance/REGI_071_RECUPERACION_COLA_OFFLINE.md | 29bf900844b60668644715e80ef89afebfb7dd02 |
| scripts/regi071_checkpoint.py | d1a88968a5faf409207049c3c0bd368dce2c0146 |
| scripts/regi071_demo.py | 5da525a92620ac3f19b86ff2b9d2af03ba004a30 |
| scripts/test_regi071_checkpoint.py | 50fff13a12db1829faaa1f62858612b952ab0c90 |

Los SHA-256 de los cinco originales están fijados y se comprueban
antes y después del ensayo. Los 27 tests originales pasaron y el
JSON de demo generado coincide byte por byte con el versionado:

`e567950a57d0e0ed720f90f2a273d9a108fca9f77851b5fd4141551093051104`.

## Control de alcance

El original admite una ruta SQLite de laboratorio y presupone
esquema, archivos y actor confiables. No debe apuntarse a una cola
real o base ajena. REGI-090 no modifica ese contrato; proporciona
un punto de entrada sin argumentos, sin rutas ni comandos de usuario
y sin lecturas del catálogo privado. Solo intervienen tres fixtures DEMO
aritméticas/hash, dos directorios temporales nuevos y eliminados al
terminar, y subprocesos Python con entorno reducido. Antes de ejecutar
se verifican los originales y que los archivos del laboratorio son
regulares y de enlace único; cada hijo tiene timeout y debe quedar
recolectado antes de solicitar recuperación.

Un hook de auditoría en el hijo deniega red, creación de subprocesos,
extensiones SQLite, conexiones a otra base y escrituras Python
fuera del checkpoint temporal. No es un sandbox del sistema
operativo; no promete defensa frente a un atacante con control
simultáneo del entorno o extensiones nativas. La independencia
del control reside en comprobar cada transición de eventos,
identidad, intento, estado y resultado sintético a partir de las
tres fixtures fijas, sin confiar solo en el reporte de SQLite.

El supervisor exige la demo 071 íntegra: salida abrupta 71 antes
de COMMIT (0 resultados); salida 72 después (1 resultado, no se
repite); fallo, reintento explícito y replay final idéntico
(2 resultados sintéticos, 2 eventos de confirmación, 0 acciones
reales). Una segunda base nueva ejecuta tres interrupciones 70
tras claim; se rechaza la recuperación no confirmada las tres veces,
y al gastar los tres intentos se registra failed y se deniega
otro retry. No hay reintento automático de tareas reales.

## Reproducción

```sh
PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s scripts -p 'test_regi071_*.py' -v
PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s scripts -p 'test_regi090_*.py' -v
python scripts/regi090_supervisor.py
tmp=$(mktemp -d)
python scripts/regi069_cli.py --prepare-snapshots "$tmp/snapshot"
(cd scripts; REGI066_SNAPSHOTS="$tmp/snapshot" python -m unittest discover -p 'test_*.py')
```

6/6 pruebas nuevas y 799/799 pruebas Python globales superadas.
Pruebas nuevas: transiciones/estados imposibles, huellas de
origen alteradas, resultado alterado, coerción de booleanos,
comando ajeno y symlink, hook contra conexiones ajenas, red,
procesos y escritura externa. El workflow exacto push-only de
la rama independiente usa contents:read; no toca workflows
anteriores, producción o la cola activa.

Verificación de almacenamiento SQLite local de fixtures únicamente.
No implica recuperación de memoria real, hardware, corte eléctrico,
sincronización móvil/PC, servicio remoto, cola distribuida o
exactly-once de efectos externos. Sin ejecución autónoma,
permisos, inferencia, publicación ni gastos.
