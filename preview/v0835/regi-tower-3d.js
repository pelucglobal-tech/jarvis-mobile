// REGI Constelación: núcleo central y un módulo por departamento, iluminado con tareas reales.
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

(() => {
  const host = document.querySelector('.regi-grand-atrium');
  const canvas = document.getElementById('regi-tower-3d');
  const status = document.getElementById('regi3dStatus');
  if (!host || !canvas || !window.WebGLRenderingContext) {
    if (status) status.textContent = 'VISTA ARQUITECTÓNICA';
    return;
  }
  try {
    const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    const renderer = new THREE.WebGLRenderer({canvas,antialias:false,powerPreference:'low-power'});
    renderer.shadowMap.enabled=false;
    const scene = new THREE.Scene();
    scene.background = new THREE.Color(0x030716);
    scene.fog = new THREE.FogExp2(0x030716, 0.014);
    const camera = new THREE.PerspectiveCamera(50, 1, 0.1, 200);
    camera.position.set(0, 9, 31);
    const controls = new OrbitControls(camera, canvas);
    controls.enablePan=false; controls.enableDamping=true;
    controls.minDistance=12; controls.maxDistance=60;
    controls.autoRotate=!reducedMotion; controls.autoRotateSpeed=0.5;
    scene.add(new THREE.HemisphereLight(0x9bdcff, 0x0a0f24, 2.4));
    const glow = color => new THREE.MeshStandardMaterial({color,emissive:color,emissiveIntensity:1.2,roughness:.3,metalness:.4});
    const wire = (color,opacity) => new THREE.MeshBasicMaterial({color,wireframe:true,transparent:true,opacity});
    const add = (geometry, material, parent=scene) => { const mesh=new THREE.Mesh(geometry,material); parent.add(mesh); return mesh; };

    const core = add(new THREE.IcosahedronGeometry(2.1,1), glow(0x20d9ff));
    const shell = add(new THREE.IcosahedronGeometry(3.1,1), wire(0x8c55ff,.5));
    const rings = [4.2,5.1].map((r,i) => { const ring=add(new THREE.TorusGeometry(r,.045,8,96), glow(i?0xffb454:0x20d9ff)); ring.rotation.x=1.2+i*.7; return ring; });
    for (let i=0;i<3;i++) { const floor=add(new THREE.TorusGeometry(9+i*4,.03,6,120), wire(0x2b6cff,.35)); floor.rotation.x=Math.PI/2; floor.position.y=-9; }

    const starPositions=[];
    for (let i=0;i<700;i++) { const a=i*2.39996, r=28+(i*37%40); starPositions.push(Math.cos(a)*r, (i*53%60)-30, Math.sin(a)*r); }
    const stars=new THREE.BufferGeometry();
    stars.setAttribute('position', new THREE.Float32BufferAttribute(starPositions,3));
    scene.add(new THREE.Points(stars, new THREE.PointsMaterial({color:0x9fc8ff,size:.14})));

    const COLORS={idle:0x2f6bff,pending:0xffb454,done:0x35e6a0};
    const podGeometry=new THREE.OctahedronGeometry(.62,0);
    const pods=[];
    for (let i=0;i<42;i++) {
      const angle=i*(Math.PI*2/14), radius=10+(i%2)*1.6, y=-8+i*.4;
      const mesh=add(podGeometry, glow(COLORS.idle));
      mesh.position.set(Math.cos(angle)*radius, y, Math.sin(angle)*radius);
      const link=new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(0,0,0), mesh.position]);
      const line=new THREE.Line(link, new THREE.LineBasicMaterial({color:COLORS.idle,transparent:true,opacity:.1}));
      scene.add(line);
      pods.push({mesh,line,row:null});
    }
    const drones=pods.filter((_,i)=>i%5===0).map((pod,i)=>({group:add(new THREE.SphereGeometry(.16,8,8), glow(0xffffff)),pod,phase:i*.7}));

    const panel=document.createElement('div');
    panel.className='regi-const-panel';
    panel.setAttribute('aria-live','polite');
    host.appendChild(panel);
    const style=document.createElement('style');
    style.textContent='.regi-grand-atrium.regi-3d-ready{min-height:72vh}.regi-grand-atrium.regi-3d-ready>:not(canvas):not(.regi-const-panel){display:none}.regi-grand-atrium .regi-tower-3d{touch-action:none}.regi-const-panel{position:absolute;z-index:3;left:8px;right:8px;bottom:8px;max-height:42%;overflow:auto;padding:12px;border-radius:14px;background:rgba(6,12,32,.85);border:1px solid #2b6cff;color:#eaf4ff;font-size:14px}.regi-const-panel button{margin:8px 6px 0 0}';
    document.head.appendChild(style);
    const el=(tag,text)=>{const node=document.createElement(tag);node.textContent=text;return node;};
    let departments=[], selected=null, motionPaused=reducedMotion;
    canvas.setAttribute("aria-describedby", "regi-hq-access-help");

    function describe(row) {
      const n=row.pending.length;
      return row.name+'. '+(n?n+(n===1?' tarea pendiente: ':' tareas pendientes: ')+row.pending.slice(0,3).join('; '):'Sin tareas pendientes.');
    }
    function toggleMotionButton() {
      const button=el("button",reducedMotion?"Movimiento reducido del sistema":motionPaused?"Reanudar movimiento":"Pausar movimiento");
      button.type="button"; button.disabled=reducedMotion; button.setAttribute("aria-pressed", String(motionPaused));
      button.onclick=()=>{ motionPaused=!motionPaused; controls.autoRotate=!motionPaused; button.textContent=motionPaused?"Reanudar movimiento":"Pausar movimiento"; button.setAttribute("aria-pressed",String(motionPaused)); };
      return button;
    }
    function showPanel() {
      const rows=pods.map(p=>p.row).filter(Boolean);
      const total=rows.reduce((sum,row)=>sum+row.pending.length,0);
      if (!selected || !selected.row) {
        panel.replaceChildren(el('strong','CONSTELACIÓN REGI'), el('div', rows.length+' departamentos · '+total+' tareas pendientes. Toca un módulo.'), el('div','Ámbar: hay pendientes · Verde: todo completado · Azul: sin tareas'),toggleMotionButton());
        return;
      }
      const row=selected.row;
      const speak=el('button','🔊 Escuchar'), back=el('button','Cerrar');
      speak.onclick=()=>{ if (!window.speechSynthesis) return; speechSynthesis.cancel(); const u=new SpeechSynthesisUtterance(describe(row)); u.lang='es-ES'; speechSynthesis.speak(u); };
      back.onclick=()=>{ selected=null; showPanel(); };
      panel.replaceChildren(el('strong',row.name), el('div',row.purpose), el('div',describe(row)), speak, back,toggleMotionButton());
    }
    function refresh() {
      let tasks=[];
      try { tasks=JSON.parse(localStorage.getItem('peluc_jarvis_tasks_v03')||'[]'); } catch {}
      if (!Array.isArray(tasks)) tasks=[];
      const rows=window.REGI_HQ_DIRECTORY ? window.REGI_HQ_DIRECTORY.summarize(departments,tasks) : [];
      pods.forEach((pod,i)=>{
        const row=rows[i]||null; pod.row=row;
        const done=row && tasks.some(t=>t && (t.status||t.estado)==='Completada' && [row.id,row.name].includes(t.department));
        const color=row&&row.pending.length?COLORS.pending:done?COLORS.done:COLORS.idle;
        pod.mesh.material.color.setHex(color); pod.mesh.material.emissive.setHex(color);
        pod.line.material.color.setHex(color);
        pod.line.material.opacity=color===COLORS.idle?.1:.5;
      });
      showPanel();
    }

    const ray=new THREE.Raycaster(), pointer=new THREE.Vector2();
    let down=null;
    canvas.addEventListener('pointerdown',e=>{down=[e.clientX,e.clientY];});
    canvas.addEventListener('pointerup',e=>{
      if (!down || Math.hypot(e.clientX-down[0],e.clientY-down[1])>8) return;
      const box=canvas.getBoundingClientRect();
      pointer.set((e.clientX-box.left)/box.width*2-1, -(e.clientY-box.top)/box.height*2+1);
      ray.setFromCamera(pointer,camera);
      const hit=ray.intersectObjects(pods.map(p=>p.mesh))[0];
      if (hit) {
        const pod=pods.find(p=>p.mesh===hit.object);
        if (pod?.row) { selected=pod; showPanel(); window.dispatchEvent(new CustomEvent("regi:hq-selected", {detail:{id:pod.row.id,source:"3d"}})); }
      }
    });

    window.addEventListener("regi:hq-selected", event=>{
      if (event.detail?.source !== "directory") return;
      selected=pods.find(pod=>pod.row?.id===event.detail.id)||null; showPanel();
    });
    window.addEventListener("regi:tasks-updated", refresh);
    function resize(){
      const width=Math.max(1,host.clientWidth), height=Math.max(1,host.clientHeight);
      const dpr=Math.min(window.devicePixelRatio||1,width<620?0.85:1.05);
      renderer.setPixelRatio(dpr);
      renderer.setSize(width,height,false);
      camera.aspect=width/height;
      camera.fov=width<height?68:50;
      camera.updateProjectionMatrix();
    }
    let lastFrameAt=0, frameActive=false, onScreen=true;
    function render(now){
      if(now-lastFrameAt<33)return;
      lastFrameAt=now;
      const t=now*.001;
      if(!reducedMotion&&!motionPaused){
        drones.forEach(drone=>{ const k=(t*.25+drone.phase)%1; drone.group.position.copy(drone.pod.mesh.position).multiplyScalar(k); drone.group.visible=!!(drone.pod.row&&drone.pod.row.pending.length); });
        core.rotation.y=t*.35; shell.rotation.y=-t*.15; rings[0].rotation.z=t*.4; rings[1].rotation.z=-t*.3;
        pods.forEach((pod,i)=>{ pod.mesh.rotation.y=t+i; pod.mesh.scale.setScalar(pod===selected?1.9:pod.row&&pod.row.pending.length?1.2+Math.sin(t*3+i)*.18:1); });
      } else {
        // Keep a static scene while rotation is paused or reduced motion is requested.
        drones.forEach(drone=>{ drone.group.position.set(Math.sin(drone.phase)*5, 0, Math.cos(drone.phase)*5); });
        pods.forEach(pod=>pod.mesh.scale.setScalar(pod===selected?1.9:1));
      }
      controls.update();
      renderer.render(scene,camera);
    }
    function setActive(){
      const next=onScreen && !document.hidden;
      if(next===frameActive)return;
      frameActive=next;
      if(next){resize();refresh();}
      renderer.setAnimationLoop(frameActive?render:null);
    }
    const resizeObserver=new ResizeObserver(resize);
    resizeObserver.observe(host);
    const observer=new IntersectionObserver(entries=>{ onScreen=entries[0].isIntersecting; setActive(); });
    observer.observe(host);
    document.addEventListener('visibilitychange',setActive);
    window.addEventListener('regi:sede-visible',()=>{ onScreen=true; resize(); refresh(); setActive(); });
    canvas.addEventListener('webglcontextlost',e=>{e.preventDefault();renderer.setAnimationLoop(null);});
    canvas.addEventListener('webglcontextrestored',()=>{frameActive=false;setActive();});
    host.classList.add('regi-3d-ready');
    canvas.style.opacity='1';
    if (status) status.textContent='CONSTELACIÓN ACTIVA';
    resize(); refresh(); setActive();
    fetch('./regi-org-catalog-v1.json').then(r=>r.json()).then(c=>{departments=c.departments||[];refresh();}).catch(()=>{panel.textContent='No se pudo cargar el catálogo de departamentos.';});
  } catch (error) {
    console.warn('Sede 3D no disponible:', error);
    canvas.style.display='none';
    if (status) status.textContent = 'VISTA ARQUITECTÓNICA';
  }
})();
