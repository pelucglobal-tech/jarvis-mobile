# REGI — Catálogo inicial de skills y protocolo de adopción

Fecha: 15-12-2026
Estado: diseño documental; ninguna skill externa está instalada o activa por este documento.

## Objetivo

Convertir las ideas observadas en @pietrodrame.ai en procedimientos reproducibles para REGI, sin dar permisos autónomos nuevos ni depender de una suscripción de pago.

## Catálogo propuesto

| Skill | Entrada | Salida verificable | Límites |
|---|---|---|---|
| spec_project | Objetivo y restricciones del propietario | Especificación, alcance, criterios de aceptación y riesgos | No iniciar cambios ni asumir autorización |
| plan_work | Especificación aprobada | Tareas ordenadas, dependencias, estimación y puntos de control | No ejecutar tareas externas |
| build_change | Tarea aprobada y archivos objetivo | Cambio mínimo con registro de archivos modificados | No tocar secretos, producción ni cuentas |
| test_change | Diff y criterios de aceptación | Pruebas ejecutadas, resultados y regresiones | No declarar éxito con pruebas omitidas |
| review_security | Diff, workflows y configuración | Hallazgos por severidad y recomendaciones | No exponer valores secretos |
| release_gate | Artefactos y pruebas | Informe de listo/no listo para despliegue | Despliegue/publicación requiere autorización del propietario |

## Protocolo común obligatorio

1. Leer las instrucciones de la skill y confirmar su origen/licencia.
2. Identificar archivos y sistemas afectados antes de actuar.
3. Separar hechos observados, hipótesis y recomendaciones.
4. Definir pruebas antes de modificar código.
5. Hacer cambios pequeños, trazables y reversibles.
6. Ejecutar pruebas locales/CI sin secretos ni llamadas externas.
7. Informar resultados reales, incluyendo fallos y pasos omitidos.
8. Detenerse ante gasto, credenciales, permisos, publicación, contacto externo o escritura de producción.

## Criterios para evaluar herramientas mencionadas por el canal

### Agent Skills (Addy Osmani)
Candidato prioritario para estudiar el patrón de ciclo de vida (definir, planificar, construir, verificar, revisar, publicar). No copiar comandos de instalación directamente a producción. Comparar su contenido con el catálogo REGI y extraer solo procedimientos útiles.

Repositorio anunciado: https://github.com/addyosmani/agent-skills
Licencia y estado deben volver a verificarse en el repositorio antes de instalar.

### Ponytail
Candidato para reducir cambios innecesarios. No adoptar métricas de ahorro promocionales sin benchmark propio. Nunca permitir que una skill suprima validaciones, pruebas o controles de seguridad.

Repositorio anunciado: https://github.com/DietrichGebert/ponytail

### Graphify
Candidato para generar un mapa local del repositorio y documentos. Antes de usarlo, revisar qué archivos procesa, exclusiones, datos enviados fuera del equipo y dependencias. El primer ensayo debe usar un clon sin secretos y solo lectura.

Repositorio anunciado: https://github.com/Graphify-Labs/graphify

### OmniRoute
No adoptar en esta fase. Es una pasarela local a proveedores externos; la existencia de niveles gratuitos no garantiza cuota suficiente, privacidad, disponibilidad ni compatibilidad con los términos de cada proveedor. Requiere evaluación de cada proveedor y autorización expresa antes de conectar cuentas o claves.

Repositorio anunciado: https://github.com/diegosouzapw/OmniRoute

### PhoneBox
Candidato opcional para un panel de supervisión en Android. No instalar APK ni activar depuración USB hasta revisar releases, permisos, red, autenticación y modelo de amenazas. La conexión Wi-Fi/USB debe quedar aislada y sin acceso a acciones críticas de REGI por defecto.

Repositorio anunciado: https://github.com/ersinkoc/phonebox

## Prueba de aceptación para futuras skills

Una skill solo se considera apta cuando:
- su fuente y licencia se verifican;
- su contenido puede revisarse antes de ejecutarse;
- no requiere pagos ni claves no autorizadas;
- funciona en un entorno de prueba sin secretos;
- produce salidas estructuradas y auditables;
- incluye pruebas negativas para acciones prohibidas;
- no publica, compra, contacta ni modifica producción;
- el propietario aprueba expresamente cualquier permiso adicional.

## Decisión actual

Prioridad: diseñar y probar internamente las seis skills de REGI con procedimientos propios, empezando por spec_project, plan_work y test_change. No instalar todavía Ponytail, OmniRoute, Graphify, Agent Skills ni PhoneBox. No se han creado agentes activos ni se han concedido permisos nuevos.

## Registro de evidencia

- Captura aportada por el propietario del perfil @pietrodrame.ai, 15-12-2026.
- Publicación indexada sobre cuatro herramientas para Claude Code: https://imginn.com/p/DghVRvGBtPg/
- Guía técnica independiente con requisitos, comandos y advertencias: https://www.josegerardo.ai/recursos/herramientas-vibe-coding-claude-code
- Publicación indexada de PhoneBox: https://instastatistics.com/id-id/pietrodrame.ai/Dgme31XvvAl
- Publicación indexada de Free Claude Code: https://instastatistics.com/it-it/pietrodrame.ai/DgdCnaiATXM

Nota: las publicaciones y guías de terceros son fuentes de investigación, no prueba de que una herramienta sea segura, gratuita sin límites o apropiada para producción.
