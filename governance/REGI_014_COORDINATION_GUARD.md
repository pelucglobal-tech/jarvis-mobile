# REGI-014 — Validador de coordinación Nexo/ChatGPT
**Entregable:** código operativo offline y pruebas; no integra, despliega ni programa tareas por su cuenta. Candidato de origen: 676f55dda3e80b06d4432822188b8e77665a74c8. Rama independiente: work/chatgpt/REGI-014.

## Uso
Desde raíz, con la copia exacta del registro tomada en el instante de consulta:
```sh
python scripts/regi014_coordination_guard.py REGI_COORDINACION_NEXO_CHATGPT.md
python -m unittest discover -s scripts -p 'test_regi014_coordination_guard.py'
```
El informe JSON ordena las filas disponibles por prioridad, muestra reservas activas, verifica formato y duración (hasta cuatro horas), señala reservas vencidas para revisión humana, conflictos potenciales de archivos, ramas incorrectas, duplicados y la exclusión D13. Sale con código 2 ante incidencias. No modifica nada.

Para preparar una reserva nueva, use el SHA de blob recibido de la API de GitHub, no el SHA del commit. El comando requiere una fila POR TOMAR, una rama derivada del responsable y el ID de tarea, alcance explícito y ausencia de incidencias:
```sh
# Ejemplo: usar una fila realmente libre, SHA actual y archivos autorizados.
python scripts/regi014_coordination_guard.py REGI_COORDINACION_NEXO_CHATGPT.md \
  --reserve REGI-099 --assignee ChatGPT --expected-sha SHA_BLOB_REAL \
  --minutes 120 --path scripts/ejemplo.py > propuesta.md
```
REGI-099 y SHA_BLOB_REAL son marcadores, no una tarea ni un SHA existentes. La salida conserva todas las otras filas y los saltos de línea, sin escribir el registro original. La integración usa el SHA esperado en una actualización de archivo condicional de GitHub; si falla, volver a leer. No forzar ni sustituir reservas vencidas automáticamente.

## Validación
- Python 3.12.16; 15/15 pruebas unitarias aprobadas, incluidas reserva de un solo estado, SHA obsoleto, CRLF, conflictos, caducidad, cruce de medianoche y exclusión D13.
- Ejecución sobre registro real con blob afd02d07cebf9a3e727786fe2312b7e192c8db91, 31/12/2026 08:36 UTC: 15 filas, cinco reservas activas (REGI-002, 006, 007, 014, 015), ningún solapamiento ni incidencia detectada; SHA calculado coincide con GitHub.
- La herramienta no distingue derechos ni permisos reales; no sustituye el protocolo, ni evidencia de ejecución, ni verificación remota de ramas. Los globs se comprueban conservadoramente y las rutas deben versionarse entre acentos graves; los solapamientos posibles requieren revisión. Los permisos, estado y SHA deben revalidarse inmediatamente antes del commit remoto.
- Coste: 0 € en esta ejecución; solo biblioteca estándar, sin servicios externos ni inferencia.
