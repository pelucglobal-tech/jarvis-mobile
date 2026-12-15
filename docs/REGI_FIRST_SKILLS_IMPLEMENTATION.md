# REGI — Primeras skills deterministas

Fecha: 15-12-2026

Estado: implementadas como primitivas Python internas; no son agentes de IA ni conceden permisos.

## Disponibles
- `spec_project`: valida objetivo, restricciones y criterios de aceptación; marca acciones prohibidas para revisión del propietario.
- `plan_work`: valida dependencias, detecta referencias inexistentes/ciclos y ordena tareas.
- `test_change`: resume evidencia de pruebas que ya se le entrega; no ejecuta pruebas ni inventa resultados.

## Garantías
- Sin llamadas a IA, red, shell ni proveedores externos.
- No escribe en producción ni ejecuta tareas del plan.
- Ninguna skill autoriza publicación, gasto, contratación, contacto externo, despliegue o compromisos.
- Cada resultado incluye `execution_authorized: false` o `release_approved: false`.
- Cualquier acción real requiere el flujo de autorización del propietario.

## Ejecución de pruebas
Desde la raíz del repositorio:
`python -m unittest scripts/test_regi_skill_primitives.py`

## Integración con los 42 departamentos — 15-12-2026

El trabajador supervisado incluye ahora `department_review_plan`. La operación:
- valida el catálogo real de 42 departamentos y su registro de permisos mediante el auditor organizativo;
- genera un plan de revisión de 42 fichas con `plan_work`;
- coloca primero D12 (Canales automatizados), D13 (Trabajos online) y D14 (Investigación y Desarrollo), según las prioridades iniciales del propietario;
- informa el plan como propuesta de revisión, sin ejecutarlo, activar agentes ni modificar tareas.

La prueba correspondiente exige 42 departamentos, 42 entradas en el plan, el orden prioritario D12/D13/D14, cero acciones externas y 0 EUR. La nueva operación se añade al conjunto cerrado del trabajador, que ahora contiene siete auditorías internas.
