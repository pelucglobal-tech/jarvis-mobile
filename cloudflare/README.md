# REGI API — Cloudflare Worker

## Estado verificado (20 de diciembre de 2026)

El Worker desplegado incluye autenticación del propietario, sincronización D1 protegida y un ejecutor interno de cuatro roles en modo local determinista. La interfaz incluye inicio de sesión con sesión temporal y sincronización manual supervisada. **No es todavía un sistema multiagente autónomo: no hay agentes LLM independientes trabajando por iniciativa propia ni sincronización automática entre dispositivos verificada.**

Infraestructura verificada:
- Base D1 `regi-memory` creada por el propietario en Cloudflare, región Western Europe.
- Tabla `regi_sync_state` y registro inicial creados; consulta `SELECT *` confirmó revision 0 y estado `{}`.
- `cloudflare/wrangler.toml` declara el binding `REGI_DB` con el ID de la base D1.
- Último despliegue del Worker completado correctamente: https://github.com/pelucglobal-tech/jarvis-mobile/actions/runs/50687011219
- Último despliegue de GitHub Pages completado correctamente: https://github.com/pelucglobal-tech/jarvis-mobile/actions/runs/50687009892
- El workflow comprobó `GET /api/health` (HTTP 200), que `GET /api/sync/state` sin token devuelve HTTP 401 `owner_authentication_required` y una lectura autenticada real de `GET /api/sync/state` contra D1 (HTTP 200), validando revisión y esquema versionado sin escribir datos.
- Las pruebas automatizadas cubren lectura/escritura simulada, autenticación, conflicto de revisión, límites de tamaño, validación estricta de `schemaVersion: 1`, lista permitida de 14 categorías y rechazo de campos sensibles.
- La tabla D1 tiene un registro inicial en `id = 1`, revisión 0 y estado `{}`; el Worker lo expone como una copia vacía versionada.

Pendiente de verificación:
- La lectura autenticada real de D1 está verificada desde GitHub Actions usando el secreto del propietario; la prueba no imprimió ni expuso el secreto ni modificó datos.
- La escritura autenticada real (PUT) desde la interfaz, con una categoría no sensible autorizada, sigue pendiente.
- La interfaz puede consultar la nube sin aplicar datos localmente y permite seleccionar categorías para una subida manual con combinación y control de revisión. No afirmar que la memoria se sincroniza entre dispositivos hasta completar una prueba real en dos dispositivos.
- No se ha comprobado desde un navegador del propietario que el endpoint de salud responda; el smoke test de GitHub sí lo comprobó durante el despliegue.

Trabajo programado supervisado (verificado):
- Workflow `REGI - Supervised Cloud Worker`: https://github.com/pelucglobal-tech/jarvis-mobile/actions/runs/49376696105
- El ciclo programado del 14-12-2026 terminó correctamente; revisó 6 lotes internos con 24 borradores de Aula Digital y consultó 9 fuentes públicas permitidas, de las que 6 respondieron.
- El resultado se guardó como artefacto temporal de GitHub Actions (retención de 7 días): `regi-background-work-49376696105`.
- El proceso valida y prepara informes; no renderiza vídeos, no publica, no solicita trabajos, no crea cuentas y no genera ingresos. Las fuentes fallidas quedan señaladas para revisión.

## Ejecutor interno de agentes (v0.5.0)

- `GET /api/agents/status` requiere autenticación del propietario e informa si el modo activo es `offline_rules` o `gemini`, sin invocar proveedores.
- `POST /api/agents/run` recibe `jobId` y un tipo permitido (`coordinator`, `researcher`, `content` o `quality`).
- Solo acepta tareas internas en estado `queued`, las reclama con control de revisión, ejecuta el modo local o Gemini según los indicadores explícitos y guarda el borrador y un evento en D1.
- No dispone de herramientas, navegador ni permisos para publicar, contactar, comprar o modificar sistemas externos.
- El modo local determinista está disponible sin proveedor ni coste: genera planes, plantillas educativas, análisis de material aportado y revisiones preliminares. El resultado queda identificado como `offline_rules`; no debe confundirse con una respuesta de IA.
- El modo Gemini permanece desactivado por defecto. Solo se activa si el propietario configura manualmente ambos indicadores del Worker: `REGI_AGENT_EXECUTION_ENABLED=true` y `REGI_ZERO_COST_CONFIRMED=true`. El endpoint autenticado `GET /api/agents/status` informa del modo activo sin llamar a ningún proveedor.
- El despliegue de 20-12-2026 confirmó en producción el modo `offline_rules`, ejecutó el agente de contenido y verificó que el resultado quedó persistido en D1. No realizó inferencias de Gemini. El workflow siguiente amplía la prueba a los cuatro roles (coordinator, researcher, content y quality).

## Endpoints

