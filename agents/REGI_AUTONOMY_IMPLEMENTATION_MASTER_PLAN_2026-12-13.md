# REGI — Plan maestro de autonomía supervisada
Fecha: 2026-12-13
Estado: hoja de ruta técnica viva; no equivale a capacidades ya desplegadas.

## Objetivo
Construir REGI como sistema capaz de avanzar trabajo interno mientras el propietario no está conectado: investigar fuentes permitidas, descomponer objetivos, preparar contenido, ejecutar procesos digitales reversibles y dejar informes verificables. La autonomía se concede por capacidad y por riesgo, nunca por el mero hecho de registrar un agente.

## Límites permanentes
- El propietario conserva la decisión final.
- Sin compras, gastos, suscripciones, créditos, cargos, ni servicios con riesgo de facturación.
- Sin publicar, enviar mensajes, contactar personas/clientes, postularse a empleos, contratar, aceptar contratos/NDA, comprometer a la empresa o compartir datos externamente sin autorización expresa y específica.
- No solicitar ni almacenar contraseñas, OTP, claves API o tokens en informes, prompts o memoria exportable.
- Minimizar permisos; separar secretos de los datos de trabajo; auditar toda acción.
- Los agentes registrados no están activos por defecto. Un agente solo puede ejecutar tareas cuando su estado y permisos estén habilitados expresamente.
- No modificar el index.html raíz de producción; el trabajo de interfaz permanece en preview/v0835 salvo autorización posterior.

## Niveles de autonomía
| Nivel | Capacidades | Estado |
|---|---|---|
| A0 — Preparación | Analizar, redactar planes, generar borradores e informes internos | Parcialmente disponible |
| A1 — Ejecución interna | Ejecutar scripts locales/cloud de bajo riesgo, validar archivos, renderizar borradores y reintentar operaciones idempotentes | Parcial; limitado a workflows concretos |
| A2 — Coordinación | Descomponer objetivos, asignar a agentes activos, gestionar dependencias, checkpoints y recuperación | Motor/cola locales implementados; sin agentes ejecutores reales |
| A3 — Integraciones de solo lectura | Consultar servicios conectados con permisos mínimos, registrar resultados y alertas | Pendiente de conexión segura y pruebas |
| A4 — Acciones externas | Publicar, enviar, comprar, contratar, postularse o asumir compromisos | Siempre bloqueado por defecto; requiere autorización específica del propietario |

## Etapas de construcción y criterios de salida

### Etapa 1 — Gobierno, identidad y permisos
- Catálogo de acciones permitidas/prohibidas y matriz de permisos por agente.
- Identidad de propietario validada en backend; secretos nunca devueltos al navegador.
- Registro de auditoría con actor, acción, alcance, fecha, resultado y evidencia.
- Pruebas negativas: sin token, token incorrecto, permisos insuficientes, campos sensibles y replay.
- Criterio de salida: todas las rutas sensibles fallan de forma segura y pasan pruebas automatizadas.

Estado: base parcial existente (REGI_OWNER_TOKEN, bloqueo de campos sensibles en sync, reglas de aprobación); auditoría integral y pruebas de identidad aún por completar.

### Etapa 2 — Memoria y continuidad multi-dispositivo
- Diseñar almacenamiento duradero con revisiones, backups, restauración y conflictos.
- D1 solo después de comprobar el plan y facturación de Cloudflare; no activar Workers Paid ni recursos que puedan facturar.
- Probar sincronización con concurrencia, restauración y aislamiento por propietario.
- No sincronizar secretos, credenciales ni datos sensibles.
- Criterio de salida: lectura/escritura autenticada, recuperación de backup y prueba de coste/plan documentada.

Estado actualizado a 2026-12-15: D1 `regi-memory` y binding `REGI_DB` existen; el Worker ha completado una lectura autenticada real de `/api/sync/state` (HTTP 200). La escritura autenticada desde la interfaz, la prueba de conflicto/revisión, la restauración y la sincronización entre dos dispositivos siguen pendientes. No habilitar servicios de pago ni asumir coste cero sin revisar el plan y la facturación.

### Etapa 3 — Motor de trabajos en la nube
- Convertir objetivos aprobados en trabajos versionados con pasos, dependencias, checkpoints, heartbeats, timeouts, reintentos limitados y cancelación.
- Separar planificador, ejecutor y verificador; cada paso debe tener entradas/salidas tipadas.
- Idempotencia para evitar duplicados; bloqueo de concurrencia; cola de errores y recuperación tras interrupción.
- Los trabajos externos deben quedar bloqueados hasta autorización explícita.
- Criterio de salida: pruebas de caída, reanudación, duplicados, timeout, cancelación y evidencia.

Estado actualizado a 2026-12-15: existe un ejecutor cloud acotado con dos operaciones internas allowlisted (auditoría de departamentos y revisión estructural de la cola de contenido), ejecutadas en paralelo y con bitácora JSONL fsync. La ejecución verificada completó 2/2 tareas. No consume la cola local de tareas del usuario, no crea trabajos nuevos, no usa IA y no es una cola durable general; recuperación automática de tareas de negocio sigue pendiente.

