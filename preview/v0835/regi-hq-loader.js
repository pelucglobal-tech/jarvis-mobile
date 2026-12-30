// Display the detailed illustrated view immediately; initialize the local WebGL model only on demand.
(function(){
 'use strict';
 const host=document.querySelector('.regi-grand-atrium'), status=document.getElementById('regi3dStatus');
 const artButton=document.getElementById('regiHQArt'), explore=document.getElementById('regiHQExplore'), canvas=document.getElementById('regi-tower-3d');
 if(!host||!status||!artButton||!explore)return;
 let ready=false,busy=false,interactive=false;
 function paint(){
   host.classList.toggle('regi-3d-ready',interactive&&ready);
   if(canvas){canvas.style.display=interactive&&ready?'block':'none';canvas.style.opacity=interactive&&ready?'1':'0';}
   status.textContent=interactive&&ready?'3D REAL · EXPLORACIÓN':busy?'CARGANDO MODELO 3D LOCAL…':'VISTA ARQUITECTÓNICA · ILUSTRACIÓN';
   artButton.setAttribute('aria-pressed',String(!interactive));explore.setAttribute('aria-pressed',String(interactive&&ready));
   explore.disabled=busy;
   window.dispatchEvent(new CustomEvent('regi:hq-render-mode',{detail:{interactive:interactive&&ready}}));
 }
 function unavailable(){ready=false;interactive=false;busy=false;paint();status.textContent='VISTA ARQUITECTÓNICA · 3D NO DISPONIBLE EN ESTE NAVEGADOR';}
 window.addEventListener('regi:hq-ready',()=>{ready=true;busy=false;paint();});
 window.addEventListener('regi:hq-unavailable',unavailable);
 artButton.addEventListener('click',()=>{interactive=false;paint();});
 explore.addEventListener('click',async()=>{
   if(busy)return;interactive=true;if(ready){paint();return;}busy=true;paint();
   try{await import('./regi-tower-3d.js');if(!ready)unavailable();}catch{unavailable();}
 });
 paint();
})();
