# REGI / PELUC GLOBAL GROUP — Memoria maestra del proyecto

**Actualizado:** 2026-12-21  
**Propósito:** consolidar decisiones y hechos importantes de las conversaciones del proyecto para evitar perder continuidad. Este documento es un resumen operativo, no una transcripción literal de todos los chats.

## 1. Identidad y objetivo
- Nombre actual del asistente/proyecto: **REGI** (antes JARVIS / JARVIS Mobile).
- Organización: **PELUC GLOBAL GROUP**, con catálogo de 42 departamentos.
- REGI debe coordinar investigación, planificación, producción, revisión y tareas internas; debe poder utilizarse desde PC y móvil.
- Objetivo prioritario: empezar a generar ingresos mediante sistemas digitales automatizados, sin inversión inicial, no depender de microtareas manuales.
- Primer proyecto de ingresos priorizado: **Canales automatizados → Aula Digital / Educación y tutoriales**.
- PELUC KIDS permanece en preparación y bloqueado hasta que el propietario defina público, concepto y criterios de seguridad.

## 2. Decisiones permanentes del propietario
- El propietario conserva siempre la decisión final.
- Presupuesto inicial y preferencia de coste: **0 €**. No habilitar facturación, servicios de pago ni compromisos que puedan generar cargos.
- No gastar, comprar, contratar, crear cuentas, solicitar trabajos, publicar, contactar a terceros, enviar mensajes externos, aceptar compromisos ni compartir datos externamente sin aprobación específica del propietario.
- No revelar ni pedir claves, tokens o credenciales en conversaciones. Los secretos deben permanecer en sus gestores.
- Los permisos de gasto, publicación, contacto, contratación, compromisos y difusión externa permanecen desactivados por defecto.
- Los resultados de investigación y aprendizaje se guardan como evidencia pendiente de revisión; no se convierten en reglas, entrenamiento o cambios de código automáticamente.
- Excluir de la prioridad operativa el departamento de microtareas/Trabajos Online manuales. No asignarle ciclos de trabajo productivo ni activarlo. La investigación informativa sobre oportunidades automatizadas puede continuar sin ejecutar microtareas.

## 3. Preferencias y contexto práctico
- El propietario habla español; los flujos y explicaciones para él deben estar en español.
- El alcance de investigación de oportunidades puede ser internacional, pero debe distinguirse lo que realmente está disponible para residentes en España.
- El propietario dispone de ordenador Windows y móvil.
- Tiene formación FP y soldadura, e interés en informática e IA.
- Tiene cuenta PayPal; la verificación bancaria se comentó como pendiente en conversaciones anteriores, por lo que no asumir que sigue pendiente ni que está completada sin comprobarlo.
- Evitar que el propietario tenga que realizar microtrabajos manuales. Priorizar canales automatizados, productos digitales y flujos repetibles de contenido.

## 4. Historia técnica resumida
- Primeras versiones JARVIS v0.2–v0.7: prototipo local; memoria, decisiones, departamentos, agentes y tareas locales; voz básica; IA, nube y coordinación real todavía no conectadas.
- Evolución posterior: REGI UI v0.8.x, con páginas de Hablar, Resultados, Conexiones, Mi acceso, Gobierno, Evolución, Diagnóstico y Conocimiento.
- Repositorio GitHub: `pelucglobal-tech/jarvis-mobile`.
- Infraestructura: Cloudflare Worker `regi-api`, base D1, GitHub Actions y GitHub Pages.
- Proyecto Google Cloud: `REGI-PELUC-GLOBAL-GROUP`; ID `regi-peluc-global-group`.
- GitHub Pages y Worker han tenido despliegues satisfactorios; verificar cada nuevo despliegue antes de declararlo publicado.
- REGI conserva memoria D1 privada con autenticación de propietario. La lectura autenticada se verificó; escritura desde interfaz y sincronización real entre dispositivos no deben darse por completadas sin pruebas específicas.
- El usuario instaló ChatGPT Desktop y confirmó acceso desde PC; REGI es una aplicación web/repositorio aparte, no se integra automáticamente en el historial de ChatGPT.

## 4.1 Rendimiento y QA de la sede 3D (24 diciembre 2026)
- La escena `preview/v0835/regi-tower-3d.js` ya limita el render a aproximadamente 30 FPS, reduce el pixel ratio en móvil, desactiva sombras en tiempo real, pausa fuera de pantalla y respeta la preferencia de movimiento reducido.
- Se añadió `cloudflare/test-regi-tower-3d.mjs` para proteger estas características con pruebas de regresión y se amplió `regi-development-qa.yml` para ejecutar la suite cuando cambie la escena o sus pruebas.
- Commits: prueba `02e3237321832772a0e0aeb22712a83c4d4832e5`; filtro QA `55a820aec00863736f9840172ee083b6f5608289` (actualización posterior de ambos filtros push/PR en curso).
- No se ha modificado la geometría ni se afirma una mejora visual/rendimiento medida en dispositivo; requiere prueba real en Android y PC.
 
## 5. Agentes y departamentos: estado real
- El catálogo contiene 42 departamentos y 66 perfiles declarados (61 perfiles nuevos y 5 perfiles existentes), según el roster y las auditorías disponibles.
- El último análisis de cobertura de handlers identificó 61 perfiles nuevos, 55 con handlers internos y 6 que requieren decisión del propietario. Esto **no significa 55 agentes autónomos activos**.
- Cuatro roles internos —coordinator, researcher, content y quality— han superado pruebas de humo de producción en modo `offline_rules`, con persistencia D1.
- El ejecutor interno admite una lista cerrada de tareas, concurrencia limitada, journal y controles fail-closed. No equivale a autonomía general.
- Los perfiles nuevos siguen declarados `registered_not_active`; no se han concedido permisos de IA ni permisos externos por el simple hecho de registrarlos.
- La auditoría del dispatcher comprueba los 42 departamentos y genera un informe. Es de solo lectura y no activa agentes ni concede permisos.
- La activación segura debe ser por capas: primero auditoría y borradores internos, después tareas internas limitadas con stop/control y revisión; nunca habilitar acciones externas o gasto de forma implícita.
- El departamento de microtareas manuales queda excluido.

## 6. Ciclos automáticos y límites de continuidad
- GitHub Actions ejecuta trabajos programados, no un proceso persistente 24/7. Los horarios pueden retrasarse y las ejecuciones tienen límites de duración.
- El dispatcher de 42 departamentos ejecuta auditoría, worker interno supervisado y ejecutor limitado; no debe describirse como una plantilla de agentes conversacionales autónomos.
- Cambio preparado en esta rama: aumentar el ciclo supervisado del dispatcher de una vez al día a cada seis horas (minuto 17 UTC), manteniendo tareas internas y controles existentes. No ejecuta acciones externas ni concede permisos.
- Las fuentes públicas pueden consultarse y conservarse como evidencia fechada; la revisión y aprobación siguen siendo necesarias.

## 7. Gemini / IA
- El Worker admite Gemini como único proveedor previsto y bloquea rutas a proveedores con posible coste.
- Modelo configurado por defecto: `gemini-3.8-flash`; fallback: `gemini-3.5-flash-lite`.
- La ejecución Gemini de agentes requiere simultáneamente `REGI_AGENT_EXECUTION_ENABLED=true` y `REGI_ZERO_COST_CONFIRMED=true`, además de `GEMINI_API_KEY`.
- La configuración de una clave no demuestra cuota gratuita, disponibilidad ni respuesta del modelo.
- No activar esas variables hasta confirmar en Google AI Studio que el proyecto tiene cuota gratuita real para el modelo. Si no está confirmado, permanecer en `offline_rules`; no habilitar billing ni introducir tarjeta.
- El modo offline es determinista y no equivale a un modelo generativo.

## 8. Aula Digital e ingresos
- Aula Digital es el primer canal priorizado: educación y tutoriales en español.
- Se han preparado lotes de 24 Shorts y materiales de guion, subtítulos, render y QA. Los MP4 generados son borradores, no contenido aprobado para publicar.
- El control editorial/derechos bloquea la publicación mientras falten verificación de hechos, licencias y revisión humana. Los subtítulos multilingües requieren revisión competente.
- No se ha demostrado monetización ni ingresos. No prometer resultados ni publicar automáticamente.
- Próximos hitos: verificar fuentes y derechos; completar revisión audiovisual y locución; elegir plataforma y configurar cuentas solo con aprobación; preparar metadatos y calendario; publicar únicamente con autorización específica.

## 9. Hitos recientes verificados (21-12-2026)
- PR #123: auditoría de cobertura de handlers integrada; 28/28 tareas internas allowlisted ejecutadas en el ciclo de CI, sin acciones externas.
- PR #124: ajuste del modelo Gemini y pruebas; despliegue Cloudflare Worker correcto; D1 revision 27; cuatro roles offline superaron smoke tests.
- PR #125: preflight editorial limita lecturas al repositorio y bloquea symlinks externos; pruebas específicas correctas.
- PR #126: interfaz distingue «clave Gemini configurada» de «conexión autenticada».
- PR #127: documentación aclara diferencia entre perfiles registrados, handlers y agentes autónomos.
- PR #128: conocimientos sincronizados se marcan `pending_review` por defecto; no se autoaplican.
- PR #129: informe de cobertura actualizado con cifras verificadas.
- Commit main más reciente conocido antes de esta rama: `bd70c848cf7db0344855bbbbed7d549de0d57d20`; GitHub Pages deployment run 50916125102 terminó `success`.

## 10. Pendientes prioritarios
1. Confirmar cuota gratuita Gemini en AI Studio sin activar billing; si no existe, conservar modo offline.
2. Probar escritura autenticada de memoria desde interfaz y sincronización entre PC y móvil.
3. Completar revisión humana de los lotes de Aula Digital: hechos, derechos, voz, audio, vídeo y subtítulos.
4. Completar el inventario de permisos de los cinco perfiles históricos cuyo esquema antiguo no declara todos los permisos.
5. Diseñar activación por departamento con matriz de tareas permitidas, límites, stop switch, logs y pruebas de coste cero; excluir microtareas.
6. Activar únicamente procesos internos de los departamentos que tengan handler probado y controles aprobados; no marcar perfiles como autónomos sin evidencia de ejecución real.
7. Terminar diagnóstico de voz, conexión Gemini y disponibilidad real de REGI desde móvil/PC.
8. Después: integración de WhatsApp, oficina 3D y nuevas fuentes, siempre bajo aprobación y sin coste no autorizado.

