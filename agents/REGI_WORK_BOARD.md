# REGI — Panel de trabajo y continuidad
**Actualizado:** 2026-12-11  
**Propósito:** mantener el foco en REGI como prioridad de infraestructura, sin perder las dos líneas de contenido.

## Prioridad 1 — REGI debe poder trabajar de forma segura
| Tarea | Estado | Siguiente paso |
|---|---|---|
| Definir autonomía por fases y límites | DOCUMENTADO | Revisar el plan con el propietario |
| Definir catálogo de tareas internas permitidas | DOCUMENTADO | Convertirlo en cola ejecutable cuando exista planificador |
| Política de memoria y continuidad | DOCUMENTADO | Probar copia/restauración en la vista previa |
| Ciclo Gemini | MANUAL, NO EJECUTADO | No ejecutar hasta confirmar coste cero y autorización |
| Investigación de metadatos de vídeo | MANUAL, NO EJECUTADA | Ejecutar workflow manual y revisar artefacto |
| Recopilación de fuentes públicas sin IA | PROGRAMADA CADA 6 HORAS (UTC) | Revisar la primera ejecución y el informe generado |
| QA de Aula Digital | QA REFORZADO; WORKFLOW MANUAL, NO EJECUTADO | Ejecutar QA manual y revisar resultado |
| Sincronización entre dispositivos | NO DISPONIBLE | Diseñar backend y seguridad antes de crear recursos |
| Agentes autónomos persistentes | NO IMPLEMENTADOS | Diseñar cola, asignación, aislamiento y auditoría |

## Mejoras técnicas recientes
- [x] Documentar pruebas de recuperación de memoria sin tocar datos reales ni incluir secretos.
- [x] Corregir el orden de validación de subtítulos en el QA de Aula Digital.
- [x] Comparar automáticamente los diez tiempos, textos y escenas del preview con el SRT.
- [x] Restringir redirecciones del monitor a HTTPS en el mismo host de cada fuente.
- [x] Registrar cuándo una página supera el límite de descarga de 700 KB.
- [x] Añadir pruebas offline de extracción y redirecciones antes de cada ciclo programado.
- [x] Añadir seis pruebas unitarias offline al QA de Aula Digital y ejecutarlas antes del validador estático.
- [ ] Verificar una primera ejecución programada del monitor.
- [ ] Ejecutar QA manual de Aula Digital y revisar el resultado.

## Prioridad 1B — Trabajos Online
- [x] Verificar requisitos y condiciones de Prolific, Clickworker y TELUS mediante páginas oficiales para España.
- [x] Guardar informe inicial con fuentes, mínimos de pago, comisiones y limitaciones.
- [ ] Revisar vacantes individuales y disponibilidad de cuenta solo cuando el propietario lo autorice.

## Prioridad 1C — Altas y oportunidades online
- [x] Recuperar que OneForma ya tiene cuenta; evitar duplicados.
- [x] Comparar Prolific, Clickworker, RWS y Outlier con requisitos reales para España y español.
- [x] Documentar pasos de alta, verificaciones y límites de privacidad.
- [ ] El propietario debe completar identidad, teléfono, datos fiscales y aceptaciones personales cuando decida registrarse.
- [ ] No enviar solicitudes, aceptar NDA/contratos ni declarar disponibilidad o capacidad de facturación sin confirmación específica.

## Prioridad 2 — Aula Digital con REGI
- [x] Guion, storyboard y locución borrador.
- [x] Vista previa de tres escenas.
- [x] Diez subtítulos sincronizados con la vista previa.
- [x] Script QA y workflow manual.
- [x] Seis pruebas unitarias offline para el parser SRT y la sincronización de subtítulos.
- [ ] Ejecutar QA y revisar artefacto.
- [ ] Revisar el guion con el propietario.
- [ ] Preparar entorno local gratuito y producir MP4 de prueba.
- [ ] Revisión audiovisual y autorización antes de publicar.

## Prioridad 3 — PELUC KIDS
- [x] Brief con tres conceptos.
- [x] Estándar interno de seguridad y privacidad.
- [x] Matriz comparativa de conceptos.
- [ ] El propietario decide rango de edad.
- [ ] El propietario elige una dirección editorial.
- [ ] Preparar personaje y piloto solo después de esa decisión.

## Próximas verificaciones de fiabilidad
- [ ] Confirmar que la vista previa y el exportador actual implementan exactamente las exclusiones descritas en el plan de backup.
- [ ] Ejecutar pruebas de restauración solo en un perfil aislado, con datos ficticios y aprobación para la prueba.
- [ ] No declarar backup fiable ni sincronización multi-dispositivo hasta disponer de evidencias reproducibles.

## Límites que no cambian
- Coste inicial 0 €; nada de tarjetas, suscripciones, créditos ni servicios con overage.
- No ejecutar IA de pago ni Gemini mientras el nivel de facturación no esté confirmado.
- No publicar, enviar, contactar, solicitar empleos, comprar ni aceptar compromisos.
- No modificar `index.html` raíz ni desplegar el Worker sin autorización expresa.
- No crear recursos Cloudflare ni bases de datos sin aprobación.
- No presentar un documento, prototipo o workflow preparado como si ya estuviera ejecutándose.

## Definición de «REGI trabaja sola»
REGI solo se considerará autónoma cuando exista un planificador activo y verificado, una cola persistente, un ejecutor con permisos mínimos, memoria recuperable, registro de actividad y una rutina segura que haya completado ejecuciones reales sin supervisión inmediata. La documentación y los workflows manuales actuales son preparación, no autonomía completa.
