# REGI-025 — Revisión independiente del detector de coordinación

Origen: trabajo de ChatGPT REGI-014, commit 04eb180956a38bfd354358f30d4a69af9bf60838. Candidata base: f78cb03755f61cf6bf233cf79eaba09c6cb7d70a. Se preserva la rama original.

En la primera ejecución las 15 pruebas originales pasaron. El registro real consultado (blob b17c2079668198202746fdcab14d469e83dcb46f, 31/12/2026 10:15 UTC) tenía 25 tareas, tres reservas vigentes y tres tareas disponibles, sin hallazgos. No se alteró ninguna reserva ajena.

La revisión detectó cuatro casos límite: patrones con comodín inicial sin prefijo común, estados con sufijo sin separador, rutas duplicadas en reservas vigentes y separadores de departamentos que eludían la exclusión D13. Se reforzaron los controles y añadieron regresiones. El detector sigue siendo offline, sin acceso a GitHub ni credenciales. Las coincidencias conservadoras pueden requerir revisión humana. Una propuesta nunca sustituye la actualización condicional por SHA ni la revisión de permisos y archivos.

Validación: 19/19 pruebas enfocadas; 322/322 pruebas Python desde scripts/; el registro real vuelve a pasar sin incidencias. Ciclo de candidata base exacta: 28/28 tareas y 6/6 revisores acotados, 0 agentes autónomos IA activados. Sin producción, gastos, publicación comercial ni inferencia externa.