## 11. Hitos técnicos añadidos (24-12-2026)

- La torre 3D se ha trasladado desde Inicio a la vista independiente **Sede 3D**, para que la experiencia arquitectónica pertenezca a la sede y no a la portada.
- Se corrigió el renderizado en blanco de REGI Tower: orden de inicialización de materiales, refresco del renderer al abrir Sede 3D y reanudación del bucle de render al hacerse visible la pestaña.
- La torre incorpora controles de cámara por zonas (vista general, planta principal, mezzanine, corona, investigación, estrategia, producción e innovación), además de controles Orbit para explorar el modelo.
- El modelo arquitectónico usa materiales y texturas generados localmente y reduce densidad de elementos en pantallas móviles; no requiere un servicio de texturas de pago.
- Se añadió comprobación de sintaxis del módulo 3D y una prueba de regresión de arranque e integración de torre/sincronización. En el commit de CI más reciente inspeccionado (201b7dbd905463f7eafc064c4fe0b377cf39d2a2), las pruebas **REGI Task Queue Tests** y **REGI - Cloud Sync Client Safety Tests** finalizaron correctamente.
- La corrección del renderizado está integrada en el repositorio. La confirmación de un despliegue de producción específico de esa corrección debe comprobarse por separado antes de afirmarlo.

## 12. Operación supervisada verificada (24-12-2026)

- El workflow `REGI - Supervised Cloud Worker` (run 51562343221) terminó `success` el 24-12-2026 a las 10:08 UTC. Pasaron todas las pruebas de seguridad y se ejecutaron: monitor de fuentes públicas (7/9 fuentes disponibles), memoria de aprendizaje supervisado (7 evidencias candidatas; 7 duplicados omitidos; 0 aplicadas automáticamente; D1 revision 28; 0 llamadas a proveedores), worker de producción (24 guiones comprobados en 6 lotes; 24/24 estructuralmente completos), ejecutor interno (28/28 tareas internas completadas) y ciclo de Aula Digital (16/16 ejecuciones locales por Short; persistencia D1 verificada; 0 llamadas a proveedores). Artefacto `regi-background-work-51562343221`, retención hasta 31-12-2026.
- El workflow `REGI - 42 Department Dispatcher` (run 51561839178) terminó `success` el 24-12-2026 a las 10:05 UTC. Comprobó 42/42 departamentos y 66 perfiles; los 66 perfiles siguen inactivos. Clasificación: 12 existing_pipeline, 7 scheduled_audit, 16 manual_review, 3 integration_pending, 2 blocked_owner_decision, 1 blocked_owner_approval y 1 blocked_integration. Esta auditoría no activa perfiles ni concede permisos.
- El despliegue de GitHub Pages del commit `d3f540f58c409a8b015d3d0128b07b6765b09d1d` terminó `success` (run 51562220370).
- El ciclo automático del Worker se mantiene separado del ciclo de GitHub Actions. Los workflows ejecutan tareas por intervalos y terminan; no constituyen procesos autónomos permanentes 24/7.
- El modo de conversación local de REGI está diseñado para funcionar sin llamadas externas, pero las respuestas son reglas deterministas, no un modelo generativo. La conversación con Gemini continúa bloqueada hasta confirmar cuota gratuita real; no activar billing.

## 11. Regla para futuras conversaciones
Antes de modificar el proyecto, consultar este documento y el estado actual de GitHub/Cloudflare. Separar siempre:
- **Implementado y probado**
- **Programado pero sujeto a retrasos**
- **Preparado como borrador**
- **Pendiente de integración**
- **Bloqueado por revisión o autorización**
Nunca convertir una intención, perfil registrado, API key o workflow programado en una afirmación de autonomía real.

## Actualización verificada — 22/12/2026

- Nuevo dossier de fuentes primarias de Aula Digital: `research/REGI_AULA_DIGITAL_PILOT_SOURCE_DOSSIER_2026-12-22.md`. Usa Comisión Europea, AEPD y NIST para delimitar afirmaciones de los tres vídeos.
- Guion del piloto 01 alineado con su hoja audiovisual maestra (“Qué es la inteligencia artificial”); pilotos 02 y 03 siguen privacidad y verificación de respuestas.
- QA de los tres productos digitales: workflow 50993147878 success; 5/5 pruebas; se generó ZIP de revisión temporal de 16.493 bytes, sin precio, tienda, ventas o publicación.
- Dispatcher workflow 50993147055 success: worker de borradores, ejecutor de 28 tareas y auditoría de 42 departamentos completados.
- Se añadieron fuentes HTML oficiales de Comisión Europea, AEPD y NIST a la lista permitida del monitor de fuentes públicas. Workflow supervisado 50993271782 y tests de cola 50993271868 pendientes al cierre de esta actualización.
- El ciclo de memoria de aprendizaje mantiene la evidencia como pendiente de revisión; no aplica fuentes como reglas ni modifica código automáticamente.
- Pages del commit 1c5db57 estaba en cola (run 50993269018); no declarar ese despliegue completado hasta comprobarlo.
- Todas las acciones realizadas siguen siendo internas, sin coste, sin publicar, sin abrir cuentas, sin compras ni contactos externos.

### Resultado adicional de ejecución — 22/12/2026

- REGI - Supervised Cloud Worker run `50993271782`: **success**.
- Monitor de fuentes permitió consultar 9/9 URLs públicas HTTPS de la allowlist; memoria privada D1 incorporó 3 evidencias nuevas y omitió 6 duplicados. Revisión D1 subió a revision 28.
- Todas las nuevas evidencias quedan en `pending_review`, `reviewRequired=true`, `autoApplied=false`; no se auto-aplican a reglas o instrucciones.
- Ejecutor acotado: 28/28 tareas internas completadas.
- Ciclo Aula Digital supervisado: 16/16 roles locales por Short completados; D1 persistence verificada; 0 llamadas a proveedores IA y 0 acciones externas.
- Informe temporal de este ciclo: https://github.com/pelucglobal-tech/jarvis-mobile/actions/runs/50993271782/artifacts/17519552775 (retención de GitHub).
- Task Queue Tests run `50993271868` aún no había terminado la suite Python de seguridad del monitor en la última comprobación; no asumir éxito global hasta confirmar.


## Recuerdo consolidado de conversaciones y decisiones — 22/12/2026

Este bloque reúne los acuerdos que deben conservarse entre conversaciones. No es una transcripción literal de todos los chats; es una memoria operativa de decisiones, hitos y pendientes contrastados.

### Origen y evolución
- 02/12/2026: se definió JARVIS v1.0 como asistente integral para Android, con arquitectura Personal/Business, PELUC CORE, NEXUS, gestor de tareas, memoria, proyectos, informes y módulo de autorizaciones. El propietario aceptó que el asistente hiciera el trabajo técnico, con 0 € iniciales y sin gastos ni publicaciones sin autorización.
- 03/12/2026: se confirmó el prototipo JARVIS v0.2 como local, con tareas y comandos básicos, pero sin IA, Drive, sincronización multidispositivo ni coordinación real. Se guardó la tarea de preparar los planes de Canales Automatizados y Trabajos Online con 0 € y sin publicaciones ni gastos.
- Evolución posterior: JARVIS pasó a llamarse REGI. Se desarrolló la interfaz REGI v0.8.x, con Hablar, Resultados, Conexiones, Mi acceso, Gobierno, Evolución, Diagnóstico y Conocimiento. El usuario instaló ChatGPT Desktop y confirmó acceso desde PC además del móvil; REGI sigue siendo una aplicación/repositorio separado del historial de ChatGPT.
- Infraestructura que se ha ido preparando: GitHub `pelucglobal-tech/jarvis-mobile`, GitHub Pages, Cloudflare Worker `regi-api`, D1 y proyecto Google Cloud `REGI-PELUC-GLOBAL-GROUP`. La presencia de un proyecto o clave no demuestra cuota gratuita, conexión autenticada ni sincronización completa.

### Objetivo empresarial y prioridades
- PELUC GLOBAL GROUP tiene un catálogo de 42 departamentos; PELUC KIDS permanece en preparación y bloqueado hasta definir público, concepto y criterios de seguridad.
- Prioridad del propietario: empezar a generar ingresos con sistemas digitales automatizados, sin inversión inicial, no depender de microtareas que exijan trabajo manual del propietario.
- Primer canal elegido: Canales automatizados → Aula Digital / Educación y tutoriales, con contenido original en español.
- D12 Canales automatizados y D14 Investigación y Desarrollo son las prioridades estratégicas inmediatas. D04 apoya investigación de fuentes públicas verificables.
- D13 Trabajos online/microtareas manuales queda excluido de la prioridad productiva y no debe recibir agentes activos, tareas ni ciclos de microtrabajo. Su registro se conserva solo para no perder la estructura histórica.
- Alcance de oportunidades: internacional, pero debe distinguirse la disponibilidad real para residentes en España. El propietario habla español; los flujos destinados a él deben estar en español.

### Gobierno y autorizaciones permanentes
- El propietario conserva la decisión final. Presupuesto inicial: 0 €.
- No gastar, comprar, contratar, abrir cuentas, solicitar trabajos, publicar, contactar a terceros, enviar mensajes externos, aceptar compromisos ni compartir datos externamente sin aprobación específica.
- No habilitar facturación, tarjetas, servicios de pago o cuotas inciertas. No pedir ni pegar claves/API tokens en el chat; los secretos permanecen en sus gestores.
- La autorización actual para activar departamentos y agentes se interpreta como permiso para preparar y ejecutar únicamente trabajo interno, acotado, verificable y sin coste. No elimina las puertas separadas de aprobación para IA externa, edición de datos, cuentas, publicación, contacto, contratación, gasto o compromisos.
- No marcar un perfil como agente autónomo por aparecer en un catálogo o tener un handler. Diferenciar perfil registrado, handler implementado, pipeline programado, agente realmente ejecutado y servicio persistente.
- Aprendizaje: guardar evidencia fechada como `pending_review`; no autoaplicar reglas, autoentrenar ni modificar código de forma autónoma sin revisión.

