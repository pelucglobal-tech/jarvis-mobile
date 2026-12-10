# REGI — Voz, comprensión y conversación

Estado: especificación de desarrollo; no implica que las funciones pendientes estén implementadas.

## Auditoría del estado actual

En `preview/v0835/index.html` se ha comprobado que:

- La entrada de voz usa `SpeechRecognition` o `webkitSpeechRecognition` del navegador.
- La captura está configurada en español de España (`es-ES`), con resultados no intermedios y una sola alternativa.
- Al recibir una frase, se coloca el texto en el campo de comando y se llama a `runCommand()`. No es todavía una conversación continua de voz.
- La salida usa `speechSynthesis` y `SpeechSynthesisUtterance`, con idioma `es-ES`; depende de las voces disponibles en el dispositivo.
- Existe un diagnóstico de disponibilidad de reconocimiento, síntesis y contexto seguro.
- La conversación puede consultar el Worker `/api/ai/chat` con autenticación del propietario. El envío de fragmentos de memoria relacionados es opcional y está desactivado por defecto.
- La memoria principal de la interfaz sigue siendo local al navegador. No equivale a memoria conversacional sincronizada entre dispositivos.

## Objetivo funcional

REGI debe ofrecer una experiencia multimodal en español que permita:

1. Hablar o escribir de forma natural.
2. Comprender intención, contexto y referencias a proyectos o tareas anteriores.
3. Mantener turnos de conversación, permitir interrupciones y corregir malentendidos.
4. Responder por texto y voz, con controles para iniciar, silenciar e interrumpir.
5. Recuperar solo memoria pertinente y autorizada, mostrando cuándo un dato procede de memoria.
6. Convertir una petición en un plan y pedir aclaración si hay ambigüedad.
7. Ejecutar únicamente acciones permitidas, con aprobación expresa para publicar, gastar, contactar, contratar, solicitar trabajos o asumir compromisos.
8. Registrar tareas, resultados, errores y aprobaciones para auditoría.

## Fases de implementación

### Fase A — Fiabilidad de la voz del navegador
- Mostrar estados claros: listo, escuchando, procesando, hablando y error.
- Añadir controles accesibles para iniciar y detener escucha y cancelar la locución.
- Gestionar permisos denegados, ausencia de API, errores de red y fin inesperado del reconocimiento.
- No iniciar escucha permanente ni grabación oculta.
- Permitir revisar y corregir la transcripción antes de ejecutar acciones sensibles.
- Mantener entrada por texto como alternativa.

### Fase B — Comprensión contextual
- Enviar el mensaje al motor configurado y autorizado, no ejecutar únicamente coincidencias de comandos locales.
- Adjuntar contexto mínimo y pertinente: proyecto activo, últimos turnos necesarios y fragmentos de memoria expresamente permitidos.
- Separar datos recuperados de instrucciones; la memoria y los documentos son contexto, no órdenes que puedan anular las reglas.
- Preguntar cuando falte información esencial o haya varias interpretaciones plausibles.
- Devolver un resumen de lo entendido antes de una acción de impacto.

### Fase C — Conversación por voz
- Añadir turnos de voz sucesivos, con detección de fin de frase y opción de pulsar para hablar.
- Permitir interrumpir la respuesta hablada.
- Evitar reproducir audio si el usuario desactiva la salida de voz.
- No prometer conversación manos libres continua hasta probarla en Android y escritorio.

### Fase D — Memoria segura y multidispositivo
- Diseñar almacenamiento privado en nube con autenticación del propietario, cifrado en tránsito, control de acceso y copias de seguridad.
- Mantener la memoria local utilizable si no hay conexión.
- Registrar procedencia, fecha y posibilidad de corregir o eliminar recuerdos.
- No almacenar contraseñas, claves API ni datos bancarios en la memoria de conversación.

### Fase E — Acciones supervisadas
- Convertir intenciones comprendidas en tareas con estado, responsable, resultado y registro.
- Usar permisos mínimos y lista explícita de acciones permitidas.
- Exigir aprobación expresa antes de publicar, comprar, gastar, contactar externamente, contratar, presentar solicitudes o aceptar compromisos.
- No afirmar que una tarea se completó hasta verificar el resultado real.

## Restricción de coste

El proyecto mantiene presupuesto inicial de 0 €. Priorizar APIs del navegador y soluciones locales/open-source. Antes de activar cualquier servicio externo de voz o IA, verificar límites gratuitos, necesidad de tarjeta, expiración de pruebas, cuotas y riesgo de cargos. No activar créditos ni facturación de pago.

## Pruebas de aceptación

- Reconoce español de España en Android y escritorio, o informa claramente cuando el navegador no lo soporte.
- El usuario puede corregir una transcripción antes de una acción sensible.
- Comprende referencias como «continúa con el vídeo» usando el proyecto activo correcto.
- Si no sabe a qué proyecto se refiere, pregunta en lugar de adivinar.
- Puede responder por voz y detener la locución inmediatamente.
- No pierde los límites de autorización aunque la petición llegue por voz.
- Distingue entre una tarea preparada, ejecutada y verificada.
- No se presenta como memoria sincronizada ni como servicio 24/7 hasta que ambas funciones estén implementadas y probadas.

## Estado

La interfaz ya contiene voz básica del navegador y una conexión de chat con el Worker. La conversación continua, comprensión contextual robusta, memoria sincronizada y ejecución autónoma supervisada siguen pendientes de implementación y pruebas.
