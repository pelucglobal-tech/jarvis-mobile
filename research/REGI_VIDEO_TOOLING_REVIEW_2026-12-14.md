# REGI — Segunda ronda de evaluación de herramientas de vídeo
Fecha: 2026-12-14

## Resultado confirmado de producción
- GitHub Actions run: https://github.com/pelucglobal-tech/jarvis-mobile/actions/runs/49274783416
- Estado: success.
- Cinco trabajos de render (lotes 01–05): success.
- Trabajo agregado "Verify and package all 20 Shorts": success.
- Artefacto principal: `regi-aula-digital-shorts-drafts-49274783416` (4.4 MB aprox.), más los cinco artefactos individuales.
- Los artefactos caducan el 2026-12-21. Deben descargarse antes de esa fecha si se quieren conservar.
- Esto confirma render y QA técnico automatizado, no revisión editorial humana ni autorización para publicar.
- No se ha conectado OAuth de YouTube ni se ha publicado contenido.

## Evaluación estática de repositorios públicos
Esta revisión se ha basado en sus README públicos y metadatos de licencia; no se ha instalado ni ejecutado ningún repositorio.

### 1. Capite — https://github.com/muneebkhan08/Capite
- README declara licencia MIT, Python 3.11+, faster-whisper, 27 estilos de subtítulos animados y edición de transcripción palabra a palabra; exporta MP4/SRT/VTT/TXT/ASS.
- Encaje potencial: mejorar legibilidad, sincronía y estilos de subtítulos de Aula Digital.
- Limitación: es un estudio local independiente (web UI/Docker y dependencias); no es un plugin listo para GitHub Actions ni una mejora demostrada de nuestro renderer actual.
- Decisión: candidato para prueba aislada en el ordenador del propietario; no integrar en producción todavía.

### 2. PurffleShorts — https://github.com/Chamanrajragu/purffle-shorts
- README declara MIT, Python 3.10–3.13, múltiples proveedores LLM, voces, subtítulos palabra a palabra, clips de podcasts y publicación programada en varias plataformas.
- Encaje potencial: estudiar estilos, segmentación de escenas, cola y estructura de metadatos.
- Riesgo: combina muchas integraciones y proveedores, algunos de pago; la capacidad de publicar automáticamente no significa que debamos habilitarla.
- Decisión: solo referencia de arquitectura y diseño. No instalar claves, no habilitar subida/publicación, no copiar su flujo externo.

### 3. FreeVerse Video Studio — https://github.com/yogesh-badigineni/freeverse-video-studio
- README declara Apache-2.0, render local con FFmpeg, flujos de edición, guion-a-vídeo, contenido educativo y shorts verticales; integra runtimes opcionales como Ollama, ComfyUI, Piper y Faster-Whisper.
- Encaje potencial: estudiar storyboard, animación de escenas y flujos educativos; su enfoque local puede evitar tarifas de render en nube.
- Limitación: requiere instalar backend/frontend y dependencias en un ordenador; las afirmaciones de coste cero, seguridad y filtros infantiles son declaraciones del proyecto y no una auditoría independiente.
- Decisión: candidato para evaluación manual posterior en el ordenador, sin instalar todavía ni usarlo para PELUC KIDS.

### 4. OpenMontage — https://github.com/GuyRonnen/openmontage
- README declara AGPLv3 y describe pipelines agentic con Piper, Remotion, FFmpeg y fuentes de material abierto; los ejemplos también muestran producciones con servicios de IA de pago.
- Encaje potencial: estudiar composición, secuenciación de escenas y uso de material audiovisual real.
- Riesgo: AGPLv3 requiere revisión jurídica/técnica antes de incorporar o distribuir código; el flujo de coste cero no cubre todas las funciones de IA generativa.
- Decisión: estudiar conceptos, no incorporar código ni desplegarlo en REGI por ahora.

## Mejoras priorizadas para REGI
1. Mantener el pipeline actual como línea base: los 20 vídeos ya pasan el job agregado de QA.
2. Diseñar una prueba comparativa de subtítulos (estilo actual frente a 2 estilos de alto contraste), sin alterar los 20 entregables aprobados.
3. Evaluar Capite localmente solo si el propietario quiere hacer una prueba en su ordenador; primero verificar requisitos, dependencias, licencia y seguridad.
4. Mantener el contenido con voz original de PELUC GLOBAL GROUP: problema → demostración → pasos → requisitos/limitación → CTA.
5. Medir retención, finalización, guardados y compartidos cuando exista analítica del canal; no inferir viralidad por el número de vistas de otros perfiles.
6. No automatizar publicación, comentarios, mensajes, compras ni conexiones de cuentas sin autorización expresa del propietario.

## Fuentes
- https://github.com/muneebkhan08/Capite
- https://github.com/Chamanrajragu/purffle-shorts
- https://github.com/yogesh-badigineni/freeverse-video-studio
- https://github.com/GuyRonnen/openmontage
- https://github.com/pelucglobal-tech/jarvis-mobile/actions/runs/49274783416
