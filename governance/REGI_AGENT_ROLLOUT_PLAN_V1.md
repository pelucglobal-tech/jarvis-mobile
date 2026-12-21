# REGI — Ampliación segura del equipo de agentes (propuesta)

Fecha: 2026-12-21  
Base revisada: `main` en `ca36c7c98fabd23e91fe9338e8525a7b43268184`

## Estado real: no confundir perfiles con agentes ejecutándose

Los workflows existentes `.github/workflows/regi-42-department-dispatcher.yml` y `.github/workflows/regi-safe-public-source-research.yml` ejecutan trabajos programados y limitados. El segundo se programa cada seis horas; el primero, diariamente. El pipeline supervisado incluye auditoría, investigación pública permitida, preparación de contenidos y un ejecutor de 27 tareas internas allowlisted. Son procesos deterministas/offline, no agentes LLM autónomos con iniciativa libre.

La API expone indicadores de configuración de D1, autenticación del propietario y Gemini. Estos indicadores confirman presencia de configuración, no disponibilidad del proveedor, cuota, éxito de llamadas ni sincronización entre dispositivos. El modo de ejecución seguro permanece en `offline_rules` salvo habilitación explícita y controles de coste.

Esta propuesta **no activa agentes ni concede permisos**. Registra seis roles internos candidatos para ampliar la cobertura sin duplicar los cuatro roles ya cubiertos por el pipeline ni alterar los workflows de producción.

## Roles internos ya cubiertos por los workflows existentes

| Rol operativo | Trabajo permitido | Límite |
|---|---|---|
| Coordinación | Ordenar tareas allowlisted y generar el mapa diario | No cambia permisos ni activa perfiles |
| Investigación pública | Leer fuentes públicas de la lista permitida y resumir señales | No inicia sesión, postula, contacta ni crea cuentas |
| Preparación editorial | Revisar estructura y preparar borradores de Aula Digital | No certifica exactitud, derechos ni seguridad editorial |
| Calidad/ejecución | Ejecutar pruebas y tareas internas limitadas; registrar resultados | No publica, compra, contrata ni despliega |

## Seis roles candidatos para la siguiente ampliación

Todos comienzan como `proposed_inactive`. Solo podrán pasar a ejecución cuando exista un handler probado, tests negativos de seguridad, límites de tiempo/coste, evidencia de ejecución y revisión del propietario.

| ID | Nombre | Función interna | Disparador propuesto | Bloqueos |
|---|---|---|---|---|
| A067 | Verificador factual | Contrastar afirmaciones de guiones con fuentes públicas y marcar afirmaciones no verificadas | Por lote editorial | No inventa fuentes ni decide publicación |
| A068 | Revisor de derechos | Mantener checklist de licencias, atribución y procedencia de recursos | Por lote de recursos | No declara derechos concedidos sin evidencia |
| A069 | Revisor de accesibilidad | Comprobar subtítulos, legibilidad, ritmo y estructura accesible | Por render candidato | No sustituye prueba en dispositivos |
| A070 | Guardián de costes | Detectar servicios, variables o pasos que puedan generar cargos | Antes de ejecutar un workflow nuevo | Bloquea por defecto cualquier coste no autorizado |
| A071 | Verificador de sincronización | Validar coherencia de snapshots y conflictos entre dispositivos con datos de prueba | En CI y pruebas supervisadas | No sobrescribe datos locales ni sincroniza producción sin aprobación |
| A072 | Auditor de liberación | Reunir evidencias de QA, revisión editorial, derechos y seguridad antes de recomendar liberar un borrador | Antes de marcar un lote listo | No publica ni libera contenido por sí mismo |

## Contrato de seguridad obligatorio

- Presupuesto inicial: 0 EUR; sin servicios de pago ni llamadas de IA por defecto.
- Solo lectura y escritura en artefactos internos de prueba/reportes cuando el handler esté expresamente allowlisted.
- Sin acceso a secretos, tokens, cuentas personales, correo, mensajería ni datos bancarios.
- Sin compras, contratación, solicitudes, publicaciones, respuestas a usuarios, contacto externo ni compromisos.
- No activar agentes ni conceder permisos mediante cambios de catálogo. Cada activación requiere un cambio separado, tests y autorización específica del propietario.
- Los perfiles antiguos que no declaren expresamente todos los permisos sensibles se consideran bloqueados para esos permisos.
- Un test verde acredita el comportamiento probado, no la operación en móvil/PC ni la generación de ingresos.
- Los informes deben distinguir: borrador, guion estructuralmente completo, renderizado, revisado, aprobado y publicado.

## Criterios para activar un candidato

1. Handler independiente con allowlist de entradas y salidas.
2. Pruebas que demuestren rechazo de gasto, publicación, contacto, acceso a secretos y escritura fuera de su ámbito.
3. Prueba de coste cero y ausencia de llamadas externas no previstas.
4. Evidencia CI y artefacto verificable.
5. Aprobación explícita del propietario para activar ese rol concreto.
6. Activación gradual y posibilidad de deshabilitarlo sin afectar los workflows existentes.

## Próxima secuencia técnica

1. Incorporar primero A067 y A068 como validadores locales sobre borradores ya existentes.
2. Añadir A069 al QA de vídeo una vez que haya renders verificables.
3. Añadir A070 como control previo a nuevos workflows.
4. Añadir A071 solo con fixtures de prueba hasta superar la sincronización real en dos dispositivos.
5. Añadir A072 como informe de liberación, manteniendo publicación bloqueada.

**Resultado de este cambio:** propuesta documentada para seis roles adicionales; ninguno queda activo por el mero hecho de registrar su perfil. Los workflows actuales no se modifican.
