// Distinguish the approved illustration from actual older renders; load WebGL on demand.
(function(){
 'use strict';
 const host=document.querySelector('.regi-grand-atrium'), status=document.getElementById('regi3dStatus');
 const artButton=document.getElementById('regiHQArt'), explore=document.getElementById('regiHQExplore'), canvas=document.getElementById('regi-tower-3d');
 if(!host||!status||!artButton||!explore)return;
 const towerButton=document.getElementById('regiHQTower'), campusButton=document.getElementById('regiHQCampus'), image=host.querySelector('.regi-hq-art');
 let ready=false,busy=false,interactive=false,staticMode='concept';
 const STATIC={
   concept:{src:'./regi-hq-tower-v2.webp',label:'VISTA ARQUITECTURA · ILUSTRACIÓN DE DISEÑO',alt:'Ilustración isométrica del diseño de REGI: seis niveles de oficinas acristaladas y cerebro holográfico, sin actividad en directo'},
   tower:{src:'./regi-hq-static-tower.webp',label:'VISTA TORRE REAL · CAPTURA DEL MODELO v0.8.100',alt:'Captura del modelo REGI v0.8.100 de seis plantas y cerebro central, sin actividad en directo'},
   campus:{src:'./regi-hq-static-campus.webp',label:'VISTA CAMPUS · CAPTURA DEL MODELO v0.8.100',alt:'Captura del modelo REGI v0.8.100 con campus y entorno ilustrativo, sin actividad en directo'}
 };
 const frameButton=document.getElementById('regiHQFrame'), nav=document.getElementById('nav'), view=document.getElementById('sede3d');
 // Measure only when layout changes or the user requests explicit framing.
 // Scoped to HQ; no modification to the sticky navigation or render cycle.
 let navOffset=0;
 function updateNavOffset(){
   const value=Math.ceil(nav?.getBoundingClientRect().height||0)+12;
   if(value!==navOffset){navOffset=value;view?.style.setProperty('--regi-hq-nav-offset',value+'px');}
   return value;
 }
 if(nav&&view){
   updateNavOffset();
   if(typeof ResizeObserver==='function')new ResizeObserver(updateNavOffset).observe(nav);
   else window.addEventListener('resize',updateNavOffset);
 }
 frameButton?.addEventListener('click',()=>{
   const offset=updateNavOffset();
   host.focus({preventScroll:true});
   const top=Math.max(0,window.scrollY+host.getBoundingClientRect().top-offset);
   window.scrollTo({top,behavior:'instant'});
 });
 function paint(){
   host.classList.toggle('regi-3d-ready',interactive&&ready);
   if(canvas){canvas.style.display=interactive&&ready?'block':'none';canvas.style.opacity=interactive&&ready?'1':'0';}
   status.textContent=interactive&&ready?'3D REAL · EXPLORACIÓN':busy?'CARGANDO MODELO 3D LOCAL…':STATIC[staticMode].label;
   artButton.setAttribute('aria-pressed',String(!interactive&&staticMode==='concept'));
   if(towerButton)towerButton.setAttribute('aria-pressed',String(!interactive&&staticMode==='tower'));
   if(campusButton)campusButton.setAttribute('aria-pressed',String(!interactive&&staticMode==='campus'));explore.setAttribute('aria-pressed',String(interactive&&ready));
   explore.disabled=busy;
   window.dispatchEvent(new CustomEvent('regi:hq-render-mode',{detail:{interactive:interactive&&ready}}));
 }
 function unavailable(){ready=false;interactive=false;busy=false;paint();status.textContent=STATIC[staticMode].label+' · 3D NO DISPONIBLE EN ESTE NAVEGADOR';}
 window.addEventListener('regi:hq-ready',()=>{ready=true;busy=false;paint();});
 window.addEventListener('regi:hq-unavailable',unavailable);
 window.addEventListener('regi:hq-context-restored',()=>{
   // Restoration is not permission to re-enter 3D. A new explicit click
   // reuses the already-restored model; no second module instance.
   ready=true;busy=false;interactive=false;paint();
   status.textContent=STATIC[staticMode].label+' · 3D RECUPERADO: PULSA EXPLORAR EN 3D';
 });
 function staticView(mode){staticMode=mode;interactive=false;if(image){image.src=STATIC[mode].src;image.alt=STATIC[mode].alt;}paint();}
 artButton.addEventListener('click',()=>staticView('concept'));
 if(towerButton)towerButton.addEventListener('click',()=>staticView('tower'));
 if(campusButton)campusButton.addEventListener('click',()=>staticView('campus'));
 explore.addEventListener('click',async()=>{
   if(busy)return;interactive=true;if(ready){paint();return;}busy=true;paint();
   try{await import('./regi-tower-3d.js');if(!ready)unavailable();}catch{unavailable();}
 });
 paint();
})();
