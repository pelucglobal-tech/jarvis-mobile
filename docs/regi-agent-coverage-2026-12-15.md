# REGI — Cobertura real de perfiles y manejadores

**Revisión:** 2026-12-21  
**Fuente de verificación:** auditoría `A094_agent_handler_coverage_audit`, incorporada en [PR #123](https://github.com/pelucglobal-tech/jarvis-mobile/pull/123). Esta página sustituye las cifras históricas del informe del 15 de diciembre, que ya no representan el catálogo actual.

## Resultado de la última auditoría

- Departamentos incluidos en el catálogo: **42**.
- Perfiles nuevos comprobados por la auditoría: **61**.
- Perfiles con manejadores internos acotados y allowlisted: **55**.
- Perfiles bloqueados para decisión del propietario: **6**.
- Manejadores únicos referenciados por los perfiles mapeados: **26**.
- Referencias a manejadores inexistentes: **0**; la cobertura de manejadores pasó.
- Perfiles activados por la auditoría: **0**.
- Permisos modificados por la auditoría: **0**.
- Llamadas a IA, acciones externas y gasto de esta auditoría: **0**.

La auditoría verifica que los manejadores asignados existen en el registro interno permitido. **No demuestra que los 55 perfiles sean agentes autónomos activos**, que estén ejecutándose continuamente ni que tengan acceso a Gemini u otros proveedores.

## Interpretación operativa

Un perfil registrado, un perfil vinculado a un manejador y un agente activo son estados distintos:

1. **Registrado:** existe una definición de perfil.
2. **Con manejador acotado:** sus operaciones internas referenciadas resuelven a manejadores allowlisted.
3. **Activo y operativo:** requiere habilitación explícita, ejecución comprobada y supervisión propia. La auditoría A094 no realiza esa activación.

Los seis perfiles bloqueados siguen requiriendo decisión del propietario. No se asignan identidades, departamentos, capacidades ni permisos por inferencia.

## Salvaguardas vigentes

- La auditoría no activa perfiles ni cambia permisos.
- No habilita gasto, compras, contratación, publicación, contacto externo ni compromisos.
- No realiza llamadas a IA ni operaciones externas.
- La cobertura de manejadores no equivale a autonomía 24/7 ni a aprendizaje automático.
- Cualquier activación posterior debe tener alcance limitado, pruebas, registro y aprobación explícita del propietario para las capacidades sensibles.

## Historial

El informe anterior del 15 de diciembre reflejaba una enumeración inicial de 28 perfiles nuevos y 5 perfiles existentes. La auditoría posterior amplió la comprobación a 61 perfiles nuevos y detectó 55 con manejadores acotados y 6 pendientes de decisión. Las cifras antiguas se conservan aquí solo como contexto histórico, no como estado actual.
