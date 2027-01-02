# REGI-032 — protección duradera candidata de piloto de Workers AI

Base 42fbbf1a4e09a8d0a2e19b33566cb020bac79431. REGI-017 está revisada en su rama original c43a94350582bed36147d17ba5cb4413d04462c2 (sin modificarla); REGI-026/027 prueban guardias offline y persistencia SQLite. Este cambio conecta una protección nueva al único punto de llamada Workers AI del Worker candidato, sin activar ningún proveedor.

## Puerta cerrada por defecto
- Las dos confirmaciones históricas y el binding ya no bastan. Se requiere autorización específica nueva del piloto, modelo fijo conocido, referencia de lease y fila durable válida. No se crea ninguna fila desde el Worker ni se renueva.
- Esquema D1 opcional, NO aplicado a D1 real. Máximo tres intentos totales por lease de hasta 15 minutos. Reserva atómica y persistente antes del binding; nonce único, sin paralelismo, devolución de intentos ni reintentos. Caducidad/reloj/registros ausentes, cuota agotada, error de almacenamiento o resultado ambiguo bloquean. Si falla el cierre, se conserva ticket ocupado o se detiene el lease; un administrador con acceso directo a la base sigue pudiendo alterar o eliminar filas/esquema, no es un sistema antifraude ni medidor global de cuenta.
- Chat y agente manual individual comparten tope de lease. Equipo de cuatro roles y cola scheduled siguen offline; no se cambia a Gemini automáticamente si Workers AI fue elegido. Status solo informa disponibilidad puntual de piloto, no certifica cuota de la cuenta.
- Callback Worker valida el resultado (incluidos errores de proveedor devueltos en objeto), oculta mensajes de excepción de proveedor, usa exclusivamente el modelo fijado y no reintenta. No se modifica la configuración Wrangler, no se activa flag adicional, no se crean recursos ni se instala el esquema.

## Evidencia
- 74 pruebas específicas de Node sobre guardia + rutas Worker con bindings de prueba (34 guardia incluida protección de configuración, 40 rutas). Casos sin lease, flags antiguos, modelo, 403/429, concurrencia, errores, fallo al finalizar, tope compartido chat/agente, equipo offline, status.
- 6 pruebas SQLite local con las consultas SQL exactas del guardia (32 intentos simultáneos, una reserva vencedora; tope conjunto, no devolución/renovación/resurrección, caducidad). No equivalen a ejecución en D1 real.
- 915 pruebas locales acumuladas: 222 app, 168 Node Worker/MCP, 484 Python scripts, 10 D1 jobs, 6 SQLite piloto y 25 guardia offline Node.
- Sin inferencia real, sin facturación, sin permisos nuevos, sin despliegue. El panel de Cloudflare no dispone de sesión de cuenta accesible; no se ha certificado plan ni consumo del día. Sigue pendiente comprobación de cuenta, prueba de dispositivos y autorización específica.

**Bloqueo de despliegue:** el workflow de producción existente exige estado Workers AI habilitado y fue diseñado para los flags históricos. La candidata necesariamente devolverá offline si falta el nuevo lease; no fusionar/desplegar hasta acordar y revisar por separado una verificación de despliegue que acepte el estado seguro y una autorización de piloto. No hay migración automática ni debe crearse un lease antes de verificar cuota efectiva. El código no evita cargos generados por terceros, otros servicios o una cuenta de pago; cuenta gratuita requiere evidencia de la cuenta misma.
