# REGI-008 — Indicadores verificables de ciclos y resultados
31/12/2026, relevo Nexo. Muestra: últimos 12 runs **programados** visibles del dispatcher de main `27a0485c9958aa2d22dbf6c3e1d9012312597c5e`, verificados mediante el job del ejecutor de cada run. Excluye ejecuciones PR/push. No es garantía de todos los runs históricos; los números de run pueden saltar por otros disparadores. Nunca confundir una ejecución repetida con una tarea nueva ni con un agente activo.

## Datos medidos
- 12/12 runs programados correctos; 60/60 jobs correctos, 336/336 ejecuciones acumuladas de las mismas 28 tareas acotadas.
- Periodo de finalización observado (UTC): 2026-12-30T19:12:48Z a 2026-12-31T07:33:25Z. Intervalo mínimo 49.5 min, medio 67.3 min, máximo 105.5 min entre evidencias sucesivas. El disparador nominal es horario; GitHub puede demorar. No se observa un hueco de más de tres horas en esta muestra.
- Los 12 logs mantienen autonomía bloqueada (7/11 controles acreditados, 4 pendientes). Ningún perfil IA activo acreditado. No se prueba éxito del MCP autenticado ni inferencia por health público.
- El resultado candidato REGI-004 en [PR 202](https://github.com/pelucglobal-tech/jarvis-mobile/pull/202), SHA `676f55dda3e80b06d4432822188b8e77665a74c8`, comprobación [52931269646](https://github.com/pelucglobal-tech/jarvis-mobile/actions/runs/52931269646): 28/28, 15 operaciones sobre artefactos del repositorio y 13 fixtures, 42 filas de evidencia y 22 paquetes de revisión preparados. Esta clasificación se verificó en la candidata; no sumar como nuevas ejecuciones ni atribuirla automáticamente a main. 646 pruebas locales, 11/11 CI; candidata no desplegada.
- Presupuesto autorizado: 0 €. La evidencia del ejecutor mide actividad acotada sin acciones externas; no equivale a verificar factura, saldo o consumo a nivel de cuenta. Auditoría [REGI-001](https://github.com/pelucglobal-tech/jarvis-mobile/blob/71aea1910a456d9fe60f206ed154d994b70163b6/governance/REGI_001_AUDITORIA_COSTE_MCP.md) confirma que cuota efectiva e inferencia real siguen pendientes. No se acredita ingreso, venta ni analítica comercial en estos logs; marcar como no verificado, no inventar números ni ingresos.

| Run | Hora de finalización UTC | Ejecuciones | Jobs | Estado |
|---|---|---:|---:|---|
| [52820871111](https://github.com/pelucglobal-tech/jarvis-mobile/actions/runs/52820871111) · job 163505999624 | 2026-12-30T19:12:48Z | 28/28 | 5/5 | Verificado |
| [52829287558](https://github.com/pelucglobal-tech/jarvis-mobile/actions/runs/52829287558) · job 163534563762 | 2026-12-30T20:02:16Z | 28/28 | 5/5 | Verificado |
| [52838568464](https://github.com/pelucglobal-tech/jarvis-mobile/actions/runs/52838568464) · job 163566078981 | 2026-12-30T20:58:15Z | 28/28 | 5/5 | Verificado |
| [52848085673](https://github.com/pelucglobal-tech/jarvis-mobile/actions/runs/52848085673) · job 163598504584 | 2026-12-30T21:57:08Z | 28/28 | 5/5 | Verificado |
| [52857151875](https://github.com/pelucglobal-tech/jarvis-mobile/actions/runs/52857151875) · job 163629226239 | 2026-12-30T22:55:08Z | 28/28 | 5/5 | Verificado |
| [52865361707](https://github.com/pelucglobal-tech/jarvis-mobile/actions/runs/52865361707) · job 163657097530 | 2026-12-30T23:51:00Z | 28/28 | 5/5 | Verificado |
| [52877922386](https://github.com/pelucglobal-tech/jarvis-mobile/actions/runs/52877922386) · job 163699232654 | 2026-12-31T01:21:32Z | 28/28 | 5/5 | Verificado |
| [52891318040](https://github.com/pelucglobal-tech/jarvis-mobile/actions/runs/52891318040) · job 163743736292 | 2026-12-31T03:07:00Z | 28/28 | 5/5 | Verificado |
| [52899374382](https://github.com/pelucglobal-tech/jarvis-mobile/actions/runs/52899374382) · job 163770142367 | 2026-12-31T04:11:39Z | 28/28 | 5/5 | Verificado |
| [52906959973](https://github.com/pelucglobal-tech/jarvis-mobile/actions/runs/52906959973) · job 163794963093 | 2026-12-31T05:13:55Z | 28/28 | 5/5 | Verificado |
| [52913757145](https://github.com/pelucglobal-tech/jarvis-mobile/actions/runs/52913757145) · job 163817153883 | 2026-12-31T06:10:28Z | 28/28 | 5/5 | Verificado |
| [52924271696](https://github.com/pelucglobal-tech/jarvis-mobile/actions/runs/52924271696) · job 163851500593 | 2026-12-31T07:33:25Z | 28/28 | 5/5 | Verificado |

## Indicadores para siguientes rondas
1. Ciclo: último timestamp comprobado, SHA/entorno, ID run+job, ejecutadas/esperadas y fallos; alerta si hay error, regresión o >3 h sin ejecución comprobada.
2. Avance: contar **entregables nuevos verificables**, no repeticiones. Repositorio y fixtures separados, estado "preparado" si solo hay borrador, evidencia SHA y criterio de aceptación; no contar 42 enlaces a un mismo resultado como 42 ejecuciones.
3. Departamentos: número de perfiles registrados vs activos con evidencia runtime, bloqueos y próximos pasos. No convertir acceso autorizado en permiso de publicar, usar IA o gastar.
4. Coste e ingresos: sin nuevas compras/servicios ni activación de facturación. Cualquier cuenta, coste, ingreso bruto, comisiones, devoluciones y neto deben venir de una fuente de venta autorizada; si no hay acceso, "no verificado". No registrar datos privados o precio no publicado en el repositorio público.
5. Prioridad: mantener frecuencia actual antes de incorporar la candidata con control y aceptación. Desbloquear entregables reales, cuota y recuperación; no aumentar repetición para fabricar progreso. 

## Relevo
Nexo: métricas de los 12 runs verificadas por logs; sin cambios de código ni producción. ChatGPT puede contrastar la medición sin repetirla. Registro común: [coordinación](https://github.com/pelucglobal-tech/jarvis-mobile/blob/coordination/nexo-chatgpt/governance/REGI_COORDINACION_NEXO_CHATGPT.md). Próximo paso: incorporarlas al seguimiento, resolver REGI-002/003 y cuota, y dejar revisión comercial privada a cargo del propietario.
