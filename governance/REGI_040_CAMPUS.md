# REGI-040 — campus exterior de REGI

Base candidata v0.8.83: `e556ef6e60ede3e1534fce6e612759db26448a66`.
Propuesta v0.8.84: la sede ya no está aislada sobre una cuadrícula. Se añade una plataforma de 48 × 40 unidades de escena, jardines elevados (12 árboles de dos copas), paseos perimetrales, acceso conectado a la escalinata, dos estanques decorativos y ocho luminarias. Son elementos arquitectónicos ilustrativos; no son departamentos, sensores, personas ni actividad de agentes.

El exterior se agrupa en 11 mallas (incluidos 2 lotes instanciados de árboles). Se oculta al enfocar una planta, se recupera en torre completa, con encuadre ajustado para el conjunto. No se añaden reflejos dinámicos, sombras, assets de red ni animación exterior. Mantiene 42 salas, 36 lotes de muebles y el renderizado bajo demanda de REGI-039; prueba geométrica lee la envolvente 48 × 40 y verifica visibilidad/instancias.

Local: 942 regresiones (242 app, 168 Worker/MCP, 491 Python, 10 D1, 6 SQLite piloto y 25 guardia offline), 11 sesión/voz adicionales, 6 bloques inline comprobados. QA-040 conserva la aceptación real Chromium escritorio/móvil emulado de REGI-039 y genera capturas ficticias de la vista. No acreditar resultado de navegador hasta comprobar CI.

No es prueba física de S8, rendimiento GPU/batería ni producción. No se cambia la vista privada .77, main, permisos, IA, cuentas ni facturación.
