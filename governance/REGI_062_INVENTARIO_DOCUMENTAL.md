# REGI-062 — inventario documental físico offline

**Estado:** verificado en fixtures sintéticos (2027-01-02; Python 3.12.16; Linux).  
**Base candidata:** `15402d3bb975a6d5b88d3078630e9ed794708b9c`.  
**Rama:** `work/chatgpt/REGI-062`.  
**Coste externo:** 0; biblioteca estándar de Python, sin red/CI/cuentas/servicios ni producción.

## Alcance

Herramienta independiente para contrastar archivos concretos y autorizados con un manifiesto local de identidad, versión, ruta, SHA-256 esperado y **estado declarado**. No duplica informe de ciclo, no registra reservas, no revisa derechos ni convierte una coincidencia física en aprobación. No altera originales y no explora directorios ni conecta servicios. El índice siempre declara `approval=NO_EVALUADA`.

El manifiesto JSON tiene claves `schema: 1` y `entries`: cada entrada requiere exactamente `id`, `version`, `path`, `sha256` (64 hex minúsculas) y `declared_state` (PREPARADO/VERIFICADO/BLOQUEADO/CANCELADO/PENDIENTE). El SHA debe proceder de una referencia previamente confiable; calcularlo del archivo que queremos validar y pegarlo como esperado no prueba integridad histórica. Para el ejemplo, el generador suministra expectativas ficticias deliberadamente diferentes.

## Reproducción

Desde raíz del repositorio, Python 3 con `O_NOFOLLOW`/descriptores de directorio POSIX:

```sh
PYTHONPATH=scripts python -m unittest discover -s scripts -p 'test_regi062_inventory.py' -v
python scripts/regi062_demo.py /tmp/regi062-demo-nuevo
python scripts/regi062_inventory.py --root /tmp/regi062-demo-nuevo/fixtures --manifest /tmp/regi062-demo-nuevo/manifest.json > /tmp/regi062-demo-nuevo/index-cli.json
# El script anterior devuelve 1 intencionadamente: hay anomalías.
cmp /tmp/regi062-demo-nuevo/index-cli.json governance/REGI_062_INDICE_EJEMPLO.json
sha256sum governance/REGI_062_INDICE_EJEMPLO.json
```

El directorio de demo debe ser nuevo y controlado. Para comprobar otro conjunto, usar una raíz explícitamente autorizada y manifiesto propio; conservar todos los resultados en local si contienen rutas/identificadores/hashes privados. No compartirlos con terceros ni subir datos reales.

Salida JSON estable por orden de identidad/versión/ruta/SHA/estado; números de fila identifican duplicados. Códigos: 0 = identidad física coincide para todas las entradas y no hay duplicados; 1 = al menos una anomalía física o duplicado requiere revisión; 2 = entrada inválida (no se genera índice). El 0 **no** significa que el estado declarado sea correcto ni que una entrega sea aceptada.

## Verificación realizada

32/32 pruebas locales (incluida reproducción del demo), comprobaciones: hashes exactos y alteración de mismo tamaño, archivos/ancestros ausentes, versiones distintas, duplicado de identidad+versión, ruta cacheada solo una vez, SHA esperado/real (incluido mismo contenido con SHA esperado distinto), índice reproducible con orden distinto, no cambios al original, sin rutas absolutas, rutas inválidas/absolute/traversal, symlink raíz/archivo/directorio, hardlink, FIFO sin bloqueo, directorio no regular, límites por archivo/total/manifest, modificación o sustitución durante lectura, duplicado de claves JSON, campos/schema inválidos, UTF-8/JSON ilegible y códigos CLI.

Ejemplo ficticio de seis filas y cinco rutas únicas: 3 COINCIDE, 2 CAMBIADO, 1 AUSENTE; 3 grupos de duplicados (RUTA, SHA_ESPERADO, SHA_REAL), 59 bytes leídos, needs_review=true, approval=NO_EVALUADA. El código CLI devolvió 1 y el índice fue idéntico byte a byte al generado y a una segunda generación. SHA-256 de `governance/REGI_062_INDICE_EJEMPLO.json`:

`d230a9c52fad5b036132fe4d078caf356bd91107d08ee0b62d23e6d48beb70dc`

## Límites / siguiente paso

- Sin autenticidad criptográfica del manifiesto, firma, procedencia de estado, relación con un commit, vigencia de evidencias, aceptación ni inspección global de archivos no declarados. Los SHA repetidos pueden ser reutilizaciones legítimas y se marcan para revisión, nunca se borran ni fusionan.
- El inventario se toma sobre la raíz que el operador selecciona (no resolver una raíz no autorizada). Usa aperturas relativas a descriptores sin seguir enlaces, niega hardlinks observados y entradas no regulares y compara inode/tamaño/fechas y ruta al leer; requiere un directorio autorizado, aislado y no modificado concurrentemente por actores hostiles. No es sandbox ni snapshot atómico de múltiples archivos, no garantiza detectar toda carrera de renombrado de directorios/montajes ni un sistema de archivos malicioso. Un mismo path se lee una vez, por diseño. No atribuirle seguridad frente a un atacante del host.
- Límites explícitos: máximo 200 entradas, 512 KiB de manifiesto, 32 MiB/archivo, 128 MiB de bytes de archivo leídos por ejecución; rutas POSIX conservadoras ASCII (segmentos de máximo 100 caracteres, hasta 12 segmentos, longitud 240); no admite Windows ni rutas arbitrarias. No requiere dependencias.
- Salida local minimizada a metadatos declarados y físicos (no contenidos ni paths absolutos); aun así no es segura para difusión si el operador suministra referencias privadas. Solo fixtures sintéticos en la evidencia de GitHub.
- Próximo paso: revisión independiente de Nexo y prueba sobre copia autorizada de pequeño conjunto real, con SHA de referencia validado, sin publicar resultados ni modificar los ficheros. Integración y cualquier paso externo permanecen separados.
