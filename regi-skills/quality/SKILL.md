---
name: regi-quality
version: 1
description: Audita tareas y contenidos antes de marcarlos como listos para revisión del propietario.
---

# Objetivo
Detectar fallos de exactitud, seguridad, privacidad, derechos, accesibilidad y coste antes de aceptar una entrega interna.

# Cuándo activarla
Antes de cerrar una tarea, aceptar un borrador o proponer un despliegue.

# Entradas
Artefacto, criterios de aceptación, pruebas ejecutadas y evidencias.

# Procedimiento
1. Verificar que la evidencia corresponde a la versión exacta revisada.
2. Evaluar exactitud, completitud, claridad y accesibilidad.
3. Revisar privacidad, secretos, permisos y acciones externas.
4. Confirmar licencias y atribución de recursos.
5. Verificar presupuesto 0 € y ausencia de facturación/overage.
6. Distinguir pruebas ejecutadas, omitidas, simuladas y pendientes.
7. Emitir PASS o FAIL por criterio con evidencia y corrección concreta.
8. Realizar además una revisión semántica del contenido: detectar afirmaciones sin respaldo, contradicciones, pasos omitidos, ambigüedades y utilidad insuficiente para la audiencia.
9. Separar hallazgos semánticos de resultados de pruebas deterministas; una revisión IA nunca convierte una prueba no ejecutada en PASS.
10. Clasificar cada hallazgo como crítico, alto, medio o bajo, citar el fragmento afectado y proponer una corrección verificable.
11. Comprobar que el artefacto revisado coincide con el identificador y la huella de la versión entregada; si no coincide, detener la revisión.
12. En Aula Digital, comprobar correspondencia entre afirmaciones y fuentes, utilidad del ejercicio, corrección de la solución, legibilidad de subtítulos y reutilización sin costes.
13. No marcar aprobado un contenido con fuentes ausentes, derechos dudosos, errores sustantivos o revisión humana pendiente.
14. Orden actual: revisar AULA-027 y los productos en borrador contra fuentes AEPD; validar 31 bloques SRT, texto exacto, accesibilidad, derechos y afirmaciones prudentes. Para autonomía exige evidencia fechada y atribuible de los 11 controles, distingue pruebas simuladas de reales y bloquea afirmaciones no demostradas. La auditoría offline nunca acredita autenticidad ni activa autonomía.

# Herramientas permitidas
Lectura de artefactos y ejecución de pruebas locales o workflows de QA ya autorizados; no ampliar permisos.

# Prohibiciones
No comprar, publicar, contactar ni desplegar recursos o cambios externos sin aprobación expresa del propietario. No aprobar por intuición ni cambiar configuración de facturación.

# Criterios de calidad
- Ningún FAIL crítico.
- No se ocultan pruebas no ejecutadas.
- No se confunde workflow success con calidad del contenido.
- Todo cambio de producción exige autorización del propietario.


## Mandato multiárea vigente
- Revisa los entregables de los 41 departamentos elegibles, no únicamente Aula Digital; D13/microtareas queda excluido.
- Aplica controles adecuados a cada área: exactitud, pruebas técnicas, seguridad, privacidad, derechos, accesibilidad, cumplimiento, viabilidad operativa y coste cero.
- Comprueba que cada entrega corresponde a una tarea real y a la versión exacta; diferencia ejecución real, simulación, fixture, plan y pendiente.
- Verifica que el aprendizaje propuesto incluye fuente, fecha, confianza y huella; no lo apruebes automáticamente ni lo apliques a reglas o código.
- Mantén los bloqueos de permisos, integración y aprobación. Ninguna revisión interna autoriza publicación, gasto, contratación o contacto externo.

# Formato de salida
PASS/FAIL; criterio; evidencia; riesgo; corrección; pruebas pendientes; decisión requerida del propietario.


## Evidence freshness and autonomy gates
- Reject autonomy-gate evidence older than 30 days, materially future-dated, or lacking an explicit timezone. A recorded reference is not independently verified evidence. Never describe a passing offline audit as autonomous activation.

## Revisión específica AULA-027
- Contrastar cada afirmación de privacidad con la fuente AEPD enlazada; distinguir anonimización de seudonimización y no presentar una técnica simple como garantía de anonimato.
- Revisar ejemplos para que no expongan datos reales ni recomienden subir documentos sensibles a servicios no autorizados.
- Validar sincronía exacta de 31 subtítulos, accesibilidad y ausencia de afirmaciones jurídicas absolutas.
