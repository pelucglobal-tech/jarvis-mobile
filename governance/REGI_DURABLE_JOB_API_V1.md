# REGI — API de control de tareas persistentes

**Estado:** propuesta de API; no desplegada por esta rama.  
**Autorización:** todas las rutas requieren la sesión temporal del propietario o su token.  
**Ejecución:** este API organiza y controla estados; no ejecuta tareas.

## Rutas

- `GET /api/jobs`: lista hasta 100 tareas.
- `POST /api/jobs`: crea una tarea en estado `queued`.
- `GET /api/jobs/{jobId}`: devuelve detalle e historial de eventos.
- `POST /api/jobs/{jobId}/approve`: registra aprobación o rechazo del propietario para una tarea `external`. Aprobar no la ejecuta.
- `POST /api/jobs/{jobId}/control`: pausa, reanuda, cancela o reintenta una tarea con control de revisión.

## Control de estados

El cuerpo de control contiene solo `action` y `expectedRevision`:

```json
{ "action": "pause", "expectedRevision": 3 }
```

Transiciones admitidas:

| Acción | Estado de origen | Estado nuevo |
| --- | --- | --- |
| pause | queued | paused |
| resume | paused | queued |
| cancel | queued, paused, blocked, failed | cancelled |
| retry | failed | queued |

- La revisión esperada es obligatoria; una revisión antigua produce HTTP 409.
- Cada transición actualiza la tarea y añade un evento inmutable en una operación D1 atómica.
- Las tareas externas requieren aprobación previa para reanudarse o reintentarse.
- No se permite solicitar `running`, `completed` ni una acción `execute` mediante esta ruta.
- Ninguna transición de este endpoint inicia un worker, realiza llamadas de IA o lleva a cabo acciones externas.

## Límites permanentes

El propietario conserva la decisión final. Publicar, contactar, comprar, pagar, contratar, registrarse o comprometer a PELUC GLOBAL GROUP sigue bloqueado sin una autorización específica, independiente y vigente. La aprobación registrada en la cola no equivale a ejecución.

## Verificación

La suite `cloudflare/test-job-queue-api.mjs` cubre autenticación, método HTTP, revisión optimista, transiciones, historial y bloqueo de reanudación externa sin aprobación. `cloudflare/test_d1_job_queue_schema.py` verifica las restricciones de la base de datos. El workflow de PR ejecuta pruebas aisladas y no despliega el Worker ni modifica D1 de producción.
