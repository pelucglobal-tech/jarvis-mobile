# REGI — Monitor de fuentes públicas sin IA
**Estado:** implementado en modo manual; no hay horario automático activo.

## Qué hace
- Consulta una lista fija de nueve páginas públicas de plataformas y proveedores de proyectos.
- Extrae fragmentos breves con términos relacionados con país, idioma, elegibilidad, proyectos y pagos.
- Guarda un informe Markdown y un JSON con URL, fecha, resultado y extracto.
- Limita cada descarga a 700 KB y cada conexión a 15 segundos.

## Qué no hace
- No llama a Gemini ni a ningún otro proveedor de IA.
- No usa claves, tokens, cookies, login ni datos personales.
- No crea cuentas, no solicita empleos, no envía mensajes y no publica.
- No confirma por sí solo que una vacante esté abierta, que el usuario sea elegible o que un pago esté garantizado.
- No navega fuera de la lista de fuentes aprobadas.

## Ejecución
Workflow: `.github/workflows/regi-safe-public-source-research.yml`  
Script: `scripts/regi_safe_source_research.py`

El workflow solo tiene `workflow_dispatch`. No se ha ejecutado y no se ha activado un horario. La activación programada requiere aprobación expresa del propietario.

## Interpretación responsable
Los extractos son pistas para revisión, no recomendaciones definitivas. Antes de considerar una plataforma se deben verificar país admitido, idioma requerido, edad, método de pago, comisiones, condiciones y posibles costes en la fuente original.
