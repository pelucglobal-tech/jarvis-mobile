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
