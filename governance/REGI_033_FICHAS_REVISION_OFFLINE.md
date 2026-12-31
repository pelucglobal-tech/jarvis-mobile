# REGI-033 — Fichas de aprendizaje pendientes de revisión

## Entregable

`scripts/regi033_review_cards.py` convierte la cola curada REGI-026 en
artefactos locales concretos por departamento. Cada ficha conserva el
identificador de evidencia, fuente, autor, consulta, afirmación, limitación,
acción y criterio de aceptación. Incluye la fecha UTC hasta la que puede
revisarse el registro (inclusive), el estado `pending_review` y la exigencia
de revisión humana. No concede permisos de ejecución ni de publicación.
No entrega cursos, acciones realizadas ni nuevas fuentes contrastadas.

- Reconcilia la cola actual con el corpus curado y su hash de blob, evaluado
  con fecha UTC real. Ante elementos rechazados, caducados, duplicados,
  contradictorios, fuera de alcance o sin permisos seguros, no materializa.
- Una ficha por pareja evidencia/departamento; el SHA-256 de JSON canónico
  sin identificador determina la identidad de la ficha. Cada departamento
  tiene un artefacto `DNN-<bundle_id>.json`, cuyo identificador es el SHA-256
  del contenido sin `bundle_id`. La fecha de evaluación no se incorpora al
  identificador, para conservarlo cuando la misma fuente sigue vigente.
- Requiere un directorio local existente y confiable. Apertura POSIX mediante
  descriptores de directorio y `O_NOFOLLOW` (sin segmentos `..` ni enlaces
  simbólicos); ficheros temporales exclusivos, enlace atómico sin reemplazar
  el destino. Un nombre existente solo se reutiliza si contiene exactamente
  los mismos bytes. Colisiones o archivos inseguros fallan cerrado.
- No usa red, APIs, secretos, memoria activa ni servicios de pago. No
  garantiza integridad ante otro proceso con permisos de modificación sobre
  el mismo directorio, ni una transacción de todos los archivos ante fallos
  de sistema; un reintento reutiliza los artefactos idénticos.
  La verificación de fuentes externas sigue pendiente y las fichas deben
  revalidarse antes de reutilizarlas después de su vencimiento.

## Ejecución reproducible

```sh
python -m unittest discover -s scripts -p 'test_regi033_*.py' -v
destino=$(mktemp -d)
python scripts/regi033_review_cards.py "$destino"
python scripts/regi033_review_cards.py "$destino"
```

Ejecución directa local en UTC el 31/12/2026 y corpus actual:

- 7 fuentes curadas, 26 departamentos, 45 fichas de revisión.
- Primera ejecución: 26 archivos creados, 0 reutilizados; segunda:
  0 creados, 26 reutilizados, sin duplicados.
- 7/7 pruebas específicas superadas: reconciliación e identidad, estabilidad
  entre fechas vigentes, caducidad sin archivos, mutaciones contradictorias,
  reintentos y colisiones, enlaces simbólicos, navegación de rutas.
- No significa 45 acciones ejecutadas, 26 departamentos autónomos, ni
  verificación externa de fuentes o derechos de reproducción. Se conserva
  la restricción de referencia sin copiar fuentes.

Sin cambio de memoria activa, programación, facturación, permisos,
producción ni publicación.
