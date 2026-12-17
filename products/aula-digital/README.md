# Aula Digital · Catálogo de productos

Este índice organiza los materiales preparados para Aula Digital. Los estados describen el trabajo dentro del repositorio; no implican publicación, ventas ni disponibilidad comercial.

## Kit práctico de IA v1

**Carpeta:** `kit-practico-ia-v1/`

- **Guía completa:** `GUIA_25_PLANTILLAS.md` — 25 plantillas en cinco bloques prácticos.
- **Muestra gratuita:** `MUESTRA_GRATUITA_5_PLANTILLAS.md` — selección breve para evaluar el enfoque.
- **Cuaderno de siete días:** `CUADERNO_7_DIAS.md` — práctica progresiva y revisión crítica.
- **Ficha de producto:** `FICHA_PRODUCTO_Y_VALIDACION.md` — público, propuesta de valor, hipótesis y métricas que faltan por validar.
- **Vista previa web:** `vista-previa/index.html` — demostración estática, sin pagos ni recogida de datos.

## Preparación técnica

- El empaquetador ZIP y el manifiesto de integridad se mantienen como herramientas de preparación.
- La calculadora económica sirve para simular escenarios; no sustituye tarifas reales, asesoramiento fiscal ni datos de ventas.
- Los controles de calidad revisan originalidad, utilidad, derechos y revisión editorial antes de considerar un contenido apto para revisión del propietario.

## Flujo de trabajo

1. Redactar y revisar el material.
2. Ejecutar las comprobaciones automáticas.
3. Corregir fallos y verificar enlaces y archivos.
4. Presentar el paquete al propietario para su aprobación.
5. Solo después de una autorización expresa, estudiar plataforma, precio, condiciones, impuestos y publicación.

## Límites permanentes

- No se publican productos ni se abren cuentas comerciales automáticamente.
- No se realizan compras, gastos, pagos ni compromisos.
- No se contacta con terceros ni se comparten datos sin autorización expresa.
- No se prometen ingresos ni se presentan hipótesis como demanda validada.
- La decisión final corresponde al propietario.

## Próxima validación comercial

Antes de elegir plataforma o precio habrá que validar: utilidad real con usuarios de prueba, claridad de licencia y derechos, costes y comisiones vigentes, tratamiento fiscal aplicable y proceso de reembolso. No se debe asumir que una plataforma es gratuita o adecuada sin comprobar sus condiciones actuales.

## Kit de procesos para pequeños negocios v1

**Carpeta:** `kit-procesos-pequenos-negocios/`

- **Guía:** `GUIA_20_PROCESOS.md` — 20 procesos agrupados en cuatro áreas.
- **Muestra:** `MUESTRA_5_PROCESOS.md` — cinco fichas de ejemplo.
- **Ficha de validación:** `FICHA_PRODUCTO.md` — hipótesis de público, prueba de utilidad y métricas pendientes.

Estado: borrador interno, sin publicación ni ventas. Debe superar revisión de calidad y validación de utilidad antes de plantear distribución.

### Herramienta complementaria: matriz de automatización

Dentro de `kit-procesos-pequenos-negocios/` se ha añadido una matriz CSV y una guía para puntuar repetición, claridad de reglas, digitalización, juicio humano, sensibilidad de datos e impacto externo. El script `scripts/regi_automation_suitability.py` genera un informe CSV de clasificación; no ejecuta tareas ni concede permisos. Las tareas con impacto externo quedan bloqueadas para ejecución automática, y las candidatas internas siguen requiriendo aprobación del propietario y pruebas simuladas.

## Kit de calendario editorial de 30 días v1

**Carpeta:** `kit-calendario-editorial-30-dias/`

- **Guía:** `GUIA_CALENDARIO_30_DIAS.md` — 30 ideas variadas, cinco pilares y controles editoriales.
- **Muestra gratuita:** `MUESTRA_7_IDEAS.md` — siete ideas y ficha breve de producción.
- **Ficha de producto:** `FICHA_PRODUCTO.md` — público hipotético, valor propuesto y validación pendiente.

Estado: borrador interno. No programa ni publica contenido. Las publicaciones requieren revisión y autorización específicas.

## Herramienta interna: manifiesto e integridad de paquetes

