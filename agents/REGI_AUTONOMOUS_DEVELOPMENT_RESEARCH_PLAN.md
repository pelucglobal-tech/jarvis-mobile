# REGI — Plan de investigación y desarrollo autónomo supervisado

Estado: propuesta técnica documentada; no activa nuevas automatizaciones por sí sola.
Ámbito: repositorio `pelucglobal-tech/jarvis-mobile`, especialmente la vista previa `preview/v0835/`.
Versión principal: `index.html` raíz excluido de cambios sin autorización expresa.

## Objetivo

Permitir que REGI prepare trabajo útil mientras el propietario no está conectado: investigación, análisis de vídeos y tutoriales, diagnóstico del proyecto, propuestas de mejora y borradores revisables. No debe fingir que está trabajando continuamente ni ejecutar acciones externas sensibles.

## Líneas de trabajo

### 1. Investigación web y audiovisual
- Buscar documentación oficial, manuales, tutoriales y vídeos públicos sobre desarrollo web móvil, PWA, seguridad, accesibilidad, GitHub Actions, Cloudflare Workers y automatización de producción de contenidos.
- Priorizar fuentes oficiales y vídeos de canales oficiales; registrar título, canal o entidad, URL, fecha de consulta y motivo de relevancia.
- Cuando un vídeo tenga subtítulos o transcripción accesibles legalmente, resumir solo los puntos técnicos relevantes. Si no hay transcripción, no inventar su contenido: registrar únicamente metadatos verificables.
- Comparar cada recomendación con la arquitectura real de REGI y señalar incompatibilidades, requisitos y costes potenciales.
- No descargar, republicar ni reutilizar vídeos, música, imágenes o material protegido.

### 2. Investigación de desarrollo
- Revisar la vista previa y detectar errores reproducibles, riesgos de seguridad, problemas móviles, accesibilidad y deuda técnica.
- Proponer mejoras pequeñas, reversibles y priorizadas.
- Preparar pruebas y criterios de aceptación antes de recomendar cambios.
- No modificar la raíz de producción, crear recursos Cloudflare, cambiar secretos, desplegar servicios nuevos ni añadir proveedores sin aprobación expresa.

### 3. Memoria y calidad
- Mantener procedencia y fecha de cada conocimiento incorporado.
- Preparar historial de cambios y recuperación de registros antes de introducir edición destructiva.
- Mantener copias exportables y compatibles; excluir siempre tokens, claves, credenciales y perfil privado del dispositivo.
- No tratar los informes de investigación como memoria permanente hasta que se revisen y se incorporen de forma controlada.

### 4. Informes y prioridades
Cada informe debe incluir:
1. Fecha y fuentes consultadas.
2. Hallazgos verificables y enlaces.
3. Relevancia para REGI, PELUC KIDS o Aula Digital con REGI.
4. Propuesta concreta, dificultad y dependencias.
5. Coste estimado y riesgos; si no se puede verificar que sea gratuito, marcar «coste no confirmado».
6. Estado: propuesta, pendiente de revisión, aprobada o descartada.

## Límites permanentes

- El propietario conserva la decisión final.
- No gastar, comprar, suscribirse, crear cuentas, contratar, postularse a trabajos, publicar, enviar mensajes, contactar a terceros, compartir datos ni aceptar compromisos.
- No consumir créditos de IA ni activar servicios con facturación, cuotas de pago, overages o método de pago obligatorio.
- No almacenar secretos en el navegador, informes, artefactos o registros.
- No hacer scraping que eluda controles de acceso, iniciar sesión automáticamente ni extraer contenido privado.
- No afirmar que un flujo ha terminado si no existe un resultado verificable.
- La automatización debe detenerse ante errores, fuentes insuficientes, señales de coste o necesidad de permisos nuevos.

## Diseño técnico propuesto

- Mantener el ciclo actual de oportunidades de trabajo separado del futuro ciclo de I+D.
- El futuro ciclo de I+D debe empezar en modo solo lectura y producir informes como artefactos privados con retención limitada.
- Las fuentes iniciales deben ser una lista explícita de documentación y canales oficiales, revisable por el propietario; no una navegación indiscriminada.
- Separar descubrimiento, análisis y propuesta. Ningún paso de análisis debe desencadenar por sí mismo cambios de código o despliegues.
- Antes de activar un nuevo workflow, revisar permisos mínimos, frecuencia, límites de ejecución, secretos utilizados y coste potencial.
- La búsqueda audiovisual debe comenzar con fuentes públicas y metadatos verificables. No integrar YouTube Data API hasta comprobar cuotas, requisitos de credenciales y ausencia de facturación o cargos.

## Criterios de aceptación antes de activar

- No se realizan escrituras fuera de los artefactos de informe.
- Cada afirmación tiene fuente o se marca como no confirmada.
- Los vídeos sin transcripción se describen solo mediante metadatos disponibles.
- El informe termina con una marca de finalización validada.
- Los fallos de fuente o de IA quedan registrados sin activar proveedores alternativos.
- El flujo puede ejecutarse manualmente y probarse sin consumir créditos de IA.
- El propietario puede revisar y detener la automatización.

## Orden recomendado

1. Mejorar historial y recuperación de memoria local en la vista previa.
2. Añadir un panel de informes de I+D con fuente, fecha, categoría y estado de revisión.
3. Preparar una lista curada de documentación y vídeos oficiales.
4. Diseñar un workflow independiente de I+D en modo solo lectura.
5. Probarlo sin IA de pago; cualquier uso de Gemini queda sujeto a la cuota gratuita realmente disponible y a la autorización del propietario.
6. Solo después, valorar automatización adicional y despliegue supervisado.
