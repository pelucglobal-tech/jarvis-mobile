# REGI-082 — Revisión independiente de integración CLI

Candidata local de partida: `a3859b6154aa1382980715b3e786118957e19c46`.
Entrega independiente de ChatGPT: `fa037b43e1622114feef075dabade931bc44ad1d`.

## Procedencia

Se obtuvieron los siete commits de origen indicados por el manifiesto.
Se contrastaron directamente los 24 blobs Git y SHA-256 con la rama
REGI-069 y sus commits de origen. Se comprobaron las tres dependencias
REGI-026/033 ya presentes en la candidata: idénticas byte por byte.
No se sobrescribió ninguno de esos archivos. Los 21 originales de
061–066 y el manifiesto REGI-069 se conservan exactos, con las pruebas
originales incluidas (blob del manifiesto
`b53576b7830f1827b42ce637b53409b1c3641367`).

REGI-069 aporta un CLI local, pruebas y documentación. La adaptación
Nexo se limita al CLI, que no está listado entre esos 24 blobs
originales, más cuatro pruebas adversariales independientes.
Se rechazan rutas de entrada/salida con antecesores simbólicos o
traversal, lecturas de ficheros no regulares y de tamaño excesivo.
La lectura acotada usa descriptor sin seguimiento de enlace final.
La verificación de salida comprueba asimismo que el marcador no afirma
reservas, cuota, ejecución o aplicación automática. El marcador no es
firma de autenticidad. Se trabaja únicamente con carpetas locales
controladas, no se garantiza seguridad frente a procesos hostiles
con escritura concurrente sobre ellas.

## Validación reproducible

```sh
export PYTHONDONTWRITEBYTECODE=1
tmp=$(mktemp -d)
python scripts/regi069_cli.py --prepare-snapshots "$tmp/copias"
REGI066_SNAPSHOTS="$tmp/copias" PYTHONPATH=scripts python -m unittest -v \
  test_regi026_knowledge_queue test_regi033_review_cards \
  test_regi061_knowledge_search test_regi062_inventory test_regi063_capacity \
  test_regi064_queue test_regi065_experiments test_regi066_interop \
  test_regi069_cli test_regi082_integration_safety
python scripts/regi069_cli.py --demo-request > "$tmp/request.json"
python scripts/regi069_cli.py --request "$tmp/request.json" --output "$tmp/result"
python scripts/regi069_cli.py --verify-output "$tmp/result"
(cd scripts; REGI066_SNAPSHOTS="$tmp/copias" python -m unittest discover -p 'test_*.py')
```

- 203/203 pruebas originales, antes de adaptar; 207/207 después de
  la adaptación (cuatro nuevas). Regresión Python global: 709/709
  con fixture temporal.
- Demo CLI con UTC real: 45 fichas curadas, tres consultas con 1, 1 y
  0 coincidencias, propuestas ficticias LEARN y DOC, dos unidades
  hipotéticas LEARN previstas, DOC pendiente, cinco experimentos
  ficticios; siete artefactos coinciden y el índice se reproduce.
- SHA-256 manifiesto generado:
  `7346bfb42dc428c3ed7c05380072435176bfef7b97372c6da126f064f5ed18a8`.
  Índice: `43f8c86b4755f964376109e58954d33582138bd918158af13a8be1e75e8d9379`.
  Ambos coinciden con la demo original.
- Pruebas originales REGI-066 conservadas con su fixture preparada
  en temporal mediante `--prepare-snapshots`. No se altera su entorno
  global ni su manifiesto. El workflow de QA aislada queda restringido
  a push de la rama exacta de revisión; no cambia triggers existentes.

No implica cuota gratuita de servicios, capacidad efectiva en
producción, aprobación humana, reservas reales, verificación externa
de fuentes ni agentes activos. Cero inferencias, gastos y unidades
ejecutadas; sin memoria activa, publicación, producción, ni runtime.
