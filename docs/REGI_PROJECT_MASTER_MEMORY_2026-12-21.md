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
