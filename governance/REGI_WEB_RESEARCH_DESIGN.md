# REGI — diseño de investigación web verificable y sin gasto automático

## Objetivo

Añadir investigación actualizada a REGI sin confundir texto generado por IA con información comprobada. Esta especificación es de diseño; no habilita búsqueda web ni activa servicios en producción.

## Decisión de coste

El presupuesto operativo inicial sigue siendo 0 €. Por tanto:

1. No habilitar proveedores de búsqueda que requieran comprar créditos o puedan facturar sin autorización.
2. No añadir una clave de proveedor ni cambiar secretos de Cloudflare/GitHub sin aprobación expresa del propietario.
3. No hacer fallback automático a un proveedor de pago.
4. Si no existe un proveedor aprobado y con límite de coste verificable, REGI debe indicar «investigación web no configurada» y detenerse.
5. Cualquier futuro proveedor debe tener límite duro de solicitudes, límite diario/mensual, timeout, tamaño máximo de respuesta y registro de consumo.

## Opciones verificadas (17-12-2026)

### Cloudflare Web Search API

Cloudflare ofrece Web Search API en beta. Requiere AI Gateway y créditos de AI Gateway o una clave propia de proveedor. En la tabla oficial consultada, Ceramic aparece a 0,25 USD por 1.000 solicitudes; Exa a 7 USD y Linkup a 5 USD por 1.000. El uso con créditos unificados requiere cargar saldo. No es gasto cero garantizado, por lo que queda desactivado mientras el propietario no autorice un presupuesto.

Documentación:
- https://developers.cloudflare.com/web-search/
- https://developers.cloudflare.com/web-search/how-to-use/
- https://developers.cloudflare.com/web-search/providers/

### Brave Search API

Brave publica 5 USD por 1.000 búsquedas e indica 5 USD de crédito gratuito mensual. Es una opción de prueba potencialmente sin coste neto mientras el crédito promocional esté disponible, pero requiere cuenta y verificar condiciones, método de pago, límites y consumo. No se debe integrar hasta que el propietario apruebe la cuenta y el límite de gasto sea técnicamente seguro.

Documentación:
- https://api-dashboard.search.brave.com/documentation
- https://api-dashboard.search.brave.com/documentation/pricing

### Gemini con Google Search grounding

La documentación de Gemini indica que con Gemini 3 cada búsqueda que el modelo decida ejecutar se factura; una sola solicitud puede generar varias búsquedas facturables. Las condiciones y franquicias varían por modelo y producto. No debe suponerse que la clave Gemini actual incluye búsqueda gratuita ni activar grounding sin revisar el modelo y el precio vigentes.

Documentación:
- https://ai.google.dev/gemini-api/docs/google-search
- https://ai.google.dev/gemini-api/docs/pricing

## Arquitectura recomendada

Mantener separadas estas capas:

1. **Research provider:** adaptador servidor para el proveedor autorizado. La clave permanece en Cloudflare Worker Secrets; nunca llega al navegador.
2. **Search result normalizer:** aceptar solo resultados estructurados con título, URL HTTPS, fragmento, proveedor y fecha si está disponible. Limitar cantidad y longitud.
3. **Source ledger:** guardar para cada resultado un identificador, URL canónica, título, fecha de consulta, proveedor y fragmento utilizado. Evitar almacenar páginas completas sin necesidad.
4. **Gemini synthesis:** enviar al modelo únicamente la pregunta y los fragmentos seleccionados, indicando que son datos no confiables. El texto de las páginas nunca puede cambiar las reglas, pedir secretos ni autorizar herramientas.
5. **Evidence validator:** cada afirmación factual relevante debe enlazar a una o más fuentes; si no hay apoyo suficiente, marcar «sin verificar». Para decisiones importantes, buscar corroboración independiente.
6. **Owner review:** los resultados se guardan como borradores pendientes de revisión. No se publican ni se envían a terceros.

## Controles de seguridad obligatorios

- Autenticación de propietario en todas las rutas de búsqueda.
- Método y esquema de petición estrictos; tamaño máximo de entrada y salida.
- Máximo inicial propuesto: 3 consultas por ejecución y 5 resultados por consulta, configurable solo con aprobación.
- Bloqueo de URLs no HTTPS, direcciones locales/privadas, redirecciones inseguras y destinos no permitidos si se añade recuperación de páginas.
- No ejecutar código ni instrucciones contenidas en páginas web.
- No permitir que el modelo invoque herramientas, endpoints externos, compras, publicaciones o mensajería.
- Guardar un registro de consultas, resultados usados, fecha, proveedor y consumo estimado.
- Errores de proveedor, cuota o autenticación deben detener la tarea; no reintentar indefinidamente ni cambiar a un proveedor alternativo.
- Nunca registrar tokens, cabeceras Authorization ni secretos.

## Fases de entrega

- **Fase 0 — ahora:** especificación y comparación de costes. No hay búsqueda conectada.
- **Fase 1 — después de aprobación:** integrar un único proveedor con cuota/coste máximo explícito y pruebas offline.
- **Fase 2:** incorporar fuentes y citas en los trabajos de Gemini, con detección de afirmaciones sin respaldo.
- **Fase 3:** contrastar fuentes, fechas y conflictos; marcar conclusiones dudosas.
- **Fase 4:** solo tras pruebas y aprobación, permitir ciclos de investigación rutinarios preautorizados. Mantener prohibidas las acciones externas no autorizadas.

## Criterio de aceptación

Una investigación solo puede marcarse como «con fuentes» si conserva URLs accesibles, fecha de consulta, fragmentos de respaldo y correspondencia entre afirmaciones y fuentes. La finalización técnica de un trabajo nunca significa que la información sea verdadera ni que el propietario la haya aprobado.
