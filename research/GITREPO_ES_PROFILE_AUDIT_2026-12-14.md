# REGI — Auditoría de referencia: @gitrepo.es
Fecha: 2026-12-14
Estado: investigación pública; no se ha contactado al creador ni se ha interactuado con la cuenta.

## Alcance y límites
- Perfil público consultado: @gitrepo.es, GitRepo · GitHub en español. En la consulta: 41,3 mil seguidores, 19 seguidos y 190 publicaciones.
- El sitio público de GitRepo declara un catálogo de 138 repositorios explicados, organizados por categorías, y una publicación corta diaria en Instagram, YouTube y TikTok.
- Se revisaron metadatos y descripciones de 24 Reels recientes (dos páginas de 12). Se analizaron en profundidad tres vídeos mediante walkthrough audiovisual: PhoneBox, CrossDesk y WinePS4.
- No se ha visto cada uno de los 190 elementos del perfil ni cada vídeo del catálogo. La API de Reels devuelve hasta 12 por página; los posts estáticos, carruseles, Stories y destacados no quedan cubiertos por esa revisión. Por tanto, esto es una auditoría inicial documentada, no una revisión exhaustiva de todas las publicaciones.
- Los números públicos pueden cambiar. Las cifras de los Reels y la biografía son una instantánea de la fecha de consulta.

## Qué hace GitRepo
- Explica repositorios de GitHub con lenguaje sencillo y vídeos cortos de aproximadamente 35–45 segundos.
- El sitio cataloga 138 repos por áreas: vídeo/audio (17), redes sociales/creadores (6), diseño/foto/3D (15), agentes IA/programación (32), IA local/gratis (9), Android (10), trabajo/oficina/dinero (16), Internet/descargas (16), Windows/Mac/Linux (14) y otros (3).
- Cada ficha pretende explicar función, público, requisitos, ventajas, límites, alternativas, opinión, instalación y enlace al repositorio/README.
- El flujo de conversión público es: ver el Reel → comentar una palabra clave → recibir el enlace por DM.
- El sitio dice que seleccionan herramientas gratuitas y open source; aclara que no son autores de los repositorios y que cada proyecto mantiene su propia licencia.
- Su página “Acerca” dice que redactan a partir del README, licencia y versiones; la opinión se basa en lo que el proyecto declara y no necesariamente en pruebas de laboratorio. REGI debe mejorar ese punto: verificar funcionamiento, requisitos y costes antes de afirmar que algo funciona.

## Evidencia de formato audiovisual
### PhoneBox — 43 segundos
URL: https://www.instagram.com/reel/DgTEE7PRg8U/
- Apertura: “Ese celular viejo que tienes en un cajón puede ser el panel de control de tu compu”.
- Secuencia: problema cotidiano → alternativa al hardware caro → demostración de panel/atajos/widgets → compatibilidad/licencia/requisitos → característica de control de sesiones IA → CTA.
- Visual: animación 2D vertical, fondo oscuro, avatar recurrente, gráficos vectoriales y mockups de interfaz; transición final a README real.
- Audio: voz en español desde el primer instante, música electrónica discreta y efectos de interfaz.
- CTA con palabra clave “PANEL”.

### CrossDesk — 39 segundos
URL: https://www.instagram.com/reel/DgaJPnePemk/
- Apertura: “Alguien creó un AnyDesk gratis y de código abierto”.
- Secuencia: comparación conocida → fricción del método actual → solución multiplataforma → cómo conectar → detalle técnico diferencial → permiso explícito a la IA → CTA “REMOTO”.
- Visual: avatar, iconos, líneas de conexión, mockup de acceso y captura real del repositorio.
- Incluye un mensaje de permiso antes de que la IA use el ordenador remoto; es un mecanismo visual alineado con el principio de control del propietario.

### WinePS4 — 43 segundos
URL: https://www.instagram.com/reel/Dgz5NgSCQko/
- Apertura: resultado sorprendente (“Tu PS4 ahora puede abrir programas y juegos de Windows”).
- Secuencia: demostración de escritorio → Steam y juegos → rendimiento → periféricos → requisitos y límites de madurez → CTA.
- Punto positivo: declara claramente que necesita jailbreak y que muchos programas aún no funcionan. REGI debe adoptar esa transparencia sobre limitaciones.

## Patrones útiles observados
1. El primer segundo presenta un problema o resultado muy concreto; no empieza con una introducción corporativa.
2. Una sola herramienta y una sola promesa central por vídeo.
3. Ritmo rápido, cambios visuales frecuentes y texto cinético que refuerza palabras clave.
4. La explicación alterna ilustraciones simples con evidencia real de interfaz o documentación.
5. Se usa una comparación familiar (“alternativa a X”) para que el público entienda rápido la utilidad.
6. La secuencia incluye requisitos y límites, no solo ventajas.
7. CTA específico y medible (palabra clave), asociado a entregar el recurso solicitado.
8. Duración observada en la muestra: aproximadamente 38–43 segundos. No es prueba de que esa duración sea siempre óptima.

