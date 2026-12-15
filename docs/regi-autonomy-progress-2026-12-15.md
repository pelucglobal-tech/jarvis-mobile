# REGI — Avance de autonomía supervisada
**Fecha:** 2026-12-15  
**Repositorio:** `pelucglobal-tech/jarvis-mobile`

## Cambio aplicado
Se reforzó `scripts/regi_background_worker.py` para que cada borrador de Aula Digital pase por una comprobación estructural antes de avanzar:
- título incluido en el documento fuente;
- gancho explícito o apertura hablada dentro de la locución;
- sección de locución;
- storyboard;
- subtítulos.

Si falta una sección, el informe marca la pieza como bloqueada y especifica qué falta. Si la estructura está completa, el siguiente paso es revisión editorial del propietario; no se considera aprobada para render ni publicación. La prueba estructural no certifica exactitud factual, derechos, pronunciación, calidad visual ni adecuación editorial.

## Pruebas y ejecución
- Se añadieron pruebas unitarias para guiones incompletos, guiones estructuralmente completos y apertura hablada sin etiqueta explícita de «Gancho».
- Ejecución GitHub Actions: https://github.com/pelucglobal-tech/jarvis-mobile/actions/runs/49438004364
- Resultado verificado: trabajo completado correctamente; pruebas de seguridad, investigación pública, procesado de cola y guardado de informe finalizaron con éxito.
- Revisión independiente de los seis lotes y sus documentos fuente: **24/24 guiones** contienen las cinco señales estructurales requeridas.
- El worker no renderizó ni publicó vídeos y no generó ingresos.

## Principios de diseño reforzados
1. Progresar por etapas de bajo riesgo antes de ampliar autonomía.
2. Mantener permisos cerrados por defecto y separar la revisión editorial de la autorización para publicar.
3. Registrar el resultado de cada ejecución y bloquear silenciosamente menos: un fallo debe dejar un estado visible y una siguiente acción concreta.
4. Mantener al propietario como aprobador de decisiones externas, económicas o irreversibles.

## Referencias técnicas
- n8n, gestión de errores de workflows: https://docs.n8n.io/build/flow-logic/handle-errors-gracefully/
- n8n, consulta y repetición de ejecuciones: https://docs.n8n.io/workflows/executions/all-executions/
- Australian Cyber Security Centre, adopción cuidadosa de agentes de IA: https://www.cyber.gov.au/publication/careful-adoption-of-agentic-ai-services
- Microsoft Learn, riesgo y supervisión de agentes: https://learn.microsoft.com/en-us/security/zero-trust/sfi/manage-agentic-risk

## Pendiente antes de autonomía más amplia
- Incorporar un registro verificable de los cinco perfiles de agentes existentes declarados en el catálogo, sin inventar sus identidades.
- Definir y probar un ejecutor de tareas internas con lista permitida, límites de tiempo, reintentos controlados y registro de resultados.
- Probar sincronización real de escritura D1 desde la interfaz con una categoría no sensible y autorización específica del propietario.
- Probar recuperación, pausa y revocación de sesiones y permisos.
- Evaluar opciones de IA y producción audiovisual que respeten el coste de 0 €; no activar servicios que puedan facturar sin autorización.

## Límites actuales
REGI sigue siendo un sistema supervisado con tareas programadas parciales. Este avance no crea un agente general de IA, no mantiene actividad autónoma ilimitada, no conecta Instagram/YouTube, no activa los 42 departamentos y no autoriza gastos, publicaciones, contactos ni compromisos externos.
