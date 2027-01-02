# REGI-039 — sede 3D con renderizado bajo demanda

Base: candidata v0.8.82, `57410b1d9206737d08154b3591646a10d5b5cba7`.
En QA-038 se observaron 1.404 llamadas de dibujo acumuladas en la ventana de muestreo de 500 ms tras pedir el primer dibujo, incluso en modo de movimiento reducido emulado; el código seguía usando un bucle continuo aunque la escena estaba inmóvil.

Propuesta candidata v0.8.83: detener el bucle animado cuando se pausa o se pide movimiento reducido; planificar como máximo un frame estático pendiente. Redibujar al cambiar cámara (OrbitControls sin inercia en modo estático), planta, selección, datos, tamaño o visibilidad; cancelar al ocultar o perder contexto. Mantener el modo animado, la geometría, los 42 departamentos, estados reales, los límites DPR, la alternativa accesible y las condiciones de seguridad.

Local: 942 regresiones (242 app, 168 Worker/MCP, 491 Python, 10 D1, 6 SQLite piloto y 25 guardia offline), 11 sesión/voz adicionales, 6 bloques inline comprobados. Prueba Three.js con renderer simulado confirma cancelación del bucle, un solo frame pendiente, reposo después del dibujo, redibujado por selección y reanudación. QA real Chromium `scripts/qa_regi039_hq_browser.py` conserva la cobertura anterior y añade ventanas de reposo y redibujo. No acreditar resultado de navegador hasta comprobar CI.

No es una medición de batería/FPS/GPU del Samsung S8. No se modifica la vista privada v0.8.77 ni main, no se activa agente, IA ni servicio de pago.
