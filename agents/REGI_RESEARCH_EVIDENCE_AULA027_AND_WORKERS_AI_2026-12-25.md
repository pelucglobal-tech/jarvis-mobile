# REGI · Evidencia de investigación AULA-027 y cuota Workers AI

**Consulta:** 25 de diciembre de 2026  
**Coste:** 0 € · **Acciones:** solo lectura de documentación pública  
**Estado:** evidencia de investigación; no acredita configuración de la cuenta ni aprueba publicación.

## A. Privacidad y uso de IA

1. **AEPD — ¿Y los datos seudonimizados son datos personales?**  
   https://www.aepd.es/preguntas-frecuentes/0-conceptos-basicos/FAQ-0006-sobre-los-datos-seudonimizados  
   La AEPD indica que los datos seudonimizados que pueden identificar a una persona mediante información adicional siguen siendo datos personales y quedan sujetos a obligaciones de protección de datos.

2. **AEPD — ¿Los datos anonimizados son datos personales?**  
   https://www.aepd.es/preguntas-frecuentes/0-conceptos-basicos/FAQ-0005-sobre-los-datos-anonimizados  
   La información anónima queda fuera del ámbito del RGPD cuando no guarda relación con una persona identificada o identificable, o se ha convertido en anónima de forma que el interesado no sea identificable. La AEPD habla de ausencia de probabilidad razonable de identificación.

3. **AEPD — Protección de datos por defecto** (modificada el 5 de enero de 2026)  
   https://www.aepd.es/derechos-y-deberes/cumple-tus-deberes/medidas-de-cumplimiento/proteccion-de-datos-por-defecto  
   Explica que por defecto deben tratarse solo los datos necesarios, con mínima cantidad, extensión, conservación y accesibilidad.

4. **AEPD — Principios del tratamiento**  
   https://www.aepd.es/preguntas-frecuentes/2-rgpd/3-principios-relativos-al-tratamiento-de-datos/FAQ-0207-cuales-son-los-principios-relativos-al-tratamiento-de-datos  
   Resume licitud, transparencia, limitación de finalidad, minimización, exactitud, conservación limitada, integridad y confidencialidad.

5. **AEPD — Guía básica de anonimización**  
   https://www.aepd.es/documento/guia-basica-anonimizacion.pdf  
   Advierte que anonimización y seudonimización no son equivalentes; la evaluación depende del contexto y del riesgo de reidentificación. Una inicial o sustitución simple no basta por sí sola para afirmar anonimización.

### Aplicación editorial a AULA-027

- Mantener la distinción entre anonimización y seudonimización.
- No afirmar que borrar el nombre o sustituirlo por iniciales anonimiza el documento.
- Mantener los ejemplos ficticios y la regla de no compartir documentos de terceros sin autorización.
- Identificar metadatos como consejo técnico general, sin atribuir literalmente esa recomendación a una FAQ concreta.
- Evitar convertir la lección en asesoramiento jurídico individual.
- La lección y sus 31 bloques SRT están estructurados; aún requieren revisión editorial humana, comprobación de locución/ritmo y validación visual en móvil y escritorio.

## B. Workers AI — cuota pública documentada

1. **Cloudflare Workers AI — Pricing** (actualizada el 9 de diciembre de 2026)  
   https://developers.cloudflare.com/workers-ai/platform/pricing/  
   La documentación pública indica una asignación de 10.000 Neurons al día en Workers Free; el exceso requiere Workers Paid y tiene tarifa publicada. En Workers Free, al superar el límite las operaciones fallan en vez de continuar facturando por exceso. El contador se reinicia a las 00:00 UTC.

2. **Cloudflare — Select models now require Workers Paid** (28 de julio de 2026)  
   https://developers.cloudflare.com/changelog/post/2026-07-28-models-require-workers-paid/  
   Identifica modelos restringidos a Paid y menciona GLM-4.7-Flash entre los modelos que siguen disponibles en Workers Free en la fecha del aviso.

### Lo que esta evidencia NO demuestra

- No demuestra que la cuenta REGI esté efectivamente en Workers Free en este momento.
- No demuestra que la vinculación AI de la cuenta esté activa, que quede cuota hoy ni que el modelo configurado sea el modelo libre indicado.
- No demuestra inferencia real de producción ni que el consumo de REGI permanezca dentro de la cuota.
- No cambia el estado de los gates `live_model_quota_verified` ni `live_inference_verified`. Ambos siguen BLOQUEADOS hasta una comprobación explícita en el panel y una prueba real autorizada que no pueda activar facturación.

## Decisión de calidad

**PASS de investigación documental; NO PASS de cuenta/producción.** La documentación pública apoya los principios educativos de AULA-027 y explica la cuota gratuita, pero no sustituye evidencia de cuenta ni la revisión del propietario. Publicación y ventas permanecen desactivadas.