- `GET /api/health`: comprueba que el Worker responde.
- `GET /api/ai/status`: requiere token del propietario e informa de si Gemini está configurado; no garantiza cuota ni disponibilidad.
- `POST /api/ai/chat`: requiere token del propietario y acepta `provider: "gemini"` o `provider: "cloudflare_workers_ai"`; cada proveedor exige su propia confirmación explícita de coste cero y, si no está habilitado, responde en modo local sin inferencia.
- `POST /api/auth/session`: intercambia `REGI_OWNER_TOKEN` por una sesión HMAC temporal de 15 minutos. El token temporal se entrega una sola vez y debe mantenerse solo en memoria del navegador; no guardarlo en `localStorage`, archivos ni URL. La clave de firma se deriva del secreto del propietario y deja de validar si este se rota.\n- `GET /api/sync/state` y `PUT /api/sync/state`: aceptan el token de propietario para operaciones de mantenimiento o una sesión temporal y requieren binding D1 `REGI_DB`.
- `GET /api/google/status`: informa que Drive y Sheets no están conectados.

CORS permite únicamente el origen `https://pelucglobal-tech.github.io`.

## Coste y credenciales

- El repositorio mantiene la política de presupuesto inicial de 0 €.
- No añadir proveedores, hosting, bases de datos ni servicios de pago sin autorización específica.
- La API de Gemini puede tener cuotas gratuitas y límites sujetos a la cuenta y al proveedor. Antes de usarla, el propietario debe comprobar el plan, la cuota disponible y las condiciones vigentes. Una clave API no demuestra que las llamadas sean gratuitas.
- `REGI_OWNER_TOKEN` y `GEMINI_API_KEY` deben guardarse como secretos de Cloudflare/GitHub, nunca en el frontend, el repositorio ni los informes.
- No pegar tokens, contraseñas ni claves en el chat.
- No introducir el token de propietario en JavaScript público ni persistirlo en localStorage de una web estática. La integración de la interfaz requiere un mecanismo de sesión seguro, con autenticación del propietario y caducidad/revocación.

## Sincronización D1

La tabla `regi_sync_state` y su registro inicial están creados; el binding `REGI_DB` está declarado en Wrangler. La API ofrece sesiones HMAC temporales de 15 minutos, mantiene autenticación obligatoria y aplica control de revisión optimista, tamaño máximo de 200 KiB, esquema versionado con categorías permitidas y bloqueo de campos que parezcan credenciales. La lectura autenticada real contra D1 ya se ha verificado mediante el workflow de producción. La interfaz descarga sin aplicar automáticamente, y al subir vuelve a leer la última revisión, combina las categorías seleccionadas con las no seleccionadas y rechaza revisiones obsoletas (HTTP 409). La escritura real y la sincronización entre dos dispositivos siguen pendientes.

Antes de habilitar sincronización desde la aplicación:
1. Desde la interfaz, comprobar que el propietario puede iniciar una sesión temporal y leer la revisión D1 ya verificada por GitHub Actions.
2. Con autorización expresa del propietario, subir una categoría de prueba no sensible y comprobar su lectura posterior.
3. Probar conflicto de revisión y rechazo de campos sensibles contra la base real.
4. Probar la recuperación en un segundo dispositivo y conservar el modo local como respaldo.
5. Documentar recuperación y exportación de datos.

No afirmar que la memoria está sincronizada entre dispositivos hasta completar y verificar estos pasos.

## Límites permanentes

- El propietario conserva la decisión final.
- Sin autorización específica no se compra, gasta, publica, contacta, contrata, acepta compromisos ni comparte información externamente.
- Los perfiles de agentes permanecen inactivos hasta recibir permisos concretos.
- El Worker no realiza acciones externas por cuenta propia.
- Google Drive/Sheets OAuth, publicación, sincronización automática desde la app y orquestación multiagente siguen pendientes de integración y verificación.


### Actualización de seguridad y pruebas (15 de diciembre de 2026)

- La interfaz de propietario ya no persiste `REGI_OWNER_TOKEN` en `localStorage`. La clave se mantiene únicamente en el campo de contraseña y en memoria de la pestaña; al recargar la página, el propietario debe introducirla de nuevo.
- Si se genera una clave nueva desde la interfaz, debe actualizarse también el secreto `REGI_OWNER_TOKEN` en GitHub Actions antes de que la API acepte esa clave. Generarla no rota por sí sola el secreto del Worker.
- El token de sesión temporal sigue limitado a memoria y caduca a los 15 minutos. La clave permanente no debe copiarse al chat, al repositorio ni a informes.
- El 15-12-2026 se verificaron en el backend la disponibilidad de Gemini, una conversación de prueba real y una escritura/lectura D1 temporal no sensible con limpieza posterior. Estas pruebas de backend no sustituyen la validación desde el navegador Android del propietario.
- La página móvil v0.8.38 está publicada; la validación visual y funcional desde el teléfono del propietario sigue pendiente.


