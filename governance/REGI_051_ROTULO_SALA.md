# REGI-051 — Identificador visual de sala enfocada

Base de revisión: f3387c435a46764e7c6f389a3002914e7129575f, v0.8.90. Candidata: v0.8.91.

- Rótulo DOM no interactivo, esquina inferior del encuadre 3D, con ID y nombre del departamento real del catálogo. Accesible como nota; el panel de controles mantiene su anuncio y foco de teclado.
- Solo aparece durante el enfoque explícito de una sala, desaparece al volver a planta, elegir otra sala, cerrar, salir a ilustración o perder WebGL. No se fabrican actividades, no se añaden mallas ni bucles de render, ni se cambian las capturas estáticas v0.8.89.
- Pruebas Node específicas del modelo: verifican aparición, texto, cierre/retorno/cambio, y ausencia de render permanente en reposo. Se añadió harness Chromium aislado con comprobaciones de rótulo, tamaño dentro del lienzo, accesibilidad, teclado, retorno, selección, alternativa sin WebGL y reposo; captura limpia del host, con el rótulo visible. No se afirma aceptación física.
- Pruebas locales completas: 242 app, 168 Worker/MCP, 508 Python, 10 D1, 6 SQLite, 25 guardia IA, 11 sesión/voz, 6 bloques inline: 976 verificaciones aprobadas (incluye las pruebas específicas del modelo). El harness Chromium no pudo iniciarse aquí: /usr/bin/chromium apunta a binario ausente; caché Playwright no contiene Chromium. No se instaló software. El workflow aislado REGI-051 probará el navegador real al publicarse la rama de revisión.
- Sin acciones externas, inferencia ni producción. Las imágenes estáticas de referencia quedan intactas.
