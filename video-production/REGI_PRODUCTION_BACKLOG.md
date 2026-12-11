# REGI — Próximos trabajos de producción y automatización

Fecha: 2026-12-11
Estado: planificación de trabajo; no activa automatizaciones ni autoriza publicaciones.

## Líneas independientes

### A. Aula Digital con REGI
- Piloto 01: «¿Qué es la inteligencia artificial y qué puede hacer por ti?».
- Guion y storyboard preparados; pendiente de revisión del propietario.
- Próximo trabajo técnico: montar una composición original de tres escenas, con subtítulos y narración opcional.
- La primera prueba debe poder hacerse sin cuentas externas, tarjetas, créditos ni servicios alojados.
- Si la narración gratuita no está disponible, entregar primero una versión muda/subtitulada; no activar pruebas de pago.

### B. PELUC KIDS
- No producir todavía.
- Antes de guion o imagen se necesita aprobación del propietario sobre edad destinataria, objetivo educativo, personaje original, duración y tono.
- Aplicar revisión reforzada de seguridad infantil, privacidad y derechos.

## Tareas paralelas de REGI

1. **Monitor audiovisual:** validar manualmente el parser y las tres fuentes públicas aprobadas; registrar fecha, títulos, URLs y errores. El monitor no ve ni resume el contenido de los vídeos.
2. **Control de calidad:** mantener una ficha por pieza con guion, storyboard, subtítulos, fuentes, licencias y estado de aprobación.
3. **Preparación de render:** documentar una instalación local reproducible de Node.js y FFmpeg y una prueba breve de HyperFrames para cuando el propietario disponga de ordenador.
4. **Protección de datos:** mantener claves, tokens y perfiles de dispositivo fuera de los informes y copias exportables.
5. **Costes:** verificar condiciones y cuotas antes de cada herramienta. Si el coste cero no está demostrado, detenerse y pedir autorización.

## Límites de ejecución

- No modificar index.html raíz ni desplegar el Worker sin autorización expresa.
- No ejecutar llamadas a Gemini, APIs de pago ni tareas programadas con IA.
- No crear recursos Cloudflare, cuentas, suscripciones ni métodos de pago.
- No publicar, enviar mensajes, contactar a terceros ni registrar cuentas.
- Los informes y borradores no equivalen a aprobación.
- El propietario conserva la decisión final en todas las fases.

## Criterio de finalización del siguiente hito

El monitor solo se considerará probado cuando una ejecución manual termine correctamente y se inspeccione el artefacto generado. La producción del piloto solo se considerará completada cuando exista un archivo reproducible y revisado; hasta entonces su estado será «preparación».