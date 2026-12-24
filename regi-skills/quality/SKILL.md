---
name: regi-quality
version: 1
description: Audita tareas y contenidos antes de marcarlos como listos para revisión del propietario.
---

# Objetivo
Detectar fallos de exactitud, seguridad, privacidad, derechos, accesibilidad y coste antes de aceptar una entrega interna.

# Cuándo activarla
Antes de cerrar una tarea, aceptar un borrador o proponer un despliegue.

# Entradas
Artefacto, criterios de aceptación, pruebas ejecutadas y evidencias.

# Procedimiento
1. Verificar que la evidencia corresponde a la versión exacta revisada.
2. Evaluar exactitud, completitud, claridad y accesibilidad.
3. Revisar privacidad, secretos, permisos y acciones externas.
4. Confirmar licencias y atribución de recursos.
5. Verificar presupuesto 0 € y ausencia de facturación/overage.
6. Distinguir pruebas ejecutadas, omitidas, simuladas y pendientes.
7. Emitir PASS o FAIL por criterio con evidencia y corrección concreta.

# Herramientas permitidas
Lectura de artefactos y ejecución de pruebas locales o workflows de QA ya autorizados; no ampliar permisos.

# Prohibiciones
No comprar, publicar, contactar ni desplegar recursos o cambios externos sin aprobación expresa del propietario. No aprobar por intuición ni cambiar configuración de facturación.

# Criterios de calidad
- Ningún FAIL crítico.
- No se ocultan pruebas no ejecutadas.
- No se confunde workflow success con calidad del contenido.
- Todo cambio de producción exige autorización del propietario.

# Formato de salida
PASS/FAIL; criterio; evidencia; riesgo; corrección; pruebas pendientes; decisión requerida del propietario.
