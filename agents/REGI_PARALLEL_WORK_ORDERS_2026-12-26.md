# REGI · Orden de trabajo multiárea supervisado

**Fecha:** 26 de diciembre de 2026  
**Objetivo:** producir avances verificables en todas las áreas elegibles, en paralelo y sin concentrar el trabajo en un solo departamento.  
**Presupuesto:** 0 € · **Fuera de alcance:** D13 / microtareas.  
**Estado:** orden interna preparada; no acredita que los receptores hayan ejecutado estos nuevos encargos.

## Reglas comunes
- Trabajar con los cuatro roles transversales: coordinator, researcher, content y quality. No convertir los 66 perfiles catalogados en agentes activos ni modificar sus permisos.
- Cubrir los 41 departamentos elegibles mediante seis líneas de trabajo: plataforma y continuidad; I+D y herramientas; operaciones y administración; investigación de oportunidades; productos/contenidos; distribución, soporte y cumplimiento.
- Priorizar tareas internas que desbloqueen REGI y puedan completarse sin gasto: análisis, código revisable, pruebas aisladas, documentación, especificaciones y borradores.
- D13/microtareas queda excluido de asignación, recomendaciones y cola.
- La inferencia Workers AI solo puede usarse en solicitudes manuales iniciadas por el propietario y cuando el saldo/cuota gratuita de la cuenta esté verificado. No usar fallback de pago, Gemini ni facturación. Los workflows automáticos siguen sin inferencia.
- Cada entrega incluye responsable, departamentos, evidencia/commit, prueba, limitaciones, coste y siguiente dependencia.
- Los aprendizajes se registran como propuestas con fuente, fecha, confianza y huella; requieren revisión del propietario antes de incorporarse a memoria aprobada o reglas.
- No publicar, vender, enviar mensajes, contactar a terceros, contratar, comprar, compartir datos ni aceptar compromisos.

## coordinator — coordinación de 41 departamentos
1. Mantener una matriz por departamento con modo real, bloqueo, responsable, dependencia y entregable interno.
2. Coordinar seis líneas de trabajo en paralelo y evitar duplicar tareas entre ellas.
3. Separar tareas completadas por handlers offline de handoffs realmente ejecutados por un receptor.
4. Priorizar el cierre de D31 (escritura/sincronización de memoria), backup/restore, experiencia conversacional y fiabilidad.
5. Preparar decisiones puntuales del propietario solo cuando sean imprescindibles; no bloquear el resto de áreas por una decisión ajena.

## researcher — evidencia y oportunidades
1. Investigar fuentes oficiales accesibles sobre herramientas gratuitas, límites de uso, licencias y requisitos de plataformas.
2. Preparar fichas de oportunidad para modelos de ingreso sin inversión inicial en educación, recursos digitales, automatización, servicios digitales y distribución; sin prometer ingresos ni inventar demanda.
3. Investigar herramientas y alternativas locales gratuitas para render, edición, documentación, analítica y operaciones.
4. Registrar URL, entidad responsable, fecha, acceso, afirmación respaldada y limitaciones.
5. Mantener cuota real de la cuenta separada de límites públicos de producto; no hacer inferencias para comprobar cuota.

## content — entregables internos
1. Preparar documentación de producto y onboarding para REGI: cómo conversar, crear tareas, consultar memoria, revisar resultados y recuperar errores.
2. Preparar borradores internos multiárea: procedimientos operativos, plantillas administrativas, fichas de producto, guías formativas, briefs de distribución/SEO y documentación técnica.
3. Revisar activos digitales ya existentes y proponer mejoras sin ampliar lotes innecesariamente.
4. No generar ni publicar nuevos materiales comerciales hasta completar revisión factual, derechos, privacidad y aprobación.

## quality — revisión independiente
1. Verificar evidencia, pruebas, huellas y trazabilidad de cada entrega.
2. Distinguir fixture/simulación, comprobación estática, prueba de CI, inferencia real y aceptación física en dispositivos.
3. Revisar privacidad, derechos, accesibilidad, seguridad, coste total y riesgos de cada línea.
4. Confirmar que handoffs marcados como preparados no se presenten como revisados por el receptor.
5. Bloquear cualquier resultado que dependa de cuenta, integración o dispositivo sin prueba real.

## Líneas de trabajo y entregables
| Línea | Departamentos de referencia | Entregable interno verificable |
|---|---|---|
| Plataforma y continuidad | D07, D26, D29, D30, D31, D32, D33, D36, D38, D41 | Matriz de fallos, plan de memoria/sync, backup/restore y QA móvil-PC |
| I+D y herramientas | D14, D35, D37, D39 | Comparativa de herramientas sin coste, pruebas reproducibles y backlog técnico |
| Operaciones y administración | D01, D08, D11, D27, D42 | Procedimientos, controles, registro de decisiones y tablero de riesgos |
| Investigación de oportunidades | D04, D10, D25, D39 | Fichas contrastadas de oportunidades sin inversión, con requisitos y riesgos |
| Productos y contenidos | D02, D12, D15-D20, D22, D28, D34, D40 | Auditoría de activos existentes, mejoras de producto y materiales en borrador |
| Distribución, soporte y cumplimiento | D05, D06, D09, D22-D24, D27, D28 | Estrategia interna, SEO, métricas requeridas, privacidad y respuestas de muestra sin envío |

Las líneas se solapan deliberadamente cuando un departamento presta apoyo transversal. D03, D06, D09, D10, D21, D24, D29 y D31 conservan sus bloqueos específicos; este plan no los desbloquea ni concede permisos.

## Estado de referencia al emitir la orden
- Dispatcher 51938022488: 42/42 departamentos comprobados; D13 excluido.
- Catálogo: 66 perfiles registrados, 0 activados.
- Executor 51938022488: 28 handlers internos completados; los 28 handoffs quedaron preparados pero no ejecutados por receptores; peer review determinista offline.
- Deploy 51938026333: Worker publicado; modo de ejecución manual Workers AI configurado; Gemini desactivado; smoke tests sin inferencia.
- Cuota de cuenta, inferencia real, restauración integrada en perfil desechable y aceptación Android-PC siguen sin evidencia suficiente.
- Aula Digital: tres paquetes completos estructuralmente, pendientes de revisión editorial/comercial; cero publicaciones e ingresos verificados.

## Criterio de aceptación
Una línea solo pasa a `completed` cuando existe artefacto verificable, evidencia, prueba y limitaciones documentadas. Preparar una cola, asignar un rol, pasar un fixture o completar CI no significa que un agente autónomo haya trabajado en segundo plano.
