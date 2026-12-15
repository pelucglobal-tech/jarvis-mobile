# REGI — Diagnóstico seguro del error Cloudflare 10013

Estado: diagnóstico pendiente de confirmación por Cloudflare; no es una corrección de código confirmada.

## Hechos comprobados en REGI

- La suite combinada de sincronización/API terminó correctamente antes del paso de despliegue (87 pruebas, 0 fallos, ejecución GitHub Actions 49612730566).
- El despliegue del Worker falló en el paso de publicación de Wrangler con el código API 10013.
- Los pasos posteriores de smoke test, configuración/verificación de secretos y lectura autenticada D1 se omitieron porque el despliegue falló.
- Por tanto, el código del Worker en GitHub no debe darse por desplegado en producción.

## Qué significa y qué no significa

El código 10013 es una respuesta genérica de error de la API de Cloudflare. Hay informes públicos recientes de fallos similares durante la creación de versiones o sesiones de subida de Workers, incluso después de compilaciones correctas. Estos informes hacen plausible un problema del lado de la API/plataforma, pero no demuestran que la cuenta de REGI tenga la misma causa.

No concluir que el token está mal, que el código del Worker está mal o que la base D1 está dañada sin evidencia adicional.

## Diagnóstico seguro recomendado

1. En GitHub Actions, abrir la ejecución fallida del workflow Deploy REGI API y conservar únicamente el nombre del paso, endpoint de API, código HTTP, código Cloudflare, marca temporal UTC y cualquier identificador de solicitud.
2. No publicar el log completo si contiene identificadores de cuenta, cabeceras, variables de entorno, nombres de secretos o datos privados.
3. En Cloudflare Dashboard, comprobar que el Worker regi-api sigue existiendo y que la versión anterior continúa activa. No borrar ni recrear el Worker.
4. Revisar el estado de Cloudflare y las incidencias de Workers en la franja horaria del fallo.
5. Si vuelve a fallar, abrir una consulta con Cloudflare Support e incluir solo los datos saneados del punto 1. No enviar tokens, claves Gemini, cookies ni valores de secretos.
6. No cambiar el identificador de cuenta, binding D1, nombre del Worker ni secretos para intentar sortear un error 10013 sin una instrucción específica de Cloudflare.

## Criterios para reintentar

- Solo después de comprobar que no existe una incidencia activa o de recibir una recomendación de Cloudflare.
- Mantener la misma configuración y el mismo código durante el diagnóstico inicial; no combinar cambios de código y configuración.
- Un despliegue solo se considera correcto cuando Wrangler termina con éxito y los smoke tests posteriores devuelven los resultados esperados.
- La lectura autenticada D1 debe ser de solo lectura. No probar escrituras reales ni enviar solicitudes a Gemini como parte del diagnóstico.

## Seguridad y límites

- No pedir al propietario que pegue tokens, claves o contraseñas en el chat.
- No ejecutar escrituras D1, pruebas Gemini, acciones externas ni operaciones con coste.
- El propietario conserva la decisión final sobre cualquier cambio de cuenta, permisos, secretos o configuración de producción.