`scripts/regi_product_manifest.py` genera `MANIFEST.json` y `MANIFEST.md` para una carpeta de producto. Incluye rutas relativas, tamaño en bytes y huella SHA-256 por archivo. No modifica los materiales fuente, no comprime ni distribuye el producto y no concede aprobación comercial.

Ejemplo desde la raíz del repositorio:

```bash
python scripts/regi_product_manifest.py products/aula-digital/kit-calendario-editorial-30-dias ./salida-manifiesto
```

La herramienta excluye los propios manifiestos para evitar que el inventario se incluya a sí mismo. La carpeta de salida debe dedicarse a ese inventario; los manifiestos se generan allí y pueden reemplazar archivos homónimos.

## Auditor automático del catálogo

`scripts/regi_catalog_readiness.py` revisa cada carpeta de producto y genera un CSV que indica si existen guía, muestra y ficha de producto. Distingue entre documentación incompleta y documentación lista para revisión humana. En todos los casos fija `publication_authorized=no`: completar documentos nunca equivale a autorizar una publicación.

Ejemplo desde la raíz del repositorio:

```bash
python scripts/regi_catalog_readiness.py products/aula-digital ./informe-catalogo.csv
```

La auditoría es local y de solo lectura sobre los materiales fuente. No verifica demanda, licencias, exactitud de fuentes ni condiciones comerciales, y no publica ni distribuye archivos.

## Planificador de producción por lotes

`scripts/regi_production_planner.py` ordena ideas usando cuatro valoraciones explícitas (impacto, reutilización, esfuerzo y riesgo, cada una de 1 a 5). Produce un CSV priorizado, señala duplicados y marca todas las filas como `pendiente_revision`. La puntuación es una ayuda transparente para ordenar trabajo, no una predicción de ventas ni una decisión autónoma.

Ejemplo:

```bash
python scripts/regi_production_planner.py products/aula-digital/PLAN_PRODUCCION_EJEMPLO.csv ./plan-produccion.csv
```

El planificador no crea contenido por sí mismo, no asigna tareas a personas, no publica y no autoriza gastos ni acciones externas. Las puntuaciones de ejemplo son ilustrativas y deben sustituirse por valoraciones revisadas.


## Ejecución integral local (preparación por lotes)

`scripts/regi_aula_batch_pipeline.py` reúne en una sola ejecución la auditoría del catálogo, el plan de producción, la generación de briefs editoriales y los inventarios SHA-256 de cada producto. Es una operación local y determinista basada en los CSV de entrada; no investiga en internet ni genera ventas o demanda.

Ejemplo desde la raíz del repositorio:

```bash
python scripts/regi_aula_batch_pipeline.py --salida ./salidas/regi-aula-2026-12-17
```

La carpeta de salida debe ser nueva: el proceso rechaza sobrescribirla. El resumen `RESUMEN.json` deja explícitamente `publication_authorized=false`, `external_actions_performed=false` y `spending_authorized=false`. Los documentos generados siguen siendo borradores pendientes de revisión. El pipeline prepara todos los resultados en una carpeta temporal y solo publica la carpeta local definitiva si todos los pasos terminan correctamente. Si falla, elimina su carpeta temporal y no deja una salida parcial.


### Verificación de integridad documental

La auditoría del catálogo comprueba también que cada guía, muestra y ficha requerida pueda leerse como UTF-8 y no esté vacía. El CSV separa documentos ausentes, vacíos o ilegibles y rechaza sobrescribir un informe existente. Esta comprobación técnica no evalúa la calidad editorial ni autoriza distribución.


## Comparador de versiones de productos

`scripts/regi_manifest_diff.py` compara dos inventarios `MANIFEST.json` y detecta archivos añadidos, eliminados, modificados o sin cambios mediante sus huellas SHA-256. Comprueba que ambos manifiestos correspondan al mismo producto, rechaza rutas inseguras, entradas duplicadas y hashes inválidos. No modifica los manifiestos ni los materiales originales y nunca autoriza publicación.

Ejemplo:

```bash
python scripts/regi_manifest_diff.py ./version-anterior/MANIFEST.json ./version-actual/MANIFEST.json --salida ./informe-cambios.json
```

