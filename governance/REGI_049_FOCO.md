# REGI-049 · Enfoque explícito de una sala — candidata v0.8.90

Base remota 17aa4d19bfd19be2bd89773925459e0f8cec2052, copia local 8f25d15. Solo mejora de navegación de la sede, sin incorporar geometría, imágenes nuevas, proveedores, permisos ni cambios de datos.

Al seleccionar una sala del directorio o del modelo, el panel 3D ofrece dos botones nativos: «Enfocar sala seleccionada» y «Volver al encuadre de planta». El primero usa la posición mundial del mesh seleccionable existente (objetivo real), encuadra exclusivamente la planta de la sala y coloca la cámara a distancia 16, sin animación de transición. El segundo recupera el encuadre habitual de planta sin borrar la sala seleccionada. Cambiar a otra sala devuelve el encuadre de planta. Los controles conservan el foco de teclado tras reemplazar el panel, y el botón de enfoque refleja su estado mediante aria-pressed. El estado de movimiento/reducción y la suspensión de render fuera de pantalla no se modifican; mientras esté pausado se solicita un redibujo y vuelve al reposo.

Se conservan 42 salas, 6 plantas y fallback arquitectónico. Las capturas estáticas siguen identificadas honestamente como v0.8.89; la aplicación, la caché y el backup identifican v0.8.90.

## Validación local

- Node: 387/387 (`node --test preview/v0835/test*.js cloudflare/test*.mjs`). En el ensayo de Three.js con renderer y controles simulados, geometría real del pod D16: centro de proyección dentro de 0,001, distancia 16, retorno a planta, selección persistente, reposo sin bucle y cambio a otra sala.
- Python desde scripts: 508/508 (`python -m unittest discover -v`).
- Se compiló la nueva prueba de navegador. La ejecución local de Chromium no pudo iniciarse: el wrapper /usr/bin/chromium refiere un binario ausente y la caché de Playwright no tiene el navegador. No se descargó nada en este trabajo. No se afirma aceptación real local.
- Workflow aislado REGI-049 (solo rama de trabajo, permisos de lectura, comprobación del SHA/base); harness exige Chromium real con SwiftShader, sin conexiones externas, comprueba los 42 directorios, 6 plantas y fallback, foco/retorno en D01, D16, D42, teclado y reposo tras cada acción, desplazando el canvas antes de esperar el redibujo. Queda pendiente su CI, y permanece pendiente aceptación en Android/PC físico, GPU y accesibilidad completa.

No se publica, despliega ni inicia inferencia.

Regresiones por suites separadas adicionales: preview Node JS/MJS 242/242; Cloudflare Node 168/168; MCP 5/5; D1 10/10; SQLite piloto 6/6; guardia de inferencia offline 25/25; sesión y voz/aprendizaje 11/11; sintaxis 6/6 bloques inline.