## Integración programada de Aula Digital (21 de diciembre de 2026)

- PR #64 conectó el lote `SHORTS_BATCH_2026-12-14-05.json` con el ejecutor de cuatro roles y añadió una ejecución programada supervisada cada seis horas.
- El ciclo es idempotente por día UTC: si los cuatro roles ya terminaron ese día, no crea trabajos duplicados.
- PR #65 añadió diagnóstico seguro de errores HTTP; PR #66 y #67 ajustaron el origen de las llamadas servidor-servidor; PR #68 alineó el User-Agent con el cliente HTTP usado por los smoke tests de producción.
- Ejecución de producción completada: https://github.com/pelucglobal-tech/jarvis-mobile/actions/runs/50721781950
- Resultado verificado: coordinador, investigador, contenido y calidad completaron 4/4 tareas; los cuatro resultados se guardaron y se verificó su persistencia en D1. No hubo llamadas a proveedores de IA ni acciones externas.
- El mismo ciclo revisó 24 borradores de scripts en 6 lotes, consultó 8 de 9 fuentes públicas permitidas y completó 7/7 tareas internas acotadas.
- Informe de ejecución guardado en el artefacto `regi-background-work-50721781950`, con retención de 7 días.
- Los cuatro roles siguen funcionando con reglas locales deterministas: no son cuatro modelos LLM independientes, no trabajan por iniciativa propia fuera de los ciclos programados y sus resultados son borradores para revisión del propietario.
- Publicar, contactar, comprar o asumir compromisos sigue bloqueado sin autorización expresa.


## Cloudflare Workers AI — proveedor conversacional opcional (24 de diciembre de 2026)

- Se añadió el binding nativo `AI` en `cloudflare/wrangler.toml` y una ruta opcional para `@cf/zai-org/glm-4.7-flash`.
- La ruta está protegida por autenticación de propietario y dos indicadores independientes: `REGI_CLOUDFLARE_AI_ENABLED=true` y `REGI_CLOUDFLARE_AI_FREE_CONFIRMED=true`. Tras la autorización expresa del propietario y su confirmación del plan Workers Free, ambos indicadores y `REGI_AGENT_EXECUTION_ENABLED` están activos en producción. Gemini conserva `REGI_ZERO_COST_CONFIRMED=false`.
- El endpoint autenticado `GET /api/ai/status` informa si el binding está presente y si el proveedor está habilitado. El chat acepta `provider: "cloudflare_workers_ai"`, pero mientras falte la doble confirmación responde mediante reglas locales sin invocar `env.AI.run`.
- La implementación está cubierta por `cloudflare/test-cloudflare-ai-chat.mjs`: modo desactivado sin llamadas, autenticación obligatoria, ejecución solo con los dos indicadores y binding, y ausencia de binding. El workflow de despliegue ejecuta estos tests y comprueba en producción que el binding está presente y que la inferencia sigue desactivada.
- Cloudflare publica una asignación de 10.000 Neurons diarios para Workers Free. En Workers Free, superar los límites diarios detiene nuevas operaciones; en Workers Paid, el uso por encima de la asignación puede generar cargos. Por tanto, no activar hasta confirmar que la cuenta es Workers Free y que el propietario acepta enviar mensajes de conversación a este proveedor.
- Modelo `@cf/zai-org/glm-4.7-flash`: Cloudflare lo describe como multilingüe, orientado a diálogo e instrucciones y con Zero Data Retention. Esto no sustituye la revisión de privacidad ni autoriza a enviar secretos, contraseñas o datos confidenciales.
- Documentación oficial: https://developers.cloudflare.com/workers-ai/platform/pricing/ ; https://developers.cloudflare.com/workers-ai/models/glm-4.7-flash/ ; https://developers.cloudflare.com/workers-ai/configuration/ai-sdk/
- Despliegue verificado: https://github.com/pelucglobal-tech/jarvis-mobile/actions/runs/51597127734
- Estado real tras el despliegue: binding presente, inferencia Cloudflare AI desactivada, Gemini desactivado, agentes locales deterministas disponibles. No se realizó ninguna inferencia de IA externa.


### Uso opcional de Workers AI por los agentes internos

