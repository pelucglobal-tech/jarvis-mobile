# REGI-059 — Evidencia no sensible de preparación comercial y soporte

Fecha de ronda: 2027-01-02. Rama `work/chatgpt/REGI-059`. Base verificada: `eea532406aafce4b07b090f2361858c09446282f`.

## Resultado
- Dossier privado preparado: matriz de 22 verificaciones (4 contrastes de documentación, 7 pendientes del titular, 4 pendientes de asesoría, 7 bloqueadas por autorización), 10 escenarios ficticios y borradores de respuesta para revisión.
- Archivo ZIP privado validado mediante prueba de integridad; contiene guía, matriz CSV, simulador de comisiones con supuestos y lógica de diagnóstico sin efectos externos, pruebas y salida.
- Pruebas ejecutadas localmente: `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest -v`, 18 tests PASS (5 aritmética hipotética, 11 rutas de triaje para supuestos ficticios, 2 integridad documental). Resultado reproducible por el titular con el dossier privado; no hay código de operación comercial publicado.
- SHA-256 del archivo privado entregado: `bd0557e8f741ad06d1c1ffcebaf0d4e694dab076e588ddc54eff2eb9737057d8`. No hay aquí enlaces a archivos privados, guiones de atención ni datos personales.
- No se ha operado la cuenta de proveedor, no se ha creado ni publicado ficha ni cuenta, no se ha ejecutado compra/cobro, correo, descarga de comprador, reembolso, ni facturación. No se ha modificado el producto o el kit aprobado. No se ha ejecutado CI, ni se ha utilizado servicio de pago. Coste incurrido: 0 €.

## Referencias oficiales consultadas (documentación pública)
- https://payhip.com/pricing (plan mensual sin cargo y comisión de transacción; pasarela adicional).
- https://help.payhip.com/article/127-digital-eu-vat (IVA digital incluido/adicional y ejemplo de cálculo).
- https://help.payhip.com/article/351-product-visibility (distingue acceso Invisible y Unlisted).
- https://help.payhip.com/article/59-adding-a-digital-product
- https://help.payhip.com/article/107-testing-checkout-flow (prueba de compra crea un registro; no ejecutada).
- https://help.payhip.com/article/80-download-credits
- https://help.payhip.com/article/81-download-limit-exceeded
- https://help.payhip.com/article/85-resend-receipts
- https://help.payhip.com/article/128-custom-checkout-questions
- https://help.payhip.com/article/281-refund-request
- https://help.payhip.com/article/158-buying-from-payhip
- https://stripe.com/es/payments/pricing
- https://securepayments.paypal.com/es/business/paypal-business-fees
- https://www.boe.es/buscar/act.php?id=BOE-A-2007-20555
- https://sede.agenciatributaria.gob.es/Sede/iva/iva-comercio-electronico/cuestiones-generales.html
- https://europa.eu/youreurope/business/selling-in-eu/selling-goods-services/ecommerce-distance-selling/index_en.htm
- https://europa.eu/youreurope/citizens/consumers/shopping/guarantees/faq/index_en.htm

## Límites / siguiente puerta
PREPARADO el dossier; VERIFICADOS únicamente documentación pública y tests locales. No se ha validado la aceptación comercial en la plataforma, precio final real, tipo o obligaciones fiscales, contratos, recaudación efectiva, recepción de correo, reembolso, ni controles de cuenta. Requiere revisión privada por titular y asesoría; toda acción de cuenta, compra, publicación o contacto necesita autorización específica. NO-GO hasta esas puertas. No fusionar a producción.
