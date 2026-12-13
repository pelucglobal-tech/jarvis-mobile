# REGI — Blueprint de departamentos y automatización
Fecha: 2026-12-11
Estado: diseño operativo inicial; no implica que los agentes estén desplegados ni que los procesos externos estén activos.

## Objetivo
Construir PELUC GLOBAL GROUP como una operación digital supervisada, con REGI coordinando departamentos y automatizando primero tareas internas repetibles, de coste cero y reversibles.

## Principios obligatorios
- Presupuesto inicial: 0 €. No activar pruebas, APIs, servicios, créditos, suscripciones ni recursos que puedan generar cargos.
- El propietario conserva la decisión final.
- Sin autorización específica no se publica, compra, contrata, solicita empleo, contacta a terceros, acepta condiciones, comparte datos ni asume compromisos.
- No se automatizan tareas de plataformas que prohíban bots o delegación. Clickworker queda fuera de la automatización de ejecución de tareas.
- Separar preparación, pruebas, despliegue y operación real. No presentar un documento o workflow como servicio autónomo ya activo.
- Proteger credenciales, documentos de identidad y datos personales. Nunca incluir secretos en informes o artefactos.

## Estructura inicial: seis departamentos prioritarios

### D01 — Dirección y coordinación REGI
Misión: convertir objetivos aprobados en planes, asignar trabajo y mantener el tablero general.
Entradas: decisiones del propietario, estado de departamentos, informes y bloqueos.
Salidas: prioridades, tareas asignadas, registro de decisiones, informe semanal.
Automatizable sin coste: consolidar estados, detectar tareas bloqueadas, preparar propuestas y resúmenes.
Requiere aprobación: cambiar prioridades corporativas, comprometer recursos o asumir obligaciones.

### D02 — Producción Aula Digital
Misión: crear vídeos educativos originales en español.
Flujo: investigación temática → esquema → guion → storyboard → locución/subtítulos → montaje → control de calidad → aprobación → publicación.
Automatizable primero: plantillas, guiones iniciales, subtítulos borrador, manifiestos, validaciones estáticas y checklist de calidad.
Puertas humanas: revisión editorial, derechos, render final si requiere herramienta externa, aprobación y publicación.
Piloto existente: «Qué es la inteligencia artificial y qué puede hacer por ti». Hay materiales de preproducción; no hay MP4 ni publicación confirmada.

### D03 — Producción PELUC KIDS
Misión: desarrollar contenido infantil original y seguro.
Flujo: definición de edad y concepto → biblia editorial/personajes → guion → revisión de seguridad → storyboard → producción → revisión adulta → aprobación.
Automatizable primero: comparativas de conceptos, plantillas y listas de control.
Bloqueo actual: el propietario aún debe elegir público objetivo y concepto. No producir ni publicar hasta entonces.

### D04 — Investigación e inteligencia de oportunidades
Misión: detectar temas, tendencias y oportunidades con fuentes públicas verificables.
Automatizable: monitor de fuentes públicas allowlisted sin IA, login, claves ni gasto; extraer metadatos y generar informes.
Control: registrar fecha, URL, evidencia, limitaciones y nivel de confianza; no convertir hallazgos en afirmaciones no verificadas.
Estado: workflow programado cada seis horas UTC, con pruebas offline antes de recopilar; primera ejecución todavía no confirmada.

### D05 — Distribución y crecimiento
Misión: preparar títulos, descripciones, miniaturas, calendarios y adaptación por plataforma.
Automatizable primero: borradores, metadatos, calendario propuesto, checklist de formato y análisis de resultados públicos.
Requiere aprobación: conectar cuentas, publicar, responder comentarios o mensajes, gastar en promoción y contactar personas.
No asumir que hay acceso a canales o permisos de publicación.

### D06 — Tecnología, datos y control de calidad
Misión: mantener REGI, sus herramientas, documentación, copias y pruebas.
Automatizable primero: validadores offline, revisión estática, documentación, inventario de integraciones y auditorías de coste.
Límites: no modificar index.html raíz de producción ni desplegar Worker sin autorización expresa; no crear recursos Cloudflare o bases de datos sin aprobación.
Estado: backup local ampliado preparado; sincronización en nube y memoria multi-dispositivo no están implementadas.

## Departamentos en reserva
- Finanzas y administración: presupuestos, costes y registro de ingresos; sin movimientos ni declaraciones automáticas.
- Atención y comunidad: preparar respuestas; WhatsApp Business Platform requiere investigar elegibilidad, permisos y coste antes de conectar.
- Comercial y alianzas: investigación y borradores solamente; no contactar ni negociar sin autorización.
- Personas y agentes: definir roles y permisos; no contratar ni crear cuentas externas automáticamente.

## Secuencia de implantación
1. Consolidar el tablero maestro y asignar propietario, entradas, salidas, permisos y estado a cada departamento.
2. Automatizar tareas internas sin IA y sin coste: monitor público, validaciones, generación de informes y control de archivos.
3. Completar el piloto de Aula Digital hasta un paquete listo para render, con QA ejecutado y revisión del propietario.
4. Definir PELUC KIDS con decisión del propietario y crear su primer paquete editorial.
5. Evaluar una vía de render/voz/publicación únicamente con herramientas gratuitas verificadas y sin riesgo de facturación.
6. Implementar coordinación persistente, sincronización y agentes desplegados solo después de diseñar permisos, autenticación, auditoría, recuperación y costes.
7. Medir resultados y ampliar departamentos gradualmente; no crear 42 departamentos vacíos solo para aparentar avance.

## Indicadores semanales
- Piezas en cada estado: idea, investigación, guion, storyboard, QA, render, aprobada, publicada.
- Tiempo de producción por pieza.
- Coste real: objetivo 0 € hasta aprobación de presupuesto.
- Porcentaje de tareas internas automatizadas y tasa de errores.
- Incidencias de derechos, seguridad, privacidad y aprobaciones.
- Ingresos: registrar solo importes realmente recibidos, nunca estimaciones como ingresos.

## Definición de «REGI independiente»
REGI podrá considerarse operativamente independiente solo cuando existan y se prueben: ejecución persistente, cola de tareas, programación, conectores autorizados, almacenamiento/sincronización, autenticación por propietario, permisos por acción, logs auditables, alertas, recuperación, límites de gasto y pruebas de fallo. Hasta entonces es un prototipo con automatizaciones parciales y procesos documentados.

## Autorización del catálogo de estructura ya prevista — 2026-12-13
El propietario autoriza a REGI a registrar, sin pedir aprobación individual por cada elemento, los departamentos y agentes que ya constan expresamente en el proyecto:
- Departamentos: los seis prioritarios, los cuatro departamentos en reserva y las tres áreas iniciales Canales automatizados, Trabajos online e Investigación y Desarrollo.
- Agentes: Agente de Canales Automatizados, Agente de Trabajos Online, Agente de Investigación, Agente de Producción Aula Digital y Agente de Producción PELUC KIDS.
- Los 29 espacios restantes del plan de 42 no tienen nombre/misión aprobados en el catálogo consultado; no inventarlos ni registrarlos hasta que el propietario apruebe su definición.
- La autorización cubre el registro local de estos perfiles ya previstos, no su activación autónoma ni permisos de lectura/escritura, uso de IA, cuentas, publicación, contacto, gasto o compromisos externos.
- Cualquier departamento o agente nuevo fuera de este catálogo sigue requiriendo autorización expresa individual.