### Departamentos, agentes y automatización
- Catálogo actual: 42 departamentos y 66 perfiles (61 nuevos y 5 perfiles históricos). Los perfiles del catálogo siguen declarados `registered_not_active`; no son 66 agentes autónomos activos.
- La cobertura histórica de handlers identificó aproximadamente 55 perfiles con funciones internas acotadas y 6 que requieren decisión del propietario. Algunos departamentos requieren integración, revisión humana o definición adicional; otros están bloqueados por seguridad o aprobación.
- El dispatcher `.github/workflows/regi-42-department-dispatcher.yml` se ejecuta cada seis horas (minuto 17 UTC), además de push/manual/PR. Ejecuta auditoría de 42 departamentos, worker supervisado de borradores y ejecutor interno de 28 tareas permitidas. Son jobs finitos de GitHub Actions, no un servicio persistente 24/7.
- Cuatro roles internos (coordinator, researcher, content y quality) han superado pruebas en modo `offline_rules`. El ejecutor acotado usa lista permitida, concurrencia máxima 3, journal y controles fail-closed.
- La activación segura debe ser por capacidades: auditoría, investigación pública permitida, preparación de borradores y QA interno primero; revisión humana y aprobación para cualquier acción externa. Los departamentos con integraciones ausentes, seguridad infantil, cuentas externas o dependencias no resueltas no deben fingir estar activos.
- D13 se ha cambiado en el registro de automatización a `manual_review` con trigger `disabled_by_owner_priority`, handler `excluded_manual_microtasks` y exclusión explícita de microtrabajos manuales. La investigación general de monetización automatizada permanece en D04/D12/D14.

### Aula Digital y productos
- Primer hito editorial: tres vídeos piloto distintos y demostrativos antes de ampliar el lote de 24 Shorts.
- Piloto 01: qué es la inteligencia artificial; piloto 02: privacidad y datos; piloto 03: verificación de respuestas de IA.
- Requisitos antes de publicar: fuentes primarias y fecha por afirmación, revisión factual, locución española, subtítulos revisados por hablante competente, reproducción completa del MP4 en móvil, audio/legibilidad, licencias y aprobación específica del propietario.
- Los renders y subtítulos generados hasta ahora son borradores/QA técnico; no equivalen a revisión humana, licencia comprobada ni contenido listo para publicar.
- Tres productos digitales revisados internamente: kit de 25 plantillas IA, calendario editorial de 30 días y kit de 20 procesos para pequeños negocios. No tienen precio aprobado, tienda, cobros, ventas ni distribución pública.

### Aprendizaje y estado técnico verificado a 22/12/2026
- Dossier de fuentes primarias creado en `research/REGI_AULA_DIGITAL_PILOT_SOURCE_DOSSIER_2026-12-22.md`, con Comisión Europea, AEPD y NIST.
- Lista de fuentes públicas permitidas ampliada en `scripts/regi_safe_source_research.py`; HTTPS, lista fija, extractos breves, sin login ni llamadas a IA.
- Ciclo supervisado GitHub Actions run 50993271782: success; 9/9 fuentes consultadas, 3 evidencias nuevas persistidas en D1, 6 duplicados omitidos, revisión requerida, autoaplicación false, 0 llamadas a proveedores IA y 0 acciones externas. D1 revision 28.
- Ejecutor acotado: 28/28 tareas internas completadas; ciclo Aula Digital: 16/16 roles locales por Short; persistencia D1 verificada.
- QA de productos digitales run 50993147878: success, 5/5 pruebas; paquete temporal de borradores, no publicado.
- Dispatcher run 50993147055: success; worker de borradores, ejecutor acotado y auditoría de departamentos completados.
- Tests de cola run 50993271868: success.
- GitHub Pages para commit `54e9a561d2b9bc9ce71bc3e5f0343d0c3859ca68`: run 50993388148 success. La versión correspondiente quedó desplegada.
- Gemini: modelo configurado `gemini-3.8-flash` con fallback `gemini-3.5-flash-lite`; no activar ejecución hasta verificar cuota gratuita real en AI Studio. No habilitar billing. Si no está verificado, mantener `offline_rules`.
- Pendiente técnico: escritura autenticada de memoria desde interfaz y sincronización real PC/móvil deben probarse antes de declararlas completadas.

### Pendientes de mayor prioridad
1. Implementar una matriz de activación interna por departamento/perfil que distinga `internal_only`, `manual_review`, `integration_pending` y `owner_blocked`, con pruebas y exclusión explícita D13.
2. Ejecutar solo handlers internos existentes y probados; resolver los seis perfiles/dependencias que requieren decisión o integración sin conceder permisos externos.
3. Completar revisión humana de los tres pilotos: fuentes, derechos, voz, audio, vídeo y subtítulos; después preparar un primer producto/activo descargable de Aula Digital para revisión, sin tienda ni publicación.
4. Verificar cuota gratuita de Gemini en AI Studio sin activar facturación; conservar modo offline mientras no esté acreditada.
5. Probar escritura autenticada de memoria y sincronización PC/móvil.
6. Completar el inventario de permisos de perfiles históricos con esquemas incompletos.
7. Mantener el dispatcher de seis horas y revisar logs/artefactos; no describirlo como trabajo 24/7 persistente.
8. WhatsApp, oficina 3D, conexiones sociales, métricas externas y publicación quedan para fases posteriores con integración y autorización específicas.

### Regla de continuidad
Al empezar una nueva sesión, leer esta memoria maestra, el registro de automatización y el estado actual de GitHub. Presentar al propietario únicamente hechos verificados, tareas terminadas, bloqueos y el siguiente resultado concreto. No pedirle repetir decisiones ya registradas.


### Ejecución posterior a la exclusión D13 — 22/12/2026 06:48 UTC
- Se actualizó el registro `governance/REGI_DEPARTMENT_AUTOMATION_REGISTRY_V1.json`: D13 queda en `manual_review`, trigger `disabled_by_owner_priority`, handler `excluded_manual_microtasks`; no se asignan microtareas ni agentes productivos a ese departamento. Commit: `9c99ce7787da09e5585ca8c4438b49004cc31b18`.
- El push inició los workflows 50993721446 (dispatcher) y 50993721682 (supervised worker); ambos terminaron con todos sus jobs principales en **success**.
- Dispatcher: auditoría de 42 departamentos y ejecución interna acotada; el ejecutor confirmó **28/28 tareas internas completadas**. Pruebas incluyeron rechazo explícito de microtareas (`test_microtasks_rejected`) y enrutamiento de Aula Digital a revisión del propietario.
- Worker supervisado: 7/9 fuentes consultadas; 7 evidencias candidatas, 0 nuevas persistidas y 7 duplicados omitidos; D1 revision 28; `reviewRequired=true`, `autoApplied=false`, 0 llamadas a proveedores IA y 0 acciones externas. Aula Digital completó 16/16 roles locales por Short.
- Artefactos temporales del dispatcher disponibles: informe de 42 departamentos (run 50993721446), resumen de ejecución interna y reporte del worker; retención de 7/14 días según artefacto.
- Esta ejecución demuestra auditoría y procesos internos supervisados, no activación de 66 agentes autónomos ni trabajo persistente 24/7. Los perfiles permanecen `registered_not_active` hasta que exista una matriz de capacidades internas, handlers comprobados y controles por perfil.


### Activación supervisada reforzada y conversación REGI — 22/12/2026 06:53 UTC
- Se actualizó el prompt base de REGI en `cloudflare/worker.js` para incorporar las prioridades del propietario: español, presupuesto 0 €, ingresos digitales automatizados, Aula Digital, exclusión de microtareas manuales, distinción entre perfiles registrados/procesos programados/agentes ejecutables y tratamiento de evidencia pendiente como no aprobada. Commit: `fadf2b5a1d661afacfe1b27e19dcb63a2412dde7`.
- El dispatcher de departamentos cambió su calendario de cada seis horas a **cada hora** (`17 * * * *`). Commit: `40be68cc4f1c1a0742d1b98cd72388b5353f8243`.
- El worker supervisado de investigación y aprendizaje público cambió de cada seis horas a **cada hora** (`23 * * * *`). Commit: `716231b844e19f77b5de3d1350ee55fcf05f9eb4`. Son ciclos programados finitos, no un proceso persistente 24/7.
- Se reforzó `.github/workflows/deploy-regi-worker.yml` para verificar en producción la ejecución coordinada del equipo de cuatro roles internos y su persistencia D1. Commit: `6fbc3e447e7ead68445d81b897d35c6433287741`.
- Deploy REGI API run 50994490866: **success**. GitHub Pages run 50994489537: **success**. El Worker se desplegó y la API respondió a smoke tests; lectura autenticada D1 y presencia de clave Gemini verificadas sin realizar inferencia de IA.
- Smoke tests de producción: coordinator, researcher, content y quality ejecutaron borradores internos deterministas y se persistieron en D1; posteriormente el endpoint `/api/agents/team-run` ejecutó los cuatro roles en una tarea interna y guardó los cuatro resultados en D1. Resultado: modo `offline_rules`, proveedor local, 0 llamadas a proveedores, 0 acciones externas. La verificación coordinada aparece en el run 50994490866.
- Los flujos de investigación y dispatcher activados por los nuevos commits terminaron en success. Último ciclo de aprendizaje: 8/9 fuentes consultadas, 8 candidatas, 0 nuevas evidencias porque las 8 eran duplicadas; D1 revision 28, revisión requerida, autoaplicación false, 0 llamadas a proveedores y 0 acciones externas.
- Estado de conversación: la interfaz v0.8.38 ya contiene el envío de mensajes al endpoint autenticado `/api/ai/chat`, respuesta de voz del navegador y autenticación temporal. El secreto `REGI_OWNER_TOKEN` se configura y valida en el servidor; por seguridad el propietario debe introducirlo en la pestaña de REGI tras abrirla, no se guarda en localStorage. La presencia de `GEMINI_API_KEY` y la autenticación están verificadas; no se hizo una llamada de inferencia real porque no se ha verificado la cuota gratuita disponible en este momento. No activar facturación ni asumir que la llamada será gratuita.
- El panel de tareas ya contiene la consola de cola persistente en D1: permite guardar una tarea interna y ejecutar un agente individual o el equipo de cuatro roles en modo offline_rules. No es un conjunto de 66 agentes autónomos.
- Regla operativa: los perfiles de catálogo permanecen `registered_not_active` hasta que exista una capacidad real por perfil. Los cuatro roles internos están disponibles y probados; no activar en bloque los 66 perfiles ni cambiar sus estados para simular autonomía. D13 microtareas permanece excluido.