### Etapa 4 — Agentes y coordinación real
- Definir perfiles por departamento, responsabilidades, herramientas permitidas, límites y criterios de calidad.
- Activar solo agentes del catálogo aprobado y con permisos mínimos; perfiles propuestos no se convierten en agentes por defecto.
- Enrutar trabajos según competencia y carga; exigir revisión cruzada para entregables importantes.
- Un agente no puede conceder permisos a otro ni elevar su propio nivel.
- Criterio de salida: pruebas de aislamiento, delegación, límites de permisos, supervisión y trazabilidad.

Estado actualizado a 2026-12-15: el catálogo declara 42 departamentos y 33 perfiles (5 existentes y 28 nuevos). Los 33 ya están identificados y auditados como `registered_not_active`. Los 28 nuevos tienen los nueve permisos explícitamente desactivados. En los cinco perfiles antiguos se verificaron seis permisos desactivados, pero su esquema original omitía `hire`, `commit` y `shareExternally`; esos campos se marcan como desconocidos/bloqueados. Se añadió una migración en la vista previa para completar esos tres campos con `false` al abrir la aplicación, y los perfiles creados en adelante incluyen el esquema completo. No se han activado agentes ejecutores reales.

### Etapa 5 — Producción digital
- Pipeline repetible para investigación, guion, storyboard, render, audio, subtítulos, QA y revisión del propietario.
- Validar licencias, derechos, precisión, seguridad infantil cuando aplique, duración, audio y formatos.
- Generar versiones y evidencias; nunca publicar por completar el pipeline.
- Criterio de salida: artefactos reproducibles, QA técnico y editorial, revisión del propietario y publicación separada.

Estado: 12 Shorts de Aula Digital renderizados con voz sintética eSpeak NG y subtítulos; son borradores no publicados. Calidad subjetiva de voz aún no evaluada. Piloto largo pendiente de render. PELUC KIDS requiere definir edad, concepto y personaje antes de producir.

### Etapa 6 — Integraciones seguras
- Primero lectura: correo, calendario, almacenamiento y métricas; scopes mínimos y registros de auditoría.
- Después preparar borradores; nunca enviar ni cambiar datos externos sin autorización.
- WhatsApp Business Platform requiere verificar elegibilidad, costes, plantillas y reglas; no usar automatizaciones no oficiales.
- Criterio de salida: conexión revocable, pruebas de permisos, manejo de errores y coste cero demostrado.

Estado: Gmail y Calendar conectores disponibles en ChatGPT, pero no integrados en el backend de REGI. WhatsApp Business instalado por el propietario; API oficial no conectada.

### Etapa 7 — Operación continua y alertas
- Scheduler con ventanas, límites de ejecución, deduplicación, pausas, mantenimiento y presupuesto duro de cero.
- Alertas solo ante urgencia, bloqueo, error repetido, decisión del propietario o cambio relevante.
- Panel de salud: última ejecución, siguiente ejecución, tareas, errores, artefactos y coste estimado/real.
- Criterio de salida: varias ejecuciones programadas verificadas, alertas probadas, límites de cuota y apagado de emergencia.

Estado actualizado a 2026-12-15: el dispatcher de los 42 departamentos está programado diariamente a las 06:17 UTC; el worker de investigación y revisión sigue ejecutando lotes acotados mediante GitHub Actions. En la última ejecución verificada revisó 24 guiones en 6 lotes, consultó 9 fuentes públicas (6 disponibles) y no renderizó ni publicó vídeos. Son workflows por lotes, no un agente general ni un servicio siempre activo.

### Etapa 8 — Seguridad operativa y recuperación
- Backups versionados, restore probado, rotación de credenciales, retención mínima y plan de incidentes.
- Botón de parada global y suspensión de workflows.
- Revisiones periódicas de dependencias, permisos, logs y facturación.
- Criterio de salida: simulacro de incidente y recuperación documentados.

Estado: backup/import local y controles parciales; recuperación cloud y parada global aún pendientes.

## Próxima secuencia técnica
1. Verificar los últimos workflows y artefactos de producción; revisar audio y sincronía con comprobaciones técnicas.
2. Añadir QA automatizado de MP4: resolución, duración, presencia de pista de audio, volumen no nulo, subtítulos y consistencia del manifiesto.
3. Preparar piloto largo de Aula Digital como borrador no publicado.
4. Completar auditoría de permisos y trazabilidad del worker.
5. Completar auditoría de los cinco perfiles existentes y documentar sus identidades, roles y permisos reales; no activarlos por inferencia.
6. Probar escritura autenticada de una categoría no sensible en D1, con confirmación visible, control de revisión y restauración; después validar sincronización en dos dispositivos.
7. Verificar plan y facturación de Cloudflare antes de ampliar uso; detenerse ante cualquier coste o cuota incierta.
8. Diseñar una cola cloud durable separada del ejecutor de auditoría, con tareas tipadas, checkpoints, idempotencia, cancelación y pruebas de recuperación.

## Definición honesta de “REGI autónoma”
REGI estará preparada para trabajo supervisado en ausencia del propietario cuando las etapas 1–5 y 7–8 superen sus criterios de salida y existan ejecuciones programadas verificadas. Aun entonces, las acciones externas de nivel A4 seguirán necesitando autorización específica. ChatGPT no permanece trabajando por sí mismo al terminar una conversación; la continuidad debe venir de workflows/servicios desplegados y comprobables.
