# REGI-060 — laboratorio formativo interno de continuidad

Estado: herramienta local verificada con casos sintéticos; no acredita entrenamiento ni actividad de agentes reales.
Base candidata: eea532406aafce4b07b090f2361858c09446282f.
Áreas verificadas en el catálogo: D31 (Memoria, datos y continuidad), D33 (Pruebas y aseguramiento de calidad), D34 (Formación y aprendizaje interno), D38 (Gestión de riesgos y continuidad), D42 (Auditoría, gobierno y transparencia). D13 excluido.

16 situaciones originales de recuperación no destructiva, tratamiento de evidencia, coste cero y decisiones que requieren al propietario. Cuatro opciones con retroalimentación individual y desglose por área. No evalúa permisos vivos, no modifica registros de agentes ni usa datos reales. Es un ejercicio manual (no un autorizador automático).

## Ejecutar (Python 3.12.16; biblioteca estándar)

```sh
PYTHONPATH=scripts python -m unittest discover -s scripts -p 'test_regi060_training.py' -v
python scripts/regi060_training.py --questions
python scripts/regi060_training.py --demo
python scripts/regi060_training.py --answers respuestas.json
```

Para practicar, crear archivo JSON local con claves C01 a C16, cada valor A, B, C o D. No introducir datos de personas ni secretos. La salida contiene feedback y los IDs a repasar. La demo integra deliberadamente cuatro respuestas incorrectas; no es una calificación de persona o agente.

## Evidencia

- 16/16 tests locales: 16 casos únicos, cinco áreas, cuatro opciones, evaluación, detección de errores, puntuación, retroalimentación, idempotencia JSON, rechazo de respuestas incompletas/adicionales/inválidas, claves duplicadas y tamaño excesivo.
- Demo obtenida: 12/16 correctas; revisar C01, C03, C07 y C16; `actions_executed=0`, `certification=false`.
- El ejercitador no altera la reserva ni el ejecutor, no repite auditoría de permisos ni simula restauración real, no accede a recursos privados, no se conecta a servicios ni cambia producción. Sin CI y sin coste externo.

Siguiente paso: revisión de los ejercicios y práctica voluntaria por el propietario; si se amplía, mantener la evaluación formativa separada de permisos y de la contabilidad de resultados reales.
