# Matriz para priorizar tareas candidatas a automatización

Herramienta de análisis, no ejecutor. Sirve para separar tareas repetitivas de tareas que necesitan criterio humano o autorización.

## Escalas

Puntúa cada dimensión de 1 a 5:

- **Repetición:** 1 = ocasional; 5 = muy frecuente.
- **Reglas claras:** 1 = depende mucho del contexto; 5 = pasos y excepciones bien definidos.
- **Entrada digital:** 1 = datos dispersos/manuales; 5 = datos estructurados y accesibles.
- **Juicio humano:** 1 = casi ninguno; 5 = requiere criterio humano alto.
- **Dato sensible:** 1 = ninguno o anonimizado; 5 = datos personales/confidenciales de alto riesgo.
- **Impacto externo:** 1 = borrador interno reversible; 5 = afecta clientes, dinero, cuentas, publicación o compromisos.

## Puntuación orientativa

Puntuación = repetición + reglas claras + entrada digital − juicio humano − dato sensible − impacto externo.

La puntuación ayuda a ordenar la revisión, pero no concede permisos.

## Clasificación conservadora

- **Candidata pendiente de aprobación:** puntuación igual o superior a 8, juicio humano máximo 2, dato sensible máximo 2 e impacto externo máximo 1.
- **Revisión humana obligatoria:** cualquier otro caso.
- **Bloqueada para ejecución automática:** cuando hay impacto externo superior a 1, dato sensible superior a 2 o juicio humano superior a 3.

La matriz nunca registra ni concede aprobación. Una tarea candidata solo puede probarse con datos ficticios o anonimizados y en modo de simulación. Cualquier automatización real requiere aprobación independiente y explícita del propietario, alcance concreto, permisos mínimos, registro de actividad y mecanismo de parada.

## Ejemplos

- Preparar un resumen interno puede ser candidata pendiente de aprobación si usa datos no sensibles y se revisa antes de utilizarlo.
- Enviar un mensaje a un cliente tiene impacto externo: debe permanecer bajo aprobación humana.
- Ejecutar pagos, compras, publicaciones o aceptar compromisos no se autoriza mediante esta matriz.

## Límites

La matriz no conecta servicios, no modifica sistemas, no envía mensajes y no ejecuta tareas. No introduzcas nombres, correos, credenciales, datos bancarios ni información confidencial. La decisión final corresponde al propietario.
