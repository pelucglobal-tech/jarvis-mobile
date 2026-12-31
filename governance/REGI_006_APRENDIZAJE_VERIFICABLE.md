# REGI-006: cola de aprendizaje accionable y verificable (31/12/2026)

**Resultado: VERIFICADO en ejecución local aislada.** Candidato de referencia: `676f55dda3e80b06d4432822188b8e77665a74c8`. Rama independiente `work/chatgpt/REGI-006`. No se modifica la rama candidata, main, la memoria activa, proveedores ni flujos programados.

## Mejora entregada

El repositorio ya tiene `scripts/regi_safe_source_research.py` (recopilación pública permitida), `scripts/regi_learning_memory.py` (conservación de registros pendientes y deduplicación de evidencia) y `scripts/regi_research_and_ops_agents.py` (triaje de URL). No se repiten ni sustituyen estos procesos. El nuevo `scripts/regi006_learning_queue.py` actúa **después de la curación**, antes de una eventual incorporación: valida evidencias estructuradas y devuelve tareas propuestas de revisión, con criterio comprobable de aceptación por departamento.

- Entrada limitada a 256 KiB y 100 registros, esquema explícito y campos obligatorios.
- Fuente oficial de un conjunto inicial de cinco hosts conocidos, URLs HTTPS limpias, fecha de consulta válida no futura y antigüedad máxima configurable por código de 90 días.
- Cada candidato incluye autor institucional, título, afirmación parafraseada, limitación, acción concreta, aceptación y modo de derechos exclusivamente de referencia. No se incorpora texto copiado, recursos ni permisos.
- Deduplicación reproducible por URL canónica y afirmación normalizada. Las variantes conflictivas de una misma evidencia se retiran juntas. No se bloquean hallazgos independientes de una misma fuente por compartir URL.
- Excluye D13 por política; los departamentos válidos se limitan a D01–D42, salvo D13. Asignación solo a colas de **revisión**; sin ejecutar acciones, activar agentes ni conceder permisos.
- Todo candidato queda pendiente de revisión; el programa no accede a red ni a APIs, ni usa credenciales. Rechaza patrones sensibles frecuentes sin imprimir entradas rechazadas. Las verificaciones estructurales no certifican la verdad de una afirmación ni garantizan detectar todos los datos sensibles.
- No sobrescribe archivos de entrada/salida; JSON con claves duplicadas, constantes no finitas, exceso de tamaño o cabecera inválida falla cerrado. Con filas inválidas, escribe una cola separada de candidatas válidas para inspección (exit 2); no debe importarse automáticamente.

## Entregables y evidencia

- `research/REGI_006_EVIDENCIAS_PUBLICAS.json`: 7 evidencias contrastadas con documentación oficial consultada el 31/12/2026. Las referencias enlazadas, las limitaciones y las acciones concretas están dentro del JSON; no se copian fragmentos ni se conceden licencias.
- `research/REGI_006_COLA_REVISION_VALIDADA.json`: resultado real de ejecutar el programa sobre esas siete evidencias: 7 candidatas, 0 duplicadas, 0 rechazadas; 26 colas departamentales, 45 asignaciones de revisión. Cobertura: D04, D07, D11, D14, D15, D16, D17, D18, D19, D20, D23, D26, D27, D28, D30, D31, D32, D33, D34, D36, D37, D38, D39, D40, D41, D42. No son agentes activados.
- `scripts/test_regi006_learning_queue.py`: 24/24 pruebas locales (incluida red bloqueada por mock, control de D13, fuente/fecha/derechos, conflicto de duplicados, ausencia de sobrescritura, errores redactados y corpus real).
- En particular, el hallazgo de OWASP (validación sintáctica y semántica) se aplica de forma reproducible a esta misma mejora: un ID correctamente formado, pero excluido, se rechaza; lo corroboran pruebas locales. No se propone activar ningún trabajo externo.
- Las fuentes primarias se obtuvieron por lectura pública de resultados de documentación. No se efectuó un nuevo fetch de cada fuente desde el script; su accesibilidad particular en dispositivos REGI no se acredita.

## Reproducción local (Python 3.12.16; solo biblioteca estándar)

```sh
python -m unittest discover -s scripts -p 'test_regi006_*.py' -v
python scripts/regi006_learning_queue.py research/REGI_006_EVIDENCIAS_PUBLICAS.json /tmp/REGI_006_COLA_NUEVA.json --as-of 2026-12-31
cmp research/REGI_006_COLA_REVISION_VALIDADA.json /tmp/REGI_006_COLA_NUEVA.json
```

Usar una ruta de salida nueva para cada ejecución. El parámetro fijo reproduce el resultado histórico; para una nueva revisión usar la fecha actual y verificar nuevamente las fuentes que hayan caducado. Exit 0: candidatos estructuralmente válidos (pendientes); 1: entrada/salida inválida; 2: una o más filas rechazadas (no importar automáticamente).

SHA-256 de los cuatro archivos verificados:
```text
9c048ea56ed5e3b3c4a6ad465ce61df776b6f4039c1c6be5dfa0a72b6847c153  scripts/regi006_learning_queue.py
5a94ae1e7c8f0a7bf7156d0975b46ca029063681cc2522948131ff48ee089d5e  scripts/test_regi006_learning_queue.py
196d23e1d87752337a8bc21dddb286e40e9da38b3ef343e94277b03331e9b468  research/REGI_006_EVIDENCIAS_PUBLICAS.json
cff16b73edfbaaad4b4fd5cd25b17ffdbdbfc9b5615b3d0db0c2d1395f5b4b55  research/REGI_006_COLA_REVISION_VALIDADA.json
```

## Siguiente paso / límites

Nexo puede revisar esta rama e integrar el módulo de forma aislada en el candidato, adaptando el monitor de fuentes mediante un paso explícito de curación. No se modifican los workflows ni se escribe en la nube sin revisión. La documentación de terceros no prueba disponibilidad de cuotas, sincronización entre equipos, seguridad integral, derechos de publicación, ventas ni autonomía continua. Las propuestas deberán tomarse como tareas independientes, tras revisar reservas y dependencias; no duplicar REGI-002, REGI-004 ni REGI-007. No se ha gastado dinero ni ejecutado IA externa.
