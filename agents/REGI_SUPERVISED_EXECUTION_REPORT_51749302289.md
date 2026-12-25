# REGI — Informe de ejecución supervisada 51749302289

Fecha de generación: 2026-12-25 07:42 UTC  
Repositorio: `pelucglobal-tech/jarvis-mobile`  
Dispatcher: [run 51749302289](https://github.com/pelucglobal-tech/jarvis-mobile/actions/runs/51749302289)  
Pages: [run 51749300809](https://github.com/pelucglobal-tech/jarvis-mobile/actions/runs/51749300809)

## Estado de ejecuciones
- Dispatcher: success; cinco jobs completados.
- Pages: success; build, report-build-status y deploy completados.

## Roles internos
| Rol | Tareas completadas | Fallidas |
|---|---:|---:|
| coordinator | 9/9 | 0 |
| researcher | 6/6 | 0 |
| content | 6/6 | 0 |
| quality | 7/7 | 0 |
| **Total** | **28/28** | **0** |

Alcance: handlers deterministas offline. No se usó inferencia LLM, secretos, acciones externas ni presupuesto.

Los 28 handoffs fueron validados sin errores, pero su estado es `prepared_not_executed`; no se ejecutaron los roles receptores. Las 28 peer reviews fueron controles deterministas offline, no revisión humana ni inferencia IA.

## Departamentos y perfiles
- 42 departamentos revisados.
- 66 perfiles catalogados: 5 perfiles preexistentes y 61 nuevos de catálogo.
- **0 perfiles activos; 66 registrados no activos.**
- Mapa de colaboración: 39 departamentos cubiertos por workstreams.
- Auditoría de handlers: 19 con evidencia de repositorio; 23 no ejecutables por diseño. La presencia de archivos/triggers no acredita éxito runtime.

## Backup y restauración
- Job dedicado completado con **15/15 pruebas aisladas aprobadas, 0 fallos**.
- Incluye confirmación exacta, allowlist, restauración selectiva, round-trip aislado, rechazo de datos sensibles y rollback.
- La interfaz actual exporta y verifica copias en modo de solo lectura; no conecta el helper de restauración a un flujo de navegador.
- Por tanto, `backup_restore_verified=false` se mantiene hasta integración y aceptación en un perfil de navegador desechable.

## Aula Digital
- 24/24 guiones estructuralmente completos.
- 0 vídeos renderizados; 0 publicaciones.
- Tres productos con integridad estructural completa; 0 aprobaciones editoriales, 0 validaciones comerciales y 0 ventas.
- Revisión del propietario sigue siendo obligatoria.

## Riesgos y autonomía
- Riesgos: 11 altos, 2 medios, 0 bajos.
- Readiness: blocked; 7/11 controles con evidencia y 4 bloqueados.
- `autonomy_enabled=false`; `agents_activated=false`.
- Los cuatro bloqueos: cuota gratuita real, inferencia live, restauración integrada y sincronización Android-PC real.

## Límites
- Gasto: 0 €.
- Llamadas IA: 0.
- Secretos leídos: no.
- Permisos cambiados: 0.
- Acciones externas: 0.
- Gemini: OFF.
- Publicación/ventas: no autorizadas.
- D13 / microtareas: excluidas.

Este informe acredita el resultado de una ejecución CI concreta, no una operación autónoma continua ni la aceptación de dispositivos reales.
