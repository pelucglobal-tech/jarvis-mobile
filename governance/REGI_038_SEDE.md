# REGI-038 — sede: acceso corporativo y arquitectura agrupada

Base candidata: `77eaf6a589bc7a82194bcedb5732f7dddadcdefb` (0.8.81).
Candidata propuesta 0.8.82; solo revisión. La vista privada 0.8.77 y main permanecen intactas.

- Plaza de acceso, escalones, bancos laterales, pórtico y luz arquitectónica cálida; amplía la huella sin inventar departamentos. Las seis plantas conservan sus siete salas, cerebro central, directorio y marcadores de estado real.
- Agrupación por planta y material: 353 cajas estáticas opacas en 49 mallas instanciadas, medidas en el modelo real de Three.js en prueba de construcción. No es una medición de rendimiento GPU ni de fps: son 304 mallas menos frente a dibujar individualmente estas mismas cajas. Vidrio transparente, mallas de selección y mobiliario preexistente conservan comportamiento separado.
- Resolución adaptativa, cese de dibujo fuera de vista y movimiento reducido se mantienen. No se añaden recursos de red, dependencias, permisos, IA, cuentas ni gastos.
- Local: 242 app, 168 Worker/MCP, 491 Python, 10 D1, 6 SQLite piloto y 25 guardia offline (942); pruebas de sesión/voz adicionales 11, sintaxis inline 6 bloques. El test de geometría comprueba apertura de plaza, 42 proxies, 36 lotes de muebles y selección de seis plantas.
- QA Chromium aislado: `scripts/qa_regi038_hq_browser.py` y workflow de rama independiente. Conserva las 32 fases de aceptación de REGI-021, observa llamadas instanciadas reales y produce capturas sintéticas. Resultado de esta ejecución pendiente hasta verificar Actions, no prueba física S8 o PC.
