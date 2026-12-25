# REGI — Guía segura para actualizar la aplicación Android

**Objetivo:** comprobar que el teléfono carga la versión web y la caché PWA actuales sin borrar datos locales ni credenciales.
**Estado:** guía preparada; verificación visual en el dispositivo pendiente.

## Antes de empezar
- Conéctate a una red estable.
- No compartas la clave permanente, tokens, códigos de sesión ni capturas que los muestren.
- No borres almacenamiento/datos del sitio, no desinstales REGI y no restaures copias como método de actualización.
- Mantén abierta la cuenta/sesión del propietario solo en la pantalla privada de REGI.

## Actualización normal
1. Abre REGI desde su icono o desde la dirección oficial guardada.
2. Comprueba que la dirección pertenece a `pelucglobal-tech.github.io` y usa HTTPS.
3. Cierra otras pestañas antiguas de REGI.
4. Vuelve a abrir la aplicación con conexión. La página registra el service worker y solicita comprobar si existe una versión nueva.
5. Espera a que termine la carga; después cambia de sección y vuelve a entrar.
6. En el apartado de estado PWA, comprueba que el servicio sin conexión aparece como activo.
7. Si la interfaz no cambia, cierra completamente Chrome y vuelve a abrir REGI una sola vez.

## Qué no debes hacer
- No pulses «Borrar datos» o «Borrar almacenamiento» de Chrome: puede eliminar datos locales del navegador.
- No borres carpetas ni registros de memoria para forzar una actualización.
- No inicies sesión en otro dispositivo pegando tokens temporales; cada dispositivo debe autenticarse por separado con el procedimiento privado.
- No uses la opción de restaurar/importar durante la actualización.

## Comprobación visual
- Confirma que la pantalla identifica REGI MOBILE v0.8.38 (versión de interfaz; no confundir con la versión interna de caché).
- Comprueba que la pantalla de nube muestra sus controles y que «Comparar memoria local y nube» no modifica datos.
- Comprueba que no hay aviso de módulos ausentes.
- Si la versión sigue antigua, anota navegador, hora y texto del aviso. No envíes secretos ni datos personales.

## Resultado
- **PASS:** versión de interfaz esperada, service worker activo, módulos cargados y datos locales intactos.
- **PENDIENTE:** si solo se ha actualizado la página pero no se ha probado la nube.
- **FAIL:** pantalla vacía, módulos ausentes, pérdida de datos o cualquier cambio inesperado. Detente y comunica únicamente el mensaje de error saneado.

**Importante:** cambiar la caché PWA a `v0.8.58` solo prepara la actualización. No demuestra que el teléfono haya descargado la nueva versión ni valida sincronización Android–PC.