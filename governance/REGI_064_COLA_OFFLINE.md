# REGI-064 — Priorizador local de cola interna (D01, D36, D11)

**Estado:** verificado en datos sintéticos, 2027-01-02. Base candidata `15402d3bb975a6d5b88d3078630e9ed794708b9c`. Rama aislada `work/chatgpt/REGI-064`. No comprueba cuentas, capacidades ni reservas reales. No cambia el registro compartido; no ejecuta tareas ni concede permisos. Sin IA, servicios externos, gastos ni CI.

## Entregables

- `scripts/regi064_queue.py`: Python de biblioteca estándar. JSON local a JSON por stdout; no modifica la entrada.
- `scripts/regi064_fixture.json`: 16 filas ficticias, responsables ALPHA/BETA y referencias de evidencia inventadas expresamente como fixtures. No es el registro real.
- `scripts/test_regi064_queue.py`: 31 pruebas unitarias/integración local, sin dependencias.

## Esquema y decisión

Instantánea raíz `as_of` (fecha explícita AAAA-MM-DD), `owner_slots` (plazas declaradas por código de responsable), `tasks` (lista). Cada fila exige:

| Campo | Tipo/valores |
|---|---|
| id, owner | identificadores ASCII en mayúsculas, guion y guion bajo, hasta 40 caracteres, primer carácter letra |
| work_key | clave explícita de trabajo en minúsculas, números, guion/guion bajo, hasta 64 caracteres; iguales se consideran posible duplicidad |
| status | queued, in_progress, complete, blocked |
| scope | internal, external, approval_required; solo internal puede recomendarse |
| urgency | entero 0–3, mayor primero |
| due | fecha calendario o null (sin vencimiento) |
| depends_on | IDs únicos de dependencias directas; las transitivas se recorren |
| evidence | none, prepared, verified (declarado por la persona que construye la instantánea, no autenticado por el programa) |
| evidence_ref | null si none; en otro caso identificador ASCII no sensible, no URL ni ruta |

Fallos estructurales bloquean toda la cadena: IDs o work_key duplicados, dependencia ausente/ambigua, ciclo (componentes fuertemente conexas, incluso autorreferencia), alcance no interno, bloqueo declarado o incoherencia evidencia/estado/dependencia. Una tarea completa solo libera dependientes si figura complete con evidencia verified declarada y no tiene otros bloqueos. Una tarea en curso consume una plaza declarada, incluso si contiene una inconsistencia. Las dependencias sin completar impiden recomendar tareas; no se propone completar dependencias por la fuerza. Capacidad desconocida o cero impide recomendar.

Orden: primero urgencia descendente; luego vencida/hoy/futura/sin fecha, fecha más cercana, evidencia prepared antes de none, plazas libres declaradas en orden descendente, código de responsable y finalmente ID. El filtro posterior limita propuestas al número de plazas libres declaradas para ese responsable y lista otras candidatas en deferred_capacity. No se asigna ni reserva nada.

La entrada se limita a 256000 bytes, 250 tareas, 50 dependencias por fila y 100 responsables en el mapa de plazas (0–100 plazas/rol). Se rechazan claves JSON duplicadas, valores especiales NaN/Infinity, datos/campos inválidos, fechas imposibles, tipos erróneos e identificadores no conformes. No introducir datos privados en los campos. Una instantánea válida con tareas bloqueadas sale 0; entrada inválida sale 2, sin emitir plan.

## Reproducción local (Python 3.12.16; sin instalación)

Desde la raíz de la rama:

```bash
PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s scripts -p 'test_regi064_queue.py' -v
python scripts/regi064_queue.py scripts/regi064_fixture.json > /tmp/regi064-plan.json
sha256sum scripts/regi064_fixture.json /tmp/regi064-plan.json
```

La demo reproduce:

- 16 filas: 9 bloqueadas, 1 completa declarada, 1 en curso declarada, 3 elegibles, 1 no disponible, 1 esperando dependencia.
- Propuestas únicamente `LEARN`, `DOC`; `TRAIN` aplazada por capacidad.
- Ciclo LOOP_A/LOOP_B más descendiente bloqueado, ID duplicado AMBIG y clave de trabajo duplicada same-work, dependencia ausente, alcance externo excluido.
- ALPHA: 2 plazas declaradas y 0 tareas en curso; BETA: 1 plaza y 1 en curso, sin plazas disponibles.
- `reservations_made=0`, `actions_executed=0`, `evidence_authenticated=false`.

Pruebas efectivamente ejecutadas: **31/31 OK** (fecha, urgencia y capacidad inválidas; dependencias y referencias inválidas; ambigüedad y ciclos transitivos, incluida SCC múltiple; duplicidad de IDs/trabajo incluso completo; completitud con evidencia declarada; límites/CLI; reproducción determinista al reordenar filas y dependencias; ausencia de efectos; fixture completa).

- SHA-256 fixture: `51d6657f681e5ade297cc7ebbf7f53ba24cc4fd327e42de27c7530ecd6e9ba04`.
- SHA-256 salida JSON de la demo: `b0a31b7adc2a9c3ef189f877277c883d9d37156168046bca8a43d18f1f409b50`.

## Límites / siguiente paso

No lee automáticamente registro ni catálogo, no sabe si las declaraciones son auténticas o vigentes, no descubre duplicados semánticos (solo identidad o clave exacta), no mide capacidad real, no conoce empresas, prioridades o precios externos y no activa agentes. Una propuesta es una ayuda a la revisión humana, no autorización ni permiso, ni una decisión de ejecución. Antes de adoptar: preparar una instantánea de lectura sanitizada del registro, cotejar cada evidencia y disponibilidad con fuentes autorizadas, revisar claves de trabajo y conflictos y confirmar manualmente las reservas según el protocolo de coordinación. No integrar automáticamente en producción.
