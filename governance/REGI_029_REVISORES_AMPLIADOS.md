# REGI-029 — cuatro revisores adicionales acotados
Base candidata: e7b87af23dfde0ad1174262e36c7d101617ec793.
Trabajo interno del 31-12-2026; no modifica el catálogo, sus permisos, el runtime del móvil ni producción.

La ejecución completa de 28 operaciones permite ahora 10 revisiones deterministas de perfiles registrados (antes seis). Los cuatro nuevos leen entradas públicas locales o evidencia de la misma ejecución. El informe conserva el alcance, los checks, los hallazgos y un hash de checks y detalles. Una revisión superada significa que los controles evaluados pasan, no que un perfil se convierta en IA autónoma ni que contenido o venta hayan recibido autorización humana.

| Perfil | Departamento | Efecto comprobado |
|---|---|---|
| A009 | D02 | Tres lecciones, 198 cues (dos propuestas y un original ya legible), 93 bloques: alineación con texto/tiempo provisional y ningún cue fuera de objetivo. La sincronía con locución real sigue sin medir. |
| A010 | D02 | Tres originales, ocho referencias declaradas y cuatro incidencias editoriales originales identificadas. Derechos, verificación de fuentes y aprobación humana siguen pendientes. |
| A017 | D04 | Siete registros curados, 26 departamentos y 45 asignaciones de revisión; ninguna duplicada/caducada/rechazada al 31/12. Se contrasta el blob y rutas exactas; no se consultan fuentes externas ni se aplican propuestas. |
| A061 | D42 | 42 filas, 28 operaciones distintas y 25 departamentos con enlaces a evidencia de repositorio, 22 paquetes preparados no ejecutados. Detecta inflación, duplicados, clasificación falsa, alteraciones y activación indebida. |

## Pruebas
- `python scripts/regi_internal_executor.py`: 28/28 operaciones y 10/10 revisiones; cero activaciones persistentes, IA, acciones externas y gastos.
- `cd scripts && python -m unittest discover -p 'test_*.py'`: 462/462, incluidas 29 pruebas nuevas (12 Aula, 8 fuentes, 9 reconciliación).
- Node app 222/222; Node Cloudflare/MCP 128/128; D1 10/10; guardia offline Node 25/25. Total 847 pruebas locales.
- Guardia de coordinación sobre registro real 29 tareas, 3 reservas, 0 conflictos tras normalizar delimitador de la fila 021.
- Workflow de dispatcher ejecuta las pruebas específicas y la ronda en CI del borrador; pendiente acreditar el run remoto antes de integrar como verificado.

No se ha abierto una cuenta, publicado material comercial ni autorizado inferencia. Las tres condiciones restantes de autonomía y la aceptación física se conservan; 8/11 en candidata, 7/11 en main.