### Mapa de colaboración transversal añadido — 24/12/2026
- Se añadió `scripts/regi_cross_department_collaboration.py` y su suite `scripts/test_regi_cross_department_collaboration.py`.
- Define seis equipos de trabajo transversales: Aula Digital; investigación y oportunidades; plataforma y fiabilidad; gobierno y recursos; audiencia y distribución; aprendizaje interno.
- El mapa relaciona 39 departamentos con uno o más equipos, mantiene 8 departamentos con puertas de revisión/validación del propietario y excluye expresamente D13 (microtareas). D03 y D21 permanecen bloqueados por las decisiones y salvaguardas de contenido infantil.
- Se incorporó al workflow horario `.github/workflows/regi-42-department-dispatcher.yml`: ejecuta pruebas del mapa y genera `output/regi-cross-department-collaboration.json` como artefacto junto al informe de departamentos.
- Commits: `2603d148c2e961dfc06b5d9641dfbea412aa4a05` (script), `80461065b84ea587d426e7a29b7244fb13108961` (tests iniciales), `ecdead19d3085dcc52537ede065e789f20a28a4a` (ajuste de cobertura esperada), `4f0d82ac9b7373bc0dd1b52c020e71066adc4db7` (integración en workflow).
- Este cambio crea coordinación y visibilidad compartida, no concede permisos, no activa los 66 perfiles y no convierte el mapa en ejecución autónoma. Los handlers internos existentes siguen siendo el único trabajo ejecutable; 0 llamadas a IA externa, 0 acciones externas y 0 €.
- La primera ejecución del nuevo job y sus pruebas queda pendiente de confirmación en GitHub Actions; no declarar el mapa validado en CI hasta ver el resultado.


### Corrección de CI del mapa transversal — 24/12/2026 13:27 UTC
- La primera ejecución del dispatcher con el mapa (run `51594503773`) detectó un error de validación de tipo: `OWNER_GATED` es un diccionario y la comprobación intentaba usar `issubset` directamente. El fallo quedó localizado en las pruebas del mapa; los otros dos jobs del dispatcher (worker de contenido y ejecutor interno) terminaron en success.
- Se corrigió la comprobación a partir del conjunto de claves del diccionario en commit `c49d02a8011276f9de14c8625d692b130c497b09` y se añadieron ambos archivos del mapa a los filtros push del workflow en commit `4d0355d1b32ba02fa15ff240ff3eccd016283a9d`.
- Nueva ejecución del dispatcher run `51594623883` quedó en estado `queued` al registrar esta nota. Pendiente comprobar resultado y corregir cualquier fallo adicional antes de dar el mapa por validado.


### Validación CI completada del mapa transversal — 24/12/2026 13:27 UTC
- Dispatcher run `51594623883`: **success** en los tres jobs: auditoría y mapa, ejecutor interno acotado y worker de Aula Digital.
- Las pruebas del dispatcher y del mapa transversal pasaron; el paso `Build cross-department collaboration map` terminó correctamente y el artefacto `regi-42-department-report-51594623883` se guardó con el JSON del mapa junto al informe de 42 departamentos (retención hasta 31/12/2026).
- La suite confirmó 42 departamentos comprobados, 39 vinculados a seis equipos, 8 puertas de revisión (algunas se superponen con equipos), D13 excluido y cero perfiles activados/permisos cambiados/acciones externas/gasto.
- Los otros jobs del mismo ciclo terminaron también en success; esto mantiene las 28 tareas internas existentes y la producción/revisión interna de Aula Digital dentro de los límites ya definidos. No significa que los 66 perfiles estén activos ni que haya ejecución persistente 24/7.
- Run verificado: https://github.com/pelucglobal-tech/jarvis-mobile/actions/runs/51594623883


### Avance operativo y Aula Digital — 24/12/2026 13:33–13:35 UTC
- API health verificada por workflow run `51592606771`: REGI API v0.5.1, D1 configurada, autenticación del propietario configurada, secreto Gemini presente y modo `offline_rules`. La presencia de la clave no confirma cuota gratuita. No activar Gemini ni facturación.
- Worker supervisado run `51595464718` terminó en success. En su artefacto `regi-background-work-51595464718`: el monitor recogió 9 evidencias candidatas de fuentes públicas; 2 nuevas se persistieron como pendientes de revisión, 7 duplicados se omitieron, revisión requerida, ninguna evidencia autoaplicada, revisión D1 29, cero llamadas a proveedores y cero acciones externas.
- Se amplió `scripts/regi_safe_source_research.py` con fuentes oficiales de Payhip y Ko-fi para estudiar plataformas de descargas digitales sin cuota mensual fija. Payhip devolvió 403 desde el monitor automatizado en ese ciclo, por lo que queda pendiente reintentar desde una fuente accesible; Ko-fi Shop se obtuvo correctamente. Se documentó la investigación comparativa en `docs/REGI_AULA_DIGITAL_PLATFORM_RESEARCH_2026-12-24.md`. Datos publicados consultados: Payhip Free Forever 0 USD/mes + 5 % de plataforma y tarifas del procesador; Ko-fi Shop 0 USD/mes + 5 % y tarifas del procesador; Gumroad 10 % + 0,50 USD en venta directa y 30 % vía Discover. Payhip declara gestión del IVA digital UE/Reino Unido; esto no cubre las demás obligaciones fiscales del propietario.
- Se crearon cuatro guiones originales nuevos para Aula Digital, lote `AULA-DIGITAL-SHORTS-2026-12-24-07-CTFL`: AULA-025-S a AULA-028-S. Temas: comparar opciones con IA; convertir tareas repetidas en listas; verificar textos generados por IA; diseñar un vídeo educativo en cuatro pasos. Se actualizó el manifiesto y `scripts/regi_aula_digital_agent_cycle.py` para que el ciclo de cuatro roles use este lote nuevo. Publicación y acciones externas permanecen explícitamente desactivadas.
- Primeras dos ejecuciones de CI del nuevo lote fallaron únicamente en una aserción del test que esperaba el título del Short dentro de la locución; el contenido real cargó correctamente. Se corrigió el test para comprobar una frase real de la locución. La ejecución posterior del worker para el commit `eaed084182c87678be06dc79583c0c9a1c04c562` quedó en cola al registrar esta actualización; pendiente verificar CI y la ejecución de los 16 roles (4 Shorts × 4 roles) antes de afirmar que se completaron.
- Los workflows `REGI - Aula Digital Pilot QA` run `51595580680` y `REGI - Aula Digital editorial and rights preflight` run `51595580786` finalizaron success con el lote nuevo, confirmando las pruebas generales del piloto y los controles editoriales/de derechos; esto no equivale a aprobación para publicar.
- Los tres productos digitales existentes continúan completos en estructura para revisión del propietario; su auditoría anterior registró 3/3 integridad mínima y preflight estructural 3/3, pero 0 aprobaciones editoriales, 0 ventas y 0 ingresos. Se han empaquetado como borradores ZIP.
- No se cambia el modelo de permisos ni el estado de los 66 perfiles. Los cuatro roles locales siguen siendo procesos acotados; no son agentes generativos independientes ni procesos persistentes 24/7.


### Nueva ejecución de cuatro roles por Short verificada — 24/12/2026 13:34 UTC
- Worker run `51595709484` terminó en **success** con todas las pruebas previas, recopilación pública, persistencia de evidencias, worker de producción, ejecutor interno y ciclo de Aula Digital completados.
- Lote procesado: `AULA-DIGITAL-SHORTS-2026-12-24-07-CTFL`; 4 Shorts nuevos (AULA-025-S a AULA-028-S) × 4 roles (`coordinator`, `researcher`, `content`, `quality`) = **16/16 ejecuciones completadas y verificadas en D1**. Cada registro conserva el borrador exacto y el rol; paralelismo máximo 3.
- Ejecución interna del mismo run: **28/28 tareas allowlisted completadas**, 0 fallos, 0 acciones externas, 0 llamadas a IA externa y 0 €.
- El ciclo de aprendizaje de este run registró 9 candidatas, 9 duplicados omitidos, 0 nuevas evidencias persistidas, revisión D1 29, sin autoaplicación y sin llamadas a proveedores. El ciclo anterior run `51595464718` había persistido 2 evidencias nuevas, con revisión D1 29. No presentar el ciclo actual como aprendizaje nuevo; el nuevo lote sí produjo 16 salidas de rol persistidas.
- Los cuatro roles son ejecutores deterministas `offline_rules`, no cuatro modelos generativos autónomos. Sus borradores son material de apoyo, con fuentes externas y revisión editorial pendientes. No se generaron vídeos renderizados ni se publicó contenido.
- Repetición posterior run `51595731372` también terminó en success; el ciclo fue idempotente y no duplicó los trabajos completados del lote.
- Se añadió `products/aula-digital/kit-practico-ia-v1/FICHA_VENTA_BORRADOR.md`: primera página comercial interna, sin precio, sin tienda y sin publicación. El auditor `scripts/regi_aula_digital_product_audit.py` ahora exige también ese borrador para considerar íntegro el kit práctico; el empaquetador ya incorpora automáticamente todos los archivos de la carpeta.
- Run principal verificado: https://github.com/pelucglobal-tech/jarvis-mobile/actions/runs/51595709484


