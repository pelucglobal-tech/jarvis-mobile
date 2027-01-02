# REGI-052 — A033 / D11: inventario de perfiles, permisos y revisores

Base local c4becc7e6eb580be9934a1c2cc68a843f59c36ac (REGI-049). Trabajo exclusivamente de lectura de los registros públicos versionados, sin red, IA, cuentas, cambios de permisos ni activación persistente.

A033 realiza 12 comprobaciones de identidad, esquema y permisos sobre el catálogo real y registro de departamentos. Coteja 42 IDs exactos y nombres únicos, 61 perfiles nuevos y 5 legados (66 IDs exactos, nombres únicos, departamento por ID/nombre y estado `registered_not_active`). Los nueve campos de permisos por defecto y de cada perfil nuevo deben estar presentes y ser literalmente false; los cinco perfiles legados tienen seis campos false y tres campos omitidos documentados (commit, hire, shareExternally: 15 celdas que **no conceden permiso ni se interpretan como verificación del acceso real**). Se conservan las reglas de coste cero, decisión del propietario, prohibición de acciones externas y exclusión D13/E002.

Se reconcilia el catálogo real con la entrada del ejecutor, el registro de 42 departamentos y las operaciones reales REGI-INT-001 y REGI-INT-027 del ciclo (55 perfiles nuevos mapeados a handlers acotados, 6 con bloqueo infantil de propietario, 5 legados contados aparte; un mapeo no activa un perfil). Se registra SHA-256 de ambas fuentes, sin almacenar credenciales ni modificar el catálogo.

El registro fijo de 14 revisores queda contrastado con una segunda lista de identidad aprobada para esta entrega: ID, departamento, nombre exacto de catálogo, rol exacto y tarea permitida. Añadir, sustituir, reasignar, borrar campos o cambiar permisos de estos revisores bloquea **antes** de lanzar los revisores. El resultado A033 también verifica que las cuatro clases de condiciones del registro (existente, auditoría programada, revisión manual, bloqueada/integración) no permitan despachar un revisor sobre una rama bloqueada; D13 permanece excluida. No se confunde el resultado con A026 (banderas de seguridad de entregables) ni A061 (reconciliación de evidencias de tareas por departamento). Una revisión nueva requiere actualizar deliberadamente la lista de identidades/tareas y volver a probar, no otorgar privilegios.

La salida contiene los 14 identificadores, las 15 celdas legadas omitidas, exclusión y límites. No verifica permisos vivos, cuentas, sesiones o agentes autónomos; no modifica ni concede permisos y no abre nuevas integraciones.

## Validación

- CLI `python scripts/regi_internal_executor.py`: 28/28 operaciones, 14/14 revisores, A033 12/12 comprobaciones, 42 áreas y 66 perfiles. SHA-256 salida A033: c802f4cf96b40188197e8986ed95cb1e81f9f90f8a1127fe941d553b816aef5c.
- CLI documental `python scripts/regi030_cycle_document.py --reference c4becc7e6eb580be9934a1c2cc68a843f59c36ac --output /tmp/regi052-cycle-final.md`: 14 revisiones reconciliadas, A033/D11, 0 agentes persistentes.
- Desde scripts, `python -m unittest discover -v`: 516/516. Adversariales: ID duplicado, false numérico, permiso omitido, permiso legado no declarado/concedido, identidad/tarea de revisor alterada, D13 reactivada o D11 bloqueada, entrada de catálogo y evidencia de ciclo inconsistentes, enlace simbólico y claves JSON duplicadas.

No se publica, despliega ni inicia inferencia.