El archivo de informe debe ser nuevo; no se sobrescribe. El resultado es una comparación técnica para revisión humana, no una aprobación de distribución.


## Expediente automático de revisión del propietario

Cada ejecución integral genera REVISION_PROPIETARIO.md. Reúne comprobaciones editoriales, derechos, privacidad, accesibilidad, validación, condiciones comerciales y revisión del paquete, además del estado documental por producto. Todas las casillas quedan sin marcar y la decisión final aparece como pendiente. El documento organiza la revisión; no concede permisos ni sustituye la autorización expresa del propietario.


## Empaquetador ZIP verificable

`scripts/regi_product_package.py` crea un ZIP reproducible a partir de una carpeta de producto, con orden estable y marcas de tiempo fijas. Excluye cachés y temporales, rechaza enlaces simbólicos y rutas de salida dentro del producto, comprueba el CRC y compara cada archivo del ZIP con su SHA-256 original. No sobrescribe paquetes existentes. Devuelve tamaño, número de archivos y huella SHA-256; la verificación técnica no autoriza publicación ni distribución.

Ejemplo desde la raíz del repositorio:

```bash
python scripts/regi_product_package.py products/aula-digital/kit-practico-ia-v1 ./salidas/kit-practico-ia-v1.zip
```

La ejecución integral también genera un ZIP verificado por producto en `paquetes/`. Comprueba CRC y SHA-256 antes de incluir su resumen en `RESUMEN.json`; los paquetes son artefactos locales preparados para revisión, no publicaciones ni distribuciones automáticas.

## Auditor de repetición entre productos

`scripts/regi_content_repetition_audit.py` compara párrafos extensos de Markdown entre carpetas de productos mediante similitud de trigramas. Señala posibles repeticiones para revisión editorial humana; no detecta plagio, no determina infracciones y no elimina ni modifica contenido. Las coincidencias pueden ser plantillas o reutilización legítima. El pipeline integral genera `INFORME_REPETICION_CONTENIDO.md` y añade el número de candidatos a `RESUMEN.json`.

Ejemplo:

```bash
python scripts/regi_content_repetition_audit.py products/aula-digital/kit-practico-ia-v1 products/aula-digital/kit-procesos-pequenos-negocios --salida ./informe-repeticion.md
```


## Cola automática de mejoras

`scripts/regi_product_improvement_queue.py` convierte las auditorías documentales y de repetición en una cola determinista de propuestas priorizadas. Genera `COLA_MEJORAS.json` y `COLA_MEJORAS.md` dentro del pipeline integral. Los documentos incompletos se priorizan como alta; las revisiones editoriales y posibles repeticiones quedan como media. Los IDs son estables para facilitar seguimiento. La cola no modifica productos, no aprueba tareas y no ejecuta acciones: cada propuesta requiere revisión del propietario. El resumen registra propuestas y aprobaciones (siempre cero en esta fase).


## Propuesta de nuevas versiones

`scripts/regi_version_review.py` compara dos manifiestos SHA-256 y prepara una propuesta de versión semántica y un borrador de cambios. Archivos eliminados sugieren revisar un cambio mayor; archivos añadidos o modificados, uno menor; sin cambios, uno de parche. Es una heurística conservadora, no una regla universal: el propietario debe revisar el impacto real. No modifica versiones, productos ni manifiestos y no autoriza publicación. Ejemplo:

```bash
python scripts/regi_version_review.py anterior/MANIFEST.json actual/MANIFEST.json --version-actual 1.0.0 --salida revision-version.md
```


## Cola de trabajo por dependencias

`scripts/regi_work_queue.py` organiza tareas en bloques paralelos según sus dependencias declaradas. Comprueba IDs duplicados, dependencias inexistentes, autorreferencias y ciclos. Las tareas del mismo bloque no dependen entre sí; los bloques posteriores esperan a los anteriores. La salida queda siempre como `pendiente_revision_propietario`: es una planificación, no una ejecución, asignación a agentes ni autorización. Entrada CSV: `id,tarea,depende_de`; separa varios IDs con punto y coma. Ejemplo:

```bash
python scripts/regi_work_queue.py tareas.csv cola-planificada.csv
```


## Simulador económico de productos digitales