### Kit práctico de IA — página comercial y paquete revisados por CI — 24/12/2026 13:35 UTC
- Se añadió `products/aula-digital/kit-practico-ia-v1/FICHA_VENTA_BORRADOR.md` con titular, propuesta, público hipotético, contenidos, ejemplo C-T-F-L, FAQ y límites honestos. No incluye precio definitivo, testimonios, promesas ni garantía.
- Se amplió `scripts/regi_aula_digital_product_audit.py` para comprobar la existencia y estructura mínima de esta página comercial interna como parte del kit práctico.
- Product Pack QA run `51595915446` terminó en **success**: validación de los tres packs, empaquetado ZIP determinista y subida de borradores. El ZIP del kit práctico contiene cinco archivos, incluida `FICHA_VENTA_BORRADOR.md`; verificación local del artefacto `regi-aula-digital-product-drafts-51595915446` (retención hasta 07/01/2027).
- Este éxito confirma integridad del paquete, no calidad final, derechos, fiscalidad, demanda, autorización de venta ni ingresos. Sigue pendiente revisión del propietario.
- Dispatcher run `51595940929`, disparado por la ampliación del auditor, estaba en cola al registrar esta nota; pendiente confirmar su ejecución y las pruebas integrales.


### Auditoría integral y preflight de Gemini Free Tier — 24/12/2026 13:36 UTC
- Dispatcher run `51595940929` terminó en **success** tras ampliar la auditoría del kit práctico. Pasaron pruebas del dispatcher, el mapa transversal, los agentes de revisión, guardas de coste cero, privacidad, calidad, ingresos y research/ops; auditoría de 42 departamentos, mapa de colaboración, worker de Aula Digital y 28 tareas internas completadas.
- Se investigó la documentación oficial actual de Google AI Studio. Google publica acceso limitado gratuito sin facturación a determinados modelos; la tabla de precios muestra entrada y salida de `gemini-3.8-flash` sin coste en Free Tier. Google también indica que las cuotas son específicas del proyecto/modelo y se consultan en AI Studio; pueden variar y no se garantizan. El uso Free Tier puede utilizarse para mejorar productos de Google, por lo que no se deben enviar secretos ni información empresarial confidencial.
- El Worker ya utiliza `gemini-3.8-flash` como modelo principal y `gemini-3.5-flash-lite` como fallback, ambos documentados para uso actual. Grounding con Google Search no está disponible en Free Tier para Gemini 3 y posteriores; mantenerlo desactivado.
- Se documentó el procedimiento en `docs/REGI_GEMINI_FREE_TIER_PREFLIGHT_2026-12-24.md`. El estado técnico sigue en `REGI_ZERO_COST_CONFIRMED=false` y `offline_rules`: no activar Gemini todavía porque falta verificar en el panel Rate Limits del proyecto REGI que el modelo seleccionado tiene RPM, TPM y RPD mayores que cero, y revisar la implicación de privacidad del nivel gratuito. No activar facturación ni planes de pago.
- Enlace oficial de cuotas: https://aistudio.google.com/rate-limit?timeRange=last-28-days
- Run integral verificado: https://github.com/pelucglobal-tech/jarvis-mobile/actions/runs/51595940929


### Primer lote audiovisual nuevo renderizado y verificado — 24/12/2026 13:39 UTC
- Se actualizó `scripts/regi_aula_visual_video_pilot.py` para renderizar el lote nuevo AULA-025-S a AULA-028-S en vez de los antiguos AULA-018/021/023/024.
- Workflow `REGI - Aula Digital Animated Visual Pilot` run `51596488955` terminó en **success**. Renderizó cuatro vídeos MP4 verticales originales, con voz sintética española e-Speak NG, subtítulos SRT y gráficos originales. No utiliza clips ni música de terceros.
- Verificación independiente del artefacto `regi-aula-digital-animated-visual-pilot` (ID `17772391546`): cuatro MP4 presentes, todos 720×1280 con audio y vídeo, duraciones 18.16 s, 18.98 s, 18.39 s y 18.15 s; cada uno tiene cuatro cues SRT. El workflow verificó también duración 12–45 s, pico de audio por debajo de -1 dBFS y puertas cerradas de publicación/gasto/ventas.
- Artefacto descargado y comprobado localmente: `/mnt/data/regi-aula-digital-animated-visual-pilot.zip`. Enlaces: https://github.com/pelucglobal-tech/jarvis-mobile/actions/runs/51596488955
- Estado de los cuatro vídeos: borradores para revisión del propietario. La voz sintética requiere escucha humana para pronunciación y naturalidad; el contenido educativo necesita revisión de fuentes. No están aprobados editorial ni comercialmente y no se han publicado.


### Integración segura de Cloudflare Workers AI preparada — 24/12/2026 13:42–13:43 UTC
- Investigación oficial: Workers AI está disponible en Workers Free y Paid; Cloudflare publica 10.000 Neurons/día sin coste. En Workers Free, superar límites diarios detiene operaciones; en Workers Paid, el uso por encima de la asignación gratuita puede facturarse. El modelo `@cf/zai-org/glm-4.7-flash` está listado como disponible en Workers Free y Cloudflare lo describe como multilingüe para diálogo e instrucciones, con Zero Data Retention.
- Se añadió el binding nativo `AI` en `cloudflare/wrangler.toml`, modelo predeterminado `@cf/zai-org/glm-4.7-flash`, y dos indicadores separados `REGI_CLOUDFLARE_AI_ENABLED=false` y `REGI_CLOUDFLARE_AI_FREE_CONFIRMED=false`. Gemini continúa con `REGI_ZERO_COST_CONFIRMED=false`.
- Se implementó en `cloudflare/worker.js` la ruta `/api/ai/chat` con proveedor `cloudflare_workers_ai`, validación de sesión del propietario y doble puerta de coste cero. Si las dos banderas no están activas o falta el binding, responde en modo `offline_rules` sin invocar Workers AI. El estado autenticado `/api/ai/status` informa binding y estado del proveedor.
- La interfaz `preview/v0835/index.html` ofrece Cloudflare Workers AI como motor seleccionable solo cuando el backend informa que está habilitado; de lo contrario queda bloqueado y la conversación local sigue disponible. El texto de estado ya no presupone Gemini.
- Tests añadidos `cloudflare/test-cloudflare-ai-chat.mjs` y ampliación de `cloudflare/test-free-only-default.mjs`. Development QA run `51597127729` terminó success; Cloud Agent Executor QA run `51597127720` terminó success; Wrangler compatibility run `51597127835` terminó success.
- Deploy REGI API run `51597127734` terminó **success**: Wrangler aceptó el binding AI, despliegue de Worker correcto, smoke tests de salud y autenticación, lectura D1 autenticada, estado de IA confirmó binding Cloudflare presente y ambos proveedores desactivados, y los cuatro roles offline + team-run completaron sus smoke tests y persistieron en D1. No hubo inferencias externas.
- El primer intento de despliegue run `51597018555` falló únicamente por una aserción antigua del test que esperaba el mensaje anterior; se actualizó el test y el segundo despliegue pasó. El fallo quedó corregido y documentado.
- **No activar aún**: la cuenta del propietario debe confirmarse como Workers Free (no Workers Paid) y debe aceptar que el texto de conversación se procese mediante el modelo alojado por Cloudflare. No enviar secretos ni datos confidenciales. Si la cuenta es Paid, el consumo por encima de 10.000 Neurons/día puede generar cargos. Ambas banderas permanecen false y no se cambió billing.
- Documentación oficial: https://developers.cloudflare.com/workers-ai/platform/pricing/ ; https://developers.cloudflare.com/workers-ai/models/glm-4.7-flash/ ; https://developers.cloudflare.com/workers-ai/configuration/ai-sdk/
- Despliegue verificado: https://github.com/pelucglobal-tech/jarvis-mobile/actions/runs/51597127734


### Validación final de UI y protección del proveedor Cloudflare AI — 24/12/2026 13:46 UTC
- La interfaz móvil v0.8.38 se actualizó con dos motores opcionales en la pantalla Hablar: Gemini y Cloudflare Workers AI. La comprobación privada de estado activa un proveedor solo si el backend confirma explícitamente su bandera de coste cero; mientras ambos están desactivados, el selector queda bloqueado y la conversación local sigue funcionando.
- GitHub Pages run `51597509075` terminó **success** y publicó la interfaz con el selector de Cloudflare Workers AI y estados genéricos del motor. El siguiente Pages run `51597705954`, que incluye solo el ajuste del test de QA, también terminó **success**.
- El validador nuevo `scripts/test_regi_mobile_inline_scripts.mjs` compila los cuatro bloques JavaScript inline de `preview/v0835/index.html` y verifica la presencia del selector Cloudflare, el gate de estado y el envío del proveedor seleccionado. Se corrigieron dos expectativas del test (conteo real de cuatro scripts y escape del punto en regex). La ejecución final `REGI - Development and QA Gate` run `51597708128` terminó **success**: sintaxis móvil, 90 pruebas del Worker y controles de coste cero pasaron.
- El despliegue de Worker que incorpora binding y ruta Cloudflare AI sigue verificado como success en run `51597311105`; el despliegue inicial de integración `51597127734` también terminó success. La API informa binding presente, pero Cloudflare AI y Gemini permanecen desactivados. Ninguna inferencia externa fue ejecutada.
- Enlaces de validación: QA https://github.com/pelucglobal-tech/jarvis-mobile/actions/runs/51597708128 ; Pages https://github.com/pelucglobal-tech/jarvis-mobile/actions/runs/51597705954 ; Worker https://github.com/pelucglobal-tech/jarvis-mobile/actions/runs/51597311105
- Pendiente exclusivamente del propietario: confirmar que Cloudflare está en Workers Free (no Paid) y autorizar expresamente el tratamiento de mensajes conversacionales por Cloudflare Workers AI. Hasta entonces no activar ninguna bandera.


