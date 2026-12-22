# REGI — Tablero operativo interno de Aula Digital

**Fecha:** 2026-12-21  
**Modo:** trabajo interno asistido y revisable; sin ejecución autónoma persistente.  
**Coste:** 0 EUR.  
**Estado de los perfiles:** los IDs citados identifican funciones del catálogo; no son procesos de IA activos.

## Prioridad de trabajo
Terminar tres pilotos en español y dejar preparados los borradores multilingües. No priorizar microtareas manuales.

## Reparto funcional y estado

| Prioridad | Departamento / perfil | Encargo | Estado comprobado | Siguiente salida |
|---:|---|---|---|---|
| 1 | D02 · A005–A010 Producción Aula Digital | Guion, storyboard y paquete de tres vídeos | Guiones/storyboards 01–03 preparados; paquetes 02/03 corregidos para coincidir con SRT maestros | Revisión editorial y locución |
| 2 | D20 · A039 Subtítulos y accesibilidad | Subtítulos de seis idiomas | Piloto 01: seis idiomas; pilotos 02/03: seis idiomas cada uno; estructura verificada | Revisión humana por hablante competente |
| 3 | D19 · A038 Edición y posproducción | Render local de borradores | Renderer común 01–03 ejecutado correctamente en CI; tres MP4 silenciosos generados | Revisión audiovisual humana y locución |
| 4 | D33 · A052 QA | Validación de SRT y MP4 | Validadores 01 y 02/03; tests unitarios y validación de los 12 SRT superados; FFprobe/decodificación del lote completados | Revisión de contenido, traducción y audio |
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
El dispatcher de GitHub Actions está programado cada seis horas (minuto 17 UTC), audita los 42 departamentos y genera un informe. Los jobs son finitos; esto no es un servicio persistente 24/7. No es un motor de agentes ni demuestra operación 24/7. Para activar ejecución persistente se necesita un ejecutor real, permisos mínimos explícitos, límites de consumo, registros, parada inmediata y pruebas de coste cero. Hasta entonces, el avance se realiza como trabajo interno documentado y verificable.


## Resultado CI confirmado — 20/12/2026

