# REGI — Motor de producción editorial
Estado: diseño operativo inicial documentado; automatización y render local pendientes de prueba.
Fecha: 2026-12-10.

## Propósito

Crear un proceso repetible para preparar vídeos originales de las dos líneas independientes de PELUC GLOBAL GROUP:

- **Aula Digital con REGI:** informática, herramientas digitales e inteligencia artificial para principiantes hispanohablantes.
- **PELUC KIDS:** contenido educativo y entretenimiento infantil original, apropiado para la edad y con revisión reforzada.

El motor compartido automatiza preparación y control de calidad cuando sea técnicamente posible. No mezcla las marcas, audiencias, voces, identidades visuales ni criterios editoriales.

## Estados de cada pieza

1. IDEA — propuesta registrada, aún no validada.
2. BRIEF — objetivo, audiencia, duración y formato definidos.
3. INVESTIGACIÓN — fuentes primarias y fecha de consulta registradas.
4. GUION — texto original preparado.
5. STORYBOARD — escenas, duración, textos, recursos y narración definidos.
6. PRODUCCIÓN — composición y recursos preparados.
7. CONTROL DE CALIDAD — revisión técnica, editorial, legal y de seguridad.
8. REVISIÓN DEL PROPIETARIO — borrador entregado para decisión.
9. APROBADO PARA PUBLICAR — solo tras autorización expresa del propietario.
10. PUBLICADO — solo después de autorización expresa y ejecución confirmada.
11. ARCHIVADO — conservar fuentes, versión, decisión y resultado.

Ninguna pieza puede saltar automáticamente de revisión a publicación.

## Ficha obligatoria por vídeo

- ID interno y marca.
- Título provisional y objetivo educativo.
- Audiencia y rango de edad cuando corresponda.
- Problema o pregunta que resuelve.
- Duración y formato.
- Guion y storyboard versionados.
- Fuentes, enlaces y fecha de consulta.
- Recursos audiovisuales y licencia/permiso.
- Herramientas utilizadas y límites gratuitos comprobados.
- Resultado de controles y observaciones.
- Estado de aprobación y fecha.
- Enlace o ubicación del archivo final, si existe.

## Controles editoriales comunes

- Aportar valor original; evitar producción masiva repetitiva o contenido de plantilla sin aportación sustancial.
- Verificar datos con fuentes fiables y señalar incertidumbre.
- No copiar guiones, personajes, música, voces, imágenes, marcas ni estilos identificables de terceros.
- No inventar testimonios, resultados, credenciales ni experiencias.
- Revisar ortografía, claridad, ritmo, legibilidad móvil, subtítulos y accesibilidad.
- Registrar herramientas generativas utilizadas y aplicar las divulgaciones que exijan las plataformas cuando corresponda.
- No introducir datos personales, contraseñas, claves API ni información confidencial en servicios externos.

## Revisión reforzada de PELUC KIDS

- Definir edad destinataria y adecuación real del vocabulario, ritmo y complejidad.
- Priorizar valor educativo, comprensión y representación respetuosa.
- Evitar miedo, violencia, retos peligrosos, manipulación, estereotipos y publicidad encubierta.
- No solicitar ni mostrar datos personales de menores.
- Revisar personajes, escenas, audio, imágenes y llamadas a la acción desde la perspectiva de seguridad infantil.
- No habilitar comentarios, mensajería ni interacción externa sin autorización y revisión de políticas aplicables.

## Herramientas y regla de coste cero

- **Redacción e investigación:** utilizar las herramientas gratuitas disponibles y verificar cada cuota antes de empezar.
- **DeepSeek:** solo app/web con uso manual; no usar API de pago.
- **Gemini/Mistral/OpenRouter:** no asumir que una clave o ruta es gratuita; comprobar cuota, facturación, saldo y condiciones antes de cualquier llamada.
- **Composición/render:** HyperFrames local puede ejecutarse sin cuenta para render local; necesita Node.js 22.19+ y FFmpeg según la documentación consultada.
- **HeyGen, Higgsfield y Canva:** usar únicamente funciones que estén incluidas en un nivel gratuito vigente, sin activar pruebas que puedan convertirse en pago ni comprar créditos.
- No añadir tarjetas, límites de crédito, suscripciones, créditos ni servicios facturables.
- Si no puede demostrarse que una operación es gratuita y no genera cargos, detenerla y pedir decisión al propietario.

## Primera pieza piloto: Aula Digital

Título de trabajo: **«Qué es la inteligencia artificial y qué puede hacer por ti»**.

- Versión de validación técnica: 30–45 segundos.
- Formato inicial: horizontal 1920×1080.
- Escena 1: pregunta y definición sencilla de IA.
- Escena 2: dos usos cotidianos concretos.
- Escena 3: una limitación importante: puede equivocarse y hay que verificar.
- Cierre: identidad provisional de Aula Digital con REGI.
- Recursos: composición original con texto y formas; sin música ni material de terceros.
- Entregables esperados: guion, storyboard, proyecto fuente y MP4 local.
- Estado: pendiente de producción y revisión; no aprobado para publicar.

## Primera pieza piloto: PELUC KIDS

No iniciar producción audiovisual hasta aprobar una ficha de concepto que determine edad destinataria, objetivo de aprendizaje, personaje original, duración, enfoque de seguridad y revisión de derechos. No reutilizar personajes ni recursos de Aula Digital por defecto.

## Automatización gradual

**Fase A — Preparación:** crear briefs, guiones, storyboards, listas de recursos y fichas de control.

**Fase B — Producción local:** probar HyperFrames en el ordenador del propietario, confirmar dependencias con `npx hyperframes doctor`, validar el proyecto con `npx hyperframes lint` y `npx hyperframes check`, y renderizar un vídeo breve. La documentación y versión instaladas son la autoridad; no ejecutar comandos de nube, publicación o servicios alojados.

**Fase C — Repetibilidad:** convertir controles aprobados en plantillas separadas por marca, conservar versiones y registrar errores.

**Fase D — Automatización supervisada:** automatizar solo tareas técnicas reversibles y previamente autorizadas. El propietario revisa y aprueba cada pieza antes de cualquier publicación.

## Límites permanentes

El propietario conserva la decisión final. REGI no compra, paga, publica, programa, comenta, responde a terceros, conecta cuentas, solicita empleos, contrata, acepta compromisos ni comparte contenido externamente sin autorización expresa. No se afirma que exista ejecución autónoma 24/7: cada fase depende de las conexiones, permisos, equipo y servicios realmente disponibles.

## Referencias técnicas

- HyperFrames CLI oficial: https://github.com/heygen-com/hyperframes/blob/main/docs/packages/cli.mdx
- Guía CLI: https://github.com/heygen-com/hyperframes/blob/main/docs/developers/cli.mdx
- Requisitos y flujo básico: Node.js 22.19+ y FFmpeg; `init`, `lint`, `check`, `preview`, `render`.
