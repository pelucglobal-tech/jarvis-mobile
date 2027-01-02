# REGI-092 — A045 / D26 Gestión documental

Revisión determinista acotada al ciclo para el perfil registrado A045,
«Organiza documentación, versiones y evidencias internas.» D26 consta como
scheduled_audit; la identidad y los nueve permisos denegados se verifican
mediante A033. No cambia el catálogo ni la autorización del propietario.
D13 sigue excluido y D31 no se activa.

El revisor usa REGI-INT-003 como contexto documental del ciclo,
no como prueba de ejecución de departamentos. Independientemente coteja
los SHA-256 de los cinco originales de REGI-071 (demo JSON, informe,
checkpoint, generador y pruebas), más el supervisor REGI-090. Todos son
archivos regulares de tamaño limitado y enlace único, con cotejo antes
de importar el supervisor y después del ensayo. Los originales se conservan.

Se ejecuta únicamente el ensayo supervisado 090 ya existente,
con tres fixtures, bases SQLite temporales y sus controles de aislamiento,
sin rutas ni órdenes de usuario. A045 reconcilia el documento 071
contra el resultado efectivo 090: cuatro etapas, eventos acumulados
5/8/10/13, resultados sintéticos 0/1/1/2, estados, identificadores,
payloads y huellas; salida 71 antes de COMMIT y 72 después,
replay idéntico, tres interrupciones y recuperación no confirmada denegada,
máximo de intentos y retry agotado denegado. No se repiten resultados
confirmados por la recuperación de la fixture.

La huella de la demo es
e567950a57d0e0ed720f90f2a273d9a108fca9f77851b5fd4141551093051104.
La huella del informe final es
7da099ee35ad5fdcc80bfe518146560132827806d4843ec12ac8ea20b31dc3c5.
Son cotejos de bytes e integridad estructural, no autenticación o autoría.

A057 verifica la integridad y regeneración del corpus y el tablero 069/084;
A061 reconcilia el mapa de evidencias del ciclo. A045 verifica una cadena
documental específica con ensayo de interrupción de cola sintética.
No acredita recuperación de cola real, memoria del propietario, efectos
externos, distribución, persistencia de agentes ni producción.

## Ejecución reproducible

```sh
python -m unittest discover -s scripts -p 'test_regi092*.py' -v
python scripts/regi_internal_executor.py
tmp=$(mktemp -d)
python scripts/regi069_cli.py --prepare-snapshots "$tmp/copias"
(cd scripts; REGI066_SNAPSHOTS="$tmp/copias" python -m unittest discover -p 'test_*.py')
```

Siete pruebas nuevas cubren ensayo real, origen ausente/alterado/enlace,
supervisor alterado, discrepancias entre etapas y resultados, código de
salida/huella, coerción de booleanos y alcance no autorizado, contexto de
ciclo inválido. El CLI real completó 28/28 operaciones y 17/17 revisiones
(10/10 controles A045), con cero agentes autónomos persistentes,
acciones externas, IA y gasto.

Suite Python global: 806/806, repetida tras añadir el workflow
aislado exacto push-only work/nexo/REGI-092 (contents:read, sin
credenciales persistidas). El punto de entrada usado por el dispatcher,
regi_internal_executor.py, completó dos ejecuciones 28/28 +17/17,
y el CLI documental 030 generó el informe de 42 áreas con 17 revisiones.
No se ejecutó ni publicó el workflow remoto.
