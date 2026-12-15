# REGI — Cobertura real de perfiles por departamento
**Fecha:** 2026-12-15  
**Actualización documental:** 2026-12-15. Auditoría ampliada en el código y CI posterior; ver [última ejecución del dispatcher](https://github.com/pelucglobal-tech/jarvis-mobile/actions/runs/49441227216) — success.

## Resultado
- Departamentos auditados: **42/42**.
- Perfiles nuevos enumerados y comprobados: **28**.
- Perfiles existentes localizados en `APPROVED_PROJECT_AGENTS` y auditados individualmente: **5**.
- Total declarado, enumerado e identificado: **33**.
- Departamentos con perfiles nuevos asignados: **6/42**.
- Departamentos con perfiles existentes o nuevos: **9/42**.
- Perfiles antiguos con esquema incompleto de permisos: **5/5**; los campos `hire`, `commit` y `shareExternally` no estaban definidos y se tratan como desconocidos/bloqueados.
- Departamentos sin perfiles nuevos asignados: **36/42**.
- Agentes activados por este informe: **0**.

## Distribución de los 28 perfiles enumerados
| Departamento | Perfiles |
|---|---:|
| D01 — Dirección y coordinación REGI | 4 |
| D02 — Producción Aula Digital | 6 |
| D03 — Producción PELUC KIDS | 5 |
| D04 — Investigación e inteligencia de oportunidades | 4 |
| D05 — Distribución y crecimiento | 4 |
| D07 — Tecnología, datos y control de calidad | 5 |

## Prioridades que necesitan cobertura
Los departamentos **D12 — Canales automatizados** y **D13 — Trabajos online** no tienen perfiles nuevos asignados en el catálogo. También carecen de perfiles nuevos enumerados los demás 34 departamentos sin cobertura.

La siguiente mejora organizativa debería proponer asignaciones explícitas para D12 y D13 y revisar la identidad de los cinco perfiles existentes. No se inventan nombres ni se cambian permisos por inferencia.

## Salvaguardas
- Los 28 perfiles nuevos y los 5 existentes continúan en estado `registered_not_active`.
- Los nueve permisos de los 28 perfiles nuevos están explícitamente desactivados. En los cinco perfiles antiguos, los seis campos existentes están desactivados; tres campos faltaban en el esquema y se marcan como desconocidos/bloqueados. La vista previa incorpora una migración que completa esos campos con `false` al cargar.
- Los 33 perfiles registrados no son agentes de IA activos ni prueban autonomía operativa.
- No se ha habilitado publicación, contacto, gasto, contratación ni compromisos externos.
- El informe de auditoría es una fotografía del catálogo de esta ejecución; cualquier modificación exige nuevas pruebas.
