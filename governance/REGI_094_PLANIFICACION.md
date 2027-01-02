# REGI-094 — A055 / D36 Operaciones y planificación

Perfil registrado A055, «Organiza hitos, dependencias y reportes de progreso.»
El registro D36 es scheduled_audit con project_status_digest. A033 coteja
identidad y permisos denegados; no se modifican perfiles, registro,
gates ni autorizaciones. D13 sigue excluido y D31 bloqueado.

En cada revisión se leen las diez fuentes versionadas de alcance fijo
(catálogo, registro, plan histórico, ledger y seis lotes), se cotejan
las huellas antes y después y se reconstruyen los informes de estado y
riesgo sin escribirlos. Se comparan con REGI-INT-004/005 del ciclo real,
REGI-INT-021 (preflight de sincronización) y REGI-INT-026 (cola de
revisiones). La cola debe contener exactamente los departamentos
manuales, pendientes y bloqueados elegibles; no es una cola ejecutable.
A diferencia de A061, que reconcilia el mapa global de evidencia,
A055 organiza las dependencias concretas de los seis hitos y conserva
sus bloqueos y la revisión por propietario.

- M1/M2: presentes en repositorio, no prueba de ejecución real.
- M3: copia aislada registrada, aceptación Android-PC no acreditada.
- M4: cuota gratuita efectiva e inferencia real no verificadas.
- M5: depende de los once gates, ocho con evidencia registrada y
  tres todavía pendientes; aun con once se requiere revisión explícita.
- M6: autorización específica de acciones externas intacta.

El estado histórico M4 usa una etiqueta general de proveedor deshabilitado
mientras el ledger registra configuración para uso manual. A055 señala
la discrepancia de redacción; no certifica el estado actual del proveedor,
ni interpreta la configuración manual como cuota verificada, inferencia
probada o permiso para calls. El plan de diciembre es histórico, no una
declaración nueva de cuenta, servicio, tarifas ni plazos. No se asignan
fechas estimadas ni se añaden tareas o reservas.

Resultado actual: seis hitos, siete departamentos con decisiones o
integración pendiente, 22 solicitudes de revisión no ejecutables,
10 fuentes con huellas; 13 controles. Los hashes no autentican autoría
ni certifican referencias de evidencia remota. No se ejecutan tareas de
la cola ni se atribuyen entregas no verificadas a ChatGPT.

## Reproducción

```sh
python -m unittest discover -s scripts -p 'test_regi094*.py' -v
python scripts/regi_internal_executor.py
tmp=$(mktemp -d)
python scripts/regi069_cli.py --prepare-snapshots "$tmp/copias"
(cd scripts; REGI066_SNAPSHOTS="$tmp/copias" python -m unittest discover -p 'test_*.py')
```

Nueve pruebas específicas incluyen mutación de estado, riesgo, registro,
gate, cola, plan, cambios en fuentes y ledger de ciclo incongruente.
Workflow propuesto push exacto work/nexo/REGI-094, solo contents:read
sin credenciales persistidas. No publicado ni ejecutado remotamente.

Verificación local final: 815/815 Python global, 9/9 específicas,
28/28 operaciones y 18/18 revisores en el CLI usado por dispatcher;
A055 13/13. CLI documental 030 generado con 42 áreas y 18 revisores.
Cero acciones externas, IA, gasto y agentes autónomos persistentes.
