# Generador por lotes de briefs editoriales

El script `scripts/regi_editorial_brief_generator.py` convierte filas de un CSV en documentos Markdown independientes para revisión.

## Uso

Desde la raíz del repositorio:

```bash
python scripts/regi_editorial_brief_generator.py products/aula-digital/kit-calendario-editorial-30-dias/IDEAS_EJEMPLO.csv ./salida-briefs
```

Cada fila necesita las columnas: `dia,pilar,idea,audiencia,objetivo,fuentes`. El número de día debe estar entre 1 y 366. La carpeta de salida puede existir, pero el script no sobrescribe archivos ya creados.

## Qué automatiza

- Crea un brief por fila.
- Añade una estructura editorial reutilizable.
- Incluye una lista de revisión de fuentes, derechos, exactitud y aprobación.
- Rechaza campos vacíos, números de día no válidos y términos habituales de credenciales/datos financieros sensibles.

## Qué no hace

No investiga por internet, no verifica automáticamente las fuentes, no redacta el contenido final, no programa ni publica, no envía mensajes y no concede permisos. Los briefs son borradores que necesitan revisión humana y autorización expresa del propietario antes de cualquier uso externo.

## Prueba rápida

El CSV de ejemplo contiene tres ideas. Ejecuta el comando anterior y comprueba que aparecen `dia-001.md`, `dia-002.md` y `dia-003.md`.