### Los cuatro roles internos preparados para IA opcional con control de coste — 24/12/2026 13:48–13:49 UTC
- Se amplió `cloudflare/worker.js`: los trabajos individuales `/api/agents/run` y la ejecución coordinada `/api/agents/team-run` pueden utilizar Cloudflare Workers AI solo si están activos los tres controles `REGI_AGENT_EXECUTION_ENABLED=true`, `REGI_CLOUDFLARE_AI_ENABLED=true`, `REGI_CLOUDFLARE_AI_FREE_CONFIRMED=true` y el binding `AI` existe. El equipo realiza un máximo de cuatro llamadas por tarea manual coordinada, una por rol, y persiste los cuatro borradores en D1.
- Las salidas generativas son borradores para revisión. La capacidad de IA no da a los agentes herramientas, navegador, permisos de publicación, contacto, compra, gasto, contratación o modificación de reglas.
- La cola programada permanece expresamente en `offline_rules`, incluso si el propietario habilita el proveedor para tareas manuales. Así los ciclos automáticos no consumen Neurons ni realizan inferencias sin intervención del propietario.
- `GET /api/agents/status` informa `cloudflareWorkersAIExecutionEnabled`; las pruebas verifican que la bandera queda false por defecto y que solo se activa con las confirmaciones y binding simulados.
- Se añadieron tests para agente individual y equipo de cuatro roles con binding simulado; verifican 1 y 4 llamadas respectivamente, persistencia, permiso dinámico `useAI` y acciones externas false. Suite Development QA run `51598053236` y Cloud Agent Executor QA run `51598053269` terminaron success.
- Se desplegó la nueva lógica en producción: Deploy REGI API run `51598074520` terminó **success**. Smoke tests de salud, autenticación, D1, cuatro roles locales y team-run offline completados; los estados Gemini y Cloudflare AI permanecen desactivados y no se realizaron inferencias externas.
- Las variables `REGI_AGENT_EXECUTION_ENABLED`, `REGI_CLOUDFLARE_AI_ENABLED` y `REGI_CLOUDFLARE_AI_FREE_CONFIRMED` están `false` en la configuración versionada. No activar hasta que el propietario confirme Workers Free (no Paid) y autorice explícitamente el tratamiento de sus mensajes.
- Run de despliegue: https://github.com/pelucglobal-tech/jarvis-mobile/actions/runs/51598074520


### Confirmación final tras despliegue y documentación — 24/12/2026 13:50 UTC
- Después de actualizar README y memoria maestra, se repitieron los controles en el último commit de la documentación. Development QA run `51598259065` **success**, Cloud Agent Executor QA run `51598258995` **success**, Wrangler 4 compatibility run `51598259022` **success**, y Deploy REGI API run `51598259332` **success**.
- El despliegue final volvió a verificar en producción la autenticación, D1, cuatro roles locales, ejecución conjunta offline, y que Gemini/Cloudflare AI no realizan inferencias sin autorización. No hubo errores de despliegue ni cambios de billing.
- Pages de la versión con selector Cloudflare AI: run `51598072738` **success**.
- Enlaces: Deploy https://github.com/pelucglobal-tech/jarvis-mobile/actions/runs/51598259332 ; QA https://github.com/pelucglobal-tech/jarvis-mobile/actions/runs/51598259065 ; Agent QA https://github.com/pelucglobal-tech/jarvis-mobile/actions/runs/51598258995 ; Wrangler https://github.com/pelucglobal-tech/jarvis-mobile/actions/runs/51598259022 ; Pages https://github.com/pelucglobal-tech/jarvis-mobile/actions/runs/51598072738


### Confirmación del propietario sobre el plan Cloudflare — 24/12/2026
- El propietario ha indicado expresamente que la comprobación de su plan Cloudflare Workers Free ya está confirmada. Se registra como confirmación comunicada por el propietario; no como verificación independiente del panel por este agente.
- Sigue pendiente una autorización separada y explícita para enviar mensajes conversacionales a Cloudflare Workers AI. Hasta recibirla, mantener `REGI_CLOUDFLARE_AI_ENABLED=false`, `REGI_CLOUDFLARE_AI_FREE_CONFIRMED=false` y `REGI_AGENT_EXECUTION_ENABLED=false` en la configuración de producción; no ejecutar inferencias externas.
- La cola programada de tareas internas continúa habilitada en `offline_rules`, con máximo dos tareas por ciclo de 15 minutos, sin llamadas a proveedores ni acciones externas. Los cuatro roles internos pueden producir borradores deterministas que requieren revisión.

### Activación autorizada de Cloudflare Workers AI — 24/12/2026 14:05 UTC
- El propietario respondió afirmativamente a la solicitud expresa de consentimiento: autoriza que los mensajes que envíe a REGI y las tareas manuales de sus cuatro roles internos se procesen mediante Cloudflare Workers AI (`@cf/zai-org/glm-4.7-flash`).
- El propietario confirmó que Workers Free está contratado. Esta confirmación es comunicada por el propietario; no equivale a una lectura independiente de la cuenta. No activar Workers Paid ni facturación.
- En `cloudflare/wrangler.toml` se activaron `REGI_AGENT_EXECUTION_ENABLED=true`, `REGI_CLOUDFLARE_AI_ENABLED=true` y `REGI_CLOUDFLARE_AI_FREE_CONFIRMED=true`. `REGI_ZERO_COST_CONFIRMED=false` se mantiene: Gemini continúa bloqueado.
- El workflow de producción se adaptó para comprobar el estado de los proveedores sin gastar cuota en inferencias de prueba. Los smoke tests de producción ya no ejecutan agentes ni llamadas de IA.
- Deploy REGI API run `51600422969` terminó **success**. Una comprobación inicial detectó que el estado de agentes aún aparecía como `offline_rules`; se desplegó de nuevo y se añadió una aserción explícita del modo activo.
- Deploy REGI API run `51600645016` terminó **success**. Su verificación autenticada de producción informó `executionMode=cloudflare_workers_ai`, `cloudflareWorkersAIExecutionEnabled=true` y `geminiExecutionEnabled=false`. Esta comprobación de estado no realizó una inferencia real; queda pendiente la primera llamada conversacional real.
- La cola programada sigue intencionadamente en `offline_rules`, cada 15 minutos, máximo dos tareas internas por ciclo. No consume Neurons automáticamente. Las llamadas de IA se limitan a chats y ejecuciones manuales autorizadas; resultados guardados como borradores sujetos a revisión.
- No se habilitan publicaciones, contactos externos, compras, contratación, gasto, compromisos ni autoaplicación de conocimientos o cambios de código. No afirmar autonomía 24/7 ni que los 66 perfiles estén activos.
- Enlaces: Deploy verificado https://github.com/pelucglobal-tech/jarvis-mobile/actions/runs/51600645016 ; QA https://github.com/pelucglobal-tech/jarvis-mobile/actions/runs/51600422978 ; Agent QA https://github.com/pelucglobal-tech/jarvis-mobile/actions/runs/51600422947

### Primera conversación real de producción — 24/12/2026 14:06 UTC
- Tras verificar que el estado autenticado de producción era `cloudflare_workers_ai`, se realizó una única prueba conversacional corta autorizada por el propietario mediante `POST /api/ai/chat` con el proveedor Cloudflare Workers AI.
- Resultado: HTTP 200; `mode=cloudflare_workers_ai`; `result.provider=cloudflare_workers_ai`; el texto de respuesta tuvo 15 caracteres. GitHub Actions run `51600887465` terminó **success**.
- La prueba consumió una sola llamada de Workers AI dentro de la cuota Free confirmada por el propietario. No se usó Gemini ni se habilitó facturación.
- El paso de prueba de inferencia se ha retirado del workflow de despliegue para que las futuras publicaciones no gasten cuota automáticamente. Los despliegues rutinarios verifican estado sin llamar al modelo.
- Esto demuestra que la pasarela conversacional de producción responde; no demuestra todavía la experiencia completa desde Android/PC, sincronización entre dispositivos ni autonomía continua. Debe probarse desde la interfaz con sesión del propietario.
- Enlace de la prueba real: https://github.com/pelucglobal-tech/jarvis-mobile/actions/runs/51600887465
### Equipo de cuatro agentes probado en producción — 24/12/2026 14:16 UTC
- La primera ejecución real del equipo había fallado con `Cloudflare Workers AI no devolvió texto`. Se diagnosticó que GLM-4.7-Flash tenía el razonamiento habilitado por defecto y podía consumir el presupuesto de salida sin producir texto visible.
- Corrección aplicada en `askCloudflareWorkersAI`: `max_completion_tokens=700` y `chat_template_kwargs.enable_thinking=false`, `clear_thinking=true`, siguiendo el esquema de entrada documentado por Cloudflare. También se serializaron las cuatro llamadas, una por una, en vez de ejecutarlas en paralelo.
- Pruebas automatizadas añadidas para los parámetros y para exigir concurrencia máxima 1. Development QA run `51602308074` **success**, Cloud Agent Executor QA run `51602308120` **success**, Wrangler compatibility run `51602308199` **success**.
- Prueba real de equipo en producción: Deploy REGI API run `51602427680` **success**. Se creó una tarea interna de prueba del Aula Digital y los cuatro roles `coordinator`, `researcher`, `content` y `quality` generaron borradores mediante Workers AI; los cuatro resultados se persistieron en D1. Longitudes verificadas: 2774, 2205, 2131 y 1814 caracteres. ID de tarea: `f9c1f177-f790-4079-8e9d-69bdff5dafb9`.
- Esta prueba consumió cuatro llamadas reales de Workers AI, dentro del plan Free confirmado por el propietario. El paso temporal de prueba se eliminó del workflow; los futuros despliegues no ejecutan inferencias.
- El equipo de cuatro roles está habilitado para tareas manuales y produce borradores revisables. No son los 66 perfiles organizativos ni los 42 departamentos activos como agentes independientes. La cola automática sigue en `offline_rules` y no consume cuota.
- Enlace de la prueba de producción: https://github.com/pelucglobal-tech/jarvis-mobile/actions/runs/51602427680

