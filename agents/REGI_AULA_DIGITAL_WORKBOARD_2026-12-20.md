# REGI — Tablero operativo interno de Aula Digital

**Fecha:** 2026-12-20  
**Modo:** trabajo interno asistido y revisable; sin ejecución autónoma persistente.  
**Coste:** 0 EUR.  
**Estado de los perfiles:** los IDs citados identifican funciones del catálogo; no son procesos de IA activos.

## Prioridad de trabajo
Terminar tres pilotos en español y dejar preparados los borradores multilingües. No priorizar microtareas manuales.

## Reparto funcional y estado

| Prioridad | Departamento / perfil | Encargo | Estado comprobado | Siguiente salida |
|---:|---|---|---|---|
| 1 | D02 · A005–A010 Producción Aula Digital | Guion, storyboard y paquete de tres vídeos | Guiones/storyboards 01–03 preparados | Revisión editorial y locución |
| 2 | D20 · A039 Subtítulos y accesibilidad | Subtítulos de seis idiomas | Piloto 01: seis idiomas; pilotos 02/03: seis idiomas cada uno; estructura verificada | Revisión humana por hablante competente |
| 3 | D19 · A038 Edición y posproducción | Render local de borradores | Renderer 01 probado en CI; renderer común 01–03 añadido a CI | Confirmar nuevo CI y reproducir los tres MP4 |
| 4 | D33 · A052 QA | Validación de SRT y MP4 | Validador 01 y validador 02/03; tests del renderer común añadidos | Confirmar CI y decodificación completa de cada MP4 |
| 5 | D14 · E003 I+D | Verificar afirmaciones y fuentes | Revisión editorial pendiente de completar por pieza | Matriz afirmación/fuente/fecha |
| 6 | D28 · A047 Derechos y licencias | Comprobar recursos audiovisuales | Reglas de derechos documentadas; revisión final pendiente | Registro de licencias por vídeo |
| 7 | D17 · A036 Diseño visual | Miniaturas y recursos | Storyboards gráficos; no hay miniaturas finales aprobadas | Tres miniaturas originales de borrador |
| 8 | D23 · A042 SEO y metadatos | Títulos y descripciones por idioma | Metadatos de piloto 01 en borrador | Revisar y completar pilotos 02/03 |
| 9 | D25 · A044 Monetización | Investigar elegibilidad | Investigación preliminar documentada | Actualizar con fuentes oficiales antes de elegir plataforma |
| 10 | D12 · E001 Canales automatizados | Comparar herramientas y distribución sin coste | Prioridad estratégica registrada | Matriz actualizada de límites, privacidad y coste |

## Puertas de aceptación por vídeo
1. Guion y afirmaciones revisados.
2. Locución española natural o voz sintética aceptada expresamente tras escucharla; no clonar voces.
3. Subtítulos sincronizados y revisión humana de los cinco idiomas traducidos.
4. MP4 reproducido completo en móvil; imagen, audio, volumen y legibilidad revisados.
5. Recursos propios o licencias verificadas.
6. Coste real 0 EUR.
7. Aprobación editorial del propietario antes de publicar.

## Límites no negociables
- Ningún perfil de agente se considera activado por aparecer en este tablero.
- No se conceden permisos de IA externa, edición de tareas, gasto, contratación, contacto, publicación, compromisos ni compartición externa.
- No abrir cuentas, conectar canales, programar ni publicar.
- No activar servicios cloud, cuotas o API con coste incierto.
- Si falta revisión humana, evidencia o autorización, el elemento permanece bloqueado.

## Infraestructura y autonomía
El dispatcher diario de GitHub Actions actualmente audita los 42 departamentos y genera un informe. No es un motor de agentes ni demuestra operación 24/7. Para activar ejecución persistente se necesita un ejecutor real, permisos mínimos explícitos, límites de consumo, registros, parada inmediata y pruebas de coste cero. Hasta entonces, el avance se realiza como trabajo interno documentado y verificable.
