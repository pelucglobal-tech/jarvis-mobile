# Departamento Desarrollo y Verificación REGI

Fecha: 22-12-2026

## Objetivo

Crear un equipo interno para mantener la interfaz, API, conexión Gemini, persistencia D1, pruebas y controles de seguridad. El equipo trabaja con permisos mínimos y no realiza acciones externas.

## Perfiles

1. **Coordinador de Desarrollo**: prioriza incidencias y exige pruebas antes de proponer cambios.
2. **Interfaz y Experiencia**: revisa la conversación, accesibilidad y presentación del proveedor/modelo.
3. **API e Integraciones**: revisa autenticación, Gemini, D1, cuotas y errores; nunca maneja secretos en texto.
4. **QA y Seguridad**: ejecuta pruebas deterministas, regresiones y controles de permisos.

En la interfaz estos cuatro perfiles se habilitan para asignación/revisión de tareas internas. No se les concede uso de IA externa, edición de tareas, publicación, contacto, gasto, contratación, compromisos ni compartición externa. La semilla de perfiles se guarda en el almacenamiento local de cada dispositivo; no debe confundirse con sincronización D1 ni con agentes IA autónomos.

## Diagnóstico de conversación Gemini

La API devuelve ahora un campo `mode` explícito:
- `gemini`: el servidor obtuvo una respuesta de Gemini.
- `offline_rules`: el servidor respondió con reglas locales y no llamó a Gemini.
- `error`: la petición al proveedor falló.

La interfaz muestra proveedor, modelo y modo bajo cada respuesta. La existencia de una clave y la bandera de coste cero no prueban que el modelo responda. La única prueba de inferencia real es una petición satisfactoria que devuelva `provider=gemini` y `mode=gemini`. Los fallos deben conservar el código HTTP y el mensaje saneado, sin registrar claves ni tokens.

## Herramientas investigadas

### Recomendación inmediata: Promptfoo

Promptfoo es un marco de evaluación local y de código abierto para probar prompts, comparar salidas, usar aserciones deterministas y ejecutar pruebas de seguridad/red-team; también se integra en CI/CD. Para REGI conviene introducirlo primero con casos sin llamadas a modelos: comprobar que la UI no atribuye respuestas locales a Gemini, que el modo está presente, que los errores se muestran, que no se filtran secretos y que las respuestas respetan las reglas de propietario. Solo después de validar la cuota gratuita se añadirían evaluaciones que consuman Gemini. Documentación: https://github.com/promptfoo/promptfoo y https://www.promptfoo.dev/docs/integrations/ci-cd/

### Opción posterior: Langfuse

Langfuse es una plataforma open source para trazas, observabilidad, gestión/versionado de prompts y evaluaciones. Puede autoalojarse, pero requiere infraestructura y operación adicionales; por eso no se instala ahora en el Worker ni se añade un servicio externo. Considerarlo cuando REGI tenga volumen suficiente y una ubicación de alojamiento gratuita y estable. Documentación: https://github.com/langfuse/langfuse

### Catálogos de APIs gratuitas

Los listados comunitarios de proveedores gratuitos cambian y pueden incluir límites, condiciones o endpoints no verificados. No se conectará una pasarela desconocida ni se compartirán claves con terceros. Se mantiene Gemini como único proveedor configurado hasta comprobar cuota y privacidad. Un modelo local (Ollama/llama.cpp) podría ser una alternativa sin coste por petición si el PC dispone de recursos suficientes, pero requiere instalarlo y medir rendimiento; no se activa sin conocer el hardware.

### Límites de coste

Google indica que el nivel gratuito de Gemini tiene límites de uso por modelo y proyecto; el paso a nivel de pago requiere vincular facturación. No activar facturación. Cloudflare Workers AI documenta una asignación gratuita diaria de 10.000 Neurons, pero superar el cupo en el plan gratuito detiene operaciones; algunos modelos exigen plan o créditos. No se cambia el proveedor a Workers AI sin una prueba de coste cero específica.

## Automatización y límites

- QA se ejecuta en GitHub Actions en cambios relevantes y bajo lanzamiento manual; no se crea un proceso infinito ni se prometen agentes 24/7.
- Las pruebas locales no consumen cuota de Gemini.
- Las pruebas de inferencia real quedan manuales y controladas hasta confirmar cuota gratuita y límites.
- No se habilita `REGI_AGENT_EXECUTION_ENABLED` para Gemini en esta fase.
- Toda publicación, contacto, compra, contratación o compromiso requiere autorización expresa del propietario.

## Criterios de aceptación

- La respuesta de chat identifica modo, proveedor y modelo.
- El modo local se identifica como local y nunca como Gemini.
- Los errores de proveedor se muestran como errores, no como respuestas exitosas.
- Las pruebas Node del Worker pasan sin llamadas de red a Gemini.
- Los cuatro perfiles de Desarrollo aparecen habilitados solo para asignación interna y sin permisos externos.