### Optimización de Sede 3D y actualización del centro de conexiones — 24/12/2026
- Commit `0f4fe470543d930ba43b65fa9ef43cb463f9c6e4`: limitación del render a aproximadamente 30 FPS, reducción del pixel ratio, antialiasing y sombras en tiempo real desactivados, rotación automática desactivada.
- Commit `843efdcf1732102899217a1955c3c0d98795382f`: caché de geometrías reutilizables para módulos repetidos, eliminación de luces puntuales secundarias y reutilización de materiales del skyline. Se mantienen los elementos arquitectónicos y la interacción de cámara. El despliegue Pages run `51609723919` completó los trabajos build y deploy con éxito.
- Commit `85a2eff77275831ecc89a67207746577b07929e0`: se corrigió el texto obsoleto del Centro de Conexiones para describir correctamente Cloudflare Workers AI, los cuatro roles internos manuales, el modo programado `offline_rules`, el bloqueo de Gemini y la política de cero facturación. También se aclaró que la memoria D1 es una copia manual por categorías, no sincronización automática bidireccional.
- La revisión visual y de fluidez en el dispositivo del propietario sigue pendiente: el éxito de build/deploy no demuestra por sí solo FPS ni calidad percibida en su PC o Android.
- El nuevo commit de interfaz tiene QA y Pages deployment en ejecución al registrar esta nota; no marcarlo como publicado hasta que ambos terminen con éxito.


### Continuación de estabilidad PWA y ciclo Aula Digital — 24/12/2026
- Auditoría del service worker: la página cargaba 19 scripts propios, pero el precache offline incluía solo 8 de ellos (además de recursos de shell). Se añadieron los 11 scripts restantes al precache y se elevó la caché propia de REGI a `regi-mobile-v0.8.54`; al activar la nueva versión se eliminan únicamente cachés anteriores con prefijo `regi-mobile-`. Así, la instalación offline no depende de que cada módulo haya sido visitado previamente.
- Se añadió una prueba de integración que compara automáticamente todos los `script src` locales del HTML con los recursos del precache y falla si falta alguno.
- Auditoría del workflow supervisado: la ejecución `51611173762` se detuvo de forma segura porque el endpoint manual `/api/agents/run` hereda el proveedor generativo activo (Cloudflare Workers AI), mientras el ciclo programado exige ejecución local `offline_rules`. La protección estaba funcionando, pero el workflow quedaba rojo.
- Se modificó `scripts/regi_aula_digital_agent_cycle.py` para registrar un resultado `skipped` y salir correctamente cuando detecta un proveedor generativo manual-only o un modo de cola programada no confirmado como `offline_rules`. En esos casos no crea trabajos, no hace llamadas al proveedor y no ejecuta acciones externas. Solo continúa con roles locales si el estado confirma explícitamente `offline_rules` y la cola programada también.
- Se añadieron pruebas para ambos casos de omisión segura y se habilitó el workflow de pruebas para push a `main`, además de pull requests.
- Estos cambios no amplían la autorización de IA manual a inferencias programadas. Los cuatro roles con IA siguen siendo invocables manualmente y bajo revisión; el ciclo programado no consumirá Neurons.
- Los despliegues y QA de los commits `592edf373412ebfbbe880edea27b6138f89a4f5c`, `b1ef624dc387d57ce389b228ca161d4846be6b06`, `70986198b6e403086bc921dd80171de6b07a4c7e`, `4e0731e957cfd4c26c852956fe8973bcccabee76` y `d6433dde39286c3e9521421fc89205f1a6bf159d` quedan sujetos a sus workflows; no marcar como publicado o validado hasta revisar los resultados finales.


### Resultados finales de las validaciones — 24/12/2026, 15:12 UTC
- Service worker y precache de 19 scripts locales publicados en GitHub Pages: Pages run `51612095740` **success**. La caché anterior se reemplaza por `regi-mobile-v0.8.54`.
- Pruebas de sincronización/PWA, incluido el chequeo de que todos los scripts locales se precargan: run `51611876219` **success**; pruebas de cola de tareas: run `51611876191` **success**.
- Pruebas del ciclo Aula Digital y guardas para saltar inferencia programada cuando Workers AI/Gemini son solo manuales: run `51612098430` **success**.
- Worker supervisado: run `51612098285` **success**. Verificado en logs: 24 guiones comprobados en 6 lotes, 28/28 tareas internas acotadas completadas y el ciclo IA de Aula Digital se omitió explícitamente por `manual_only_provider_enabled`; no creó trabajos, no llamó a proveedores y no realizó acciones externas. La investigación de fuentes públicas encontró 9/13 fuentes accesibles en ese ciclo.
- La ejecución anterior fallida `51612033559` fue corregida: los fixtures de prueba ahora modelan explícitamente `cloudflareWorkersAIExecutionEnabled=false` y `scheduledQueueWorker.mode=offline_rules`. La nueva suite pasó.
- Enlace a la publicación: https://github.com/pelucglobal-tech/jarvis-mobile/actions/runs/51612095740
- Enlace a worker supervisado: https://github.com/pelucglobal-tech/jarvis-mobile/actions/runs/51612098285


