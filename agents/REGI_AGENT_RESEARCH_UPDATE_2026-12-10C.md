# REGI — revisión de agentes y producción audiovisual (10-12-2026, C)

## Fuentes revisadas
- Google Cloud Tech, “How Google engineers build AI agents in production (complete roadmap)”, 23-11-2026: https://www.youtube.com/watch?v=BKVDdL1InsA
- Krish Naik, “The Complete AI Security Course In 8 Hours — AI Guardrails, LLM Evals & Memory And AgentOps”, 17-06-2026: https://www.youtube.com/watch?v=rQE3w8Qjx98
- YouTube Help, “Best practices for kids & family content”: https://support.google.com/youtube/answer/10774223
- YouTube Help, “YouTube channel monetization policies”: https://support.google.com/youtube/answer/1311392
- AI Engineer, “Secure and Durable AI Agent Workflows”, 05-11-2026: https://www.artificial-intelligence.video/videos/secure-durable-agent-workflows/
- Microsoft Learn, “Operational standards for AI agents”: https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/ai-agents/integrate-manage-operate

La revisión se basa en descripciones, capítulos y documentación pública; no afirma haber visto íntegramente cada vídeo.

## Conclusiones aplicadas
1. Un agente fiable necesita memoria/contexto organizado, herramientas con permisos limitados, controles deterministas, revisión humana y evaluación de resultados.
2. Hay que registrar errores, limitar reintentos y proteger credenciales; nunca guardar secretos en la bitácora.
3. Medir acciones y resultados, no solo la calidad del texto generado.
4. La ejecución recuperable y los checkpoints son requisitos futuros para una cola persistente; la bitácora actual de REGI sigue siendo local/manual.
5. Los ejemplos de infraestructura cloud se consideran referencias arquitectónicas. No desplegar servicios con riesgo de facturación bajo la regla de presupuesto 0 €.

## Mejora incorporada en el prototipo
En `preview/v0835/index.html` se añadió un control local de calidad previo a producción, separado por marca:
- Aula Digital con REGI: objetivo didáctico, fuentes, pruebas de demostraciones, privacidad/secretos, derechos y revisión técnica.
- PELUC KIDS: edad objetivo, seguridad emocional, aprendizaje real, narrativa clara, ausencia de conductas peligrosas, derechos y control de presión comercial.
Las casillas se guardan en el navegador del dispositivo. Completar la lista no aprueba ni publica el contenido; siempre queda la revisión final del propietario. No se transmite información a terceros.

## Política editorial
- No producir en masa contenido repetitivo, engañosamente educativo o confuso.
- No usar personajes, música, imágenes ni marcas sin derechos.
- En PELUC KIDS, priorizar contenido apropiado para la edad, enriquecedor, creativo y seguro.
- No publicar ni conectar cuentas sin autorización expresa.

## Estado y límites
- Cambio guardado en GitHub en el commit que acompaña a este documento.
- JavaScript estáticamente validado; no se ha hecho una prueba real en móvil ni se confirma aquí la publicación de GitHub Pages.
- No es todavía un motor que genere, renderice o publique vídeos automáticamente.
- Presupuesto inicial: 0 €. No activar créditos, suscripciones ni servicios facturables.
