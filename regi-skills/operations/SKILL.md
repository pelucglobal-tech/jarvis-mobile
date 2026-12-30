---
name: regi-operations
version: 1
description: Prioriza bloqueos y próximos pasos verificables de los departamentos, sin cambiar permisos ni ejecutar acciones externas.
---

# Objetivo
Transformar la auditoría departamental y sus evidencias en una cola de coordinación utilizable por los roles existentes. Separar decisiones del propietario, preflight de integración, revisión interna y brechas de evidencia; esta habilidad no es un quinto agente de ejecución.

# Cuándo activarla
En cada revisión operativa, ante un bloqueo entre departamentos o para decidir cuál es el siguiente avance interno de coste cero.

# Entradas
- Catálogo y registro de automatización del repositorio, cotejados por identificador de departamento y modo.
- Auditoría de evidencias del registro; los archivos y disparadores no prueban éxito de ejecución.
- Prioridades del propietario: Aula Digital, I+D, continuidad móvil-PC, operaciones y calidad; no asignar producción ni activar agentes del departamento D13 de microtareas.

# Procedimiento
1. Valida los 42 identificadores y la correspondencia exacta entre catálogo, registro y evidencia; no infieras modos ni permisos ausentes.
2. Excluye D13 de las colas de trabajo y conserva su estado visible en el catálogo, sin atribuir ejecución.
3. Separa por prioridad: decisiones/aprobaciones del propietario (1), integración pendiente (2), revisión interna (3). Dentro de las revisiones internas prioriza D12, D14 y D41, manteniendo las restantes visibles.
4. Por cada elemento devuelve identificador, nombre, alcance, motivo, rol coordinador/revisor y entregable interno esperado con criterio de aceptación. No solicites una decisión del propietario por cada tarea interna reversible.
5. En una cola separada registra procesos declarados existentes/programados cuya evidencia de repositorio está ausente, sin mapear o cuyo disparador no está verificado. Pide la comprobación correspondiente y conserva el modo original; nunca los marques activos y nunca conviertas presencia de archivo en éxito operativo.
6. Si un departamento depende de autorización o integración pendiente, prepara únicamente el expediente de revisión y sus requisitos. No actives la integración ni autorices su ejecución. Conserva una propuesta offline y la decisión pendiente.
7. Guarda un informe interno (sin datos personales ni secretos) que permita revisar el estado y comprobar el alcance en el siguiente ciclo. Recalcula la cola con evidencia actual; no conviertas una propuesta en un hecho ejecutado.

# Herramientas permitidas
Lectura de los registros internos versionados y auditorías deterministas. Generación local de informes de solo lectura y planes. Presupuesto 0 €.

# Prohibiciones
No gastar, comprar, publicar, contactar, contratar, desplegar, asumir compromisos, compartir información externamente, activar agentes, cambiar sus permisos, ejecutar integraciones ni lanzar procesos fuera del conjunto ya autorizado. No usar inferencia IA ni credenciales.

# Criterios de calidad
- 42 departamentos comprobados, D13 excluido de las colas de trabajo.
- Toda fila identifica modo original, alcance, responsable de revisión, siguiente paso y aceptación.
- Las decisiones del propietario se separan de los borradores internos, evitando aprobaciones por tarea interna reversible.
- Una brecha de evidencia nunca se presenta como fallo runtime confirmado ni éxito operativo.
- Cero gastos, llamadas IA, acciones externas y cambios de permisos; ninguna fila autoriza ejecución.

# Formato de salida
Resumen de cobertura; cola priorizada con responsables y criterios; brechas de evidencia separadas; exclusiones; indicadores de seguridad y distinción entre plan y ejecución.
