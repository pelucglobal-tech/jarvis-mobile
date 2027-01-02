// Display a static capture of the same model immediately; initialize the local WebGL model only on demand.
(function(){
 'use strict';
 const host=document.querySelector('.regi-grand-atrium'), status=document.getElementById('regi3dStatus');
 const artButton=document.getElementById('regiHQArt'), explore=document.getElementById('regiHQExplore'), canvas=document.getElementById('regi-tower-3d');
 if(!host||!status||!artButton||!explore)return;
 const campusButton=document.getElementById('regiHQCampus'), image=host.querySelector('.regi-hq-art');
 let ready=false,busy=false,interactive=false,campus=false;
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
   status.textContent=interactive&&ready?'3D REAL · EXPLORACIÓN':busy?'CARGANDO MODELO 3D LOCAL…':campus?'VISTA CAMPUS · CAPTURA DEL MODELO v0.8.89':'VISTA ARQUITECTÓNICA · CAPTURA DEL MODELO v0.8.89';
   artButton.setAttribute('aria-pressed',String(!interactive&&!campus));
   if(campusButton)campusButton.setAttribute('aria-pressed',String(!interactive&&campus));explore.setAttribute('aria-pressed',String(interactive&&ready));
   explore.disabled=busy;
   window.dispatchEvent(new CustomEvent('regi:hq-render-mode',{detail:{interactive:interactive&&ready}}));
 }
 function unavailable(){ready=false;interactive=false;busy=false;paint();status.textContent=(campus?'VISTA CAMPUS':'VISTA ARQUITECTÓNICA')+' · 3D NO DISPONIBLE EN ESTE NAVEGADOR';}
 window.addEventListener('regi:hq-ready',()=>{ready=true;busy=false;paint();});
 window.addEventListener('regi:hq-unavailable',unavailable);
 function staticView(showCampus){campus=showCampus;interactive=false;if(image){image.src=showCampus?'./regi-hq-static-campus.webp':'./regi-hq-static-tower.webp';image.alt=showCampus?'Captura del modelo REGI v0.8.89 con campus y entorno ilustrativo, sin actividad en directo':'Captura del modelo REGI v0.8.89 de seis plantas y cerebro central, sin actividad en directo';}paint();}
 artButton.addEventListener('click',()=>staticView(false));
 if(campusButton)campusButton.addEventListener('click',()=>staticView(true));
 explore.addEventListener('click',async()=>{
   if(busy)return;interactive=true;if(ready){paint();return;}busy=true;paint();
   try{await import('./regi-tower-3d.js');if(!ready)unavailable();}catch{unavailable();}
 });
 paint();
})();
