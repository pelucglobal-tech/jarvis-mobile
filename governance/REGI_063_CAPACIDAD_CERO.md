# REGI-063 — capacidad de trabajo hipotética a presupuesto cero

Estado: simulador local verificado, no medidor de cuota de cuenta. Fecha: 2027-01-02.
Base candidata: 15402d3bb975a6d5b88d3078630e9ed794708b9c. Rama aislada: work/chatgpt/REGI-063.
Áreas D08, D35, D36. No se consultan cuentas, tarifas, cuotas, servicios ni datos privados.

## Qué hace

Entrada editable JSON con minutos por ciclo y ventana diaria, número de carriles hipotéticos independientes, reserva de minutos de cada carril, techo interno de unidades por ciclo, y trabajos ficticios con identificador, demanda, duración entera, prioridad (0 es la máxima), coste *adicional supuesto* en céntimos EUR y clasificación interna/offline. Un coste desconocido, positivo o actividad externa se excluye; no se presupone que una estimación cero garantice gratuidad real. No se programa ni ejecuta nada.

Algoritmo determinista voraz por prioridad e ID; cada unidad cabe completa en un carril de un ciclo, no se divide; los minutos de reserva no se emplean. Devuelve cargas y planes por ciclo, capacidad nominal en carril-minutos, trabajo pendiente, motivos de exclusión y ocupación (puntos básicos, redondeo hacia abajo). No busca solución óptima, no modela dependencias, colas concurrentes reales ni latencias. La entrada opcional de observaciones locales se etiqueta como dato manual no verificado o fixture, se muestra aparte, no modifica la planificación ni prueba uso de servicio.

## Reproducción (biblioteca estándar, Python 3.12.16 probado)

```sh
PYTHONPATH=scripts python -m unittest discover -s scripts -p 'test_regi063_capacity.py' -v
python scripts/regi063_capacity.py --demo-config > capacidad-local.json
python scripts/regi063_capacity.py --config capacidad-local.json
python scripts/regi063_capacity.py --demo
```

Editar únicamente el JSON local (sin secretos ni datos personales). Todos los campos desconocidos, duplicados, tipos ambiguos, límites excesivos o afirmaciones de observación verificada se rechazan. El módulo no guarda datos ni necesita red.

## Evidencia local

26/26 pruebas. El JSON de ejemplo leído desde fichero produce salida byte a byte idéntica a la demo.
Ejemplo ficticio: 120 minutos de ventana, ciclos de 30, dos carriles, 5 min de reserva por carril, máximo 5 unidades/ciclo. Capacidad teórica 200 carril-minutos y techo de 20 unidades; 19 unidades planificadas, 164 carril-minutos utilizados (82% estimado), 36 libres; 7 QA, 9 LEARN, 3 DOCS. Quedan 5 DOCS sin capacidad y 4 unidades excluidas por coste desconocido, positivo o exterior. Ninguna ejecutada. Observación sintética 3 operaciones/18 minutos, separada del cálculo.
Se prueban límites de cada carril/ciclo, conservación de demanda, prioridad, invariancia a permutar trabajos, cero carriles/tiempo/límite, no fragmentación, validación estricta, rechazo de duplicados y coste, no mutación y reproducción.

## Límites / siguiente paso

Capacidad nominal, no tiempos medidos ni autonomía real, no cuota verificada, no prueba de ejecución, no certifica que un proveedor sea gratuito. La estimación debe sustituirse con medidas locales reales revisadas y las dependencias deben pasar por el priorizador separado antes de proponer un plan; cualquier uso de servicio exige autorización y verificación de coste. No toca configuración, roles, producción ni workflows; sin CI remota, coste operativo externo 0 €.
