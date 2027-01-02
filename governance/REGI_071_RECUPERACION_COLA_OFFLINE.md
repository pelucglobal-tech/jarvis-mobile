# REGI-071 — recuperación local de cola de fixtures

**Resultado:** verificado localmente en SQLite. Base de rama independiente:
`42ce78e35ce8ba4776a0dbf3c83ceb350917b003`. Fecha 2027-01-02 UTC.
No se cambia la cola real, el runtime, las credenciales ni workflows de Nexo.
Solo se admiten identificadores DEMO y operaciones aritmética/hash sobre enteros
de fixture; no existe un ejecutor extensible, red ni acceso a proveedores.
Áreas: D38, D32, D33. Coste externo: 0 €.

## Ejecutar

Python 3.12.16 / SQLite 3.55.0 verificados, biblioteca estándar, Linux.
Desde raíz de la rama:

```sh
PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s scripts -p 'test_regi071_*.py' -v
python scripts/regi071_demo.py > /tmp/regi071-demo-local.json
cmp /tmp/regi071-demo-local.json governance/REGI_071_DEMO.json
sha256sum governance/REGI_071_DEMO.json
```

La demo usa un directorio temporal nuevo, crea checkpoint y lo reabre en cada
proceso, no comparte la base resultante y elimina el directorio temporal.
Dos generaciones de la evidencia fueron idénticas byte a byte; SHA-256
`e567950a57d0e0ed720f90f2a273d9a108fca9f77851b5fd4141551093051104`.

## Uso manual de laboratorio

```sh
dir=$(mktemp -d)
db="$dir/offline.sqlite"
python scripts/regi071_checkpoint.py "$db" init
python scripts/regi071_checkpoint.py "$db" cancel DEMO-CANCEL
python scripts/regi071_checkpoint.py "$db" run-one --fault before_commit
# exit 71 INTENCIONADO. Comprobar el estado; no se ha escrito resultado.
python scripts/regi071_checkpoint.py "$db" status
# SOLO confirmar tras comprobar que el proceso anterior terminó.
python scripts/regi071_checkpoint.py "$db" recover --confirm-worker-stopped
python scripts/regi071_checkpoint.py "$db" run-one --fault after_commit
# exit 72 INTENCIONADO. El resultado sí quedó confirmado.
python scripts/regi071_checkpoint.py "$db" status
python scripts/regi071_checkpoint.py "$db" recover --confirm-worker-stopped
python scripts/regi071_checkpoint.py "$db" run-one --fault failure
python scripts/regi071_checkpoint.py "$db" retry DEMO-SUM
python scripts/regi071_checkpoint.py "$db" run-one
python scripts/regi071_checkpoint.py "$db" run-one
```

No ejecutar comandos de interrupción sobre procesos o datos reales. El modo
`--fault after_claim` termina el subproceso con código 70 inmediatamente después
del claim persistente. Los modos 71 y 72 terminan con os._exit antes y después
del COMMIT, respectivamente, sin depender de una excepción que haga rollback
normal. Código 2 marca una operación no permitida/checkpoint inválido.

## Contrato de checkpoint

- Estado inicial pending, claim duradero running con intento monotónico,
  complete al confirmar un resultado, failed tras fallo sintético o agotar
  tres intentos, cancelled por orden explícita. Recuperar requiere confirmar
  que no queda un worker anterior activo; reencola running o lo marca failed
  si agotó intentos. No se recuperan resultados complete.
- SQLite BEGIN IMMEDIATE, clave primaria por ID, resultado con clave primaria
  por tarea, claves foráneas, synchronous FULL y journal de persistencia
  DELETE al iniciar. Resultado, estado complete y evento committed pertenecen
  a la misma transacción; si no se confirma no queda medio resultado. El
  resultado sintético puede recalcularse sin efecto lateral; no se reintenta
  automáticamente un failed.
- Identidad igual+payload igual al encolar es no-op; identidad igual y entrada
  distinta se rechaza; completar el mismo claim confirmado es no-op, y un
  intento obsoleto o modificado no confirma. Cancelar bloquea al claim y es
  idempotente; un resultado ya confirmado no puede cancelarse.
- Init no sobrescribe checkpoint existente y graba las tres fixtures en una
  transacción. Límite 100 fixtures, 3 intentos/fixture y 64 enteros acotados
  por entrada. Reporte de lectura consistente, sin payload de trabajo;
  SHA-256 de resultados y comprobación de correspondencia resultado/estado,
  intento y contenido sintético. Eventos monotónicos locales. No hay
  certificación de autenticidad criptográfica de la base ni de permisos.

## Pruebas ejecutadas

27/27 pruebas unitarias/integración ejecutadas localmente: tres salidas
abruptas reales antes/después de confirmación y después del claim; rollback,
checkpoint persistente y reproducción; reintentos, agotamiento, fallo,
cancelación pending/running, rechazo cancelación complete, fencing entre dos
conexiones y claim obsoleto, identidad/payload, idempotencia, límites,
entradas inválidas, comprobación de resultados alterados, inicialización
exclusiva, base ajena y enlace simbólico, orden y demo reproducible exacta.

Evidencia efectiva de la demo incluida:

| Momento | DIGEST | SUM | CANCEL | Resultados | Eventos |
|---|---|---|---|---:|---:|
| Salida 71 antes de COMMIT | running | pending | cancelled | 0 | 5 |
| Salida 72 después de COMMIT | complete | pending | cancelled | 1 | 8 |
| Fallo simulado del SUM | complete | failed | cancelled | 1 | 10 |
| Reintento explícito y replay | complete | complete | cancelled | 2 | 13 |

Reporte final idéntico al repetir run-one, huella canónica
`7da099ee35ad5fdcc80bfe518146560132827806d4843ec12ac8ea20b31dc3c5`.
`external_actions=0`, `real_jobs_executed=0`, `approval=NO_EVALUADA`.
Los dos resultados son cálculos locales de fixtures, no trabajo de REGI real.

## Límites / siguiente paso

La protección es transaccional solo dentro de una base SQLite local confiable,
no almacenamiento distribuido, garantías de red, exactly-once de efectos
externos, resistencia a modificaciones de otro actor/corrupción o apagado
físico, ni sandbox OS; no probar con una base ajena o datos privados. No se
comprueba un worker remoto ni disponibilidad de un servicio. Las pruebas
simulan terminación de proceso, no cortan corriente. Un claim interrumpido
consume un intento. No autodesbloquear tareas failed ni aprobar resultados.

Siguiente: revisión independiente de Nexo y ensayo explícitamente aislado con
una copia autorizada del catálogo interno y política de reanudación, sin
adaptar aún efectos reales. Para operaciones externas hacen falta contratos de
idempotencia de cada proveedor, reconciliación y autorización específica,
fuera de este alcance. No integración, CI remota, producción ni facturación.
