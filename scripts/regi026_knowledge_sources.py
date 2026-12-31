"""Curated public evidence from REGI-006; no network or new rights claims.

Source commit 1061ad792ab3387d3e0c58329f2308e3123abf36.
Original path research/REGI_006_EVIDENCIAS_PUBLICAS.json.
Git blob 521e1b22127336dd3b1524613a373510df3e3e89.
The UTF-8 bytes below are preserved verbatim from that commit.
"""
PUBLIC_SOURCE_GIT_BLOB = "521e1b22127336dd3b1524613a373510df3e3e89"
PUBLIC_SOURCE_JSON = r'''{
  "schema_version": 1,
  "records": [
    {
      "source_url": "https://developer.mozilla.org/en-US/docs/Web/Progressive_web_apps/Guides/Offline_and_background_operation",
      "publisher": "MDN Web Docs",
      "title": "Offline and background operation",
      "observed_date": "2026-12-31",
      "source_status": "observed_public",
      "rights_mode": "reference_only_no_copy",
      "claim": "El navegador controla la vida del service worker: puede finalizarlo cuando no tiene trabajo y reactivarlo ante eventos posteriores.",
      "limitation": "No demuestra persistencia continua ni compatibilidad de Background Sync en Android 9. Cualquier ejecución depende del dispositivo y navegador.",
      "departments": ["D07", "D14", "D31", "D32", "D36", "D38"],
      "action": "Diseñar una prueba con datos ficticios que registre un trabajo, cierre el cliente y simule reinicio del proceso sin afirmar continuidad 24/7.",
      "acceptance": "Tras reiniciar se recupera el estado persistido; el trabajo no se duplica y se documenta si el evento de reanudación no se produce."
    },
    {
      "source_url": "https://www.w3.org/International/questions/qa-html-language-declarations",
      "publisher": "W3C Internationalization",
      "title": "Declaring language in HTML",
      "observed_date": "2026-12-31",
      "source_status": "observed_public",
      "rights_mode": "reference_only_no_copy",
      "claim": "El idioma predominante del contenido HTML se declara en el elemento raíz y los fragmentos en otros idiomas pueden llevar su propia declaración.",
      "limitation": "El atributo de idioma no traduce el contenido ni acredita calidad lingüística, pronunciación o accesibilidad completa.",
      "departments": ["D04", "D14", "D23", "D34", "D39", "D41"],
      "action": "Añadir al checklist de internacionalización una comprobación de idioma de página y fragmentos traducidos para tres documentos ficticios.",
      "acceptance": "Cada documento tiene etiqueta de idioma correcta; los fragmentos bilingües están identificados y una persona revisa sentido y terminología."
    },
    {
      "source_url": "https://docs.github.com/en/actions/concepts/workflows-and-actions/workflow-artifacts",
      "publisher": "GitHub Docs",
      "title": "Workflow artifacts",
      "observed_date": "2026-12-31",
      "source_status": "observed_public",
      "rights_mode": "reference_only_no_copy",
      "claim": "Un flujo de Actions puede conservar los resultados de una ejecución como artefactos para que se consulten después.",
      "limitation": "Los artefactos tienen caducidad y límites de almacenamiento; la existencia de un archivo no acredita el contenido ni garantiza coste cero.",
      "departments": ["D11", "D26", "D32", "D33", "D36", "D42"],
      "action": "Definir para resultados de pruebas un esquema mínimo de manifiesto que relacione commit, suite, fecha y suma SHA-256 sin adjuntar datos privados.",
      "acceptance": "En una ejecución local ficticia, un revisor reconstruye qué suite produjo el archivo y detecta su modificación mediante la suma."
    },
    {
      "source_url": "https://cheatsheetseries.owasp.org/cheatsheets/Input_Validation_Cheat_Sheet.html",
      "publisher": "OWASP",
      "title": "Input Validation Cheat Sheet",
      "observed_date": "2026-12-31",
      "source_status": "observed_public",
      "rights_mode": "reference_only_no_copy",
      "claim": "Comprobar el tipo y forma de una entrada no sustituye comprobar su validez respecto a las reglas de negocio.",
      "limitation": "La validación no sustituye autorización, protección frente a inyección ni otras defensas; la fuente no certifica el estado del código REGI.",
      "departments": ["D07", "D14", "D26", "D30", "D33", "D42"],
      "action": "Aplicar un control sintáctico y semántico a la cola de investigación que filtre departamentos excluidos, fuentes no admitidas y fechas futuras.",
      "acceptance": "Pruebas offline con formatos válidos pero inválidos según la política devuelven rechazo y jamás activan una tarea."
    },
    {
      "source_url": "https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/licensing-a-repository",
      "publisher": "GitHub Docs",
      "title": "Licensing a repository",
      "observed_date": "2026-12-31",
      "source_status": "observed_public",
      "rights_mode": "reference_only_no_copy",
      "claim": "Que un repositorio sea visible no implica por sí mismo autorización general para reproducir, modificar o redistribuir su contenido.",
      "limitation": "Cada licencia y contenido deben comprobarse en su contexto; esta regla documental no es asesoramiento legal ni permiso de reutilización.",
      "departments": ["D04", "D14", "D17", "D27", "D28", "D34", "D37", "D39"],
      "action": "Incorporar a la revisión de herramientas y recursos una comprobación de licencia, autor y uso previsto; mantener solo referencia si faltan derechos.",
      "acceptance": "Un recurso ficticio de licencia desconocida queda marcado como referencia y no pasa a la cola de incorporación al producto."
    },
    {
      "source_url": "https://www.w3.org/WAI/WCAG22/Understanding/captions-prerecorded",
      "publisher": "W3C WAI",
      "title": "Understanding SC 1.2.2: Captions (Prerecorded)",
      "observed_date": "2026-12-31",
      "source_status": "observed_public",
      "rights_mode": "reference_only_no_copy",
      "claim": "El criterio de accesibilidad para audio pregrabado sincronizado contempla subtítulos sincronizados; existe una excepción específica para alternativa textual debidamente identificada.",
      "limitation": "Un archivo SRT por sí solo no garantiza sincronía, cobertura del audio relevante ni conformidad completa con WCAG.",
      "departments": ["D15", "D16", "D18", "D19", "D20", "D34", "D40"],
      "action": "Establecer una revisión editorial de tres puntos: cobertura del habla y sonidos relevantes, sincronía e identificación clara del hablante cuando sea necesaria.",
      "acceptance": "Una persona puede reproducir un clip original de prueba, comparar audio y subtítulos y detectar omisiones o desfases."
    },
    {
      "source_url": "https://docs.python.org/3/library/unittest.html",
      "publisher": "Python Software Foundation documentation",
      "title": "unittest — Unit testing framework",
      "observed_date": "2026-12-31",
      "source_status": "observed_public",
      "rights_mode": "reference_only_no_copy",
      "claim": "Las pruebas independientes reducen el acoplamiento por estado compartido; el marco unittest dispone de preparación y limpieza por caso.",
      "limitation": "La biblioteca de pruebas no cubre por sí misma la integración entre dispositivos ni demuestra que las funciones del producto sean correctas.",
      "departments": ["D07", "D26", "D33", "D34", "D36", "D38"],
      "action": "Usar directorios temporales y entradas independientes para las pruebas de investigación, en vez de escribir sobre la memoria activa.",
      "acceptance": "Ejecutar dos veces la suite local con los mismos fixtures sin contaminar otra prueba ni dejar escrituras fuera del área temporal."
    }
  ]
}
'''
