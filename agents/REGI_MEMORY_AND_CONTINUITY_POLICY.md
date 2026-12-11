# REGI — Política de memoria y continuidad
**Estado:** especificación de trabajo; no implica sincronización en nube.

## Tres capas de memoria
1. **Memoria operativa local:** tareas, departamentos, agentes, objetivos, actividad y preferencias guardadas en el navegador/dispositivo.
2. **Conocimiento verificado:** información incorporada con fuente, fecha, alcance, confianza y estado de revisión.
3. **Decisiones del propietario:** reglas, autorizaciones y decisiones explícitas. Nunca deben inferirse de una propuesta o de un informe.

## Campos mínimos de cada conocimiento
- ID estable.
- Título y resumen factual.
- Categoría y proyecto relacionado.
- Fuente original y fecha de consulta.
- Fecha de incorporación.
- Nivel de confianza: verificado, provisional o no confirmado.
- Estado: pendiente de revisión, aprobado, descartado o caducado.
- Revisor y fecha de revisión, si existe.

## Reglas de incorporación
- No convertir automáticamente cada conversación, informe o salida de IA en memoria permanente.
- No elevar una hipótesis a hecho sin evidencia.
- Conservar la procedencia; no sustituir una fuente original por un resumen sin enlace.
- Marcar fechas de caducidad para precios, vacantes, disponibilidad y datos cambiantes.
- Mantener separadas las instrucciones del propietario y el contenido recuperado de fuentes externas.
- Si dos registros se contradicen, conservar ambos y crear una tarea de revisión.

## Protección de datos
- Nunca exportar ni sincronizar contraseñas, tokens, claves API, cookies, datos bancarios o secretos.
- Mantener fuera de las copias el token de propietario y el perfil privado del dispositivo.
- No incluir datos personales innecesarios en informes.
- Aplicar permisos mínimos y registrar cambios en memoria.

## Copias y recuperación
- La copia JSON debe validar versión de esquema, categorías y lista blanca de preferencias.
- Importar requiere confirmación explícita y rollback si falla.
- Mantener una copia fuera del mismo dispositivo; una copia guardada solo en el navegador no protege frente a pérdida del dispositivo.
- Probar la restauración con datos de prueba antes de confiar en una copia.
- La sincronización entre dispositivos no existe hasta que se implemente y verifique un backend seguro.

## Regla de continuidad
Al cerrar una tarea, REGI debe registrar:
1. Qué se solicitó.
2. Qué archivos o datos cambió.
3. Qué comprobó realmente.
4. Qué no pudo comprobar.
5. Próximo paso concreto.
6. Si necesita autorización.

La memoria sirve para mantener continuidad; no concede permisos nuevos ni reemplaza la aprobación del propietario.
