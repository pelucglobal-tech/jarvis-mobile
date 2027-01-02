# REGI-075 — Contrato de revisión ficticia (offline)

Prototipo independiente Node que solo acepta fixture.note.preview y tres etiquetas sintéticas fijas. Propuesta única, vida máxima 30 s, confirmación por estado de prueba, cancelación, revocación y vista previa consumible una sola vez. No hay método de ejecución, permisos, secretos, autenticación, doble confirmación, llamadas externas ni persistencia. El reloj inyectado es exclusivamente de pruebas; se rechazan retroceso, tiempos inválidos, coerción, registros no planos y reentradas. Cap 16 propuestas por instancia.

Reproducir: node --test scripts/test_regi075_control.mjs. 33 pruebas específicas. No integrar en interfaz o runtime ni trasladar estos IDs sintéticos a autorización real. Una futura acción real requeriría sesión de propietario autenticada y controles por acción auditables, duraderos y aprobados por separado. Sin producción.
