# REGI · Matriz de evaluación de herramientas gratuitas
**Fecha:** 26-12-2026 · **Presupuesto:** 0 € · **Estado:** shortlist para verificación, no recomendación de instalación.

## Criterio de selección
No se considera gratuita una herramienta que exija tarjeta, prueba temporal o pago para exportar el resultado útil. Antes de adoptarla, comprobar en su web oficial: licencia vigente, límites, marca de agua, exportación, requisitos Windows/Android, privacidad, telemetría y uso comercial.

## Candidatas para prueba local
| Área | Candidata | Uso a evaluar | Condición de aceptación | Alternativa |
|---|---|---|---|---|
| Vídeo | Kdenlive | Edición y exportación de clips | Instalación local; exportar MP4 sin cuenta ni marca de agua | Shotcut |
| Vídeo | Shotcut | Edición sencilla y transcodificación | Exportación local reproducible | Kdenlive |
| Imagen | GIMP | Gráficos y miniaturas | Formatos abiertos; sin dependencia cloud | Krita |
| Diseño vectorial | Inkscape | Diagramas, iconos y SVG | SVG editable y exportación PNG | GIMP |
| Audio | Audacity | Limpieza y normalización de voz | Procesamiento local y exportación WAV/MP3 con encoder disponible | Kdenlive |
| Automatización | n8n Community (self-hosted) | Flujos internos | Evaluar requisitos de hosting; no desplegar en servicios de pago | scripts Python |
| Automatización | Python + tareas programadas | Procesos locales repetibles | Dependencias fijadas y logs; sin secretos en código | PowerShell |
| Documentación | LibreOffice | DOCX/ODT/PDF/XLSX | Exportación sin cuenta | Markdown + Pandoc |

## Plan de prueba
1. Descargar solo desde el dominio oficial y verificar firma/hash cuando el proveedor lo publique.
2. Instalar en un entorno local; rechazar instaladores que pidan tarjeta o suscripción.
3. Probar un archivo ficticio, no datos de clientes.
4. Medir: tiempo, tamaño final, calidad, marca de agua, dependencias y facilidad de uso.
5. Guardar captura/log y versión exacta.
6. No aprobar para producción hasta revisar licencia y privacidad.

## Resultado actual
- Ninguna candidata se declara verificada en este documento.
- No se han creado cuentas, activado pruebas ni instalado software.
- n8n self-hosted puede requerir equipo encendido y mantenimiento; no equivale a automatización cloud 24/7.
- Próximo paso: ejecutar las pruebas locales en el PC del propietario y registrar resultados con fecha y versión.
