# REGI-057 — Recursos de demostración privada AD001

- Fecha de ronda: 2027-01-02; rama independiente `work/chatgpt/REGI-057`, base candidata `eea532406aafce4b07b090f2361858c09446282f`.
- Estado: dos materiales de revisión y comprobador reproducible preparados y guardados en almacenamiento privado, con escritura confirmada. Verificación estática superada; render y pruebas de viewport en navegador bloqueados por el entorno. No es aprobación editorial, comercial, física ni de publicación.
- No se modifica la muestra ni el kit aprobado. No se incorporan archivos, contenidos promocionales, activos, enlaces privados ni identificadores del almacenamiento privado al repositorio.

## Artefactos privados

| Artefacto | Bytes | SHA-256 |
| --- | ---: | --- |
| Presentación HTML autónoma | 12393 | `0597946e5e77297347128c1cde453c7ae8002c1f9c51cd2367a9e360cfc5ca59` |
| Guion / storyboard de demostración, 45 s estimados | 4890 | `2a3fb95fc21fe5ff368cbca509ed6c60887ee7f830c5f0f063035bb94044478a` |
| Comprobador Python reproducible privado | 5470 | `62300d1ca79f670cd2dba80ff526d91177a2d2aa4935197de8b1f01abb180c2c` |

La presentación y el guion emplean composiciones y ejemplos ficticios nuevos a partir de los cinco temas de la muestra privada; las cinco demostraciones no se representan como páginas extraídas del kit. No incluyen compra, checkout, formularios, redes, música, voces, multimedia externa o fuentes descargables; la página HTML aplica CSP restrictiva explícita. Precio objetivo etiquetado como propuesto, total pendiente. Se explicita revisión privada.

## Pruebas ejecutadas localmente

- Lectura integral de fuentes autorizadas del proyecto: muestra móvil 6/6 páginas, contraste con muestra original de 1 página y auditoría REGI-050; coincidencia de 5/5 temas, sin reproducir sus cuerpos de instrucción.
- Comprobación reproducible con Python/lxml en modo estático: cinco títulos de demostración exactos, cinco destinos de enlace internos válidos, idioma español, un elemento principal y un H1; ausencia de scripts, formularios, marcos, medios, atributos de carga externa, importaciones CSS y fuentes descargables; política CSP de recursos y formularios; dos reglas responsive, cuadrículas de mínimo cero y ajuste de palabras comprobados estáticamente.
- Contraste calculado por luminancia para 13 pares de colores previstos: mínimo 6,18:1 (13/13 por encima de 4,5:1). No sustituye una auditoría WCAG completa.
- Siete tramos consecutivos del guion entre 0 y 45 s, sin huecos. Duración orientativa, no medida sobre grabación.
- Los tres guardados privados dieron resultado exitoso (versión inicial, tamaño concordante y metadatos de identidad verificados localmente).
- Intento de navegador Chromium/Playwright falló antes de abrir página: el wrapper existe pero falta el binario `/usr/lib/chromium/chromium`. No se localizó otro ejecutable de navegador local. El comprobador incluye recorrido navegador aislado para 6 viewports 320–1280 px, enlaces y teclado, paneles desplegables, desbordamiento, solicitudes de red y errores JS; ese tramo **no se ha ejecutado**. No se ha aprobado render, lectura visual, accesibilidad completa ni aceptación física.

Reproducir: conservar los tres artefactos privados juntos, comprobar hashes y ejecutar el script de pruebas con `--static-only` (Python/lxml disponible). Para ejecutar el tramo navegador, usar gratuitamente una instalación local ya disponible de Playwright/Chromium con `CHROMIUM_PATH` si procede (sin descargar servicios dependientes de pago); sin el argumento estático. No subir los recursos privados a GitHub ni a otros servicios.

## Límites / siguiente paso

Pendientes: revisión visual real, ensayo de lectura/tiempos y subtítulos de producción, aceptación editorial, confirmación de titularidad y permisos de distribución del contenido y marca, locutor con autorización si se produce más adelante, precio final/impuestos/condiciones de entrega y aprobación comercial. No se ha creado vídeo o audio, ni contactado a terceros, activado IA externa, gastado, cobrado, abierto cuenta, desplegado, publicado/difundido material promocional, ni modificado producción.
