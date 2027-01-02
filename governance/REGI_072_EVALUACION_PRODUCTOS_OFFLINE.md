# REGI-072 — Comparación privada de productos y edición de revisión (evidencia no sensible)

**Estado:** PREPARADO para revisión editorial interna; integridad y estructura verificadas localmente. **Fecha:** 2027-01-02. **Base candidata:** 42ce78e35ce8ba4776a0dbf3c83ceb350917b003.

## Resultado comprobado

- 2 borradores preexistentes y distintos del producto ya evaluado AD001, en almacenamiento autorizado privado: CRC e integridad comprobados; originales conservados sin cambios. Un tercer borrador potencialmente solapado con AD001 fue excluido tras identificarlo. No se revisaron las entregas reservadas a Nexo.
- Se contrastaron contenido y formatos; una matriz de 3 filas tenía cabecera de 7 campos y 8 por fila. No se atribuyó significado al dato sobrante: se diseñó nueva matriz coherente con límites explícitos de acción. El segundo producto conserva su propuesta de mejora para una revisión futura.
- Se preparó una edición privada de revisión del primer producto seleccionado: 7 archivos educativos reutilizables, 20 fichas accionables en 4 bloques de 5, muestra de 5, matriz de 5 filas, plantilla y 3 casos ficticios desarrollados. No se modifica la versión de referencia.
- El ZIP privado tiene manifiesto SHA-256 de 12 miembros, CRC correcto, código verificador, pruebas y documentación de reproducción incluidos. La evaluación privada comprende criterios de aceptación técnica y comercial separados.

## Pruebas y procedimiento

Python 3 de biblioteca estándar. 19/19 pruebas locales pasaron sobre el paquete final y las dos fuentes originales autorizadas. Verificación positiva de los hashes, contenidos esperados, esquema CSV, IDs y coherencia de las cuatro áreas y muestra, y cálculos de los tres casos ficticios. Pruebas negativas: cambio de fuente, cambio de miembro, fichero ausente con manifiesto actualizado, fila de ancho incorrecto, fórmulas activas, ID duplicado, campos vacíos, acción externa indebidamente habilitada, puntuación inválida, aprobación falsa, muestra incoherente, rutas inseguras, miembros duplicados y enlace simbólico.

Procedimiento: sobre una copia local del ZIP privado autorizado, consultar las instrucciones incluidas; ejecutar el verificador con ruta del paquete y opcionalmente las fuentes originalmente identificadas, y la suite de pruebas sobre los mismos datos. La comparación de versiones y SHA se registra en el inventario privado; el paquete, sus nombres internos, sus contenidos y sus identificadores de almacenamiento no se publican en el repositorio. La verificación del manifiesto detecta alteraciones respecto a una referencia confiable; no certifica autoría.

## Límites / siguiente paso

Separar hechos técnicos comprobados de una decisión comercial. No se ha certificado demanda, facilidad de uso física móvil/PC, derechos o marca, fiscalidad, precio, condiciones de canal y coste efectivo de venta ni autorización de distribución. Los casos e indicadores son ficticios, no compradores, ventas ni ingresos; no se ha abierto cuenta, consultado cuentas, gastado, cobrado, contactado, publicado ni desplegado. Revisar contenido y edición con propietario, validar derechos/comercialización y condiciones de canal antes de solicitar autorización específica. Coste incurrido: 0 €. La rama contiene exclusivamente este registro genérico no sensible.
