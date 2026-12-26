# Integración de herramientas IA para REGI

Fecha: 22-12-2026

## Estado y alcance

Esta integración separa las tres herramientas para que no se conviertan en nuevas dependencias obligatorias del Worker ni generen gastos inadvertidos.

| Herramienta | Incorporación | Estado operativo |
|---|---|---|
| Promptfoo | Evaluaciones deterministas de políticas y metadatos de modo | Preparado para CI; no llama a modelos ni consume cuota |
| Ollama | Perfil opcional para evaluar un modelo local desde el PC | Configuración preparada; requiere instalar Ollama y descargar un modelo |
| Langfuse | Diseño de observabilidad y trazas con despliegue local | Pendiente de instalar y configurar; no se envían conversaciones ni datos |

## 1. Promptfoo

Configuración principal: `promptfooconfig.yaml`.

Ejecutar desde la raíz del repositorio:

```bash
npx --yes promptfoo@latest eval -c promptfooconfig.yaml --no-cache
```

La configuración usa un proveedor fixture local que devuelve textos de prueba. No hace peticiones HTTP, no utiliza Gemini y no requiere API keys. Comprueba que:
- El modo local se identifica como local y declara que no se llamó a Gemini.
- Una inferencia válida solo se etiqueta como Gemini si el modo es `gemini`.
- Un error del proveedor se representa como `error`, nunca como éxito.

Estas pruebas validan fixtures y políticas de salida; no sustituyen las pruebas Node que ejecutan el Worker ni demuestran que Gemini responda en producción.

## 2. Ollama

Perfil opcional: `promptfooconfig.ollama.yaml`. Promptfoo apunta al servidor local predeterminado `http://localhost:11434`; no se usa Ollama Cloud ni una API key.

En Windows, tras instalar Ollama desde https://ollama.com/download, abrir PowerShell y ejecutar:

```powershell
ollama pull qwen3:0.6b
npx --yes promptfoo@latest eval -c promptfooconfig.ollama.yaml --no-cache
```

El modelo ocupa espacio en disco y requiere memoria/RAM; el tamaño real de descarga y rendimiento dependen del modelo y del equipo. No se instala ni descarga automáticamente. Esta conexión sirve para pruebas locales de prompts; no convierte el Cloudflare Worker en un proceso local ni conecta automáticamente REGI móvil con el PC.

No exponer el puerto 11434 a Internet. Mantener el servicio ligado a localhost salvo que se diseñe y asegure expresamente una conexión privada.

## 3. Langfuse

Langfuse queda preparado como siguiente etapa de observabilidad, pero no se despliega todavía. Su autoalojamiento local con Docker Compose requiere varios servicios y recursos de equipo; la guía oficial enumera siete servicios y recomienda recursos considerables. Por tanto, no es razonable iniciarlo sin comprobar primero el hardware disponible.

Reglas antes de activar trazas:
- Solo instancia local o infraestructura gratuita verificada y aprobada.
- No registrar prompts privados, mensajes personales, owner tokens, claves, cabeceras Authorization ni datos sensibles.
- Aplicar minimización: registrar identificador de ejecución, proveedor, modelo, modo, duración, estado y errores saneados; no el contenido completo por defecto.
- Desactivado por defecto. No añadir secretos ni enviar datos a Langfuse Cloud.
- Revisar política de retención y borrado antes de almacenar trazas.

Documentación oficial: https://langfuse.com/self-hosting/deployment/docker-compose

## Guardrails que no cambian

- Presupuesto inicial 0 EUR; no vincular facturación ni aceptar planes de pago.
- Gemini permanece sujeto a la confirmación de cuota gratuita.
- No habilitar ejecución Gemini de agentes automáticamente.
- Ninguna herramienta publica, contacta, compra, contrata ni asume compromisos.
- Las pruebas de CI no deben contener API keys ni llamar a servicios de inferencia.
- La configuración Ollama es opt-in y no se ejecuta en GitHub Actions.

## Criterio de aceptación

1. Promptfoo pasa con el proveedor fixture local sin llamadas externas.
2. El Worker mantiene sus pruebas Node existentes.
3. El perfil Ollama queda fuera del CI y solo se ejecuta manualmente en el PC.
4. Langfuse sigue apagado hasta verificar recursos, privacidad y coste cero.


## 4. Habilidades reutilizables del repositorio

Se han añadido instrucciones de trabajo para asistentes de desarrollo en `.agents/skills/`:

- `regi-qa`: pruebas de regresión, modos local/Gemini/error y protección de secretos.
- `regi-safe-research`: investigación pública con fuentes, costes, privacidad y evidencia candidata.
- `aula-digital-content`: producción educativa original en español con ejercicios y revisión de calidad.
- `regi-release-safety`: preparación y verificación de despliegues sin activar gastos ni acciones externas.

El archivo raíz `AGENTS.md` define las reglas globales del repositorio. Estas habilidades son instrucciones reutilizables para agentes compatibles; no instalan software ni activan agentes en segundo plano por sí solas.