## Señales públicas de rendimiento (no extrapolar)
- La página pública de promoción mostraba 4,7 millones de vistas acumuladas y 34,3 mil enlaces pedidos por DM en un periodo inicial de 42 días.
- Reels destacados mostrados en esa página: PhoneBox 381,5 mil vistas; Convx 214,9 mil; CrossDesk 202,9 mil; Mailflare 190,5 mil; DeskBox 182,9 mil; ApkStart 174 mil; SolidCraft 148,7 mil; StemKit 114,7 mil.
- En la consulta de outliers de vidIQ: PhoneBox 393,9 mil vistas (59,3× mediana indicada); CrossDesk 219,3 mil (21,2×); ApkStart 180,3 mil (29,5×). Métricas distintas pueden proceder de momentos/capturas diferentes; no mezclarlas como si fueran una única medición.
- La muestra sugiere que “dar nueva utilidad a un dispositivo viejo”, “alternativa gratuita a una marca conocida” y “función sorprendente explicada con demostración” son ángulos prometedores para investigar, no garantías de viralidad.

## Repositorios/ideas del catálogo que merecen evaluación para REGI
Evaluar uno por uno, sin instalar ni integrar automáticamente:
- Producción: FFmpeg Skill, AutoClip, OpenMontage, cinecode, HyperFrames, MoneyPrinterTurbo.
- Investigación editorial: last30days, Instagram Agent Skill.
- Organización/agentes: Claude-Mem, OpenWorker, Orkas, AgentVerse OS, OpenUI.
- Automatización social: Reelkit DM, solo si se verifica la vía oficial de Meta, permisos, seguridad y costes.
- Documentos/operaciones: Paperless-ngx, AFFiNE, Mailflare, OpenTodo.
- Recursos técnicos: CrossDesk y PhoneBox podrían servir para control remoto/paneles, pero requieren revisar seguridad y no son prioridad inmediata.

## Verificaciones y cautelas importantes
- Instagram Agent Skill declara que no publica automáticamente: la publicación requiere API oficial de Meta, cuenta profesional, página vinculada, token y revisión de app; automatización de navegador para publicar/comentar/seguir/DM puede infringir las condiciones de Instagram. Sus skills pueden servir como referencia de investigación, hooks, linter y revisión de perfil, pero no se debe asumir que permite autopublicación.
- MoneyPrinterTurbo ofrece flujos automáticos de guion, voz, clips, subtítulos, música y publicación, pero su README incluye proveedores/API y generación de vídeo que pueden generar cargos. No encaja con el presupuesto 0 € si exige servicios de pago. Solo se evaluaría su flujo local/gratuito, aislado y sin claves ni publicación, tras revisar dependencias y licencia.
- AutoClip se presenta como local-first, MIT y sin suscripción; aun así requiere equipo local y dependencias. Evaluar primero en ordenador, no instalar en el teléfono.
- FFmpeg Skill se presenta con licencia MIT; FFmpeg y sus builds pueden tener obligaciones LGPL/GPL según los componentes incluidos. Comprobar la configuración antes de redistribuir artefactos.
- El sitio de GitRepo ofrece reels patrocinados por USD 97; descartado por presupuesto 0 €.
- Su privacidad describe datos de comentarios/DM y comprobación de seguimiento para responder con enlaces. REGI no copiará la recogida de datos ni automatizará DMs sin autorización y revisión legal/técnica.

## Plan de aplicación para Aula Digital con REGI
1. Mantener el tema educativo y útil; elegir herramientas que resuelvan problemas reales y verificar README, licencia, actividad, requisitos, seguridad y coste.
2. Reescribir la fórmula en voz propia: problema real → demostración comprobable → pasos/requisitos → limitación → resumen/CTA. No copiar guiones, avatar, diseño, textos ni vídeos de GitRepo.
3. Probar una plantilla audiovisual mejorada: voz clara desde el primer segundo, avatar original opcional, 3–5 escenas, capturas propias o mockups fieles, subtítulos grandes, transiciones moderadas y cierre con una acción educativa.
4. Probar dos duraciones (22–25 s y 35–45 s) en lotes separados y comparar retención, finalización, guardados y compartidos cuando haya analítica propia.
5. Añadir control de calidad editorial: cada afirmación técnica debe tener evidencia; mostrar requisitos y riesgos; no decir “gratis” sin comprobar costes, y no llamar “funcionando” a un proyecto sin prueba.
6. Mantener revisión del propietario antes de publicar. Ninguna automatización externa, DM, compra, patrocinio o publicación queda autorizada por esta investigación.

## Fuentes
- Perfil: https://www.instagram.com/gitrepo.es/
- Catálogo y proceso: https://gitrepo.site/ y https://gitrepo.site/repo/
- Acerca y metodología: https://gitrepo.site/acerca/
- Privacidad: https://gitrepo.site/privacidad/
- Términos: https://gitrepo.site/terminos/
- Datos de promoción y Reels destacados: https://gitrepo.site/links/patrocina/
- Instagram Agent Skill: https://github.com/Jakeschincariol/instagram-agent-skill
- MoneyPrinterTurbo: https://github.com/harry0703/MoneyPrinterTurbo
- AutoClip: https://github.com/zhouxiaoka/autoclip
- FFmpeg Skill: https://github.com/kajisho5/ffmpeg-skill
