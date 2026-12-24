# REGI — Verificación del nivel gratuito de Gemini

**Fecha de revisión documental:** 24/12/2026  
**Proyecto objetivo:** REGI-PELUC-GLOBAL-GROUP  
**Política:** presupuesto 0 €; no habilitar facturación ni modelos de pago.

## Hallazgo oficial

La documentación de Google AI Studio indica que el nivel Free de Gemini API ofrece acceso limitado a determinados modelos y que los tokens de entrada/salida de Gemini 3.8 Flash son gratuitos en ese nivel. La documentación de Cloud Billing también indica que un proyecto AI Studio sin facturación o con facturación deshabilitada queda en el nivel gratuito limitado, no en un nivel de pago.

La documentación de precios advierte que el uso del nivel gratuito puede emplearse para mejorar los productos de Google. No enviar secretos, credenciales, datos personales ni información empresarial confidencial a ese nivel.

## Modelos relevantes para la configuración actual de REGI

- `gemini-3.8-flash`: aparece como modelo estable y la tabla de precios oficial muestra entrada y salida sin coste en Free Tier.
- `gemini-3.5-flash-lite`: aparece en la documentación de modelos como modelo recomendado para proyectos nuevos y se mantiene como fallback configurado en el Worker.
- Grounding con Google Search no está disponible en Free Tier para Gemini 3 y modelos posteriores. No habilitar grounding ni herramientas que puedan generar cargos.

## Lo que todavía no está verificado

Las cuotas RPM, TPM y RPD varían por proyecto, modelo y nivel. Google indica que las cuotas activas deben consultarse en AI Studio; la documentación pública no permite deducir la cuota concreta del proyecto REGI ni garantiza capacidad real. Un modelo puede tener cuota 0 para un proyecto aunque exista un nivel gratuito.

Por tanto, el secreto `GEMINI_API_KEY` configurado no demuestra que haya cuota disponible. REGI mantiene `REGI_ZERO_COST_CONFIRMED=false` y la llamada a Gemini sigue bloqueada hasta verificar la cuota real del proyecto.

## Comprobación pendiente del propietario

1. Abrir https://aistudio.google.com/rate-limit?timeRange=last-28-days
2. Seleccionar el proyecto REGI-PELUC-GLOBAL-GROUP.
3. Revisar las filas Gemini 3.8 Flash y Gemini 3.5 Flash-Lite.
4. Confirmar que el proyecto está en Free Tier y que RPM, TPM y RPD son mayores que cero para el modelo elegido.
5. No habilitar billing, upgrades, grounding, modelos premium ni planes de pago.
6. Tener presente que las solicitudes de Free Tier pueden usarse para mejorar los productos de Google; no enviar datos confidenciales.

No es necesario compartir API keys, tokens, contraseñas ni capturas que muestren credenciales. Basta con comunicar el modelo y los límites numéricos que aparecen.

## Decisión técnica vigente

- Mantener la pasarela en `offline_rules`.
- Mantener la bandera de confirmación de coste a false.
- Mantener los procesos internos locales y supervisados activos.
- Tras verificar una cuota Free Tier positiva y aceptar la política de datos, el propietario podrá autorizar una prueba mínima de chat no sensible. Si no hay cuota positiva, REGI continúa en modo local sin generar cargos.