- `REGI_AGENT_EXECUTION_ENABLED` también queda `false` por defecto. Los agentes no realizan inferencias solo porque el binding exista.
- Para un trabajo individual iniciado por el propietario (`POST /api/agents/run`) o una ejecución coordinada de los cuatro roles (`POST /api/agents/team-run`), el Worker puede usar `@cf/zai-org/glm-4.7-flash` únicamente si `REGI_AGENT_EXECUTION_ENABLED=true`, `REGI_CLOUDFLARE_AI_ENABLED=true`, `REGI_CLOUDFLARE_AI_FREE_CONFIRMED=true` y el binding `AI` está presente.
- El equipo de cuatro roles realiza un máximo de cuatro llamadas por tarea manual coordinada, una por rol, y guarda cada resultado como borrador revisable. No tiene herramientas ni permisos para publicar, contactar, comprar, contratar, gastar o cambiar reglas.
- La cola programada `runScheduledInternalQueue` se mantiene deliberadamente en `offline_rules`, incluso si las banderas de IA se activan. Los ciclos automáticos no consumen Neurons ni ejecutan inferencia. Solo los trabajos individuales o team-run iniciados manualmente por el propietario pueden utilizar el modelo cuando las puertas están abiertas.
- `GET /api/agents/status` informa de `cloudflareWorkersAIExecutionEnabled` y del modo efectivo. No realiza inferencias.
- Pruebas adicionales: `cloudflare/test-agent-execution-api.mjs` verifica ejecución individual y de equipo con binding simulado, cuatro llamadas máximas, persistencia, permisos dinámicos y bloqueo por defecto. La suite pasa en GitHub Actions run https://github.com/pelucglobal-tech/jarvis-mobile/actions/runs/51598053236 y el paquete de agentes en https://github.com/pelucglobal-tech/jarvis-mobile/actions/runs/51598053269.
- Despliegue de producción verificado: https://github.com/pelucglobal-tech/jarvis-mobile/actions/runs/51600645016. El estado autenticado informa `cloudflare_workers_ai`; la primera conversación real corta se verificó en https://github.com/pelucglobal-tech/jarvis-mobile/actions/runs/51600887465.


### Confirmación del plan y autorización de datos — 24/12/2026
El propietario ha comunicado que la comprobación del plan Workers Free está confirmada. Esta anotación refleja su confirmación, no una lectura independiente del panel de facturación. El propietario también autorizó expresamente que los mensajes enviados a REGI y las tareas manuales de sus cuatro roles internos se procesen mediante Cloudflare Workers AI. La producción está habilitada con las banderas indicadas; Gemini y la facturación siguen desactivados. La cola automática continúa únicamente con `offline_rules`, sin llamadas a proveedores ni acciones externas.


### Verificación de primera conversación real — 24/12/2026
- El despliegue `51600887465` terminó success e hizo una única llamada breve autenticada a `/api/ai/chat` con `cloudflare_workers_ai`; HTTP 200 y respuesta de 15 caracteres. Esta fue una prueba única autorizada, no un consumo recurrente.
- El paso de inferencia se retiró del workflow para que futuras publicaciones no consuman Neurons. Las comprobaciones rutinarias solo verifican estado y no llaman al modelo.
- El equipo de cuatro roles puede utilizar Workers AI en tareas manuales internas, con máximo cuatro llamadas por tarea y borradores revisables. La cola automática sigue en local/offline_rules.
- No se activa Gemini, facturación, publicación, contacto externo, compras, contratación ni gasto. La primera llamada confirma la pasarela del backend; la experiencia desde los dispositivos y la sincronización entre ellos aún requieren pruebas del propietario.

### Estabilidad de GLM y validación real del equipo de cuatro roles — 24/12/2026
- La primera ejecución real del equipo reveló `Cloudflare Workers AI no devolvió texto`. La causa operativa fue el modo de razonamiento predeterminado de GLM-4.7-Flash, que podía consumir el presupuesto de salida sin producir texto visible para el borrador.
- Se ajustó `askCloudflareWorkersAI` a `max_completion_tokens: 700` y `chat_template_kwargs: { enable_thinking: false, clear_thinking: true }`, parámetros documentados por Cloudflare para GLM-4.7-Flash. También se serializaron las cuatro llamadas en lugar de lanzarlas simultáneamente para respetar mejor el throughput del plan Free.
- Se añadieron pruebas que verifican las opciones de salida y que la concurrencia máxima del equipo sea una llamada a la vez. Development QA, Cloud Agent Executor QA y Wrangler compatibility pasan en commit `efc4651bc416ccde73e86bc5387217be10f3036f`.
- Prueba real de producción: Deploy run `51602427680` terminó **success**. Una tarea interna autorizada se procesó con los cuatro roles `coordinator`, `researcher`, `content` y `quality`; las cuatro respuestas se guardaron en D1 como borradores revisables. El registro de tarea es `f9c1f177-f790-4079-8e9d-69bdff5dafb9`.
- Esta prueba utilizó cuatro llamadas reales de Workers AI en el plan Free. El paso temporal se retiró del workflow; los futuros despliegues no ejecutan inferencias de IA.
- La ejecución del equipo sigue siendo manual y limitada. La cola programada permanece `offline_rules`, sin consumo automático de Neurons ni acciones externas.