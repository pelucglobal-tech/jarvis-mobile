# REGI-066 — Ensayo de interoperabilidad local, sin integración

**Estado:** verificado en snapshots exactos de cinco entregas. Base candidata de esta rama: `42ce78e35ce8ba4776a0dbf3c83ceb350917b003`. No altera los módulos originales, no incorpora sus cambios a la candidata y no fusiona ramas. No es un coordinador automático, no ejecuta tareas propuestas, no acredita permisos, cuotas, aprendizaje ni aceptación en producción.

## Procedimiento reproducible

Con Python 3.12.16 (biblioteca estándar y POSIX), preparar en una carpeta nueva las copias exactas de cada commit. Si un repositorio local autorizado contiene los objetos Git, ejecutar desde su raíz (sin fetch ni red durante el ensayo):

```sh
dest=$(mktemp -d)
for id in 061 062 063 064 065; do mkdir -p "$dest/$id/scripts"; done
git show dd2d5d9846c2231f811fa3dc374e00b3dfd2ebde:scripts/regi061_knowledge_search.py > "$dest/061/scripts/regi061_knowledge_search.py"
git show d28111712594d91e1b8b5613416a9e02d4bf9b98:scripts/regi062_inventory.py > "$dest/062/scripts/regi062_inventory.py"
git show 8b015d7969c8c8679b1243f0cad45ce6dd167703:scripts/regi063_capacity.py > "$dest/063/scripts/regi063_capacity.py"
git show 0057656c0aa3375dec846996d29844a72f1cfd94:scripts/regi064_queue.py > "$dest/064/scripts/regi064_queue.py"
git show 0057656c0aa3375dec846996d29844a72f1cfd94:scripts/regi064_fixture.json > "$dest/064/scripts/regi064_fixture.json"
git show 9a33e9aca135a8f8b9edb3c14295f185184956ef:scripts/regi065_experiments.py > "$dest/065/scripts/regi065_experiments.py"
for dep in regi026_knowledge_queue.py regi026_knowledge_sources.py regi033_review_cards.py; do
  git show "42ce78e35ce8ba4776a0dbf3c83ceb350917b003:scripts/$dep" > "$dest/061/scripts/$dep"
done
REGI066_SNAPSHOTS="$dest" python -m unittest discover -s scripts -p 'test_regi066_*.py' -v
python scripts/regi066_interop.py "$dest" --fault absence_and_change
python scripts/regi066_interop.py "$dest" --reference-date 2027-01-02 --fault duplicate
```

Alternativamente descargar esos archivos exactos mediante el conector GitHub autorizado a las mismas rutas antes de la ejecución local. El módulo incluye tabla de todos los hashes Git blob SHA-1 y SHA-256 conocidos y coteja los 9 archivos antes y después; rechaza extras o enlaces en sus carpetas dedicadas. No necesita Git, red o credenciales para ejecutar. Cada módulo se lanza en proceso Python aislado, sin entorno heredado salvo configuración de idioma, sin bytecode y con guardia de auditoría que rechaza sockets y creación de procesos desde los módulos. No es sandbox OS ni garantía general ante procesos hostiles con permisos de escritura concurrentes. Los 9 archivos snapshot se conservan; los datos generados se crean en carpeta temporal separada y se eliminan al terminar. No se incluyen las copias de otros módulos en esta rama.

`--reference-date` es un replay: fija explícitamente únicamente el reloj de producción de fichas en el subproceso REGI-033 y la evaluación de búsqueda. El argumento predeterminado usa UTC real. Tras vencer las fuentes, no usar el replay histórico como conocimiento vigente; se requiere revalidación antes de materializar fichas nuevas.

## Resultado efectivo, 02/01/2027 UTC

- **9/9 snapshots** coinciden con hashes registrados, antes y después.
- REGI-064 (fixture existente) propone `LEARN`, `DOC`; `TRAIN` aplazada y excluida del simulador, además de tareas bloqueadas, dependientes, externas o no disponibles. No se hizo ninguna reserva.
- Adaptador para este ensayo: prioridades de REGI-063 0 y 1 respetando orden de 064; límite de cuatro prioridades distintas, no intente usarlo como planificador general. Tiempos **estimados ficticios**, no observaciones reales: LEARN 2 × 12 min, DOC 1 × 7 min, un carril, 30 min ciclo y 5 de reserva (25 útiles), tope de 3 operaciones. Resultado: 2 unidades LEARN planificadas, 0 ejecutadas; 1 unidad DOC pendiente, no forzada. Cuota y consumo real no acreditados.
- REGI-061: productor REGI-033 materializó 45 fichas / 26 departamentos / 7 fuentes curadas; búsqueda D31 `service worker` retorna 1 referencia MDN registrada, `pending_review`, dentro del plazo a esa fecha. No revalida fuente externa ni aplica memoria.
- REGI-065: 5 experimentos sintéticos, 4 cumplen criterios y 1 no; **5 decisiones pendientes de revisión humana**. Cero acciones reales.
- REGI-062: manifiesto con 5 archivos temporales (cola, entrada estimada de capacidad, resultado de capacidad, conocimiento, experimentos), SHA-256 y commit de origen, estado declarado PREPARADO. Inventario limpio **5 COINCIDE**, aprobación NO_EVALUADA. Al eliminar experimental y alterar conocimiento: **3 COINCIDE / 1 AUSENTE / 1 CAMBIADO**, requiere revisión, aprobación NO_EVALUADA. En fixture separado, duplicado de contenido: 6 COINCIDE pero dos grupos de duplicidad SHA, requiere revisión igualmente.
- **7/7 pruebas locales**: cadena real positiva, ausencia/alteración, duplicados, ausencia de estimaciones y propuesta externa inyectada, coste desconocido excluido, snapshot adulterado rechazado, replay determinista. Se ejecutó también CLI real UTC con los resultados anteriores.
- 0 ejecuciones de unidades propuestas, 0 reservas, 0 acciones reales, 0 publicaciones/despliegues. Sin CI y sin coste externo.

## Limitaciones y siguiente paso

La cola utiliza disponibilidad declarada, no activos reales; la capacidad usa parámetros ficticios, no cuota. El adaptador solo transforma propuestas del fixture a inputs explícitos del simulador; las propuestas restantes no se marcan completas ni liberan dependencias. El inventario detecta diferencias contra un manifiesto de bytes generado por el propio ensayo: no comprueba veracidad de las afirmaciones, permisos o derechos de uso. La búsqueda y experimentos siguen pendientes de revisión humana. No demuestra conexión ni integración productiva.

Siguiente: revisión independiente de Nexo del diff y módulos originales en sus ramas, con una decisión explícita sobre adaptadores y aceptación posterior. No fusionar, desplegar o ampliar automáticamente. Mantener todos los archivos privados fuera del repo.
