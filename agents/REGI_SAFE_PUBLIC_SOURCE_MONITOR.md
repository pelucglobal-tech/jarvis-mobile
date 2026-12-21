# REGI — Investigación y memoria de aprendizaje supervisadas
**Estado propuesto:** ciclo programado cada seis horas (UTC), con persistencia autenticada y revisión del propietario.

## Qué hace
- Consulta una lista fija de seis fuentes oficiales sobre monetización de YouTube, Shorts, contenido útil, recursos de Instagram y tarifas de productos digitales.
- Extrae fragmentos breves, registra URL y fecha, y descarta fuentes fallidas o redirecciones inseguras.
- Convierte la evidencia pública en registros compatibles con la biblioteca de Conocimiento de REGI.
- Guarda los nuevos registros en la categoría \`knowledge\` de la sincronización D1, conservando los conocimientos existentes y evitando duplicados por huella estable.
- Marca cada registro como \`pending_review\`, \`reviewRequired: true\` y \`autoApplied: false\`.
- Si hay un conflicto de revisión D1, vuelve a leer y reintenta una sola vez. Si el esquema, la autenticación o el tamaño no son válidos, falla de forma cerrada.
- Conserva un resumen de ejecución como artefacto durante siete días.

## Qué no hace
- No llama a Gemini ni a otro proveedor de IA: no genera razonamientos ni afirma haber aprendido conceptos que no haya evaluado.
- No modifica el código, las reglas de seguridad, los permisos, los agentes ni las decisiones del propietario.
- No publica, crea cuentas, envía mensajes, solicita trabajos, compra ni contrata.
- No convierte extractos en hechos confirmados, ingresos, elegibilidad o recomendaciones automáticas.
- No borra registros de conocimiento existentes. Si la biblioteca alcanza su límite, bloquea la escritura y requiere revisión.

## Ejecución y controles
Workflow: \`.github/workflows/regi-safe-public-source-research.yml\`  
Investigación: \`scripts/regi_safe_source_research.py\`  
Persistencia: \`scripts/regi_learning_memory.py\`  
Pruebas offline: \`scripts/test_regi_safe_source_research.py\` y \`scripts/test_regi_learning_memory.py\`

El workflow usa el secreto \`REGI_OWNER_TOKEN\` únicamente en ejecuciones de confianza de la rama principal y llama por HTTPS a la API autenticada de REGI. El token no se escribe en informes ni se muestra en registros. La API valida el propietario, el esquema de sincronización, el tamaño máximo y la revisión optimista D1.

## Qué significa «aprender»
Esta primera fase automatiza el ciclo **consultar → registrar evidencia → deduplicar → conservar → revisar**. La evidencia queda disponible en la categoría Conocimiento cuando la biblioteca sincronizada se consulta desde REGI. La evaluación semántica con IA, el aprendizaje a partir de métricas reales y las propuestas automáticas de cambios son fases posteriores y necesitan sus propias pruebas. Ningún aprendizaje puede cambiar por sí solo las reglas de seguridad ni ejecutar acciones externas.
