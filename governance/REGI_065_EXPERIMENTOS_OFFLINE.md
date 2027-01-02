# REGI-065 — laboratorio de experimentos offline

Estado: verificado en fixtures, no mejora aplicada. 2027-01-02.
Base: 15402d3bb975a6d5b88d3078630e9ed794708b9c. Rama: work/chatgpt/REGI-065.
D14/D37/D07 (I+D, innovación, desarrollo); ejemplos D34, D31, D41, D32.

El módulo acepta únicamente cuatro tipos de experimento predefinidos y casos JSON de datos ficticios. Cada uno tiene hipótesis, métrica, dirección, umbral preestablecido, baseline y alternativa computados y diferencia observada. Todos quedan con decisión PENDING_HUMAN_REVIEW incluso si cumplen criterio. No acepta comandos, código arbitrario ni configuración de despliegue. Los resultados no son mediciones de REGI real.

## Reproducción (biblioteca estándar, Python 3.12.16 probado)

```sh
PYTHONPATH=scripts python -m unittest discover -s scripts -p 'test_regi065_experiments.py' -v
python scripts/regi065_experiments.py --demo-cases > ejemplos.json
python scripts/regi065_experiments.py --cases ejemplos.json
python scripts/regi065_experiments.py --demo
```

Editar datos ficticios de los casos preservando esquema. No introducir datos reales ni ejecutar argumentos externos.

## Evidencia

24/24 pruebas ejecutadas. Demo y JSON releído producen salida idéntica byte a byte.

| Caso | Métrica medida en fixture | Base | Alternativa | Umbral | Cumple |
|---|---|---:|---:|---:|---|
| Aprendizaje | temas distintos de una ventana de 4 ejercicios | 2 | 4 | +2 | sí |
| Memoria | escrituras obsoletas/conflictivas simuladas | 2 | 0 | -1 | sí |
| Interfaz | transiciones mínimas en grafo ficticio | 3 | 1 | -1 | sí |
| Automatización | efectos repetidos simulados | 2 | 0 | -1 | sí |
| Control negativo | secuencia sin duplicados | 0 | 0 | -1 | no |

Todos reportados como pendientes de revisión. Pruebas adversariales: caso sin ganancia, grafo inaccesible, ciclo, arco no válido, tipos inválidos, identificadores, duplicados, campos extra, tamaño máximo, determinismo, no mutación y no aplicación. El resultado depende del fixture elegido; no hay muestra estadística ni inferencia de rendimiento real.

## Límites / siguiente paso

Cobertura de temas no equivale a aprendizaje humano; el modelo de memoria no es recuperación/sincronización real ni resuelve conflictos semánticos; navegación no es UI real ni experiencia medida; deduplicación es ejercicio en memoria (sin concurrencia ni persistencia real). Revisar hipótesis y comparar con datos locales autorizados y criterios acordados antes de proponer cualquier cambio. No automodificaciones, ni agentes activados, ni red, ni despliegue, ni CI remota; 0 € de coste externo.
