# REGI-068 — viabilidad previa de un motor de texto propio local

Consulta de documentación y prueba de diagnóstico: 02/01/2027. Base local 928d9c9 (candidata remota 42ce78e35ce8ba4776a0dbf3c83ceb350917b003). No se ha instalado, descargado ni ejecutado ningún modelo. No se conoce todavía el hardware real del PC de Pedro.

## 1. Diagnóstico de solo lectura

Con Python instalado, en el PC del propietario y desde la carpeta del proyecto:

```text
python scripts/regi068_local_preflight.py --target .
```

En Windows puede utilizarse `py -3` si ese es el lanzador de Python ya disponible; en Linux, `python3`. `--target` es un directorio local existente donde posteriormente se estudiaría almacenar el modelo. Si no puede comprobarse como local, el espacio libre sale desconocido. El script no crea archivos ni modifica el sistema; imprime JSON. No se debe ejecutar desde una carpeta de red.

El módulo usa solo biblioteca estándar. Informa sistema/arquitectura, procesadores lógicos, RAM total física utilizable según el SO y RAM disponible (Linux: MemTotal/MemAvailable de proc; Windows: GlobalMemoryStatusEx), y bytes libres del destino. La GPU queda desconocida; no escanea hardware ni ejecuta comandos externos. Los valores del SO pueden ser de host, VM o contenedor y no representan necesariamente RAM instalada, recursos asignados o capacidad efectiva de un modelo. Se rechazan destinos de red/FS desconocidos, symlinks y puntos de redirección detectables; este filtro es conservador, no una auditoría de todos los montajes remotos del sistema. Si fallan las consultas, el campo es null/unknown, sin inventar cifras.

No imprime nombre de equipo/usuario, identificador de dispositivo, serie, IP, ruta del destino ni texto de errores del sistema. No enumera credenciales ni variables de entorno, no hace peticiones de red, no inicia servicios, no instala, no descarga, no ejecuta modelo ni autoriza su uso.

**Prueba real: equipo de ejecución cloud de Nexo, NO el PC de Pedro.** Linux x86_64, 9 procesadores lógicos visibles; alrededor de 9,73 GiB RAM informada y 9,15 GiB disponibles en la instantánea, 18,06 GiB libres en el destino; GPU desconocida. Son valores volátiles del entorno cloud, no una recomendación de dimensionamiento ni benchmark. Fixture Windows: simula GlobalMemoryStatusEx/GetNativeSystemInfo, no equipo Windows físico. 10/10 pruebas específicas y 541/541 pruebas completas Python desde scripts.

## 2. Candidatos documentados, no instalados

Para texto en español, probar un modelo instruct pequeño cuantizado GGUF antes de intentar uno mayor. La licencia declarada del motor y la de los pesos son distintas; revisar la revisión exacta y conservar avisos antes de cualquier descarga o distribución.

