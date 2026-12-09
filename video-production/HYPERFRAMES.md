# REGI + HyperFrames — integración de producción audiovisual

Estado: integración documental preparada; instalación y primera renderización local pendientes de verificación.
Fecha: 2026-12-09.

## Objetivo

Incorporar HyperFrames como motor de composición y renderizado de vídeo para las dos líneas independientes de PELUC GLOBAL GROUP:

- **PELUC KIDS:** historias y piezas educativas infantiles originales, con revisión reforzada de seguridad infantil.
- **Aula Digital con REGI:** tutoriales y educación sobre informática e inteligencia artificial para principiantes.

HyperFrames convierte composiciones HTML animadas en vídeo, normalmente MP4. REGI debe coordinar el flujo y mantener separados los proyectos, identidad visual y criterios editoriales de cada marca.

## Flujo de producción previsto

1. **Brief:** REGI define objetivo, audiencia, duración, formato y mensaje.
2. **Investigación:** recopila fuentes y registra enlaces, fecha y afirmaciones que requieren comprobación.
3. **Guion:** redacta una pieza original y estructura escenas, voz, textos y subtítulos.
4. **Composición:** genera los archivos HTML/CSS/JS de HyperFrames y organiza los recursos autorizados.
5. **Control:** ejecuta lint/check, revisa legibilidad, sincronización, derechos, privacidad y adecuación a la audiencia.
6. **Vista previa:** el responsable revisa la composición.
7. **Render:** exporta el MP4 localmente.
8. **Control final:** verifica duración, resolución, audio, subtítulos y reproducción.
9. **Aprobación del propietario:** solo después de aprobación expresa se podrá preparar una publicación. Esta integración no autoriza publicar, programar, comentar ni conectar cuentas.

## Estructura de carpetas propuesta

```text
video-production/
  HYPERFRAMES.md
  aula-digital/
    projects/
    assets/
    renders/
  peluc-kids/
    projects/
    assets/
    renders/
  shared/
    brand-guides/
    approved-audio/
    licenses/
```

Los recursos compartidos solo se reutilizarán cuando sus licencias y permisos lo permitan. No se copiarán personajes, música, voces ni material protegido de terceros sin autorización.

## Requisitos técnicos para el render local

La CLI oficial documenta estos requisitos:

- Node.js **22.19 o posterior**.
- FFmpeg y FFprobe disponibles en el sistema.
- Chrome/Chrome Headless Shell, que HyperFrames puede comprobar o preparar.
- Espacio de almacenamiento suficiente para cachés y vídeos.

Comprobación inicial:

```bash
node --version
npm --version
ffmpeg -version
ffprobe -version
npx hyperframes --version
npx hyperframes doctor
```

Crear un proyecto de prueba:

```bash
npx hyperframes init regi-video-prueba --non-interactive --skip-skills
cd regi-video-prueba
npx hyperframes lint
npx hyperframes preview
npx hyperframes render -o prueba.mp4
```

Consultar siempre `npx hyperframes help` y la ayuda de la versión instalada antes de automatizar comandos. En CI y producción se fijará una versión concreta de HyperFrames para que las actualizaciones no cambien los resultados sin revisión.

## Automatización y límites

- La generación de guiones, composiciones y subtítulos podrá automatizarse progresivamente.
- Los renders locales no requieren iniciar sesión en HeyGen; las funciones alojadas, servicios de medios o modelos externos pueden requerir cuenta, credenciales o tener costes.
- No se habilitarán servicios de pago, nube de render, almacenamiento externo ni API de pago sin aprobación expresa.
- No se almacenarán claves API, contraseñas ni tokens en este repositorio. Los secretos se gestionarán mediante el almacén seguro correspondiente.
- No se subirán recursos privados o datos personales a servicios externos sin autorización.
- Para PELUC KIDS se comprobarán especialmente la edad apropiada, ausencia de datos personales de menores, seguridad, derechos de imagen/voz y claridad educativa.
- Todo vídeo quedará como borrador hasta la aprobación expresa del propietario.

## Primera prueba prevista

Crear un vídeo de prueba breve para **Aula Digital con REGI**:

**Título provisional:** «Qué es la inteligencia artificial y qué puede hacer por ti».

- Duración objetivo: 30–45 segundos para validar el motor.
- Formato: horizontal 1920×1080.
- Contenido: título, tres escenas con texto y formas animadas, cierre con marca provisional.
- Recursos: composición original; sin música ni imágenes de terceros en la primera prueba.
- Entregable: MP4 local y archivos fuente editables.

Esta prueba valida la instalación y el renderizado; no constituye un vídeo aprobado para publicar.

## Referencias oficiales

- Sitio: https://hyperframes.heygen.com/
- Repositorio y documentación: https://github.com/heygen-com/hyperframes
- CLI: https://github.com/heygen-com/hyperframes/blob/main/docs/packages/cli.mdx
- Requisitos y comandos: https://github.com/heygen-com/hyperframes/blob/main/packages/cli/README.md
