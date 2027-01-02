# REGI-041 — entorno urbano alrededor del campus

Base v0.8.84: `ae7bd1023cbbc0e631fe0c447f3243ea2f3fe421`.
Candidata propuesta v0.8.85: vías perimetrales, bordillos y marcas, paso de peatones que prolonga el acceso peatonal, seis volúmenes arquitectónicos circundantes con azoteas y bandas de fachada de contraste tenue. Conjunto de contexto ilustrativo, no edificios operativos ni departamentos adicionales. Su altura máxima medida es 6,01 unidades de escena y se sitúa parcialmente en segundo plano, fuera del recinto 48 × 40. Las 42 salas siguen siendo las únicas seleccionables.

108 piezas estáticas del contexto se agrupan en 6 mallas por material. No añade sombras, tráfico ficticio, animación ni recursos de red. Se oculta el contexto al inspeccionar una planta y se recupera con vista completa. Conserva jardines, arbolado, estanques y renderizado bajo demanda. Test local de geometría real Three.js verifica envolvente, altura, grupos, selección y conservación de las 42 salas.

Local: 942 regresiones (242 app, 168 Worker/MCP, 491 Python, 10 D1, 6 SQLite piloto y 25 guardia offline), 11 sesión/voz adicionales, 6 bloques inline comprobados. QA-041 conserva la aceptación Chromium escritorio/móvil emulado y genera capturas ficticias, pendiente verificar el resultado del workflow. No prueba física, FPS ni consumo real. Vista privada .77 y main intactos, sin costes, IA, cuentas ni producción.