### Revisión de ciclos supervisados — 24/12/2026, 17:05 UTC
- Dispatcher de 42 departamentos: run `51630433810` **success**. Revisó 42/42 departamentos y 66 perfiles; los 66 siguen inactivos. Recuento de modos: 12 `existing_pipeline`, 7 `scheduled_audit`, 16 `manual_review`, 3 `integration_pending`, 2 `blocked_owner_decision`, 1 `blocked_owner_approval`, 1 `blocked_integration`. La auditoría no activa perfiles ni concede permisos.
- Mapa de colaboración interdepartamental y exclusión de microtareas: pruebas incluidas en el mismo run **success**; se mantiene D13/microtareas fuera de los flujos prioritarios.
- Worker supervisado: run `51630433810` **success**. Preflight de Aula Digital: 3 productos con integridad completa; 3/3 pasan el control estructural y quedan pendientes de revisión del propietario; 0 aprobados editorialmente, 0 validados comercialmente, 0 ventas habilitadas y presupuesto 0 EUR.
- Ciclo de fondo posterior: run `51630791947` **success**. 24 guiones comprobados en 6 lotes, 28/28 tareas internas acotadas completadas, 9/13 fuentes públicas accesibles. Memoria de aprendizaje: 9 evidencias candidatas, 9 duplicados omitidos, 0 registros nuevos persistidos (revisión requerida, sin autoaplicación). El ciclo Aula Digital con proveedor manual-only se omitió de forma segura: 0 trabajos creados, 0 llamadas a proveedores, 0 acciones externas.
- El cliente `preview/v0835/regi-agent-team-client.js` ya implementa monitor autenticado de solo lectura con temporizador recursivo `setTimeout`, guardia anti-solapamiento y pausa cuando la pestaña está oculta. PR #172 está desfasado respecto a main y no se debe fusionar sin rebase/CI verde.
- Los informes descargables de los dos ciclos están disponibles durante 7 días en los artefactos de Actions: [worker supervisado](https://github.com/pelucglobal-tech/jarvis-mobile/actions/runs/51630433810/artifacts/17787065038), [dispatcher y mapa de 42 departamentos](https://github.com/pelucglobal-tech/jarvis-mobile/actions/runs/51630433810/artifacts/17785592684), [ciclo de fondo](https://github.com/pelucglobal-tech/jarvis-mobile/actions/runs/51630791947/artifacts/17786561081).
- Estos resultados son automatización interna supervisada, no autonomía 24/7 ni aprobación editorial/comercial. No habilitan publicación, compras, contactos externos ni inferencia IA programada.


## Actualización verificada — 24/12/2026 18:20 CET

- Se detectó un bloqueo en `preview/v0835/regi-agent-team-client.js`: la interfaz rechazaba cualquier respuesta que no fuera `offline_rules`, aunque el Worker permitía tareas manuales autorizadas mediante Cloudflare Workers AI. La interfaz ahora acepta exclusivamente `offline_rules` o `cloudflare_workers_ai`, valida el número de llamadas (0 o 4 según modo), exige `externalActions=false` y muestra/exporta el proveedor y modo reales. No se habilita Gemini ni se cambia el modo programado.
- Commits de la corrección: `f63177a0173c1fbd598918f200723b4ab2023804` (interfaz) y `c195b997723e4951fd35757e3a86c081e07a0d6b` (pruebas UI).
- QA de Cloud Agent Executor run `51632494675`: success; incluye sintaxis, APIs, ejecución de equipo y puertas de seguridad. Development and QA Gate run `51632494620`: success. Wrangler compatibility run `51632494567`: success.
- Deploy REGI API run `51632494611`: success. Los logs verifican autenticación del propietario, Gemini OFF, binding Workers AI presente, `executionMode=cloudflare_workers_ai`, `cloudflareWorkersAIExecutionEnabled=true` y `geminiExecutionEnabled=false`. El despliegue no realizó inferencias; los logs confirman que las pruebas iniciales autorizadas de chat y equipo de cuatro agentes ya habían pasado anteriormente.
- Se elevó el caché del service worker a `regi-mobile-v0.8.55` para forzar la actualización del cliente de agentes: commit `a44f74f79b60e3cc6421d150ea77169da37b4e46`. Se actualizó la regresión de integración: commit `129cd47d0e25d280e9ce3883a814db8e31ac1bd6`.
- Cloud Sync Client Safety Tests run `51632666301`: success. REGI Task Queue Tests run `51632666303`: tests principales de Node pasaron; última fase Python del monitor de fuentes todavía pendiente al cierre.
- La confirmación de publicación Pages del último cambio de UI/cache debe comprobarse por separado. Tras actualizar, abrir la app con `?v=0.8.38` y permitir que el service worker instale el caché 0.8.55.
- Se mantiene: Workers AI solo en chat y tareas manuales iniciadas por el propietario; los ciclos programados siguen `offline_rules`; Gemini desactivado; presupuesto 0 EUR; sin acciones externas ni aprendizaje automático de reglas. Los cuatro roles runtime tienen estado `active_limited`; los otros perfiles del catálogo de 42 departamentos no se consideran activados por este cambio.


## Mejora de integridad del equipo de agentes — 24/12/2026 18:25 CET

- Se reforzó `preview/v0835/regi-agent-team-client.js` para no mostrar una misión como completada si la respuesta del servidor no contiene exactamente los cuatro resultados esperados y sus cuatro perfiles runtime `active_limited`. Valida orden/identidad de roles (coordinator, researcher, content, quality), texto no vacío, modo y proveedor coherentes en cada resultado, llamadas exactas (4 con Workers AI; 0 en reglas locales) y `externalActions=false`.
- Cambios: commit `496e88ac2f0ebf5459723c0fcb2596cc4cc186ac`; pruebas reforzadas en `cloudflare/test-agent-team-ui.mjs`, commit `411502487a4cb0e9a1c1a60506c611f8333cef99`.
- QA de equipo run `51633101015`: success. Development and QA Gate run `51633101068`: success. Wrangler compatibility run `51633101059`: success. El test de equipo y Worker utiliza mocks, no consume cuota real.
- Caché PWA actualizado a `regi-mobile-v0.8.56` en commit `da95d5a8b6983dcb09dee67cc93e6ed115fb1441`; prueba de integración actualizada en commit `2aaa28ba4babc1b2c6bc68ef7651ebad594986a8`.
- REGI Task Queue Tests run `51633127350`: success. Cloud Sync Client Safety Tests run `51633127395`: pendiente al registrar esta actualización. GitHub Pages build/deployment run `51633125166`: pendiente al registrar esta actualización. Deploy REGI API run `51633100972`: en curso; los pasos de tests, migración aditiva D1, despliegue Worker y smoke de rutas públicas/privadas ya aparecen success; verificación autenticada posterior todavía en curso.
- La mejora solo refuerza la validación del resultado; no amplía permisos, no activa los 66 perfiles de directorio, no cambia el ciclo programado offline, ni habilita acciones externas. Chat y tareas manuales usan el motor Workers AI solo cuando el backend confirma las puertas; Gemini sigue bloqueado por la regla de cuota gratuita.


## Actualización operativa (26-12-2026)

- El propietario confirmó Workers Free y autorizó expresamente el tratamiento de mensajes de REGI y tareas manuales de los cuatro roles mediante Cloudflare Workers AI (GLM-4.7-Flash).
- Se actualizó `cloudflare/wrangler.toml` para activar `REGI_AGENT_EXECUTION_ENABLED=true`, `REGI_CLOUDFLARE_AI_ENABLED=true` y `REGI_CLOUDFLARE_AI_FREE_CONFIRMED=true`. Gemini continúa bloqueado con `REGI_ZERO_COST_CONFIRMED=false`.
- El workflow de despliegue se ajustó para comprobar el estado habilitado sin realizar inferencias de prueba ni consumir cuota. La activación solo se considerará desplegada cuando el run termine SUCCESS y el estado autenticado de producción confirme `cloudflareWorkersAIExecutionEnabled=true`.
- La cola programada continúa en `offline_rules` (cada 15 minutos, máximo dos tareas por ciclo); no es un servicio persistente 24/7 ni consume Workers AI automáticamente.
- La autorización permite conversación y tareas manuales internas, no acciones externas. Resultados de agentes son borradores revisables. Los 66 perfiles organizativos no equivalen a 66 agentes activos.
- La planificación debe abarcar los departamentos habilitados, en seis equipos y sin el departamento de microtareas; cada área debe recibir tareas internas acotadas y registrar evidencia pendiente de revisión.


## Verificación de despliegue — 26-12-2026

- `Deploy REGI API` run `51923759330`: SUCCESS.
- Wrangler publicó `regi-api` con binding D1 `REGI_DB` y binding `AI`; variables `REGI_AGENT_EXECUTION_ENABLED=true`, `REGI_CLOUDFLARE_AI_ENABLED=true`, `REGI_CLOUDFLARE_AI_FREE_CONFIRMED=true`; Gemini `REGI_ZERO_COST_CONFIRMED=false`.
- Smoke test autenticado: lectura D1 correcta, revisión 30.
- Estado autenticado de agentes: `executionMode=cloudflare_workers_ai`, `cloudflareWorkersAIExecutionEnabled=true`, `geminiExecutionEnabled=false`.
- Development QA, Agent Executor QA y Wrangler compatibility: SUCCESS.
- Esto confirma configuración de producción y disponibilidad del proveedor; no equivale a una inferencia conversacional nueva ni demuestra aprendizaje autónomo permanente.
- Los cuatro roles internos pueden procesar tareas manuales con IA y guardar borradores. La cola programada sigue `offline_rules` cada 15 minutos, máximo dos tareas internas por ciclo. El dispatcher audita los 42 departamentos; no hay 42 agentes LLM autónomos separados.
- Se excluye D13/microtareas. Presupuesto 0 €, sin facturación, sin acciones externas sin aprobación.

### Actualización de coordinación multiárea — 26/12/2026 11:00 UTC

- Se ampliaron las instrucciones canónicas de los cuatro roles (regi-skills/*/SKILL.md) y su bundle de producción cloudflare/regi-agent-skills.js: coordinator, researcher, content y quality deben trabajar de forma transversal en los 41 departamentos elegibles, excluyendo D13/microtareas, sin limitar la cartera a Aula Digital.
- La ampliación incluye REGI/tecnología, I+D, operaciones, administración, seguridad, privacidad/cumplimiento, soporte, contenidos, productos digitales e investigación de oportunidades de ingresos sin inversión. Los cuatro roles siguen siendo un equipo transversal compartido, no 66 agentes independientes.
- Se añadió un mandato explícito de aprendizaje supervisado: propuestas con fuente, fecha, confianza y huella del artefacto; no se autoaprueban ni se aplican automáticamente a reglas o código.
- Validación: REGI - 42 Department Dispatcher run 51938022488 SUCCESS; los cinco jobs finalizaron SUCCESS. El executor completó 28/28 tareas internas acotadas y generó artefactos de informe/ejecución para revisión. No son 28 inferencias IA: son manejadores internos de lectura, auditoría y borrador.
- Cloud Agent Executor QA run 51938026354, Development and QA Gate run 51938026331, Wrangler compatibility run 51938026299 y Pages deployment run 51938025032: SUCCESS.
- Deploy REGI API run 51938026333: SUCCESS. Worker regi-api desplegado con bundle actualizado; lectura autenticada D1 revision 30; executionMode=cloudflare_workers_ai, Workers AI habilitado y Gemini desactivado. Los smoke tests no hicieron inferencia; por tanto, el despliegue no consume cuota.
- Los cuatro roles pueden ser invocados manualmente con IA por el propietario; la cola programada permanece offline_rules, máximo dos tareas internas por ciclo de 15 minutos. No hay autonomía continua 24/7 ni sincronización Android-PC demostrada por estos runs.
- Presupuesto 0 EUR; sin facturación, publicaciones, ventas, compras, contactos externos, contrataciones ni compromisos. Los 66 perfiles de catálogo siguen sin convertirse en agentes autónomos activos; D13 queda fuera de cualquier cola operativa.
- Enlaces: dispatcher multiárea https://github.com/pelucglobal-tech/jarvis-mobile/actions/runs/51938022488 ; QA equipo https://github.com/pelucglobal-tech/jarvis-mobile/actions/runs/51938026354 ; deploy Worker https://github.com/pelucglobal-tech/jarvis-mobile/actions/runs/51938026333 ; Pages https://github.com/pelucglobal-tech/jarvis-mobile/actions/runs/51938025032.

### Continuación multiárea — 26/12/2026 11:10 UTC

- Se añadió `agents/REGI_PARALLEL_WORK_ORDERS_2026-12-26.md`: seis workstreams (plataforma/continuidad; I+D/herramientas; operaciones/administración; oportunidades; productos/contenidos; distribución/soporte/cumplimiento) que cubren 41 departamentos elegibles, D13 excluido. Los cuatro roles transversales tienen encargos actualizados en las skills canónicas y bundle runtime.
- `REGI - 42 Department Dispatcher` run 51938552188 SUCCESS. Pruebas de skills, backup/restore aislado, worker supervisado, dispatcher y executor completadas; dispatcher informa 42/42 departamentos y 66 perfiles catalogados, todos inactivos.
- El executor sigue siendo un conjunto de 28 handlers internos allowlisted; handoffs 28/28 preparados, no ejecutados por receptores; peer checks deterministas offline, no revisiones IA. No confundir 28/28 handlers con agentes autónomos.
- Se creó `research/REGI_ZERO_COST_REVENUE_OPTIONS_2026-12-26.md` con páginas oficiales actuales de Payhip, Ko-fi, Gumroad y YouTube YPP. La investigación compara costes variables y ruta de monetización; no crea cuentas ni publica.
- Se corrigió el ledger para reflejar que Workers AI está configurado para uso manual owner-initiated, mientras la cuota gratuita real y la inferencia real siguen sin evidencia; ambos gates permanecen false. No se hicieron inferencias durante QA.
- Workboard actualizado con despliegue, límites y nueva orden. Presupuesto 0 EUR; sin facturación, gasto, publicación ni acciones externas. Memoria D1 read autenticada revision 30; escritura desde interfaz y Android-PC siguen pendientes. Autonomía 7/11 gates; 4 bloqueados.
- GitHub Pages del nuevo paquete multiárea run 51938550846 SUCCESS. El commit posterior del workboard y esta actualización de memoria tienen sus builds Pages en cola/in progress al registrar esta nota.
