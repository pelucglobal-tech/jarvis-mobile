# Aula Digital con REGI — Formato creativo V2
Fecha: 2026-12-14
Estado: especificación de producción para piloto; no autoriza publicación.

## Objetivo
Evolucionar desde tarjetas de texto casi exclusivas hacia tutoriales visuales breves, claros y demostrativos. Inspiración general: mezcla de presentador, tutorial gráfico y panel de agentes observada en la captura de @tomasnavas.ia. No copiar guiones, identidad visual, vídeos, música ni recursos del creador.

## Plantilla de 20–40 segundos
- 0–2 s: gancho concreto; evitar promesas absolutas.
- 2–6 s: situación/problema.
- 6–24 s: demostración en pantalla, idealmente 2–3 pasos.
- 24–32 s: resultado y matiz/precaución.
- 32–40 s: CTA útil y no engañosa.
La duración se adapta al tema; no rellenar para alcanzar un tiempo fijo.

## Reglas de edición móvil
- Una sola idea principal por vídeo.
- Rótulo principal corto; no duplicar toda la locución.
- Cambiar plano, foco o elemento visual cuando cambia el paso didáctico.
- Mantener texto dentro de zonas seguras para interfaz vertical.
- Subtítulos legibles, alto contraste y frases cortas.
- Mostrar el resultado antes de explicar detalles cuando ayude a comprender.
- Usar narración sintética solo tras escuchar y revisar pronunciación, pausas y naturalidad.
- No usar transiciones llamativas si distraen de la demostración.

## Diseño de demostraciones seguras
- Preferir mockups propios, datos ficticios y entornos de prueba.
- Nunca mostrar contraseñas, correos reales, documentos, teléfonos, identificadores, tokens o datos personales.
- No simular pantallas de servicios reales de forma que pueda confundirse con una captura auténtica; etiquetar claramente “ejemplo ilustrativo” cuando proceda.
- No incluir enlaces activos ni QR reales en ejemplos de riesgo.
- Verificar derechos y licencias de cada recurso externo antes de liberar el vídeo.

## Piloto con cuatro vídeos existentes
### AULA-018-S — QR
1. Gancho: “Un QR puede llevarte a una web falsa”.
2. Mostrar QR ficticio sin enlace activo.
3. Mostrar la vista previa de una URL inventada y resaltar dominio inesperado.
4. Cierre: comprobar dirección y remitente antes de introducir datos.

### AULA-021-S — Falsa alerta de soporte
1. Gancho: “¿Una ventana te exige llamar a soporte?”
2. Mostrar alerta ficticia marcada como ejemplo.
3. Resaltar urgencia, teléfono inesperado y petición de instalar software.
4. Cierre: cerrar la ventana y consultar el canal oficial por separado.

### AULA-023-S — Extensiones
1. Gancho: “Antes de instalar una extensión, mira esto”.
2. Mostrar ficha simulada.
3. Señalar desarrollador, permisos, fecha de actualización y necesidad real.
4. Cierre: instalar solo desde la tienda oficial y limitar permisos.

### AULA-024-S — Imágenes creadas con IA
1. Gancho: “No puedes verificar una imagen solo con un detector”.
2. Mostrar una imagen ficticia y sus metadatos/origen no concluyentes.
3. Demostrar búsqueda de contexto y contraste con fuentes independientes.
4. Cierre: distinguir indicios de pruebas; los detectores pueden fallar.

## Ficha obligatoria por vídeo
- ID, objetivo didáctico, público, gancho.
- Locución completa y SRT.
- Escenas con duración, texto en pantalla y acción visual.
- Tipo de recurso: mockup propio / captura propia / recurso externo.
- Procedencia, licencia y evidencia de permiso cuando sea externo.
- Revisión factual, ortográfica, accesibilidad y derechos.
- Estado técnico y estado editorial separados.
- `publish_authorized=false`, `external_actions=false` por defecto.

## Experimento y métricas
Comparar la plantilla V1 con el piloto V2 en temas comparables. Cuando se conecte analítica con autorización de solo lectura, registrar retención a 3 s, porcentaje medio visto, finalización, guardados y compartidos por visualización. No elegir ganador con una sola publicación ni atribuir causalidad sin datos suficientes.

## Gates de aprobación
1. QA técnica superada.
2. Revisión humana de locución completa.
3. Revisión humana de contenido y exactitud.
4. Evidencia de derechos de recursos.
5. Aprobación individual del propietario antes de publicar.
La superación de un gate no implica los demás.