- Workflow: [Aula Digital - Multilingual Subtitle QA](https://github.com/pelucglobal-tech/jarvis-mobile/actions/runs/50620423031).
- Ejecución #75: **success**.
- Compilación Python y pruebas unitarias: PASS.
- Validación estructural de los pilotos 02 y 03 en ES, EN, PT-PT, FR, DE e IT: PASS.
- Render silencioso de los pilotos 01, 02 y 03: PASS.
- Comprobación FFprobe: vídeo 720×1280 y duración objetivo de 48 segundos: PASS.
- Artefacto temporal de QA: `aula-pilot-01-render-and-qa` (incluye los tres MP4 y manifiestos); caducidad indicada por GitHub.
- Alcance de la prueba: borradores silenciosos; no valida traducción humana, voz, sincronía con locución, licencias ni aprobación editorial. No se ha publicado contenido.
- Hallazgo documental corregido: los paquetes y textos de locución de los pilotos 02/03 se alinearon con sus subtítulos maestros reales (privacidad y verificación de respuestas IA).


## Automatización interna REGI añadida — 20/12/2026

- Se amplió `.github/workflows/regi-42-department-dispatcher.yml` con un segundo job `supervised-content-worker`: ejecuta pruebas de seguridad del trabajador de contenido, valida lotes de borradores y genera informes internos.
- El workflow mantiene disparador diario (06:17 UTC), ejecución manual y validación de cambios/PR; usa permisos `contents: read`, sin credenciales de IA, sin escritura en el repo y sin acciones externas.
- El dispatcher comprueba el catálogo de 42 departamentos y los perfiles registrados; el trabajador procesa los lotes de contenido existentes. Ambos son automatizaciones deterministas supervisadas, no agentes LLM autónomos ni procesos 24/7 persistentes.
- **No está activo en producción todavía:** el cambio está en la rama del PR #49, que sigue abierto y en borrador. El workflow de la rama no se ha ejecutado en GitHub; los workflows nuevos solo podrán activarse tras integrar la definición en la rama predeterminada. No se ha fusionado el PR ni desplegado el Worker.
- El acceso a IA, D1, secretos, permisos de edición, publicación, contacto y gasto permanece cerrado. La activación de agentes con IA requiere una revisión independiente de seguridad y una autorización explícita de capacidades.


## Primera ejecución confirmada del worker REGI — 20/12/2026

- Workflow run **#28**: [resultado SUCCESS](https://github.com/pelucglobal-tech/jarvis-mobile/actions/runs/50620714541).
- Job `audit-and-route`: PASS; 42/42 departamentos comprobados, 33 perfiles catalogados auditados (28 nuevos + 5 existentes), 9/42 departamentos tienen perfiles registrados; 33/42 no tienen ninguno. Los 33 perfiles siguen inactivos.
- Job `supervised-content-worker`: PASS; 6 lotes y 24 guiones comprobados; 24/24 superan las comprobaciones estructurales. Revisión factual, editorial, de derechos y aprobación siguen pendientes.
- Se generaron dos artefactos de informe de ejecución; son temporales de GitHub Actions y no memoria persistente de REGI.
- Esta es una ejecución real de dos workers deterministas en CI, no agentes LLM autónomos ni servicio persistente 24/7. No se usaron APIs de IA, secretos, permisos de escritura ni acciones externas.


## Ejecución verificada del nuevo ciclo — 21/12/2026

- Workflow: [REGI - 42 Department Dispatcher](https://github.com/pelucglobal-tech/jarvis-mobile/actions/runs/50917141016), commit `50c44faa`; resultado global **success**.
- Ejecutor acotado: **28/28 tareas internas completadas**; 38 pruebas de seguridad y ejecución superadas; concurrencia máxima 3; journal e informes guardados como artefactos temporales.
- Auditoría: **42/42 departamentos comprobados** y 66 perfiles revisados; todos continúan `registered_not_active`. Distribución: 13 `existing_pipeline`, 7 `scheduled_audit`, 15 `manual_review`, 3 `integration_pending`, 2 `blocked_owner_decision`, 1 `blocked_owner_approval`, 1 `blocked_integration`.
- Worker de contenido: **24 guiones en seis lotes** comprobados; 24 estructuralmente completos y 0 secciones ausentes. La ejecución encontró **0/0 fuentes públicas** en el registro disponible: no equivale a investigación factual completada.
- La auditoría mantiene los 42 departamentos visibles, pero el plan de revisión operativa excluye D13 (Trabajos online/microtareas manuales). D12 Canales automatizados y D14 Investigación y Desarrollo quedan en primera prioridad.
- Artefactos temporales del run: [informe 42 departamentos](https://github.com/pelucglobal-tech/jarvis-mobile/actions/runs/50917141016/artifacts/17488681202), [ejecución interna](https://github.com/pelucglobal-tech/jarvis-mobile/actions/runs/50917141016/artifacts/17488465573), [worker de contenido](https://github.com/pelucglobal-tech/jarvis-mobile/actions/runs/50917141016/artifacts/17487991515). Los artefactos caducan según la retención de GitHub.

## Próxima prioridad de producción

1. Trabajar primero en tres vídeos piloto distintos y demostrativos, no escalar todavía los 24 Shorts tipográficos.
2. Verificar cada afirmación con fuente primaria y fecha; registrar URL y evidencia por pieza.
3. Grabar/validar locución española y revisar cada MP4 completo, incluyendo móvil, audio y legibilidad.
4. Registrar licencia o procedencia de cada imagen, música, fuente y recurso.
5. Mantener EN, PT-PT, FR, DE e IT como borradores hasta revisión humana competente.
6. Preparar una versión de muestra descargable del kit práctico de IA y un control de calidad de los tres productos digitales; sin precio, tienda, cobros ni distribución externa.
7. No publicar ni abrir cuentas sin aprobación expresa del propietario.

**Estado comercial:** no hay canal publicado, tienda, ventas ni ingresos confirmados. El objetivo inmediato es producir un primer recurso útil, original y verificable, no simular monetización.

## Ciclo posterior y despliegue confirmado — 22/12/2026

- PR #131 integrado en `main`: [PR #131](https://github.com/pelucglobal-tech/jarvis-mobile/pull/131), merge commit `89cacd770997f0a9b1dbed884f58764aee28f4ef`.
- CI del PR: [run 50918239313](https://github.com/pelucglobal-tech/jarvis-mobile/actions/runs/50918239313) **success**; 38 pruebas superadas y ejecutor interno 28/28.
- Despliegue de Pages del commit integrado: [run 50918305388](https://github.com/pelucglobal-tech/jarvis-mobile/actions/runs/50918305388) **success**.
- Dispatcher de 42 departamentos: [run 50918307788](https://github.com/pelucglobal-tech/jarvis-mobile/actions/runs/50918307788) **success**.
- Worker supervisado: [run 50918307770](https://github.com/pelucglobal-tech/jarvis-mobile/actions/runs/50918307770) **success**.
- Los tres workflows anteriores terminaron correctamente sobre el mismo commit `89cacd770997f0a9b1dbed884f58764aee28f4ef`. Esto confirma integración y ejecución de workflows, no operación 24/7 ni activación de agentes LLM.
- El plan operativo mantiene D13 (microtareas manuales) excluido de priorización; D12 y D14 son prioridad.
- Los tres vídeos piloto son los temas: introducción práctica a IA, privacidad de datos y verificación de respuestas. Las hojas de producción continúan en preproducción; los renders silenciosos de QA no sustituyen locución, revisión humana, licencias ni aprobación editorial.
- Continúan bloqueados la publicación, apertura/conexión de cuentas, gasto, contratación y acciones externas. Coste previsto del flujo actual: 0 EUR.

## Investigación editorial paralela — 22/12/2026

- Se añadió `research/REGI_AULA_DIGITAL_PILOT_SOURCE_DOSSIER_2026-12-22.md` con fuentes primarias y claims delimitados para los pilotos: Comisión Europea (usos y límites cotidianos de IA), AEPD (minimización y datos personales) y NIST AI 600-1 (confabulación y riesgo de respuestas/citas erróneas).
- Se alineó el guion 01 de `PLAN_PILOTO_3_VIDEOS.md` con la hoja audiovisual maestra AULA-PILOTO-01 (“Qué es la inteligencia artificial”), resolviendo la discrepancia anterior con el borrador de prompt de cuatro piezas.
- El piloto 02 mantiene privacidad de datos; el piloto 03 mantiene verificación de respuestas. La fuente y el alcance de cada afirmación están documentados; el montaje final y la locución todavía requieren revisión.
- Revisión inicial de tres productos digitales: kit de 25 plantillas de IA, calendario editorial de 30 días y kit de 20 procesos para pequeños negocios. Los tres tienen fichas internas, hipótesis de utilidad y controles; ninguno tiene precio aprobado, tienda, ventas o ingresos. Próxima mejora: probarlos con casos ficticios y corregir ambigüedades, sin distribución ni contacto externo.
- Puertas de aceptación sin cambios: coste 0 EUR, no abrir cuentas, no publicar, no contactar ni cobrar sin aprobación expresa.

## QA y automatización de aprendizaje — 22/12/2026

- Product Pack QA: [run 50993147878](https://github.com/pelucglobal-tech/jarvis-mobile/actions/runs/50993147878) **success**. 5/5 pruebas superadas: catálogo, enlaces a entregables, ausencia de publicación/ventas habilitadas y empaquetado determinista de los tres productos. Se generó el artefacto temporal de revisión [regi-aula-digital-product-drafts](https://github.com/pelucglobal-tech/jarvis-mobile/actions/runs/50993147878/artifacts/17519935450), 16.493 bytes, retención de 14 días.
- Dispatcher posterior a la corrección editorial: [run 50993147055](https://github.com/pelucglobal-tech/jarvis-mobile/actions/runs/50993147055) **success**. Los tres jobs (worker de borradores, ejecutor acotado y auditoría de departamentos) finalizaron correctamente.
- Se amplió `scripts/regi_safe_source_research.py` con fuentes HTML oficiales de Comisión Europea, AEPD y NIST. La lista sigue limitada a HTTPS y el extractor solo conserva extractos breves. No se han añadido llamadas a IA ni fuentes que requieran inicio de sesión.
- La ejecución del ciclo de investigación supervisada para ese cambio está pendiente: [run 50993271782](https://github.com/pelucglobal-tech/jarvis-mobile/actions/runs/50993271782). Su pipeline persiste evidencia en memoria privada solo con `reviewStatus=pending_review`, `reviewRequired=true`, `autoApplied=false`; no convierte fuentes en reglas automáticamente.
- Tests de cola de tareas asociados: [run 50993271868](https://github.com/pelucglobal-tech/jarvis-mobile/actions/runs/50993271868), pendiente de ejecución.
- Pages para la última revisión de código: [run 50993269018](https://github.com/pelucglobal-tech/jarvis-mobile/actions/runs/50993269018), pendiente de despliegue. El despliegue anterior del commit `068ce46` terminó correctamente en [run 50993158136](https://github.com/pelucglobal-tech/jarvis-mobile/actions/runs/50993158136).

## Resultado confirmado del ciclo de aprendizaje — 22/12/2026

- Workflow [REGI - Supervised Cloud Worker, run 50993271782](https://github.com/pelucglobal-tech/jarvis-mobile/actions/runs/50993271782): **success**.
- Monitor de fuentes: **9/9** fuentes públicas HTTPS de la lista permitida consultadas correctamente.
- Memoria privada D1: **3 evidencias nuevas persistidas**, 6 duplicados omitidos; revisión en revisión **revision 28**. Las 3 nuevas evidencias permanecen `pending_review`, `reviewRequired=true`, `autoApplied=false`. No se aplicaron reglas automáticamente.
- Ejecutor acotado: **28/28 tareas internas completadas**.
- Ciclo Aula Digital supervisado: **16/16 roles locales por Short** completados; persistencia D1 verificada; 0 llamadas a proveedores de IA; 0 acciones externas.
- Artefacto de informe temporal: [regi-background-work-50993271782](https://github.com/pelucglobal-tech/jarvis-mobile/actions/runs/50993271782/artifacts/17519552775), sujeto a retención de GitHub.
- Tests de cola de tareas [run 50993271868](https://github.com/pelucglobal-tech/jarvis-mobile/actions/runs/50993271868): comprobaciones JS y tests de cola superados; el test offline del monitor estaba ejecutándose en el momento de la última lectura, por lo que su resultado global aún no se declara.
