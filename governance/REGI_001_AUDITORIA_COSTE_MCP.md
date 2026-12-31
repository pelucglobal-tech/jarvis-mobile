# REGI-001 — Auditoría técnica de coste cero y conectividad MCP
Fecha: 2026-12-31 UTC. Responsable: ChatGPT. Rama aislada: `work/chatgpt/REGI-001`. Revisión de código y pruebas sin inferencia real, sin credenciales de producción, sin cambios de plan, despliegue o permisos.

## Resultado
**BLOQUEADO para inferencia real:** comprobación de cuenta y cuota efectiva pendientes. **VERIFICADOS:** ambos endpoints públicos de salud, configuración de candidato, 11/11 workflows del HEAD candidato y 25/25 pruebas locales (22 existentes focalizadas + 3 sondas de auditoría nuevas). No confundir un PASS de las sondas con una garantía de coste cero. El código de producción y el PR de integración de Nexo no se han modificado.

Base main: [27a0485](https://github.com/pelucglobal-tech/jarvis-mobile/commit/27a0485c9958aa2d22dbf6c3e1d9012312597c5e); candidato [2902b88](https://github.com/pelucglobal-tech/jarvis-mobile/commit/2902b88a2d126526474beb4fa85bf70830da7fc0); [PR #202](https://github.com/pelucglobal-tech/jarvis-mobile/pull/202), abierto/borrador/no fusionado. Revisión de estos SHA a través de GitHub.

## A. Evidencia en directo y CI
- GET [API /api/health](https://regi-api.pelucglobal.workers.dev/api/health): ok=true, v0.5.1, ready; Gemini deshabilitado; Workers AI manual habilitado; scheduledAgentExecutionMode=offline_rules. El propio endpoint advierte que no garantiza cuota, disponibilidad ni éxito. Corresponde al [health CI](https://github.com/pelucglobal-tech/jarvis-mobile/actions/runs/52923604959) de las 07:28 UTC.
- GET [MCP /health](https://regi-mcp.pelucglobal.workers.dev/health): ok=true, configured=true, authenticationRequired=true, toolsAreReadOnly=true. No prueba llamada autenticada a `/mcp`, handshake o `get_regi_status` de Claude; no se ha enviado ninguna credencial. La candidata añade fallback del health /api/health a / en `cloudflare/mcp/worker.js`, pero el PR no está desplegado. No diagnosticar un antiguo 404 como problema resuelto del conector hasta probarlo autenticado.
- [Dispatcher de main](https://github.com/pelucglobal-tech/jarvis-mobile/actions/runs/52924271696), 07:33 UTC: 5 jobs correctos; log del ejecutor confirma 28/28 internas acotadas por reglas, ledger 7/11 y 4 bloqueos, autonomy_enabled=false, agents_activated=false. No equivale a 28 agentes inteligentes.
- Los 11 workflows de PR #202 para el SHA anterior constan completed/success, incluido [MCP Read-only Connector Tests](https://github.com/pelucglobal-tech/jarvis-mobile/actions/runs/52842963237).
- No se hicieron POST a endpoints vivos ni solicitudes a proveedores de IA.

## B. Política pública y modelo
Fuentes oficiales consultadas (31/12/2026):
- [Workers AI Pricing](https://developers.cloudflare.com/workers-ai/platform/pricing/): 10.000 Neurons al día incluidos en Free y Paid; Free requiere pasar a Paid para superar la asignación; Paid cobra USD 0,011 por mil Neurons sobre la asignación. Reinicio diario a medianoche UTC. No aprobar Paid ni créditos.
- [Modelo configurado GLM-4.7-Flash](https://developers.cloudflare.com/workers-ai/models/glm-4.7-flash/): el ID `@cf/zai-org/glm-4.7-flash` está en el catálogo, con precios por unidad; no figura en el listado de modelos que la página de precios exige pagar. Eso no acredita el plan, consumo, elegibilidad o saldo particular de REGI.
- [Errores Workers AI](https://developers.cloudflare.com/workers-ai/platform/errors/): 3036/HTTP 429 = cuota diaria Free agotada; 5035/403 = modelo exige Paid. Igual que con los errores de capacidad, no autorizar reintentos o fallback de pago.

Referenciar el procedimiento ya existente [REGI_WORKERS_AI_FREE_QUOTA_OWNER_CHECKLIST.md](https://github.com/pelucglobal-tech/jarvis-mobile/blob/2902b88a2d126526474beb4fa85bf70830da7fc0/agents/REGI_WORKERS_AI_FREE_QUOTA_OWNER_CHECKLIST.md), sin duplicarlo. Para cerrar la puerta: confirmar en panel de cuenta, sin Playground ni inferencias, plan Workers Free efectivo, asignación, uso/restante, modelo y ausencia de sobrecostes/activación de pago. Registrar evidencia no sensible **privadamente**; al registro público solo PASS/BLOCKED y fecha. No modificar facturación.

## C. Hallazgo reproducido y mitigación propuesta
En `cloudflare/wrangler.toml`, las flags Workers AI de ejecución/confirmación están en true y Gemini zero-cost en false; `cloudflare/worker.js`, líneas 564–583, requiere binding y dos flags, pero no fecha de confirmación, cuota restante ni allowlist estricta del modelo. `/api/ai/chat`, líneas 1304–1330, pasa directamente de esas flags a la llamada; el límite de salida de 700 tokens no impone un presupuesto diario. El modelo procede de configuración de servidor, NO de un parámetro de la petición: el hallazgo NO es una vulnerabilidad de usuario anónimo.
El ledger conserva `live_model_quota_verified=false`. La confirmación previa del propietario descrita en tests y la cuota actual no son lo mismo. La documentación y las pruebas actuales no garantizan un límite duro de cuenta ni acreditan la disponibilidad real. No se ha detectado ningún cobro; **no se verificó la cuenta**.

Tres sondas nuevas con binding ficticio reproducen: flags true alcanzan el binding sin evidencia actual; un modelo ficticio configurado en servidor llega al binding; flag de confirmación false mantiene modo local con cero llamadas. Son observaciones del comportamiento actual, no una prueba de pago. La prueba nunca alcanza Workers AI.

Recomendación de integración (requiere revisión Nexo y decisión del propietario antes de producción): mantener Gemini desactivado y las tareas programadas en offline_rules; no usar IA manual mientras la cuenta esté sin verificar; preparar un bloqueo fail-closed con confirmación expirable, ID de modelo allowlisted, plan Free verificado, presupuesto máximo por prueba y contador/cancelación auditables; bloquear al faltar o caducar evidencia; parar ante 403/429 sin cambiar de proveedor. Para una garantía efectiva de cero sobrecoste es imprescindible el límite duro del plan Free confirmado a nivel de cuenta; una flag o contador local no sustituyen ese límite.

## D. Pruebas ejecutadas
Copia local de los archivos del SHA candidato obtenidos por GitHub; Node v24.24.0, Python 3.12.16; sin instalar dependencias ni solicitar IA. Comandos desde raíz:
```sh
node --test cloudflare/test-free-only-default.mjs cloudflare/test-cloudflare-ai-chat.mjs cloudflare/test-health-endpoint.mjs cloudflare/mcp/test-worker.mjs
python -m unittest discover -s scripts -p test_regi_zero_cost_guard.py
# guardar el bloque siguiente en cloudflare/regi001-audit-probe.mjs temporalmente
node --test cloudflare/regi001-audit-probe.mjs
```
Resultados: 15/15 Node existentes; 7/7 Python existentes; 3/3 sondas nuevas. Pruebas MCP existentes validan contrato, autenticación y allowlist, no el handler de red ni llamada autenticada real.

```js
import test from 'node:test';
import assert from 'node:assert/strict';
import worker from './worker.js';
const token = 'local-synthetic-only-audit-'.padEnd(48,'x');
const post = () => new Request('https://regi-api.pelucglobal.workers.dev/api/ai/chat',{method:'POST',headers:{Authorization:'Bearer '+token,'Content-Type':'application/json'},body:JSON.stringify({provider:'cloudflare_workers_ai',message:'Prueba ficticia de auditoría'})});
function fixture(extra={}) {
  const calls=[];
  return {calls,env:{REGI_OWNER_TOKEN:token,REGI_ZERO_COST_CONFIRMED:'false',REGI_CLOUDFLARE_AI_ENABLED:'true',REGI_CLOUDFLARE_AI_FREE_CONFIRMED:'true',AI:{async run(model,input){calls.push({model,input});return {response:'simulated only'};}},...extra}};
}
test('AUDIT: no dated quota evidence needed by current boolean gate',async()=>{
  const {env,calls}=fixture();const r=await worker.fetch(post(),env,{}); assert.equal(r.status,200);assert.equal(calls.length,1);assert.equal(calls[0].model,'@cf/zai-org/glm-4.7-flash');
});
test('AUDIT: arbitrary configured model reaches mock binding; no model-specific allowlist',async()=>{
  const {env,calls}=fixture({REGI_CLOUDFLARE_AI_MODEL:'@cf/audit-only/fictitious-model'}); const r=await worker.fetch(post(),env,{}); assert.equal(r.status,200);assert.equal(calls.length,1);assert.equal(calls[0].model,'@cf/audit-only/fictitious-model');
});
test('AUDIT: turning free confirmation off blocks model invocation',async()=>{
  const {env,calls}=fixture({REGI_CLOUDFLARE_AI_FREE_CONFIRMED:'false'});const r=await worker.fetch(post(),env,{});assert.equal(r.status,200);assert.equal((await r.json()).mode,'offline_rules');assert.equal(calls.length,0);
});
```

## E. Relevo
- REGI-001: auditoría y evidencia entregadas; BLOCKED únicamente para acreditación final de cuenta/cuota y prueba MCP autenticada. No activar ni cambiar gates del ledger.
- REGI-009: deja bloqueado piloto de inferencia real hasta cerrar condiciones anteriores. REGI-002 (navegador/restauración) queda independiente y sin reserva en esta intervención.
- Sin cambios en main ni en el candidato; no fusionar esta rama de auditoría automáticamente. Coste adicional observado en esta intervención: ninguna compra/inferencia/activación de pago. No se certifican costes de cuenta.