`scripts/regi_product_economics.py` calcula escenarios ilustrativos por unidad: precio introducido, coste variable, comisión porcentual y fija, reserva fiscal orientativa y unidades necesarias para cubrir costes fijos mensuales. Usa aritmética decimal, valida porcentajes y costes, y deja claro que no es una previsión de ventas ni asesoramiento fiscal. No consulta tarifas de plataformas, no inventa ventas, no recomienda un precio y no publica ni compra nada. Los valores de `ESCENARIOS_ECONOMICOS_EJEMPLO.csv` son ejemplos hipotéticos; sustituir comisiones y reservas por datos verificados antes de tomar decisiones.

Ejemplo:

```bash
python scripts/regi_product_economics.py products/aula-digital/ESCENARIOS_ECONOMICOS_EJEMPLO.csv ./informe-economico.json
```

El informe marca siempre `sales_forecast=false`, `publication_authorized=false` y `spending_authorized=false`. Si la contribución estimada por unidad es cero o negativa, no calcula un punto de equilibrio.


## Comparador de escenarios de volumen

`scripts/regi_sales_scenario.py` compara volúmenes hipotéticos introducidos manualmente (por ejemplo 0, 1, 5, 10 o 25 unidades) con una contribución estimada por unidad y costes fijos mensuales. Muestra el saldo ilustrativo y si ese escenario cubriría los costes fijos. No registra ventas, no valida demanda, no pronostica ingresos y no recomienda volúmenes. La contribución por unidad debe proceder de un escenario revisado con comisiones y costes reales; los valores del CSV de ejemplo son ficticios.

Ejemplo:

```bash
python scripts/regi_sales_scenario.py products/aula-digital/ESCENARIOS_VOLUMEN_EJEMPLO.csv ./escenarios-volumen.json
```

El informe marca siempre `sales_forecast=false`, `demand_validated=false`, `publication_authorized=false` y `spending_authorized=false`.


## Panel consolidado de cartera

`scripts/regi_portfolio_dashboard.py` combina el CSV de auditoría documental y el plan de producción, con informes económicos y de sensibilidad de volumen opcionales. Resume productos pendientes de revisión, prioridades de ideas y alertas de escenarios sin contribución positiva o que no cubren costes fijos en ninguno de los volúmenes hipotéticos. No vincula por aproximación nombres de productos: muestra los identificadores que aparecen en los informes de entrada. No calcula demanda, no pronostica ventas, no decide prioridades nuevas y no autoriza acciones.

Ejemplo (usando informes ya generados):

```bash
python scripts/regi_portfolio_dashboard.py ./salida/catalogo.csv ./salida/plan-produccion.csv ./salida/panel-cartera.json --economics ./informe-economico.json --volume ./escenarios-volumen.json
```

La salida se crea una sola vez y rechaza sobrescribir. Sus indicadores de autorización siempre quedan en falso; es un expediente de revisión para el propietario.


## Generador de estructuras de productos por lotes

`scripts/regi_product_scaffold_generator.py` convierte un CSV de ideas preparado por el propietario en carpetas de borrador independientes. Cada carpeta incluye README, ficha de producto, estructura de guía, muestra preliminar y lista de control de calidad. La herramienta crea estructura y campos de trabajo; no inventa investigación, no completa contenido final, no valida demanda y no crea precios. Valida el esquema, campos obligatorios, slugs seguros y duplicados. Construye en una carpeta temporal y solo renombra la salida completa al terminar; rechaza sobrescribir destinos existentes.

Entrada de ejemplo: `IDEAS_PRODUCTOS_BORRADOR.csv`.

Ejemplo desde la raíz del repositorio:

```bash
python scripts/regi_product_scaffold_generator.py products/aula-digital/IDEAS_PRODUCTOS_BORRADOR.csv ./salidas/borradores-productos
```

La salida incluye `GENERACION.json` y marca siempre aprobación del propietario requerida, publicación no autorizada, gasto no autorizado y acciones externas no realizadas. Los borradores deben ser completados, verificados y revisados antes de cualquier decisión.


### Generación integrada de nuevos productos

