# Investigación de referencia: @pietrodrame.ai

Fecha de revisión: 15 de diciembre de 2026
Estado: investigación parcial basada en la captura facilitada y publicaciones públicas indexadas. No equivale a una auditoría exhaustiva de todas las publicaciones, historias, cursos o recursos privados del creador.

## 1. Identidad y enfoque observado

La captura del propietario, tomada el 15-12-2026, muestra:
- Nombre: Pietro Drame | IA y automatización.
- Usuario: @pietrodrame.ai.
- Bio: enseña a usar IA sin pagar; menciona Claude Code, repositorios y aplicaciones gratuitas.
- En la captura: 27 publicaciones y 14,1 mil seguidores.
- Enlace visible: pietrodrame.com/lista?o=ig.
- Reels visibles sobre edición de fotos con ChatGPT, reutilización de un móvil antiguo como panel, Claude Code gratuito, continuidad cuando falla internet, navegador en Rust y más códigos para editar fotos.

Un índice externo consultado presenta cifras diferentes (5.342 seguidores y 21 publicaciones). Es una discrepancia entre fuentes/fechas; no tomar esos contadores externos como actuales. La captura directa es la referencia visual aportada por el propietario.

## 2. Publicaciones indexadas que sí se pudieron revisar

### A. Cuatro herramientas para Claude Code
Publicación indexada por Imginn, fechada 4 de diciembre de 2026:
- Ponytail: el creador afirma que reduce código/tokens; no se ha verificado aquí el porcentaje anunciado.
- OmniRoute: enrutamiento entre múltiples proveedores/modelos y fallback; los planes gratuitos tienen límites.
- Graphify: crea un mapa del proyecto para reducir relecturas; requiere Python.
- Agent Skills de Addy Osmani: conjunto de 26 skills para estructurar planificación, programación, pruebas y publicación.
El texto dice que el creador utiliza Ponytail y Graphify. No hemos instalado ni ejecutado estas herramientas.

### B. Free Claude Code
Una publicación indexada explica un proyecto puente para dirigir solicitudes de herramientas de programación hacia modelos de otros proveedores. La propia publicación aclara que no son modelos Claude y que las cuotas gratuitas tienen límites. No debe confundirse el cliente Claude Code con el modelo que responde.

### C. Otros temas visibles en la captura
- Edición de imágenes con ChatGPT.
- Usar un teléfono antiguo como panel de control de un PC.
- Mantener acceso a recursos cuando falla internet.
- Navegador reescrito en Rust.
La captura solo permite identificar los temas; no contiene suficiente información para reproducir los tutoriales o verificar sus promesas.



### D. PhoneBox: móvil Android como panel de control
Publicación indexada recientemente sobre PhoneBox:
- El Reel describe un panel táctil Android para ordenador con widgets, plantillas, estadísticas del equipo, música, calendario, temporizadores y atajos.
- También menciona aprobar o denegar solicitudes de Claude Code desde el teléfono y consultar límites de uso.
- El post advierte que no está en Play Store, que el APK se descarga desde GitHub y que la conexión por cable requiere depuración USB.
- Un índice externo del Reel mostraba 366.785 visualizaciones y 36.498 me gusta al rastrearlo; son cifras dinámicas de un tercero, no métricas oficiales ni necesariamente actuales.

Repositorio anunciado: https://github.com/ersinkoc/phonebox
La publicación no demuestra que PhoneBox sea seguro para controlar REGI. No instalar APK ni activar depuración USB sin auditar releases, permisos, autenticación, tráfico de red y modelo de amenazas.

### E. Métricas públicas: discrepancia de contadores
La captura directa del propietario muestra 14,1 mil seguidores y 27 publicaciones. Un índice externo consultado muestra 5.342 seguidores y 21 publicaciones. Deben tratarse como contadores discrepantes de distintas fechas/fuentes; no inferir crecimiento o caída a partir de ellos.

## 3. Fuentes públicas para profundizar

- Perfil: https://www.instagram.com/pietrodrame.ai/
- Enlace de bio visible en la captura: https://pietrodrame.com/lista?o=ig
- Página de recursos alternativa que aparece en un índice externo: https://pietrodrame-links.vercel.app
- Publicación de los cuatro plugins (copia indexada): https://imginn.com/p/DghVRvGBtPg/
- Publicación Free Claude Code (estadísticas/copia indexada): https://instastatistics.com/it-it/pietrodrame.ai/DgdCnaiATXM
- Agent Skills oficial: https://github.com/addyosmani/agent-skills
- Guía técnica independiente de las cuatro herramientas: https://www.josegerardo.ai/recursos/herramientas-vibe-coding-claude-code

La web de recursos de la bio no pudo abrirse desde el entorno de investigación; los enlaces y recursos que entregue el creador en Instagram aún deben inspeccionarse individualmente.

## 4. Aprendizajes aplicables a REGI

1. Arquitectura independiente del proveedor: separar la interfaz/agente del modelo subyacente y poder cambiar proveedor sin reescribir el sistema.
2. Enrutamiento y fallback: planificar proveedores alternativos, pero solo con cuotas, condiciones y límites conocidos; nunca asumir uso ilimitado o coste cero.
3. Skills especializadas: dividir el trabajo de REGI en procedimientos pequeños (definir, planificar, construir, verificar, revisar y desplegar) con pruebas y criterios de parada.
4. Contexto de proyecto: mantener mapas/índices de archivos y resúmenes para reducir lecturas repetidas, siempre con referencias comprobables.
5. Herramientas visuales y móviles: estudiar usos de dispositivos antiguos como paneles, sin concederles permisos sensibles ni convertirlos en puntos de acceso no protegidos.
6. Resiliencia: diseñar modo degradado y documentación local para cuando internet o un proveedor fallen.
7. Tutoriales verificables: convertir cada idea útil en una ficha con fuente, fecha, requisitos, coste real, permisos, riesgos, prueba aislada y resultado.

## 5. Revisión de seguridad antes de adoptar cualquier repositorio

- Confirmar que el repositorio es el oficial del autor y revisar licencia, mantenedores, actividad, issues y dependencias.
- Inspeccionar scripts de instalación, comandos shell, binarios, telemetría y permisos.
- No ejecutar comandos copiados de un Reel directamente en el proyecto de producción.
- Probar en entorno aislado y sin secretos.
- No introducir claves API en chats, issues, repositorios ni variables públicas.
- Comprobar condiciones de uso y límites de cada proveedor gratuito.
- No enviar datos de PELUC GLOBAL GROUP a proveedores externos sin autorización expresa.
- No instalar ni activar agentes que puedan publicar, contactar, comprar o modificar sistemas externos sin aprobación del propietario.

## 6. Decisión para REGI

Aprovechar los patrones de arquitectura, skills, documentación y pruebas; no copiar afirmaciones promocionales ni instalar componentes todavía. Evaluar primero cada repositorio y su compatibilidad con el stack actual de REGI.

Restricciones permanentes:
- presupuesto de 0 €;
- el propietario conserva la decisión final;
- sin compras, publicaciones, contactos externos, contrataciones ni compromisos sin autorización;
- no probar llamadas reales a modelos ni escrituras de nube sin autorización informada;
- no activar agentes autónomos por el mero hecho de que una herramienta los soporte.

## 7. Límites de esta investigación

No se pudo acceder directamente a todo el contenido de Instagram ni al enlace de recursos de la bio. La investigación cubre la captura aportada, dos publicaciones indexadas y documentación pública relacionada. Para completar una auditoría publicación por publicación, hacen falta enlaces directos o capturas de los Reels y recursos que no estén indexados públicamente.
