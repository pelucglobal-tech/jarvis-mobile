# REGI-055 — entrega local de archivo ficticio

**Estado:** verificado localmente en simulación (2027-01-02), no conectado a tienda.
**Base candidata:** eea532406aafce4b07b090f2361858c09446282f.
**Alcance:** scripts de biblioteca estándar Python; 25 archivos TXT ficticios generados, no el kit comercial aprobado ni datos de compradores. No se extrae el ZIP, no hay red, pagos, cuentas, facturas, mensajes, despliegues ni secretos.

## Reproducción

Desde la raíz del repositorio con Python 3.10+ (probado en Python 3.12.16; sin instalar dependencias):

```sh
PYTHONPATH=scripts python -m unittest discover -s scripts -p 'test_regi055_delivery.py' -v
python scripts/regi055_delivery.py demo055-nuevo
```

El directorio de salida debe ser nuevo. Contiene SQLite local, manifiesto SHA-256, resultado JSON y archivo ficticio entregado. Los estados esperados son `interrupted`, `integrity_failed`, `delivered`, `delivered` (reutilización de la misma solicitud y recibo). El recibo dice explícitamente NOT_PROCESSED / SIMULACION. NO FACTURA.

## Resultados

- 28/28 pruebas unitarias, comprobación local sin CI.
- ZIP generado determinísticamente: 25 miembros ficticios, SHA-256 `ad8bcfb5013f4c1faef6510b574c6562e0f9597ef7e95b24915bb58bfabcbcc1`. El ZIP entregado coincide.
- Se rechazan truncado, CRC incorrecto, hash distinto, contenido alterado, miembros ausentes, ruta absoluta, traversal, enlace simbólico, tamaño excesivo.
- Se prueba interrupción y reintento, persistencia tras reiniciar, reintentos idempotentes, recibo único, caducidad, pedido desconocido, límite de 3 intentos y separación de pedidos. El límite es decisión de simulación, no condición comercial propuesta; no modificar producción.
- Transacción SQLite local para el contador y recibo; no se extrae contenido ni se usa un servidor.
- Coste operativo externo: 0; sin actividad comercial.

## Límites / siguiente paso

El orden ficticio y las claves de solicitud no son autenticación real; el manifiesto se supone confiable y no sustituye firma criptográfica. El reloj se inyecta para pruebas. El recibo confirma únicamente que el simulador validó bytes y no que el comprador recibió/guardó el archivo físicamente. No es factura fiscal. No es pasarela comercial ni integración Payhip, no acredita venta, sincronización física ni aceptación en cuenta. Si se autoriza más adelante, comprobar en entorno permitido: archivo final aprobado, entrega real, derechos, precio final, fiscalidad, condiciones, acceso/expiración y tratamiento de fallos con cuenta del propietario. No lanzar compra de prueba sin autorización.
