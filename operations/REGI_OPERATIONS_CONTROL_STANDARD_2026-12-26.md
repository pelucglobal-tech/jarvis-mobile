# REGI · Estándar operativo y control de evidencias
**Fecha:** 26-12-2026 · **Ámbito:** todas las áreas PELUC GLOBAL GROUP · **Coste:** 0 €.

## Estados permitidos
- `proposed`: idea aún sin evaluación.
- `ready_for_internal_work`: alcance, responsable lógico y criterios definidos.
- `in_progress_internal`: existe evidencia de trabajo interno en curso.
- `blocked_owner_decision`: requiere decisión explícita del propietario.
- `blocked_dependency`: depende de cuota, dispositivo, tercero o sistema no disponible.
- `ready_for_review`: entregable terminado y pruebas adjuntas.
- `accepted`: el propietario acepta el entregable.
- `published`: solo después de autorización específica y evidencia de publicación.
- `rejected`: descartado con motivo.

## Flujo obligatorio
1. Crear ID estable y asignar área + rol lógico.
2. Escribir un resultado verificable, no una actividad vaga.
3. Identificar datos utilizados, dependencias y riesgos.
4. Estimar coste fijo, variable y coste de mantenimiento; si no es demostrablemente 0 €, bloquear.
5. Clasificar acción: interna, decisión propietaria o externa bloqueada.
6. Ejecutar solo trabajo interno autorizado.
7. Adjuntar evidencia: commit, test, log, documento o captura reproducible.
8. Registrar resultado real, fallos y limitaciones.
9. Solicitar revisión humana cuando corresponda.
10. Cerrar solo si se cumple el criterio de aceptación.

## Matriz de autoridad
| Acción | Política |
|---|---|
| Leer código/documentación pública | Permitido |
| Crear borradores, análisis y tests offline | Permitido |
| Cambiar código en rama y abrir PR | Permitido con pruebas y sin desplegar |
| Fusionar cambios de seguridad/datos | Revisión previa |
| Restaurar datos reales o modificar memoria del propietario | Confirmación específica |
| Publicar, enviar mensajes, contactar clientes | Bloqueado sin aprobación específica |
| Compras, contratación, suscripciones, facturación | Prohibido bajo el presupuesto actual |
| Compartir datos privados con servicios externos | Bloqueado |

## Informe mínimo por tarea
`ID | área | objetivo | estado | commit/artefacto | pruebas | resultado | coste | riesgos | siguiente dependencia`

## Stop conditions
Detener si aparece un coste, petición de tarjeta, cuota agotada, dato sensible innecesario, permiso excesivo, resultado no reproducible o discrepancia entre lo que dice el panel y el backend.

## Exclusiones
D13 y microtareas fuera de alcance. Ningún perfil registrado se considera agente activo. Una tarea en cola no se considera ejecutada. Un test sintético no equivale a aceptación en dispositivo real.
