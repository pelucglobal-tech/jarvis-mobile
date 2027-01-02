# REGI-053 — Encuadre de la sede bajo navegación fija

Base candidata v0.8.91 eea532406aafce4b07b090f2361858c09446282f. Cambios v0.8.92.

## Causa y alcance

En el código previo, la navegación global es sticky top:0 con z-index:20, y en escritorio puede ocupar varias filas. El escenario 4:5 de hasta 760 px de anchura puede medir 950 px de alto. Una alineación del escenario con el borde superior visible lo deja físicamente debajo de la navegación. La captura de enfoque REGI-051 ocultaba solamente el estado de la sede, no la navegación: el mecanismo explica que aparezca el menú en el artefacto. No se afirma una reproducción visual local ni un fallo físico Android; Chromium no está instalado en este entorno (wrapper sin binario y cache Playwright ausente).

## Mejora real de navegación

- Mide altura de menú real con ResizeObserver, actualizando propiedad CSS solo si cambia; fallback resize. Respeta menú sticky y no lo oculta en uso real.
- Margen de desplazamiento de escenario, select y botones, limitado a la sede; botón nativo «Encuadrar sede» para colocar escena justo debajo del menú y enfocar región accesible (nuevo punto de tabulación).
- Mantiene proporción 4:5; en ventanas de altura suficiente limita ancho a la altura restante del viewport, con límite inferior legible y desplazamiento normal en pantallas bajas. Usa vh y svh si disponible. No altera mallas, catálogo, actividad, cámaras ni capturas .89. El reencuadre explícito no cambia modo, no enciende WebGL y no añade bucles.
- Harness Chromium: reproduce alineación manual a y=0 y verifica solapamiento real del rectángulo sticky; prueba botón con teclado/escritorio y móvil emulado, rectángulos reales y menú visible, foco en escena, límites superior e inferior. Conserva pruebas 42 salas, 6 plantas, no-WebGL, reposo y foco/retorno. Capturas limpias ocultan header/nav/estado únicamente en screenshot, no en la aplicación; rótulo de sala visible.

## Verificación

985 comprobaciones locales superadas: 243 app (incluida prueba nueva de altura dinámica, clic y foco), 168 Worker/MCP, 516 Python, 10 D1, 6 SQLite, 25 guardia IA, 11 sesión/voz, 6 bloques inline. Harness Python compilado; Chromium real pendiente en CI aislada porque falta binario local, sin instalación adicional. La comprobación de rectángulos en navegador no se reclama como superada. Sin producción, gasto ni inferencia.
