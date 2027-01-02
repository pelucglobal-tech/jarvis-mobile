# REGI-084 — tablero local conectado a herramientas verificadas

Base local `09d25aa9ed5ec04e43762f045126c2f529a96cfb`, entrega
REGI-070 `23a9a3e3453648b5d7c2756b4098def9e57f56eb`. Cuatro
archivos copiados del commit exacto y cotejados con sus blobs Git:

| Archivo original | SHA-1 blob |
|---|---|
| governance/REGI_070_TABLERO_OFFLINE.md | 0ba4c595a2a3cbc5060c4657eb49606b7e342be9 |
| scripts/regi070_dashboard.py | 3b72794181a3a0d3192788bb4438e0f6be7cfd09 |
| scripts/regi070_fixture.json | 7e833fe65b62c42a301709f9ad34f6f204c69749 |
| scripts/test_regi070_dashboard.py | 3adce0f32f4f0d62d420812067bd4e7a0c65e7e9 |

Las 38 pruebas originales pasaron antes de adaptar. Documento, fixture y
tests originales permanecen exactos; el renderizador se refuerza:
rutas sin enlaces simbólicos en antecesores ni traversal, lecturas
acotadas de archivo regular, detección conservadora de marcadores de
secretos/correos en cadenas destinadas a mostrarse, y IDs duplicados
solo permitidos cuando explícitamente bloqueados por `duplicate_id`.
El HTML mantiene escapes de contenido y CSP restrictiva; esta
protección no convierte fuentes arbitrarias en datos autorizados
ni garantiza anonimización.

Nuevo punto de entrada, exclusivamente corpus revisado, catálogo
público presente en candidata y fixture sintético local del CLI:

```sh
tmp=$(mktemp -d)
python scripts/regi084_dashboard.py --output "$tmp/tablero.html"
python -m unittest discover -s scripts -p 'test_regi070_*.py' -v
python -m unittest discover -s scripts -p 'test_regi084_*.py' -v
```

El CLI materializa las fichas REGI-033 con fecha UTC vigente, ejecuta
069 reforzado, verifica las siete entradas del manifiesto y coteja
hashes exactos de los archivos renderizados, prepara nueve snapshots
verificados y ejecuta el ensayo 066 con error sintético declarado.
No lee salidas de cuentas, registros personales, reservas reales ni
telemetría viva; no acepta rutas de fuentes externas del usuario.
Los 42 departamentos proceden del catálogo actual; solo se muestran
referencias y experimentos atribuidos. El catálogo no prueba agentes
en ejecución, y D13 sigue excluido. No se toca la sede/runtime.

Ejecución local real: 7 fuentes curadas, 45 fichas, 42 departamentos
catalogados, 7 artefactos coincidentes, 3 consultas (1/1/0
coincidencias). HTML de 24.864 bytes, SHA-256
`d26c467872f38a651ee122a9eb60dcb97c974e2dabd840d3c01808673634e536`,
igual al informe original. La tarea simulada no ejecuta unidades ni
reserva, no verifica cuota ni fuentes externas. El HTML se conserva
fuera del repositorio y no se publica.

QA navegador preparada solo para push de la rama independiente:
Chromium aislado, dos tamaños de pantalla, red deshabilitada,
cero recursos remotos, departamentos completos, D13, navegación por
teclado/enlaces, tablas con caption y anchura de página. Binario
Chromium local no disponible; la ejecución visual remota queda
pendiente hasta que se compruebe el run exacto. No equivale a
validación física Android/PC, WCAG completa ni aceptación del usuario.

Sin escritura en producción, memoria activa, permisos, servicios,
IA, publicación de contenido ni gastos.

### Revisión del fallo de anchura en Chromium

La primera ejecución remota (run 53284067534, job 165013201995)
detectó que la anchura del documento superaba la del viewport
(`document.documentElement.scrollWidth <= innerWidth`). No se
declara esa prueba superada. El área de procedencia contenía hashes
sin separación fuera de las celdas y las tarjetas, probable causa del
desbordamiento. Se habilita ajuste de palabra global y específico
de hashes, se limitan secciones, rejillas y contenedores de tablas a
su anchura disponible, y se aplica diseño de tabla fijo (desplazamiento
local si fuese necesario). No se oculta el desbordamiento de la página.

Se conserva la aserción exacta de Chromium y se añade diagnóstico
por viewport con dimensiones y elementos desbordados, sin contenido
textual, más capturas sintéticas del tablero y procedencia antes
de evaluar la anchura. Añadida quinta prueba estática de integración
para impedir regresiones de las reglas CSS o recorte global.

Nuevo HTML local: 25.168 bytes, SHA-256
`0ca5267c81f3a3fad771a612491b0197ca188dc79d981ccbae4610648109a0fa`;
mismo corpus, consultas, artefactos y cero ejecuciones. La verificación
real de Chromium corregida queda pendiente del siguiente run.
