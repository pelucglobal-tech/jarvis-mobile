# REGI — Programa de aprendizaje aplicado y comunicación
Fecha: 2026-12-11
Estado: programa de estudio y construcción; las fuentes están seleccionadas, no se afirma haber visto íntegramente todos los vídeos.

## Objetivo práctico
Aprender lo necesario para que REGI coordine procesos persistentes, permita conversación por texto y voz, y dirija la producción de Aula Digital y PELUC KIDS con permisos supervisados.

## Ruta 1 — Agentes que no pierden el trabajo
1. [Your AI agent is a distributed system (Cloudflare Connect 2026)](https://www.youtube.com/watch?v=yDoGEqXzR9c) — recuperación tras fallos, reintentos, idempotencia, temporizadores duraderos, concurrencia y límites de contexto.
2. [Cloudflare Developers — canal oficial](https://www.youtube.com/@CloudflareDevelopers) — seguir sesiones de Agents SDK, Durable Objects, Workflows, colas, MCP y seguridad.
3. [Build a Durable AI Agent — documentación Cloudflare](https://developers.cloudflare.com/workflows/get-started/durable-agents/) — pasos reintentables, checkpoints y pausa para aprobación humana.
4. [Cloudflare Workflows — primer Workflow](https://developers.cloudflare.com/workflows/get-started/guide/) — persistencia de estado, reintentos y ejecución de varios pasos.

Aplicación en REGI:
- Cola persistente de trabajos con ID único.
- Estados: pendiente, en curso, esperando aprobación, completado, fallido y cancelado.
- Reintentos limitados y operaciones idempotentes.
- Registro de eventos y recuperación desde el último paso confirmado.
- Aprobación humana como evento explícito, nunca como simple texto interpretado.

## Ruta 2 — Hablar con REGI
1. [Web Speech API — MDN](https://developer.mozilla.org/en-US/docs/Web/API/Web_Speech_API) — reconocimiento de voz y síntesis de voz del navegador.
2. [SpeechRecognition — MDN](https://developer.mozilla.org/en-US/docs/Web/API/SpeechRecognition) — soporte desigual entre navegadores y posible procesamiento remoto.
3. [On-device speech recognition — MDN](https://developer.mozilla.org/en-US/docs/Web/API/Web_Speech_API/Using_the_Web_Speech_API#on-device_speech_recognition) — opción local cuando navegador, idioma y paquete de voz lo permiten.

Aplicación en REGI:
- Mantener el chat de texto como canal fiable y accesible.
- Añadir pulsar-para-hablar, mostrar la transcripción antes de ejecutar órdenes y permitir corregirla.
- Leer respuestas en voz alta con control de detener/repetir.
- Mostrar indicador claro de micrófono activo y explicar cuándo el reconocimiento puede enviar audio a un servicio remoto.
- Si no hay soporte o permiso, ofrecer entrada de texto; nunca fingir que escucha.
- Probar en el Android real del propietario antes de afirmar compatibilidad.

## Ruta 3 — Producción de vídeo
- Mantener flujo editorial: idea → fuentes → guion → storyboard → subtítulos → render → QA → aprobación → publicación.
- Reutilizar el piloto Aula Digital existente y su SRT/preview; el siguiente hito es ejecutar QA real, revisar el guion y producir un render de prueba con herramientas locales gratuitas.
- Crear plantillas y validaciones reutilizables para ambas líneas sin copiar obras protegidas.
- No descargar ni reutilizar vídeos de terceros sin licencia; los vídeos formativos son para aprender, no para republicar.

## Ruta 4 — YouTube y distribución
- [Ayuda oficial de YouTube: añadir subtítulos](https://support.google.com/youtube/answer/2734796) — cargar archivos de subtítulos con tiempos o editar desde Studio.
- [Términos de YouTube](https://www.youtube.com/t/terms) — respetar restricciones sobre acceso automatizado y reutilización de contenido.
- Preparar títulos, descripciones, miniaturas y calendarios; publicar o responder solo con autorización del propietario y herramientas oficiales.

## Ruta 5 — WhatsApp y comunicación
- [WhatsApp Business Platform — documentación Meta](https://developers.facebook.com/documentation/business-messaging/whatsapp/overview)
- [WhatsApp Developer Hub](https://whatsappbusiness.com/developers/developer-hub/)
- Estudiar Cloud API, webhooks, autenticación, opt-in, plantillas, precios y coexistencia con la app Business.
- No conectar ni enviar mensajes hasta verificar el coste aplicable, permisos y seguridad de tokens. Las pruebas gratuitas/sandbox no significan que el servicio de producción sea gratuito.

## Orden de construcción
A. Probar el canal texto actual de REGI y documentar exactamente qué funciona.
B. Implementar voz en el frontend de vista previa sin tocar el index.html raíz: pulsar para hablar, transcripción editable, síntesis y fallback.
C. Diseñar el contrato de tareas del backend: crear, consultar, aprobar, cancelar y recuperar.
D. Diseñar almacenamiento y cola persistentes con permisos mínimos; no crear recursos Cloudflare o bases de datos sin aprobación.
E. Ejecutar el QA de Aula Digital y generar primer MP4 de prueba solo cuando haya entorno local gratuito verificado.
F. Evaluar WhatsApp oficial tras confirmar coste y requisitos.

## Reglas de seguridad y coste
- Presupuesto inicial 0 €. No activar APIs de pago, créditos, suscripciones, pruebas con facturación ni servicios con overage.
- No incluir tokens, claves, OTP, documentos de identidad ni datos personales en el repositorio.
- No publicar, enviar mensajes, contratar, comprar, registrarse o aceptar condiciones en nombre del propietario sin autorización específica.
- No usar automatización en plataformas que prohíban bots o delegación.
- No cambiar index.html raíz ni desplegar el Worker sin autorización expresa.
- Cada capacidad debe etiquetarse como DISEÑADA, IMPLEMENTADA, PROBADA o ACTIVA; no confundir estados.

## Primeros entregables de esta ruta
- Lista de vídeos/documentación priorizada.
- Especificación del canal de voz y del contrato de tareas.
- Pruebas reales de frontend y QA antes de declarar una función lista.
