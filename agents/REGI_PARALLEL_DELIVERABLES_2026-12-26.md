# REGI · Paquete de ejecución paralela multiárea
**Fecha:** 26 de diciembre de 2026  
**Rama:** `regi/parallel-workstreams-2026-12-26`  
**Coste autorizado:** 0 €  
**Fuera de alcance:** D13 / microtareas. Gemini y cualquier inferencia de IA quedan pausados mientras la cuota gratuita de cuenta no esté verificada.

## Propósito
Convertir las seis líneas de trabajo de PELUC GLOBAL GROUP en entregables concretos y revisables. Este documento es una orden y un conjunto de borradores operativos; no afirma que los perfiles hayan trabajado de forma autónoma ni que existan ingresos.

## 1. Tecnología, REGI y continuidad
**Departamentos de referencia:** D07, D26, D29-D33, D36, D38, D41.  
**Responsable lógico:** coordinator + quality.  
**Entregables inmediatos:**
- Cerrar la revisión del backup transaccional PR #192 únicamente después de aceptación en perfil de navegador desechable.
- Mantener separados los gates: cuota gratuita, inferencia real, restauración y aceptación Android-PC.
- Preparar una prueba de sincronización de dos dispositivos que compruebe escritura, lectura, conflicto, reintento y recuperación sin exponer datos.
**Criterio de terminado:** pruebas reproducibles + registro de versión + aceptación del propietario para la parte física. No declarar sincronización completa antes de esa aceptación.

## 2. Investigación e I+D
**Departamentos:** D14, D35, D37, D39.  
**Responsable lógico:** researcher.  
**Entregables inmediatos:**
- Inventariar herramientas locales y gratuitas para edición de vídeo, subtítulos, diseño, documentación y automatización.
- Para cada herramienta registrar: web oficial, licencia, límite gratuito, requisitos Windows/Android, exportación sin marca de agua, tratamiento de datos y alternativa local.
- Priorizar software instalable/local y formatos abiertos; no crear cuentas ni activar pruebas que pidan tarjeta.
**Plantilla de evaluación:** herramienta | uso | licencia | coste real | límites | privacidad | exportación | veredicto | evidencia/fecha.

## 3. Operaciones y administración
**Departamentos:** D01, D08, D11, D27, D42.  
**Responsable lógico:** coordinator + quality.  
**Borrador de procedimiento operativo estándar (SOP):**
1. Registrar solicitud con identificador, fecha, área y responsable.
2. Clasificar como interna, requiere decisión o acción externa bloqueada.
3. Definir resultado verificable, plazo y dependencia.
4. Revisar presupuesto, privacidad, derechos y permisos antes de ejecutar.
5. Ejecutar solo pasos internos permitidos.
6. Registrar evidencia, errores, coste (incluido 0 €) y estado.
7. Escalar al propietario cualquier gasto, publicación, contacto o compromiso.
**Control obligatorio:** ningún registro pasa a “hecho” solo por haber sido asignado o añadido a una cola.

## 4. Investigación de oportunidades de ingreso
**Departamentos:** D04, D10, D25, D39.  
**Responsable lógico:** researcher.  
**Líneas a evaluar en paralelo (sin microtareas):**
- Productos digitales educativos descargables.
- Paquetes de plantillas y procedimientos para pequeños negocios.
- Servicios digitales paquetizados que puedan prepararse sin coste fijo.
- Contenido educativo de formato corto como canal de descubrimiento.
**Ficha mínima por oportunidad:** cliente objetivo; problema observable; solución mínima; evidencia pública de demanda; competidores; plataforma y comisiones; requisitos de España; coste inicial y coste por venta; esfuerzo de soporte; riesgos de derechos/privacidad; experimento pequeño sin publicación; criterio para continuar o descartar.
**Regla:** no estimar ingresos como hechos. Distinguir hipótesis, evidencia y ventas reales.

## 5. Productos, formación y contenidos
**Departamentos:** D02, D12, D15-D20, D22, D28, D34, D40.  
**Responsable lógico:** content + quality.  
**Entregables en paralelo:**
- Aula Digital: mantener el kit IA ya integrado como borrador revisable; preparar control de calidad audiovisual y una muestra.
- Procesos para pequeños negocios: tratar mapas de procesos y SOP como producto separado; revisar PR #188 por encima de solapamientos, sin fusionar a ciegas.
- PELUC KIDS: conservar bloqueado hasta que el propietario defina edad y línea editorial.
- Crear un inventario de activos existentes antes de producir nuevos lotes.
**Puerta editorial:** exactitud, originalidad, derechos, privacidad, accesibilidad, calidad de audio/vídeo y aprobación humana.

## 6. Distribución, soporte y cumplimiento
**Departamentos:** D05, D06, D09, D22-D24, D27, D28.  
**Responsable lógico:** researcher + content + quality.  
**Entregables inmediatos:**
- Preparar arquitectura de presencia orgánica: página de destino, descripción clara, preguntas frecuentes, metadatos y medición básica.
- Redactar respuestas de muestra para consultas frecuentes, incidencias, reembolsos y privacidad; mantenerlas como borradores.
- Comparar canales gratuitos y sus límites para España, sin crear cuentas ni conectar APIs.
- Preparar matriz de cumplimiento: derechos de autor, protección de datos, transparencia comercial, cookies y obligaciones de atención al cliente.
**Bloqueo:** no enviar mensajes, publicar ni conectar WhatsApp Business Platform sin aprobación específica y revisión de costes.

## Tablero de aceptación por línea
| Línea | Entrega exigida | Evidencia válida | Estado inicial |
|---|---|---|---|
| Tecnología y continuidad | pruebas y matriz de sincronización | CI + prueba aislada + aceptación Android-PC | En curso; restore aislado pendiente |
| I+D y herramientas | comparativa contrastada | fuentes oficiales y pruebas locales | Preparación |
| Operaciones/admin | SOP y registro de decisiones | documento revisado + casos de prueba | Borrador |
| Oportunidades | fichas de oportunidad | demanda/requisitos/costes con fuentes fechadas | Investigación |
| Productos/contenidos | activos revisados | checklist editorial y artefactos | Borrador |
| Distribución/soporte | plan orgánico y respuestas | matriz de canal + revisión legal/editorial | Borrador |

## Estado de las dependencias conocidas
- PR #189 (kit práctico de IA): integrada en main; no publicada ni comercializada.
- PR #188 (refinamiento editorial de calendario y procesos): abierta; requiere reconciliar solapamientos.
- PR #192 (backup/restore transaccional): abierta; 146/146 pruebas de CI en su SHA revisado, pero falta aceptación real en perfil aislado; no fusionar todavía.
- Rama `regi/integracion-2026-12-26-cambios`: sincronizada con main; todavía no contiene el parche local de Claude.
- Cuota Workers AI: no verificada; no realizar inferencias ni activar facturación. Gemini OFF.
- Los perfiles registrados no se consideran agentes autónomos activos. La cola programada permanece offline_rules.

## Regla de reporte
Cada actualización debe indicar: artefacto/commit, pruebas, resultado, limitaciones, coste y siguiente dependencia. No reportar como completado un trabajo solo porque esté planificado, asignado o encolado.