El pipeline integral también acepta un CSV de ideas de producto mediante `--ideas-productos` (por defecto usa `IDEAS_PRODUCTOS_BORRADOR.csv`). En la misma ejecución crea las estructuras preliminares en `borradores-productos/`, junto con la auditoría del catálogo, briefs, inventarios, ZIPs y expediente de revisión. Si el CSV de productos es inválido, se cancela toda la ejecución y se elimina la carpeta temporal; no queda una salida parcial. El resumen registra cuántas estructuras se crearon. Estos documentos son esqueletos, no contenido final ni productos listos para vender.

Ejemplo:

```bash
python scripts/regi_aula_batch_pipeline.py --salida ./salidas/regi-aula-lote-01
```

La generación de estructuras está integrada en la ejecución de consola y no modifica el catálogo fuente. Sigue siendo obligatorio completar y verificar el contenido, y obtener autorización expresa antes de cualquier publicación, gasto o contacto externo.


### Panel de cartera integrado

Cada ejecución del pipeline genera también `PANEL_CARTERA.json`, un resumen consolidado de productos listos para revisión humana, ideas pendientes y bloqueos documentales. El panel se construye a partir de los CSV generados en esa misma ejecución, por lo que no necesita informes externos ni datos comerciales inventados. Sus indicadores de publicación, gasto y acciones externas permanecen desactivados; no es una previsión de ventas ni una autorización.


### Control de calidad del lote

El pipeline genera `CONTROL_CALIDAD.json` para separar las comprobaciones técnicas de la aprobación humana. Resume documentación incompleta, posibles repeticiones editoriales, paquetes ZIP no verificados y nuevos esqueletos aún sin revisión. Un resultado sin bloqueos técnicos no significa que el producto esté aprobado ni listo para vender: la revisión humana sigue siendo obligatoria y las autorizaciones de publicación, gasto y acciones externas permanecen en `false`.


### Auditoría automática de borradores

`scripts/regi_draft_content_audit.py` revisa los esqueletos generados para detectar documentos ausentes, archivos vacíos o ilegibles, marcadores de contenido pendiente y textos demasiado cortos. Produce un informe JSON por producto y se ejecuta dentro del pipeline como `AUDITORIA_BORRADORES.json`. Esta comprobación mide completitud estructural, no exactitud, originalidad, utilidad ni demanda; incluso un borrador sin incidencias requiere revisión humana y no queda autorizado para publicación.


### Borradores prácticos con contenido inicial

El generador de estructuras ahora produce una primera versión más desarrollada de la guía y su muestra: diagnóstico, módulos de trabajo, tablas de proceso, ejercicios, hojas de prueba, revisión y mantenimiento. El contenido se construye únicamente a partir de los campos de la ficha y de estructuras generales; no incorpora investigación externa ni inventa fuentes o resultados. Sigue siendo un borrador: las afirmaciones específicas, los ejemplos, la exactitud, los derechos y la utilidad deben revisarse antes de cualquier distribución.


Cada borrador incorpora además `PLAN_VALIDACION.md`: un plan interno para revisar comprensión, seguimiento de ejercicios, consistencia entre documentos, fuentes/derechos y accesibilidad móvil. Sus resultados empiezan como pendientes; no realiza encuestas, contactos ni publicación y no constituye una validación de demanda.


### Auditoría reforzada y puerta de calidad integrada

La auditoría de borradores exige ahora también `PLAN_VALIDACION.md`. El control de calidad del lote recibe sus resultados y añade un bloqueo explícito cuando detecta documentos ausentes, vacíos, ilegibles, demasiado cortos o con marcadores pendientes. El resumen registra cuántos borradores se han auditado. Resolver incidencias técnicas no valida exactitud, demanda ni derechos: la revisión editorial y la autorización del propietario siguen siendo obligatorias.


## Mapa editorial automático

`scripts/regi_product_editorial_map.py` crea un índice navegable de los documentos Markdown de cada producto: lista los archivos, cuenta palabras y recoge sus encabezados. Señala encabezados repetidos y errores UTF-8. El pipeline genera `MAPA_EDITORIAL.md` para el catálogo y `MAPA_BORRADORES.md` para los esqueletos recién generados, además de incluir sus contadores en `RESUMEN.json`. Es una ayuda de navegación y cobertura estructural: no certifica exactitud, utilidad, derechos ni calidad editorial, y nunca autoriza publicación.
