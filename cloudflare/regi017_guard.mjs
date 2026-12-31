// Offline policy component. Not wired to a live binding.
export function createGuard({model, limit, expiresAt, confirmed=false, clock=Date.now}={}) {
  let used=0, stopped=false;
  return async function run(requestedModel, fakeBinding, input) {
    if (confirmed!==true || typeof model!=='string' || !model || requestedModel!==model || !Number.isSafeInteger(limit) || limit<1 || !Number.isFinite(expiresAt) || !Number.isFinite(clock()) || clock()>=expiresAt || stopped || used>=limit) throw Error('REGI017_BLOCKED');
    if(typeof fakeBinding!=='function') throw Error('REGI017_NO_BINDING');
    used++;
    try { const result=await fakeBinding(requestedModel,input); if(result?.status===403 || result?.status===429 || result?.ok===false) { stopped=true; throw Error('REGI017_PROVIDER_STOP'); } return result; }
    catch(e) { stopped=true; throw e; }
  };
}
