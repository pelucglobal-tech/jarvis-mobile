# REGI — Verificación de cuota Workers AI sin gasto ni inferencia

**Objetivo:** comprobar visualmente el estado de cuenta y el uso de Workers AI sin ejecutar inferencias, cambiar de plan ni habilitar facturación.

**Estado:** procedimiento preparado; comprobación de cuenta pendiente.  
**Restricciones:** 0 €, no cambiar plan, no añadir método de pago, no activar facturación, no comprar créditos y no lanzar pruebas de modelo.

## Fuente oficial consultada

Cloudflare Workers AI Pricing: https://developers.cloudflare.com/workers-ai/platform/pricing/

La página, actualizada el 9 de diciembre de 2026, documenta 10.000 Neurons/día de asignación gratuita. En Workers Free, las operaciones fallan al agotarse el límite; en Workers Paid el exceso se factura a 0,011 USD por cada 1.000 Neurons. El contador diario se reinicia a las 00:00 UTC. La documentación indica que el uso puede supervisarse en el dashboard de Workers AI.

**Importante:** la cuota pública no demuestra el plan, saldo, modelo ni consumo actual de la cuenta REGI.

## Comprobación de solo lectura

1. Abrir el dashboard oficial: https://dash.cloudflare.com/
2. Seleccionar la cuenta correcta de PELUC GLOBAL GROUP, sin compartir el identificador de cuenta.
3. Abrir la sección **Workers AI** desde el menú de Workers & Pages / AI (la ubicación del menú puede variar).
4. Entrar en la vista de uso o analytics de Workers AI.
5. Leer, sin modificar nada:
   - plan actual de Workers: Free o Paid;
   - asignación gratuita diaria mostrada;
   - consumo de Neurons del día;
   - fecha/hora del periodo y reinicio;
   - modelo configurado en REGI y si el panel lo marca como disponible en Free;
   - cualquier aviso de método de pago, crédito o facturación.
6. Salir sin pulsar **Upgrade**, **Enable billing**, **Add payment method**, **Buy credits**, **Top up** o botones equivalentes.

No usar el Playground ni el botón Run/Test: eso ejecutaría inferencia y consumiría cuota.

## Criterio de decisión

- **PASS documental de cuenta:** el dashboard muestra explícitamente Workers Free, la cuota disponible y el modelo configurado como permitido en Free, sin método de pago ni facturación activada.
- **BLOCKED:** plan Paid, método de pago requerido, modelo restringido, panel ambiguo, saldo/uso no visible o cualquier indicio de facturación.
- **No autoriza inferencia:** incluso con PASS visual, el gate de inferencia real sigue separado. Antes de probar producción habría que confirmar el límite duro sin cargos y obtener autorización específica del propietario.

## Evidencia mínima no sensible

Anotar solo:
- fecha/hora y zona;
- Free / Paid / no visible;
- cuota diaria mostrada;
- Neurons usados y restantes, si se muestran;
- modelo configurado y disponibilidad Free;
- facturación/método de pago: sí / no / no visible;
- resultado: PASS / BLOCKED.

No compartir tokens, claves, correo, identificadores de cuenta, capturas con datos personales ni información de facturación. No hace falta enviar capturas si se pueden comunicar estos valores.

## Resultado esperado para REGI

Hasta tener esta comprobación, mantener:
- `live_model_quota_verified=false`
- `live_inference_verified=false`
- Gemini desactivado.
- Ninguna inferencia de Workers AI ejecutada por este procedimiento.