| Motor / modelo | Evidencia oficial consultada | Decisión preliminar |
|---|---|---|
| llama.cpp | [Repositorio/licencia MIT](https://github.com/ggml-org/llama.cpp/blob/master/LICENSE), [releases con compilaciones por SO/arquitectura](https://github.com/ggml-org/llama.cpp/releases/), [servidor y parámetros](https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md) | Preferencia inicial: archivo GGUF local explícito y proceso bajo control del propietario, sin instalación automática ni servidor expuesto. |
| Ollama | [Licencia MIT](https://github.com/ollama/ollama/blob/main/LICENSE), [FAQ oficial local](https://docs.ollama.com/faq), [Windows](https://docs.ollama.com/windows) | Alternativa de ergonomía; comprobar que las funciones cloud estén deshabilitadas y que no descargue ni cambie de modelo automáticamente durante el piloto. |
| Qwen3-1.7B | [Ficha del autor](https://huggingface.co/Qwen/Qwen3-1.7B), [licencia Apache 2.0](https://huggingface.co/Qwen/Qwen3-1.7B/blob/main/LICENSE), [conversión GGUF Q4_K_M del proyecto ggml: 1,28 GB](https://huggingface.co/ggml-org/Qwen3-1.7B-GGUF/tree/main) | Candidato primero por peso menor; el autor documenta soporte multilingüe. Calidad en español no probada por nosotros. |
| SmolLM3-3B | [Ficha del autor, licencia Apache 2.0 y español declarado](https://huggingface.co/HuggingFaceTB/SmolLM3-3B), [conversión GGUF Q4_K_M del proyecto ggml: 1,92 GB](https://huggingface.co/ggml-org/SmolLM3-3B-GGUF/tree/main) | Segundo candidato, si sobran recursos y el primero no da la calidad necesaria. No se presume que sea más rápido ni mejor para REGI. |

Los tamaños de archivos son los indicados por los repositorios consultados, en GB decimales; no son consumo RAM. No se han descargado archivos, fijado revisiones ni verificado hashes de modelo. Tampoco se verificó compatibilidad concreta de drivers, CPU, sistema operativo o GPU.

## 3. Márgenes orientativos de planificación, no requisitos oficiales

El peso de 4 bits no incluye buffers, caché de contexto, aplicación, sistema operativo ni otros procesos. El contexto largo puede elevar considerablemente la memoria. Antes de decidir, un **cribado orientativo y conservador** sería:

- Qwen3-1.7B Q4: PC con al menos unos 8 GiB de RAM total, ≥4 GiB disponibles y ≥5 GiB libres en el volumen local.
- SmolLM3-3B Q4: objetivo unos 16 GiB de RAM total, ≥6 GiB disponibles y ≥7 GiB libres.
- Por debajo, no descargar basándose solo en estas cifras. No se recomienda comprar hardware. Las cifras no son mínimos del fabricante ni predicen tiempo de respuesta; dependen de la compilación, contexto y equipo. Un modelo pequeño puede fallar en razonamiento y seguridad.

Empezar con CPU, contexto corto (2.048–4.096 tokens como hipótesis de piloto, no configuración aplicada), salida limitada, una petición a la vez. No habilitar funciones de razonamiento largo ni herramientas automáticas. GPU desconocida no significa inexistente; su compatibilidad se estudia después si procede. La cantidad de CPU lógica no mide velocidad.

## 4. Ruta segura propuesta, aún no autorizada para instalación o ejecución

1. Ejecutar el preflight en el PC de Pedro y revisar únicamente las cifras e incógnitas anteriores. No asumir que sea el entorno cloud ni el Android.
2. Elegir compilación y una sola revisión de modelo, obtener aprobación de instalación/descarga en el equipo, confirmar licencia/avisos, origen, tamaño y SHA-256. No dar por verificado el contenido solo por ver una ficha.
3. Tras permiso, un piloto desconectado de Internet y estrictamente loopback `127.0.0.1` (la documentación del servidor llama.cpp declara ese valor como acceso por defecto; especificarlo igualmente). No usar enlace a Hugging Face que descargue durante el arranque; seleccionar solo el fichero local ya verificado. Para Ollama, su [FAQ](https://docs.ollama.com/faq) indica modo local con `OLLAMA_NO_CLOUD=1` o configuración equivalente y loopback por defecto; verificar configuración/resultados reales, no extrapolar la ficha.
4. Comprobar que no escucha fuera de loopback y que se mantiene sin Internet. No túneles, proxy público, acceso remoto, CORS abierto, exposición a red local, inicio automático ni integración Cloudflare. Una API local puede quedar accesible a otros procesos del PC; valorar aislamiento de proceso y control de acceso local. El navegador de REGI publicado y el teléfono no deben poder llamar libremente a un servidor local. En esta fase no se modifica el backend, ni se añaden llamadas automáticas ni fallback silencioso hacia cloud.
5. Con el equipo y aprobación, medir inicio en frío/caliente, velocidad y memoria pico con un conjunto fijo de mensajes sintéticos en español (pregunta simple, resumen de texto ficticio, clasificación estructurada, petición ambigua que deba pedir aclaración, instrucciones externas maliciosas que deba ignorar, negativa a publicar/gastar/tomar decisiones externas). Guardar cifras y resultados sin datos personales. No confiar permisos al modelo: preferir el ejecutor determinista y un gate externo fail-closed. Si supera recursos/temperatura o falla la calidad, detener el piloto; no cambiar de proveedor o activar red.

Un motor local con pesos disponibles y ejecución realmente offline **puede evitar una tarifa por consulta a un proveedor**. No prueba gasto total 0: electricidad, desgaste, espacio, Internet inicial, y eventual hardware tienen coste. No se ha medido energía ni cuota, no hay autorización de compra. Ningún benchmark, inferencia real, conexión móvil/PC o interoperabilidad REGI se acredita con este preflight.
