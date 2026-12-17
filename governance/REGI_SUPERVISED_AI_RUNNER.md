# REGI — ejecutor local de IA supervisada

## Estado

Este módulo está propuesto en la PR #48. No está activo en producción hasta que las propuestas dependientes se revisen, aprueben, fusionen y desplieguen. La presencia del código en una rama de GitHub no significa que la aplicación publicada lo esté usando.

## Qué puede hacer

- Convertir una tarea local pendiente en un trabajo interno dividido en pasos.
- Cuando el propietario pulsa expresamente **Ejecutar con Gemini**, generar borradores de análisis, planificación, redacción o revisión intelectual.
- Procesar como máximo cinco pasos por ejecución manual.
- Guardar el trabajo, los resultados y el historial en el almacenamiento local del navegador actual.
- Marcar los resultados como pendientes de revisión del propietario.

## Qué no puede hacer

- No funciona en segundo plano ni continúa trabajando cuando la página está cerrada.
- No navega por Internet ni consulta fuentes externas; no debe presentar sus resultados como investigación verificada.
- No ejecuta comandos arbitrarios, herramientas, código, navegación ni cambios de sistemas.
- No envía mensajes, contacta con terceros, publica, compra, gasta dinero, contrata ni acepta compromisos.
- No ejecuta trabajos de alcance externo.
- No sincroniza por sí solo el historial local del ejecutor entre dispositivos. La cola cloud es un registro/control compartido distinto y no es un trabajador de ejecución.

## Autenticación y datos

- Usa la sesión temporal del propietario emitida por el Worker; la sesión dura 15 minutos y se renueva cuando el servidor devuelve 401.
- No debe guardar ni mostrar el token permanente del propietario.
- Las instrucciones con patrones de credenciales detectables se bloquean antes de enviarse al proveedor.
- Los resultados locales permanecen en el navegador/dispositivo donde se ejecuta el módulo. Borrar los datos del navegador puede eliminarlos; conviene exportar copias de seguridad de REGI según el procedimiento disponible.
- El endpoint del servidor solo admite Gemini. La disponibilidad de cuota gratuita no está garantizada; cada ejecución puede consumir cuota del proveedor. No se debe cambiar a un proveedor potencialmente de pago automáticamente.

## Revisión y recuperación

- Todo resultado de Gemini es un borrador, no una confirmación de que la tarea esté completada en el mundo real.
- El propietario debe revisar contenido, hechos, cálculos, fuentes y posibles riesgos antes de utilizarlo.
- Si un paso falla, el trabajo se pausa o bloquea para revisión. No se deben reintentar errores indefinidamente ni asumir que el proveedor completó una acción.
- Los estados de la cola cloud organizan y auditan trabajos; por sí solos no autorizan ni ejecutan acciones.

## Condiciones para ampliar la autonomía

La autonomía solo debe ampliarse por etapas: primero investigación con fuentes verificables y citas; después validación de resultados y permisos por tarea; finalmente automatizaciones rutinarias con reglas concretas previamente aprobadas. Las acciones externas, gastos, publicaciones, contactos, contrataciones y compromisos seguirán requiriendo autorización expresa del propietario.
\n\n## Zero-cost execution gate\n\nThe local Gemini runner must remain disabled unless the application explicitly sets `REGI_AI_ZERO_COST_CONFIRMED === true` after the owner has verified that the configured provider, model, account, and billing settings cannot incur charges. The default is disabled. A user-initiated button click is not consent to an unknown charge. If zero-cost operation cannot be verified, REGI may prepare tasks locally but must not call the AI provider.\n