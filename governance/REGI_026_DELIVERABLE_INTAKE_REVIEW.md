# Revisión independiente del prototipo de control de entregables

Base revisada: candidata d1675ebace19005cd7c6fdef74c27379de614da2 (REGI-025; árbol 40730d9c343910f512d4f8ddefd1619bb300f779). Prototipo de ChatGPT: REGI_control_entregables.zip, SHA-256 900cdf585fc022a628aaed1bb5f9c65b6d87ddde54f116e04452fe775a350aa5. Cuatro archivos de texto (quality.py, test_quality.py, evidence.txt, README.md): se inspeccionaron antes de ejecutar. 7/7 pruebas originales reproducidas, todas sobre fixtures, no sobre un entregable comercial ni ejecución de agentes.

## Qué añade (y qué no)

La función original comprueba formato de departamento, SHA-256 de bytes y un booleano de pruebas, pero acepta perfil ficticio, commit formalmente correcto sin comprobar origen, derechos y aceptación declarados sin evidencia. La mejora es un control de **ingreso de archivos de entregable**, independiente del ejecutor de las 28 operaciones y de sus seis revisores por perfil. Esos revisores examinan resultados de un ciclo, no un archivo externo y su informe de pruebas. Tampoco sustituye el módulo de revisión de fuentes/derechos: una referencia registrada no acredita licencia ni veracidad.

El nuevo módulo comprueba:
- departamento y perfil del catálogo suministrado, coincidencia de departamento, perfil registrado no activo y permisos declarados todos false; D13 rechazado;
- SHA de fuente declarado y de pruebas iguales al commit comprobado por el llamante (no basta un valor de 40 caracteres);
- integridad de bytes de entregable y bytes de informe de pruebas frente a SHA-256 esperado; límites de 5 MB y 1 MB;
- base de derechos permitida, referencia de derechos/aceptación y referencia de prueba obligatorias, con formato restringido y sin acceso a red;
- recuentos de pruebas declarados enteros, completos, sin fallos y sin booleanos; esquema cerrado, claves JSON duplicadas, profundidad y tamaño acotados, sin eco del contenido o de referencias no válidas.

Salida siempre blocked o human_review_required; jamas VERIFIED, execute ni publish. No se modifica catálogo, permisos, producción, ni se abren llamadas de IA. Los recuentos declarados, hashes y la referencia de CI requieren examen independiente: este módulo no ejecuta las pruebas de terceros ni verifica autenticidad de informes, aprobación editorial o legal. El llamante debe comprobar fuera del módulo SHA y catálogo de origen en el repositorio autorizado y no usar su propia entrada como confirmación. Un hash correcto no certifica el contexto o legitimidad de los bytes. Los resultados no son agentes nuevos en ejecución.

## Uso

Desde el checkout que incorpore el módulo:

    python scripts/regi026_deliverable_intake.py --record /ruta/manifest.json --artifact /ruta/archivo --test-report /ruta/informe --catalog preview/v0835/regi-org-catalog-v1.json --confirmed-source-commit SHA_COMPROBADO

No ejecutar con valores de marcador. El manifest es un JSON con exactamente department, profile, acceptance_ref, rights_basis, rights_ref, source_commit, expected_sha256, test_evidence. test_evidence contiene exactamente source_commit, report_sha256, evidence_ref, passed, failed, total. El SHA esperado y SHA del informe deben calcularse sobre sus bytes. Las referencias aceptan rutas relativas simples o URL de run/job de GitHub del repositorio REGI; no se siguen URLs. Código de salida 0 significa **consistencia estructural para posterior revisión humana**, no aceptación ni autorización; 2 bloquea. La entrada no puede activar ejecución. Use exclusivamente archivos propios o autorizados, no secretos ni informes privados en ramas públicas.

## Pruebas reproducidas

- Prototipo original: 7/7, fixtures de prueba.
- Módulo endurecido: 21/21, incluidos CLI, duplicados, JSON anidado, constantes no finitas, perfil ajeno/inexistente/duplicado, permisos, D13, hashes alterados, tamaños, commit de fuente/informe y derechos/aceptación. Una prueba puede recorrer varios casos de rechazo.
- Catálogo real de la candidata, con archivos de datos ficticios: 66 perfiles probados, 65 candidatos a revisión humana y 1 bloqueo E002/D13. No representa 65 entregables reales, activaciones o pruebas reales de otros agentes.
- Reproducir tests específicos: `cd scripts && python -m unittest -v test_regi026_deliverable_intake.py`.

No se modificaron los archivos de revisores existentes. La integración, CI completa y cualquier ejecución periódica deben ser decididas por Nexo con reserva propia en el registro, comprobando la candidata real. No se publicaron archivos privados ni se utilizó un servicio de pago.
