// REGI Constelación: una torre corporativa tridimensional, 42 salas y estado local real.
import { THREE, OrbitControls } from './vendor/three-regi-0.187.0.js';

(() => {
  const host = document.querySelector('.regi-grand-atrium');
  const canvas = document.getElementById('regi-tower-3d');
  const status = document.getElementById('regi3dStatus');
  if (!host || !canvas || !window.WebGLRenderingContext) {
    if (status) status.textContent = 'VISTA ARQUITECTÓNICA';
    window.dispatchEvent(new CustomEvent('regi:hq-unavailable'));return;
  }
  try {
    const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    const renderer = new THREE.WebGLRenderer({canvas,antialias:true,powerPreference:'low-power',alpha:false});
    renderer.outputColorSpace=THREE.SRGBColorSpace; renderer.toneMapping=THREE.ACESFilmicToneMapping; renderer.toneMappingExposure=1.38;
    renderer.shadowMap.enabled=false;
    const scene = new THREE.Scene();
    scene.background = new THREE.Color(0x070d20);
    scene.fog = new THREE.FogExp2(0x070d20, 0.0040);
    const camera = new THREE.PerspectiveCamera(43, 1, 0.1, 340);
    const LEVELS=6, ROOMS_PER_LEVEL=7, FLOOR_SPACING=5.1, BASE_Y=-12.75;
    const floorY=level=>BASE_Y+level*FLOOR_SPACING;
    const home = new THREE.Vector3(46, 34, 59);
    const center = new THREE.Vector3(0, 1.6, 0);
    camera.position.copy(home);
    const controls = new OrbitControls(camera, canvas);
    controls.target.copy(center); controls.enablePan=false; controls.enableDamping=!reducedMotion;
    controls.minDistance=13; controls.maxDistance=240; controls.minPolarAngle=.20; controls.maxPolarAngle=1.62;
    controls.autoRotate=!reducedMotion; controls.autoRotateSpeed=0.32;
    controls.update();
    const sky=new THREE.HemisphereLight(0xb6cbff, 0x5c4772, 1.65);sky.name='Luz general REGI';scene.add(sky);
    const keyLight=new THREE.DirectionalLight(0xffe6be, 2.55);keyLight.name='Luz principal REGI';keyLight.position.set(13,20,15);scene.add(keyLight);
    const rimLight=new THREE.DirectionalLight(0xa88dff, 2.25);rimLight.name='Luz de contorno REGI';rimLight.position.set(-14,6,-13);scene.add(rimLight);
    const warmLight=new THREE.DirectionalLight(0xffc894,1.65);warmLight.name='Luz de acceso REGI';warmLight.position.set(-12,7,18);scene.add(warmLight);
    const material=(color,metalness=.6,roughness=.38)=>new THREE.MeshStandardMaterial({color,metalness,roughness});
    const glow=(color,intensity=.9)=>new THREE.MeshStandardMaterial({color,emissive:color,emissiveIntensity:intensity,roughness:.36,metalness:.18});
    const metal=material(0x172b53,.58,.34), deck=material(0x354968,.30,.42), glass=material(0x183a54,.40,.22), dark=material(0x263344,.12,.92), silver=material(0x9cb8da,.52,.24);
    const cyan=glow(0x36dfff,2.1), amber=glow(0xffbf78,1.55), edgeBlue=glow(0x337ecb,.62);
    const add = (geometry, mat, parent=scene) => {const mesh=new THREE.Mesh(geometry,mat);parent.add(mesh);return mesh;};
    const cylinder=(r1,r2,h,y,mat,segments=12)=>{const mesh=add(new THREE.CylinderGeometry(r1,r2,h,segments),mat);mesh.position.y=y;return mesh;};
    const hoop=(r,y,mat,t=.045)=>{const mesh=add(new THREE.TorusGeometry(r,t,5,64),mat);mesh.rotation.x=Math.PI/2;mesh.position.y=y;return mesh;};
    const towerRailMat=glow(0x356fa5,.45);
    // Six open architectural floors, seven separate department suites per level. Status lights reflect local tasks only.
    const floorPlane=add(new THREE.PlaneGeometry(140,140),dark);floorPlane.rotation.x=-Math.PI/2;floorPlane.position.y=BASE_Y-1.0;
    // The surrounding terrain is a continuous matte surface, not a wire-grid diorama.
    // Tiny deterministic texture; no image fetches, extra draws, or animation.
    const terrainCanvas=document.createElement('canvas');terrainCanvas.width=128;terrainCanvas.height=128;
    const terrainCtx=terrainCanvas.getContext('2d');terrainCtx.fillStyle='#243338';terrainCtx.fillRect(0,0,128,128);
    let terrainSeed=187;
    for(let i=0;i<1400;i++){terrainSeed=(Math.imul(1664525,terrainSeed)+1013904223)>>>0;const x=terrainSeed%128;terrainSeed=(Math.imul(1664525,terrainSeed)+1013904223)>>>0;const z=(terrainSeed>>>16)%128;terrainCtx.fillStyle=['#27373b','#223035','#2b3a3e','#273438'][i%4];terrainCtx.fillRect(x,z,1+(i%3),1+(i%2));}
    const terrainTex=new THREE.CanvasTexture(terrainCanvas);terrainTex.colorSpace=THREE.SRGBColorSpace;terrainTex.wrapS=terrainTex.wrapT=THREE.RepeatWrapping;terrainTex.repeat.set(28,28);
    floorPlane.material=new THREE.MeshStandardMaterial({map:terrainTex,color:0x9ca9aa,roughness:.96});floorPlane.name='Terreno continuo ilustrativo';
    const box=(w,h,d,x,y,z,mat,parent=scene)=>{const mesh=add(new THREE.BoxGeometry(w,h,d),mat,parent);mesh.position.set(x,y,z);return mesh;};
    const purple=glow(0xc15bf4,1.95), softWhite=glow(0xbde7ff,.55);
    // One tiny procedural texture shared by all screens, avoiding remote images and heavy shaders.
    const screenCanvas=document.createElement('canvas');screenCanvas.width=128;screenCanvas.height=64;
    const ctx=screenCanvas.getContext('2d');const screenGradient=ctx.createLinearGradient(0,0,128,64);screenGradient.addColorStop(0,'#061b36');screenGradient.addColorStop(1,'#0c4875');ctx.fillStyle=screenGradient;ctx.fillRect(0,0,128,64);ctx.strokeStyle='#3987af';ctx.lineWidth=.5;
    for(let i=8;i<128;i+=12){ctx.beginPath();ctx.moveTo(i,8);ctx.lineTo(i,56);ctx.stroke();}for(let i=8;i<64;i+=8){ctx.beginPath();ctx.moveTo(6,i);ctx.lineTo(122,i);ctx.stroke();}
    ctx.strokeStyle='#7efaff';ctx.lineWidth=1.6;ctx.beginPath();for(let i=0;i<65;i++){const y=33+Math.sin(i*.18)*10+Math.sin(i*.57)*4;i?ctx.lineTo(4+i,y):ctx.moveTo(4,y);}ctx.stroke();
    ctx.fillStyle='#82d5f8';for(let i=0;i<5;i++)ctx.fillRect(79,10+i*8,21+(i*7%22),2);ctx.fillStyle='#bb85ff';ctx.fillRect(79,52,37,2);
    const screenTexture=new THREE.CanvasTexture(screenCanvas);screenTexture.colorSpace=THREE.SRGBColorSpace;
    const screenMat=new THREE.MeshStandardMaterial({map:screenTexture,emissive:0xffffff,emissiveMap:screenTexture,emissiveIntensity:1.10,roughness:.45,metalness:.1});
    // Architectural identification on the actual entrance and tower crown.
    // Two small local textures, no external fonts, animation, or new pick targets.
    function identitySign(parent,label,width,height,x,y,z){
      const textureCanvas=document.createElement('canvas');textureCanvas.width=512;textureCanvas.height=128;
      const labelCtx=textureCanvas.getContext('2d');labelCtx.fillStyle='#071a35';labelCtx.fillRect(0,0,512,128);
      labelCtx.fillStyle='#58d8f6';labelCtx.fillRect(8,8,496,4);labelCtx.fillRect(8,116,496,4);
      labelCtx.fillStyle='#ecf8ff';labelCtx.font=label==='REGI'?'bold 88px sans-serif':'bold 42px sans-serif';
      labelCtx.textAlign='center';labelCtx.textBaseline='middle';labelCtx.fillText(label,256,66,472);
      const tex=new THREE.CanvasTexture(textureCanvas);tex.colorSpace=THREE.SRGBColorSpace;
      const mat=new THREE.MeshBasicMaterial({map:tex,color:0xffffff,toneMapped:false});
      const sign=add(new THREE.PlaneGeometry(width,height),mat,parent);sign.position.set(x,y,z);
      sign.name='Identidad arquitectónica · '+label;
    }
    const wallGlass=new THREE.MeshStandardMaterial({color:0x4e77b5,transparent:true,opacity:.23,metalness:.1,roughness:.14,depthWrite:false});
    const displayGlass=material(0x102e4c,.55,.18), deskMat=material(0xa6c0cd,.28,.45), chairMat=material(0x182744,.15,.65);
    // Static opaque architectural pieces can share one instanced draw per material per floor.
    // Keep transparent glass and interactive room groups separate for sorting and selection.
    const architecturalBox=new THREE.BoxGeometry(1,1,1);
    function batchFloorArchitecture(floor){
      const buckets=new Map();
      for(const child of floor.children.slice()){
        if(!child.isMesh||child.isInstancedMesh||child.geometry?.type!=='BoxGeometry'||child.material.transparent)continue;
        if(!buckets.has(child.material))buckets.set(child.material,[]);
        buckets.get(child.material).push(child);
      }
      for(const [mat,meshes] of buckets){
        if(meshes.length<2)continue;
        const batch=new THREE.InstancedMesh(architecturalBox,mat,meshes.length);
        meshes.forEach((mesh,i)=>{
          const {width,height,depth}=mesh.geometry.parameters;
          scale.set(width,height,depth);matrix.compose(mesh.position,mesh.quaternion,scale);batch.setMatrixAt(i,matrix);
          floor.remove(mesh);mesh.geometry.dispose();
        });
        batch.name='Arquitectura estática agrupada';batch.computeBoundingSphere();floor.add(batch);
      }
    }
    const floorGroups=[],pods=[], tierScales=[1,.98,.94,.90,.86,.82], COLORS={idle:0x43b5f7,pending:0xffac55,done:0x3cddb2,running:0xef6cff};
    const positions=[];
    // Wide U-shaped cutaway: three rear suites and two in each wing.
    for(const x of [-6.6,0,6.6])positions.push({x,z:-6.15,angle:0});
    for(const x of [-10.2,10.2])for(const z of [-1.25,4.35])positions.push({x,z,angle:x<0?Math.PI/2:-Math.PI/2});
    const matrix=new THREE.Matrix4(), pos=new THREE.Vector3(), quat=new THREE.Quaternion(), scale=new THREE.Vector3(1,1,1), axis=new THREE.Vector3(0,1,0);
    const glassPane=new THREE.BoxGeometry(1,1,1); const proxyMat=new THREE.MeshBasicMaterial({visible:false,transparent:true,opacity:0,depthWrite:false});
    function platform(group,w,d,y,x,z){
      box(w,.50,d,x,y,z,metal,group);box(w-.08,.08,d-.08,x,y+.29,z,deck,group);
      box(w,.10,.10,x,y+.13,z+d/2,cyan,group);box(w,.12,.08,x,y-.08,z+d/2+.015,metal,group);box(w,.10,.10,x,y+.13,z-d/2,purple,group);
      box(w*.95,.075,.09,x,y-.22,z+d/2+.012,purple,group);
      box(.09,.10,d,x-w/2,y+.13,z,cyan,group);box(.09,.10,d,x+w/2,y+.13,z,purple,group);
    }
    // Five illustrative suite layouts, using the same six batches on each
    // floor. No mapping to actual staff or work activity is implied.
    const furnitureTop=material(0xffffff,.13,.50), furnitureSeat=material(0xffffff,.10,.65);
    const furnitureBox=new THREE.BoxGeometry(1,1,1), readingLight=glow(0xffd4a0,1.2);
    const furnitureVariants=['estaciones','reunión','laboratorio','descanso','biblioteca','reunión','laboratorio'];
    function buildFurniture(group, y, level) {
      const items=Array.from({length:6},()=>[]);
      const variants=[];
      const warm=0xd4b68c, oak=0xb88f62, ivory=0xc6b79c, blue=0x385b79, sand=0xaf9076, leather=0x9b624c;
      function item(batch,station,x,dy,z,w,h,d,color,angle=0){items[batch].push({station,x,dy,z,w,h,d,color,angle});}
      function table(st,x,dy,z,w,d,color,height=.13){item(0,st,x,dy,z,w,height,d,color);for(const dx of [-w*.40,w*.40])item(1,st,x+dx,dy*.53,z,.13,dy*.83,d*.72);}
      function chair(st,x,z,color,angle=0){
        item(2,st,x,.50,z,.60,.17,.60,color,angle);
        item(3,st,x+.22*Math.sin(angle),.85,z+.22*Math.cos(angle),.62,.60,.12,color,angle);
      }
      function monitor(st,x,dy,z,w=.82,h=.47){
        item(4,st,x,dy,z,w,h,.12);
        item(5,st,x,dy,z+.073,w*.85,h*.73,.025);
      }
      positions.forEach((st,i)=>{
        const kind=furnitureVariants[(i+level)%furnitureVariants.length];variants.push(kind);
        if(kind==='reunión'){
          table(st,0,.91,.0,2.60,1.30,oak);chair(st,-.80,1.08,ivory);chair(st,.80,1.08,ivory);chair(st,0,-1.0,blue,Math.PI);
          monitor(st,0,1.58,-1.18,1.20,.66);item(2,st,0,1.03,.22,.46,.10,.34,ivory);
        }else if(kind==='laboratorio'){
          table(st,0,1.02,-.12,2.44,1.02,ivory);chair(st,0,1.05,blue);
          monitor(st,-.58,1.60,-.32,.90,.54);monitor(st,.58,1.60,-.32,.90,.54);item(2,st,.46,1.13,.21,.38,.09,.26,warm);
        }else if(kind==='biblioteca'){
          // Open bookcase facing the atrium and a compact reading table.
          table(st,0,.91,.60,1.52,.84,oak);chair(st,0,1.37,blue);
          for(const dy of [.45,1.02,1.59,2.13])item(0,st,0,dy,-1.34,2.42,.10,.46,oak);
          for(const x of [-1.17,0,1.17])item(0,st,x,1.28,-1.34,.10,1.83,.46,oak);
          for(let shelf=0;shelf<3;shelf++)for(let book=0;book<6;book++){
            const h=[.28,.39,.33][(shelf+book)%3];
            item(2,st,-.96+book*.37,.50+shelf*.57+h/2,-1.30,.16,h,.30,[blue,ivory,leather,warm][(shelf+book)%4]);
          }
          item(2,st,.46,1.03,.60,.39,.11,.27,ivory);
        }else if(kind==='descanso'){
          table(st,0,.59,.22,1.35,.90,warm,.16);
          for(const [x,angle] of [[-1.10,-Math.PI/2],[1.10,Math.PI/2]]){
            item(2,st,x,.52,0,1.72,.38,.77,sand,angle);
            item(3,st,x+.30*Math.sin(angle),.82,.30*Math.cos(angle),1.72,.58,.21,leather,angle);
          }
        }else{
          table(st,0,.91,0,1.95,.86,warm);chair(st,0,.96,blue);
          monitor(st,-.47,1.37,-.20);monitor(st,.47,1.37,-.20);item(2,st,0,1.015,.28,.67,.07,.29,ivory);
        }
      });
      group.userData.suiteVariants=variants;
      const materials=[furnitureTop,metal,furnitureSeat,furnitureSeat,displayGlass,screenMat];
      const names=['Mesas','Patas','Asientos','Respaldos','Monitores','Pantallas'];
      items.forEach((rows,batch)=>{
        const inst=new THREE.InstancedMesh(furnitureBox,materials[batch],rows.length);inst.name='REGI mobiliario · '+names[batch];
        rows.forEach((it,index)=>{
          quat.setFromAxisAngle(axis,it.station.angle);pos.set(it.x,it.dy,it.z).applyQuaternion(quat);pos.add(new THREE.Vector3(it.station.x,y,it.station.z));
          quat.setFromAxisAngle(axis,it.station.angle+it.angle);scale.set(it.w,it.h,it.d);matrix.compose(pos,quat,scale);inst.setMatrixAt(index,matrix);
          if(it.color!==undefined)inst.setColorAt(index,new THREE.Color(it.color));
        });
        inst.computeBoundingSphere();group.add(inst);
      });
    }
    for(let level=0;level<LEVELS;level++){
      const y=floorY(level), floor=new THREE.Group(); floor.name='REGI floor '+(level+1);scene.add(floor);floorGroups.push(floor);
      // Setbacks in plan only. The entire room/furniture/pick graph moves together;
      // floor elevations and central shaft remain unchanged.
      floor.scale.set(tierScales[level],1,tierScales[level]);
      // The ground floor supports the whole tower; higher floors leave the central atrium open.
      if(level===0){
        platform(floor,27.2,18.3,y,0,-.55);platform(floor,27.8,18.8,y-.58,0,-.55);
        // An open entrance plaza extends the real footprint, without inventing departments.
        platform(floor,28.6,6.1,y-.29,0,10.8);
        for(let i=0;i<3;i++)box(9.4,.15,1.05,0,y-.22-i*.17,13.55+i*.82,deck,floor);
        for(const x of [-11.4,11.4]){
          box(3.1,.24,3.8,x,y+.10,10.8,silver,floor);
          box(2.9,.20,3.6,x,y+.25,10.8,deck,floor);
          for(const z of [9.6,12.0])box(2.3,.52,.45,x,y+.54,z,deskMat,floor);
        }
        // Warm entrance accents are architectural, not status lights.
        for(const x of [-4.6,4.6]){box(.24,2.7,.24,x,y+1.50,10.0,silver,floor);box(.10,2.42,.09,x,y+1.50,10.13,softWhite,floor);}
        box(9.6,.24,1.75,0,y+2.86,10.05,metal,floor);
        // Wider cantilever canopy with warm soffit and framing at the arrival.
        box(10.3,.19,2.28,0,y+3.46,10.70,silver,floor);
        box(9.9,.075,2.08,0,y+3.35,10.70,metal,floor);
        for(const dx of [-4.75,4.75])box(.16,2.72,.16,dx,y+1.74,11.50,metal,floor);
        box(9.3,.08,.08,0,y+2.75,10.89,softWhite,floor);
        box(9.4,.88,.18,0,y+3.19,10.90,metal,floor);
        identitySign(floor,'PELUC GLOBAL GROUP',9.18,.72,0,y+3.19,11.01);
      }
      else {
        platform(floor,26.8,5.2,y,0,-6.55);
        platform(floor,6.7,12.6,y,-10.05,2.35);platform(floor,6.7,12.6,y,10.05,2.35);
        // Two open front terraces extend the wings, with shallow stepped
        // overhangs and warm seating. They are architectural extensions, not rooms.
        for(const x of [-10.05,10.05]){
          platform(floor,6.45,1.28,y-.025,x,8.68);
          box(6.10,.12,.12,x,y+1.23,9.30,silver,floor);
          box(6.02,.09,.095,x,y+.50,9.30,purple,floor);
          for(const dx of [-2.88,0,2.88])box(.13,.81,.16,x+dx,y+.84,9.30,silver,floor);
          box(6.04,.71,.055,x,y+.86,9.30,wallGlass,floor);
          box(2.24,.15,.48,x,y+.58,8.82,deskMat,floor);
          for(const dx of [-.78,.78])box(.20,.29,.45,x+dx,y+.37,8.82,metal,floor);
        }
      }
      // Glass curtain wall and narrow structural mullions (shared materials; no dynamic shadows).
      box(26.4,2.7,.065,0,y+1.92,-9.08,wallGlass,floor);
      for(const x of [-13.25,13.25]){box(.065,2.7,17.4,x,y+1.92,-.40,wallGlass,floor);box(.16,.18,17.5,x,y+3.27,-.40,silver,floor);}
      box(26.5,.18,.17,0,y+3.27,-9.08,silver,floor);box(26.5,.12,.17,0,y+.61,-9.08,silver,floor);
      for(let i=0;i<7;i++)box(.10,2.80,.11,-13.1+i*4.38,y+1.90,-9.08,silver,floor);
      for(const x of [-13.25,13.25])for(let i=0;i<5;i++)box(.11,2.80,.10,x,y+1.90,-8.9+i*4.35,silver,floor);
      // Dark reinforced structural corners and paired violet/cyan architectural ribs.
      // No enclosing front wall: the cutaway still exposes all seven suites.
      for(const x of [-12.95,12.95]){
        for(const z of [-8.80,7.88]){
          box(.32,4.52,.32,x,y+2.10,z,metal,floor);
          box(.08,3.98,.09,x+(x<0?.12:-.12),y+2.12,z+.19,purple,floor);
        }
      }
      if(level>0)for(const x of [-6.91,6.91]){box(.10,.10,11.75,x,y+1.26,2.40,cyan,floor);box(.10,.065,11.6,x,y+.43,2.4,purple,floor);for(const z of [-3.35,.4,4.2,8.15])box(.12,.89,.12,x,y+.83,z,silver,floor);}
      // Warm-white ceiling ribbons reveal the scale of the circulation gallery.
      box(25.5,.075,.11,0,y+3.42,-6.55,softWhite,floor);
      for(const x of [-11.8,11.8])box(.11,.075,10.5,x,y+3.42,2.48,softWhite,floor);
      for(const x of [-12.9,12.9]){box(.25,3.65,.25,x,y+2.10,7.85,metal,floor);box(.08,3.1,.08,x,y+2.05,8.0,softWhite,floor);}
      // Central independent viewing rail and three data displays.
      for(const x of [-6.6,0,6.6]){box(3.7,1.24,.09,x,y+1.94,-8.84,displayGlass,floor);box(3.44,1.0,.045,x,y+1.94,-8.77,screenMat,floor);box(3.7,.055,.10,x,y+2.77,-8.69,softWhite,floor);}
      if(level>0){for(const x of [-6.7,6.7])box(.075,.95,11.9,x,y+.77,2.4,wallGlass,floor);box(13.4,.95,.075,0,y+.77,-3.9,wallGlass,floor);}
      // The suites have glass privacy partitions, teal desks and a meeting-console area.
      buildFurniture(floor,y,level);
      positions.forEach((s,j)=>{
        const group=new THREE.Group();group.position.set(s.x,y+.30,s.z);group.rotation.y=s.angle;floor.add(group);
        const mesh=add(new THREE.BoxGeometry(4.0,2.6,3.9),proxyMat,group);mesh.position.y=1.30;
        // Room divisions are built in local space, with open access toward the atrium.
        for(const x of [-2.25,2.25]){box(.065,1.72,3.28,x,1.08,-.15,wallGlass,group);box(.11,.08,3.28,x,1.98,-.15,silver,group);for(const z of [-1.73,1.43])box(.095,1.82,.095,x,1.08,z,silver,group);}
        if(floor.userData.suiteVariants[j]!=='biblioteca'){
          box(1.35,.72,.68,0,.38,-1.27,metal,group);box(1.38,.05,.70,0,.78,-1.27,deskMat,group);
        }
        // Static reading/desk light strips and overhead frame, no additional lights or shadows.
        box(3.55,.10,.28,0,2.68,-.08,silver,group);
        box(3.35,.07,.29,0,2.61,-.08,readingLight,group);
        // Recessed desk-side light bar adds warm interiors contrasted against the cool facade.
        box(2.42,.09,.10,0,2.24,-1.47,readingLight,group);
        // Flatten only opaque static trims into the existing floor batches.
        // Leave glass, invisible pick proxies and status markers in each room.
        for(const child of group.children.slice()){
          if(!child.isMesh||child.material.transparent||child.geometry?.type!=='BoxGeometry')continue;
          child.position.applyQuaternion(group.quaternion).add(group.position);
          child.quaternion.premultiply(group.quaternion);floor.add(child);
        }
        const markerMat=new THREE.MeshStandardMaterial({color:COLORS.idle,emissive:COLORS.idle,emissiveIntensity:.60,roughness:.75,transparent:true,opacity:.18,depthWrite:false});const front=add(new THREE.BoxGeometry(4.05,.055,3.45),markerMat,group);front.position.y=.025;
        // Platform marker is visible but very thin, so seating and monitors remain visible.
        const link=new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(s.x-1.0,y+.34,s.z+1.1),new THREE.Vector3(s.x+1.0,y+.34,s.z+1.1)]);
        const line=new THREE.Line(link,new THREE.LineBasicMaterial({color:COLORS.idle,transparent:true,opacity:.45}));floor.add(line);
        pods.push({group,mesh,front,line,row:null,level,angle:s.angle});
      });
      // Four plant/console pods give the rooms visual variety without expensive models.
      for(const x of [-5.1,5.1]){box(.90,.36,.90,x,y+.42,-2.9,metal,floor);const plant=add(new THREE.IcosahedronGeometry(.57,1),material(0x2d8464,.15,.78),floor);plant.position.set(x,y+.92,-2.9);}
      batchFloorArchitecture(floor);
    }
    // Exterior campus: architectural scenery only, never additional departments or agent activity.
    // Keep terrain and trees below the tower, outside the pickable room graph.
    const campus=new THREE.Group();campus.name='REGI campus exterior';scene.add(campus);
    const ground=BASE_Y-.77, gardenMat=material(0x316949,.04,.88),
      pathMat=material(0xb4a18d,.12,.58), poolMat=material(0x1e75a0,.36,.19),
      leafMat=material(0xffffff,.04,.88), trunkMat=material(0x423e37,.18,.84),
      pathLight=glow(0xffce97,1.38), lawnMat=material(0x314d47,.02,.94);
    // Raised landscaped base, contiguous promenade and entrance path connected to the existing stairs.
    box(48,.30,40,0,ground,2,lawnMat,campus);
    for(const x of [-23.8,23.8])box(.18,.10,39.6,x,ground+.17,2,silver,campus);
    for(const z of [-17.8,21.8])box(47.6,.10,.18,0,ground+.17,z,silver,campus);
    box(4.5,.10,6.8,0,ground+.20,18.3,pathMat,campus);
    for(const z of [16.00,17.35,18.70,20.05,21.40])box(4.21,.025,.08,0,ground+.265,z,metal,campus);
    for(const x of [-2.08,2.08])box(.075,.035,6.8,x,ground+.28,18.3,pathLight,campus);
    for(const x of [-17,17]){
      box(2.5,.10,31.8,x,ground+.2,1.65,pathMat,campus);
      box(.09,.045,31.8,x+(x<0?1.12:-1.12),ground+.28,1.65,pathLight,campus);
    }
    for(const z of [-13.9,19.65])box(34.5,.10,1.85,0,ground+.2,z,pathMat,campus);
    for(const x of [-7.2,7.2]){
      box(2.6,.32,1.45,x,ground+.30,13.3,metal,campus);
      box(2.38,.13,1.28,x,ground+.53,13.3,gardenMat,campus);
      box(2.33,.06,.10,x,ground+.48,14.05,pathLight,campus);
    }
    for(const x of [-15.0,15.0])for(const z of [-7.0,4.0,10.75])box(3.0,.10,1.45,x,ground+.20,z,pathMat,campus);
    for(const x of [-17,17])for(let i=0;i<14;i++)box(2.42,.022,.035,x,ground+.26,-13.1+i*2.15,metal,campus);
    for(const x of [-4.25,4.25]){
      box(2.4,.32,4.6,x,ground+.30,18.55,metal,campus);
      box(2.20,.12,4.37,x,ground+.52,18.55,gardenMat,campus);
      box(2.16,.045,.09,x,ground+.62,20.65,pathLight,campus);
      for(const z of [17.10,18.52,19.96])box(1.48,.46,.74,x,ground+.84,z,gardenMat,campus);
    }
    // Garden beds flanking the circulation, with low perimeter walls and illuminated pools.
    const treePositions=[];
    for(const x of [-21,21]){
      for(const z of [-8.0,5.8,15.2]){
        box(4.45,.38,6.0,x,ground+.30,z,metal,campus);
        box(4.08,.12,5.65,x,ground+.55,z,gardenMat,campus);
        treePositions.push([x-.74,z-1.42],[x+.75,z+1.25]);
        // Low seating at the path edge and planted boxes: decorative, not occupied.
        const inward=x+(x<0?2.45:-2.45);
        box(.55,.14,2.05,inward,ground+.67,z,deskMat,campus);
        for(const dz of [-.79,.79])box(.40,.39,.22,inward,ground+.42,z+dz,metal,campus);
        box(.62,.42,1.25,x,ground+.80,z,metal,campus);
        box(.48,.16,1.11,x,ground+1.09,z,gardenMat,campus);
      }
    }
    for(const x of [-10.7,10.7]){
      box(7.0,.38,3.8,x,ground+.30,16.75,metal,campus);
      box(6.65,.06,3.45,x,ground+.50,16.75,poolMat,campus);
      for(const z of [15.05,18.45])box(6.62,.042,.08,x,ground+.56,z,softWhite,campus);
      // A low open pergola frames each seating area, with the pool clearly
      // visible below; scale cues only, not additional facilities.
      const pavilionZ=14.0;
      for(const dx of [-2.7,2.7]){
        box(.17,1.95,.17,x+dx,ground+1.10,pavilionZ,silver,campus);
        box(.17,1.95,.17,x+dx,ground+1.10,pavilionZ-1.6,silver,campus);
        box(.19,.12,1.82,x+dx,ground+2.12,pavilionZ-.8,metal,campus);
      }
      for(const dz of [0,-.8,-1.6])box(5.58,.12,.19,x,ground+2.12,pavilionZ+dz,metal,campus);
      box(4.35,.15,.65,x,ground+.61,pavilionZ-.70,deskMat,campus);
      box(5.42,.065,.09,x,ground+2.03,pavilionZ+.04,pathLight,campus);
      for(const dx of [-2.5,2.5])box(.095,.065,1.56,x+dx,ground+2.03,pavilionZ-.8,pathLight,campus);
      for(const dx of [-1.6,1.6])box(.25,.37,.53,x+dx,ground+.36,pavilionZ-.70,metal,campus);
      // Three static ripples highlight still water; no reflection pass or animation.
      for(let i=0;i<3;i++)box(3.0+i*.8,.02,.025,x,ground+.54,16.12+i*.63,edgeBlue,campus);
    }
    // Trees share two geometry/material batches, and path lighting shares the opaque box batch.
    const trunks=new THREE.InstancedMesh(new THREE.CylinderGeometry(.13,.21,1.55,7),trunkMat,treePositions.length);
    trunks.name='Campus · troncos';
    const crowns=new THREE.InstancedMesh(new THREE.SphereGeometry(1,9,7),leafMat,treePositions.length*3);
    crowns.name='Campus · copas';
    const treeBase=ground+.61;
    quat.identity();
    treePositions.forEach(([x,z],i)=>{
      pos.set(x,treeBase+.77,z);scale.set(1,1,1);matrix.compose(pos,quat,scale);trunks.setMatrixAt(i,matrix);
      const fullness=[1.0,.85,1.12][i%3],height=[1.0,1.24,.89][i%3];
      const index=i*3;
      pos.set(x,treeBase+1.75,z);scale.set(fullness,1.02*height,.86*fullness);matrix.compose(pos,quat,scale);crowns.setMatrixAt(index,matrix);
      pos.set(x+.38,treeBase+2.18,z-.24);scale.set(.64*fullness,.74*height,.66);matrix.compose(pos,quat,scale);crowns.setMatrixAt(index+1,matrix);
      pos.set(x-.40,treeBase+1.92,z+.28);scale.set(.58*fullness,.62*height,.62);matrix.compose(pos,quat,scale);crowns.setMatrixAt(index+2,matrix);
      for(let part=0;part<3;part++)crowns.setColorAt(index+part,new THREE.Color([[0x305b43,0x508761,0x426e4e],[0x3e6652,0x82a66b,0x638962],[0x2d6960,0x66a68b,0x478d76]][i%3][part]));
    });
    const shrubs=new THREE.InstancedMesh(new THREE.SphereGeometry(1,8,5),leafMat,36);shrubs.name='Campus · arbustos';
    let shrubIndex=0;
    for(const x of [-21,21])for(const z of [-8,5.8,15.2])for(const dx of [-1.25,1.25])for(const dz of [-2.15,0,2.15]){
      pos.set(x+dx,ground+.91,z+dz);scale.set(.53,.43,.58);matrix.compose(pos,quat,scale);shrubs.setMatrixAt(shrubIndex,matrix);
      shrubs.setColorAt(shrubIndex++,new THREE.Color([0x4c8050,0x5d9360,0x357456][shrubIndex%3]));
    }
    shrubs.computeBoundingSphere();campus.add(shrubs);
    trunks.computeBoundingSphere();crowns.computeBoundingSphere();campus.add(trunks,crowns);
    for(const x of [-15.65,15.65])for(const z of [-10.3,-1.7,7.1,15.0]){
      box(.18,1.80,.18,x,ground+1.10,z,silver,campus);
      box(.76,.12,.43,x,ground+2.0,z,pathLight,campus);
    }
    batchFloorArchitecture(campus);

    // A restrained urban context gives the campus scale, without introducing real facilities.
    // The muted buildings are illustrative silhouettes, lower than two HQ floors and outside its footprint.
    const urban=new THREE.Group();urban.name='REGI entorno urbano ilustrativo';scene.add(urban);
    const streetMat=material(0x1d2b45,.10,.89), curbMat=material(0x54637b,.10,.70),
      facadeMat=material(0x2a385d,.18,.60), roofMat=material(0x414c75,.22,.56),
      windowMat=glow(0xffc58a,.66), roadMark=material(0x8caaad,.10,.65);
    const streetY=ground-.16;
    // Streets follow the campus terrace; crossings connect the pedestrian approach.
    for(const z of [-20.65,24.65]){
      box(58.6,.09,5.25,0,streetY,z,streetMat,urban);
      box(58.6,.10,.26,0,streetY+.04,z+(z<0?2.45:-2.45),curbMat,urban);
      for(let x=-25;x<=25;x+=5){
        if(z>0&&Math.abs(x)<4)continue; // keep the central crossing clear
        box(2.4,.025,.075,x,streetY+.06,z,roadMark,urban);
      }
    }
    for(const x of [-26.65,26.65]){
      box(5.25,.09,39.9,x,streetY,2,streetMat,urban);
      box(.26,.10,39.9,x+(x<0?2.45:-2.45),streetY+.04,2,curbMat,urban);
      for(let z=-15;z<=19;z+=5)box(.075,.025,2.4,x,streetY+.06,z,roadMark,urban);
    }
    for(let i=0;i<8;i++)box(.36,.03,4.7,-1.89+i*.54,streetY+.065,24.65,roadMark,urban);
    box(4.5,.12,3.8,0,streetY+.06,29.3,curbMat,urban);
    const silhouettes=[[-24,-30,8,7,3.5],[-10,-31,10,7,5.1],[12,-30,10,8,4.3],[25,-29.5,8,7,3.7],[-34,-7,7,10,4.6],[34,-6,7,10,4.0]];
    // These are static architecture only. Keep the facades subdued against REGI's bright tower.
    for(const [x,z,w,d,h] of silhouettes){
      box(w+.8,.21,d+.8,x,streetY+.15,z,curbMat,urban);
      box(w,h,d,x,streetY+.26+h/2,z,facadeMat,urban);
      box(w+.22,.18,d+.22,x,streetY+.26+h+.09,z,roofMat,urban);
      box(w*.50,.42,d*.48,x,streetY+.26+h+.39,z,roofMat,urban);
      // Narrow rooftop edges and vertical fins provide scale without new materials.
      for(const dx of [-w*.42,w*.42])box(.11,h*.88,.12,x+dx,streetY+.28+h*.45,z+d/2+.065,roofMat,urban);
      box(w*.38,.10,.08,x,streetY+.26+h+.19,z+d/2+.09,windowMat,urban);
      for(let y=1.1;y<h-.25;y+=1.3){
        for(let j=0;j<5;j++)box(w*.116,.45,.055,x+(j-2)*w*.15,streetY+.26+y,z+d/2+.028,windowMat,urban);
        for(let j=0;j<4;j++)box(.055,.46,d*.14,x+(x<0?w/2+.028:-w/2-.028),streetY+.26+y,z+(j-1.5)*d*.19,windowMat,urban);
        box(w*.94,.08,.08,x,streetY+.26+y-.48,z+d/2+.045,roofMat,urban);
      }
    }
    // Keep individual extents for exact orbit framing before grouping the boxes
    // into six render batches. The combined urban AABB includes large empty
    // corners which used to force the campus unnecessarily far away.
    const urbanFitBoxes=urban.children.map(mesh=>new THREE.Box3().setFromObject(mesh));
    batchFloorArchitecture(urban);

    // Central architectural brain: two sculpted lobes inside the existing glass
    // shaft, with a bright blue/violet identity and magenta floor rings.
    // These are static design elements, not indicators of agent activity.
    const bottom=BASE_Y+.45, crown=floorY(LEVELS-1)+5.5;
    const towerCore=new THREE.Group();towerCore.name='REGI central brain core';scene.add(towerCore);
    towerCore.add(cylinder(3.0,3.5,.38,bottom,metal,16),hoop(3.05,bottom+.25,purple,.085),hoop(2.69,bottom+.29,cyan,.06));
    const glassShaft=cylinder(2.78,2.78,crown-bottom,(crown+bottom)/2,new THREE.MeshStandardMaterial({color:0x459be0,transparent:true,opacity:.10,metalness:.12,roughness:.12,depthWrite:false,side:THREE.DoubleSide}),20);
    glassShaft.name='REGI cilindro transparente';towerCore.add(glassShaft);
    // Outline instead of the former opaque roof disc: the brain stays visible
    // from above, inside the unchanged envelope.
    towerCore.add(hoop(2.55,crown,cyan,.065));
    const beacon=cylinder(.32,.44,crown-bottom-4.1,(crown+bottom-3.1)/2,glow(0x2aabdf,.9),10);towerCore.add(beacon);
    const magentaRing=glow(0xee46f8,1.35), neuralBlue=glow(0x36dfff,1.40), neuralViolet=glow(0xee46f8,1.40);
    for(let i=0;i<LEVELS;i++){
      const y=floorY(i)+1.2;
      const outer=hoop(2.45,y,magentaRing,.100),inner=hoop(1.98,y+.30,cyan,.055);
      outer.name='REGI anillo magenta planta '+(i+1);
      inner.name='REGI anillo azul planta '+(i+1);
      towerCore.add(outer,inner);
    }
    towerCore.add(hoop(2.45,crown-.30,purple,.08));
    function brainHemisphere(side){
      const shellGeometry=new THREE.SphereGeometry(1,26,18), positions=shellGeometry.attributes.position;
      const group=new THREE.Group();group.position.x=side*1.08;group.name=side===-1?'REGI hemisferio azul':'REGI hemisferio violeta';
      // Broad lobes with visible scalloped cortex; use the same deformation
      // for sulcus highlights so lines lie on, not behind, the tissue.
      function corticalPoint(x,y,z,offset=0){
        const ripple=1+.075*Math.sin(x*11+y*8+side*.4)*Math.cos(z*10-y*5)+.035*Math.cos(z*19+x*7+side*.8)+offset;
        return new THREE.Vector3(x*.96*ripple,y*1.35*ripple,z*1.39*ripple);
      }
      for(let i=0;i<positions.count;i++){
        const point=corticalPoint(positions.getX(i),positions.getY(i),positions.getZ(i));positions.setXYZ(i,point.x,point.y,point.z);
      }
      shellGeometry.computeVertexNormals();
      const tissue=add(shellGeometry,glow(side===-1?0x1750c9:0x7029b9,.65),group);tissue.name='REGI corteza';
      for(let j=0;j<7;j++){
        const points=[];for(let k=0;k<=25;k++){
          const a=-Math.PI*.91+k/25*Math.PI*1.82;
          const phi=.28+j*.40+.16*Math.sin(a*4+j*.83+side*.5)+.045*Math.sin(a*9-j);
          points.push(corticalPoint(Math.sin(phi)*Math.cos(a),Math.cos(phi),Math.sin(phi)*Math.sin(a),.035));
        }
        const ridge=add(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(points),25,.065,5,false),side===-1?neuralBlue:neuralViolet,group);
        ridge.name='REGI surco cortical '+(j+1);
      }return group;
    }
    const core=new THREE.Group();core.name='REGI cerebro bilateral';core.position.set(0,crown-2.0,0);core.add(brainHemisphere(-1),brainHemisphere(1));towerCore.add(core);
    // Three small luminous cross-cortex paths are decorative only. One
    // LineSegments draw, animated together with the existing scene loop.
    const bridgePoints=[];
    for(const y of [-.54,0,.54]){
      bridgePoints.push(new THREE.Vector3(-.58,y,1.05),new THREE.Vector3(-.15,y+.13,1.24),
        new THREE.Vector3(-.15,y+.13,1.24),new THREE.Vector3(.15,y-.13,1.24),
        new THREE.Vector3(.15,y-.13,1.24),new THREE.Vector3(.58,y,1.05));
    }
    const connections=new THREE.LineSegments(new THREE.BufferGeometry().setFromPoints(bridgePoints),new THREE.LineBasicMaterial({color:0xb8efff,transparent:true,opacity:.66}));
    connections.name='REGI conexiones decorativas';core.add(connections);
    // A front-facing crown plate remains above the transparent central brain.
    box(5.5,1.35,.20,0,crown+.65,1.60,metal,towerCore);
    identitySign(towerCore,'REGI',5.28,1.16,0,crown+.65,1.72);
    const crownRim=hoop(3.35,crown+.04,purple,.085);crownRim.name='REGI corona arquitectónica';towerCore.add(crownRim);
    const pedestal=hoop(2.38,crown-3.72,magentaRing,.12);pedestal.name='REGI halo cerebral';towerCore.add(pedestal);
    const drones=pods.filter((_,i)=>i%8===0).map((pod,i)=>({group:add(new THREE.SphereGeometry(.10,6,6),cyan),pod,phase:i*.7}));

    const panel=document.createElement('div');
    panel.className='regi-const-panel';
    panel.setAttribute('aria-live','polite');
    host.insertAdjacentElement("afterend",panel);
    // One DOM-only, noninteractive room identifier; no new geometry or render loop.
    const roomLabel=document.createElement('div');
    roomLabel.id='regi-hq-focused-room';
    roomLabel.className='regi-hq-room-label';
    roomLabel.hidden=true;
    roomLabel.setAttribute('role','note');
    host.append(roomLabel);
    const style=document.createElement('style');
    style.textContent='.regi-grand-atrium.regi-3d-ready{min-height:clamp(580px,82svh,920px);display:block}.regi-grand-atrium.regi-3d-ready>:not(canvas):not(.regi-const-panel):not(.regi-hq-status){display:none}.regi-grand-atrium .regi-tower-3d{touch-action:none;filter:none}.regi-const-panel{position:relative;z-index:6;margin:12px 0 18px;max-height:none;overflow:visible;padding:16px;border-radius:16px;background:linear-gradient(125deg,rgba(8,24,46,.94),rgba(8,16,30,.94));border:1px solid #4f9bd1;color:#eaf4ff;font-size:14px;box-shadow:0 12px 30px #0008}.regi-const-panel strong{display:block;color:#a8eafe;font-size:16px;letter-spacing:.04em}.regi-const-panel div{margin-top:5px;line-height:1.45}.regi-const-panel button{min-height:44px;margin:6px 5px 0 0;padding:8px 11px;border:1px solid #386595;background:#142b46;color:#ecf7ff;border-radius:8px}.regi-hq-view-buttons button[aria-pressed=true]{background:#24597a;border-color:#91daf4;color:#fff}.regi-hq-view-buttons{display:flex;flex-wrap:wrap;gap:3px}';
    style.textContent+='#sede3d .regi-grand-atrium.regi-3d-ready>.regi-hq-room-label:not([hidden]){display:block!important;position:absolute;left:12px;bottom:12px;z-index:7;max-width:min(76%,400px);box-sizing:border-box;padding:8px 11px;border:1px solid #78c9ee;border-radius:10px;background:#071b30;color:#f2fbff;font-size:clamp(12px,2.1vw,15px);line-height:1.35;font-weight:650;overflow-wrap:anywhere;pointer-events:none;box-shadow:0 3px 12px #0008}#sede3d .regi-hq-room-label[hidden]{display:none!important}';
    document.head.appendChild(style);
    const el=(tag,text)=>{const node=document.createElement(tag);node.textContent=text;return node;};
    let departments=[], selected=null, focusedRoom=null, motionPaused=reducedMotion, visibleFloor=-2;
    canvas.setAttribute("aria-describedby", "regi-hq-access-help");

    function describe(row) {
      const n=row.pending.length;
      return row.name+'. '+(n?n+(n===1?' tarea pendiente: ':' tareas pendientes: ')+row.pending.slice(0,3).join('; '):'Sin tareas pendientes.');
    }
    function toggleMotionButton() {
      const button=el("button",reducedMotion?"Movimiento reducido del sistema":motionPaused?"Reanudar movimiento":"Pausar movimiento");
      button.type="button"; button.disabled=reducedMotion; button.setAttribute("aria-pressed", String(motionPaused));
      button.onclick=()=>{ motionPaused=!motionPaused; controls.autoRotate=!motionPaused; controls.enableDamping=!motionPaused; updateRenderMode(); button.textContent=motionPaused?"Reanudar movimiento":"Pausar movimiento"; button.setAttribute("aria-pressed",String(motionPaused)); };
      return button;
    }
    // Fit all real visible bounds over an entire automatic azimuth orbit, not a
    // bounding sphere containing acres of empty sky. The limiting screen planes
    // are solved analytically for each corner's radial distance and elevation.
    const towerBounds=new THREE.Box3();
    for(const group of [...floorGroups,towerCore])towerBounds.union(new THREE.Box3().setFromObject(group));
    const campusBounds=new THREE.Box3().setFromObject(campus);
    const surroundingsBounds=campusBounds.clone().union(new THREE.Box3().setFromObject(urban));
    const panoramaBounds=towerBounds.clone().union(surroundingsBounds);
    const towerDirection=new THREE.Vector3(46,27,59).normalize();
    const campusDirection=new THREE.Vector3(46,41,59).normalize();
    let overviewFramed=false;
    function frameOverview(){
      overviewFramed=true;
      const panoramic=visibleFloor===-2;
      const bounds=panoramic?[towerBounds,campusBounds,...urbanFitBoxes]:[towerBounds];
      const target=(panoramic?panoramaBounds:towerBounds).getCenter(new THREE.Vector3());
      const direction=panoramic?campusDirection:towerDirection;
      // Use real occupied extents, with a 6% screen inset across a complete
      // automatic orbit. Solve the vertical centering once per layout change.
      const vertical=Math.tan(THREE.MathUtils.degToRad(camera.fov/2))*(panoramic?.94:.91);
      const horizontal=vertical*camera.aspect;
      const up=direction.y, flat=Math.sqrt(1-up*up);
      const radialH=Math.hypot(flat,1/horizontal),radialTop=Math.abs(flat-up/vertical),radialBottom=Math.abs(flat+up/vertical);
      const vertTop=up+flat/vertical,vertBottom=up-flat/vertical;
      let hBound=-Infinity,topBound=-Infinity,bottomBound=-Infinity;
      for(const b of bounds)for(const x of [b.min.x,b.max.x])for(const y of [b.min.y,b.max.y])for(const z of [b.min.z,b.max.z]){
        const r=Math.hypot(x-target.x,z-target.z), h=y-target.y;
        hBound=Math.max(hBound,r*radialH+h*up);
        topBound=Math.max(topBound,r*radialTop+h*vertTop);
        bottomBound=Math.max(bottomBound,r*radialBottom+h*vertBottom);
      }
      // The three required-distance inequalities are linear in the target
      // height. Their envelope is minimized at a pairwise intersection or
      // within the bounded search range; no frame-by-frame fitting.
      const lift=panoramic?8:0, candidates=[0,-lift,lift];
      const lines=[[hBound,up],[topBound,vertTop],[bottomBound,vertBottom]];
      for(let i=0;i<lines.length;i++)for(let j=i+1;j<lines.length;j++){
        const d=lines[i][1]-lines[j][1];if(Math.abs(d)<1e-8)continue;
        candidates.push(THREE.MathUtils.clamp((lines[i][0]-lines[j][0])/d,-lift,lift));
      }
      let distance=Infinity,best=0;
      for(const offset of candidates){
        const needed=Math.max(controls.minDistance,...lines.map(([bound,slope])=>bound-offset*slope));
        if(needed<distance){distance=needed;best=offset;}
      }
      target.y+=best;
      controls.target.copy(target);
      camera.position.copy(target).addScaledVector(direction,Math.min(controls.maxDistance,distance));
    }
    function selectFloor(floor){
      focusedRoom=null;
      visibleFloor=floor;floorGroups.forEach((group,i)=>group.visible=floor<0||i===floor);towerCore.visible=floor<0||floor===LEVELS-1;campus.visible=floor===-2;urban.visible=floor===-2;
      if(floor<0){frameOverview();}
      else {const y=floorY(floor);camera.position.set(21,y+15,28);controls.target.set(0,y+.9,-.6);}
      // Focus the selected floor instead of leaving the camera looking at the whole building.
      if(selected&&(floor<0||selected.level!==floor))selected=null;
      controls.update();showPanel();
    }
    function focusSelectedRoom(){
      if(!selected||!selected.row)return;
      if(visibleFloor!==selected.level)selectFloor(selected.level);
      focusedRoom=selected;
      // Target the existing room's pickable mesh, not a fictional point or new geometry.
      const target=selected.mesh.getWorldPosition(new THREE.Vector3());
      const direction=new THREE.Vector3().set(-target.x,10,3-target.z).normalize();
      const distance=Math.max(controls.minDistance,16);
      controls.target.copy(target);
      camera.position.copy(target).addScaledVector(direction,distance);
      controls.update();showPanel();
    }
    function returnToSelectedFloor(){
      if(selected)selectFloor(selected.level);
    }
    function viewButtons() {
      const row=el('div','');row.className='regi-hq-view-buttons';
      const views=[[-2,'Campus panorámico'],[-1,'Torre completa'],...Array.from({length:LEVELS},(_,i)=>[i,'Planta '+(i+1)])];
      for(const [floor,label] of views){const button=el('button',label);button.type='button';button.setAttribute('aria-pressed',String(visibleFloor===floor));button.onclick=()=>selectFloor(floor);row.append(button);}
      for(const [label,amount] of [['Acercar',.16],['Alejar',-.16]]){const button=el('button',label);button.type='button';button.onclick=()=>{camera.position.lerp(controls.target,amount);controls.update();invalidate();};row.append(button);}
      return row;
    }
    function syncRoomLabel(){
      const row=focusedRoom===selected&&focusedRoom?.row;
      const text=row&&host.classList.contains('regi-3d-ready')?row.id+' · '+row.name:'';
      if(roomLabel.textContent!==text)roomLabel.textContent=text;
      roomLabel.hidden=!text;
    }
    function showPanel() {
      syncRoomLabel();
      invalidate();
      const previousFocus=document.activeElement;
      const focusAction=previousFocus?.getAttribute?.('data-regi-room-action');
      panel.setAttribute('data-regi-camera-focus',focusedRoom?.row?.id||'');
      const rows=pods.map(p=>p.row).filter(Boolean);
      const total=rows.reduce((sum,row)=>sum+row.pending.length,0);
      if (!selected || !selected.row) {
        panel.replaceChildren(el('strong','REGI TOWER · CONSTELACIÓN'), el('div', rows.length+' departamentos · '+LEVELS+' plantas de '+ROOMS_PER_LEVEL+' salas · '+total+' tareas pendientes. Campus exterior ilustrativo: jardines y paseos. Entorno urbano ilustrativo, sin áreas operativas adicionales. Elige Campus panorámico para ver el entorno o Torre completa para enfocar el edificio. Arrastra para girar o elige una planta.'), el('div','Violeta: ejecución interna reciente registrada · Ámbar: tareas pendientes · Verde: completadas · Azul: sin pendientes registrados. El pulso y conexiones del cerebro son decorativos; el mobiliario y la biblioteca son ilustrativos.'),toggleMotionButton(),viewButtons());
        return;
      }
      const row=selected.row;
      const speak=el('button','🔊 Escuchar'), back=el('button','Cerrar');
      speak.onclick=()=>{ if (!window.speechSynthesis) return; speechSynthesis.cancel(); const u=new SpeechSynthesisUtterance(describe(row)); u.lang='es-ES'; speechSynthesis.speak(u); };
      back.onclick=()=>{if(focusedRoom)returnToSelectedFloor();selected=null; showPanel();};
      const focus=el('button','Enfocar sala seleccionada'), floor=el('button','Volver al encuadre de planta');
      focus.type=floor.type='button';
      focus.setAttribute('aria-pressed',String(focusedRoom===selected));
      focus.setAttribute('data-regi-room-action','focus');floor.setAttribute('data-regi-room-action','floor');
      focus.onclick=focusSelectedRoom;floor.onclick=returnToSelectedFloor;
      panel.replaceChildren(el('strong',row.name), el('div','Planta '+(selected.level+1)+' · Sala '+(pods.indexOf(selected)%ROOMS_PER_LEVEL+1)), el('div',row.purpose), el('div',describe(row)),el('div',(row.agents||[]).length+' perfiles · '+(row.running?'Hay una ejecución interna reciente registrada.':'Sin ejecución reciente verificada.')), focus,floor,speak, back,toggleMotionButton(),viewButtons());
      if(focusAction==='focus')focus.focus?.({preventScroll:true});
      if(focusAction==='floor')floor.focus?.({preventScroll:true});
    }
    function refresh() {
      let tasks=[];
      try { tasks=JSON.parse(localStorage.getItem('peluc_jarvis_tasks_v03')||'[]'); } catch {}
      if (!Array.isArray(tasks)) tasks=[];
      const rows=typeof window.REGI_HQ_ACTIVITY_ROWS==='function'?window.REGI_HQ_ACTIVITY_ROWS():window.REGI_HQ_DIRECTORY?window.REGI_HQ_DIRECTORY.summarize(departments,tasks):[];
      pods.forEach((pod,i)=>{
        const row=rows[i]||null; pod.row=row;
        const done=row && tasks.some(t=>t && (t.status||t.estado)==='Completada' && [row.id,row.name].includes(t.department));
        const color=row?.running?COLORS.running:row&&row.pending.length?COLORS.pending:done?COLORS.done:COLORS.idle;
        pod.front.material.color.setHex(color); pod.front.material.emissive.setHex(color);
        pod.line.material.color.setHex(color);
        pod.line.material.opacity=color===COLORS.idle?.1:.5;
      });
      showPanel();
    }

    const ray=new THREE.Raycaster(), pointer=new THREE.Vector2();
    let down=null;
    canvas.addEventListener('pointerdown',e=>{down=[e.clientX,e.clientY];});
    canvas.addEventListener('pointerup',e=>{
      const start=down;down=null;if (!start || Math.hypot(e.clientX-start[0],e.clientY-start[1])>8) return;
      const box=canvas.getBoundingClientRect();
      pointer.set((e.clientX-box.left)/box.width*2-1, -(e.clientY-box.top)/box.height*2+1);
      ray.setFromCamera(pointer,camera);
      const hit=ray.intersectObjects(pods.filter(p=>visibleFloor<0||p.level===visibleFloor).map(p=>p.mesh))[0];
      if (hit) {
        const pod=pods.find(p=>p.mesh===hit.object);
        if (pod?.row) { const wasFocused=focusedRoom;selected=pod;if(wasFocused&&wasFocused!==pod)selectFloor(pod.level);else showPanel(); window.dispatchEvent(new CustomEvent("regi:hq-selected", {detail:{id:pod.row.id,source:"3d"}})); }
      }
    });

    window.addEventListener("regi:hq-selected", event=>{
      if (event.detail?.source !== "directory") return;
      const previous=selected;selected=pods.find(pod=>pod.row?.id===event.detail.id)||null; if(selected&&(selected.level!==visibleFloor||(focusedRoom&&selected!==previous))){selectFloor(selected.level);}else {if(!selected)focusedRoom=null;showPanel();}
    });
    window.addEventListener("regi:tasks-updated", refresh);
    window.addEventListener('regi:hq-activity-updated',refresh);
    function resize(){
      if(contextLost)return;
      const width=Math.max(1,host.clientWidth), height=Math.max(1,host.clientHeight);
      const dpr=Math.min(window.devicePixelRatio||1,width<620?1.45:1.80);
      renderer.setPixelRatio(Math.max(1,dpr*adaptiveRatio));
      renderer.setSize(width,height,false);
      const previousAspect=camera.aspect;
      camera.aspect=width/height;
      camera.fov=width<height?61:52;
      if(visibleFloor<0&&(!overviewFramed||Math.abs(camera.aspect-previousAspect)>.001)){frameOverview();controls.update();}
      camera.updateProjectionMatrix();
      invalidate();
    }
    let lastFrameAt=0, frameActive=false, onScreen=true, samples=0, slowSamples=0, adaptiveRatio=1, contextLost=false;
    let staticFrame=null;
    function invalidate(){
      if(!frameActive||!motionPaused||staticFrame!==null)return;
      staticFrame=requestAnimationFrame(now=>{
        staticFrame=null;
        if(frameActive&&motionPaused)drawScene(now);
      });
    }
    function cancelStaticFrame(){
      if(staticFrame!==null){cancelAnimationFrame(staticFrame);staticFrame=null;}
    }
    function render(now){
      if(now-lastFrameAt<33)return;
      const delta=lastFrameAt?now-lastFrameAt:33;lastFrameAt=now;
      if(++samples<=60&&delta>52&&delta<250)slowSamples++;if(samples===60&&slowSamples>23&&host.clientWidth<620){adaptiveRatio=.82;resize();}
      drawScene(now);
    }
    function drawScene(now){
      const t=now*.001;
      if(!reducedMotion&&!motionPaused){
        drones.forEach(drone=>{ const k=(t*.25+drone.phase)%1; drone.pod.group.getWorldPosition(drone.group.position);drone.group.position.x*=k;drone.group.position.z*=k; drone.group.visible=(visibleFloor<0||drone.pod.level===visibleFloor)&&!!drone.pod.row?.running; });
        beacon.material.emissiveIntensity=.9+.28*Math.sin(t*1.6); core.rotation.y=t*.10;
        // A calm architectural heartbeat, independent of all task data.
        const pulse=Math.sin(t*1.6);core.scale.setScalar(1+.025*pulse);
        neuralBlue.emissiveIntensity=1.40+.25*pulse;neuralViolet.emissiveIntensity=1.40-.25*pulse;
        connections.material.opacity=.66+.16*Math.sin(t*1.6+.7);
        pods.forEach((pod,i)=>{ pod.group.scale.setScalar(pod===selected?1.05:1); pod.front.material.opacity=pod===selected?.42:.18;pod.front.material.emissiveIntensity=pod===selected?1.3:pod.row?.running?.75+Math.sin(t*2+i)*.16:.45; });
      } else {
        // Keep a static scene while rotation is paused or reduced motion is requested.
        core.scale.setScalar(1);neuralBlue.emissiveIntensity=1.40;neuralViolet.emissiveIntensity=1.40;connections.material.opacity=.66;beacon.material.emissiveIntensity=.9;
        drones.forEach(drone=>{ drone.group.position.set(Math.sin(drone.phase)*5, 0, Math.cos(drone.phase)*5);drone.group.visible=false; });
        pods.forEach(pod=>{pod.group.scale.setScalar(pod===selected?1.05:1);pod.front.material.opacity=pod===selected?.42:.18;pod.front.material.emissiveIntensity=pod===selected?1.3:.45;});
      }
      controls.update();
      renderer.render(scene,camera);
    }
    function updateRenderMode(){
      cancelStaticFrame();
      lastFrameAt=0;
      renderer.setAnimationLoop(frameActive&&!motionPaused?render:null);
      invalidate();
    }
    // OrbitControls emits change for real drag/pinch/wheel. Damping is disabled
    // while static, so an input redraws once without an ongoing animation loop.
    controls.addEventListener('change',invalidate);
    function setActive(){
      const next=!contextLost && onScreen && !document.hidden && host.classList.contains('regi-3d-ready');
      if(next===frameActive)return;
      frameActive=next;
      if(next){resize();refresh();}
      updateRenderMode();
    }
    const resizeObserver=new ResizeObserver(resize);
    resizeObserver.observe(host);
    const observer=new IntersectionObserver(entries=>{ onScreen=entries[0].isIntersecting; setActive(); });
    observer.observe(host);
    document.addEventListener('visibilitychange',setActive);
    window.addEventListener('regi:sede-visible',()=>{ onScreen=true; if(host.classList.contains('regi-3d-ready')){resize();refresh();setActive();} });
    window.addEventListener('regi:hq-render-mode',event=>{panel.hidden=!event.detail?.interactive; if(event.detail?.interactive){resize();refresh();}else {if(focusedRoom&&selected)returnToSelectedFloor();focusedRoom=null;syncRoomLabel();}setActive();});
    canvas.addEventListener('webglcontextlost',e=>{e.preventDefault();contextLost=true;frameActive=false;cancelStaticFrame();renderer.setAnimationLoop(null);host.classList.remove('regi-3d-ready');focusedRoom=null;syncRoomLabel();panel.hidden=true;window.dispatchEvent(new CustomEvent('regi:hq-unavailable'));});
    canvas.addEventListener('webglcontextrestored',()=>{
      if(!contextLost||renderer.getContext().isContextLost())return;
      // Three.js rebuilds its GPU resources in its earlier restoration listener.
      // Keep the static view; the loader can reuse this existing renderer only
      // after a fresh explicit Explore click, never start a second loop/import.
      contextLost=false;frameActive=false;cancelStaticFrame();renderer.setAnimationLoop(null);
      window.dispatchEvent(new CustomEvent('regi:hq-context-restored'));
    });
    host.classList.add('regi-3d-ready');
    canvas.style.opacity='1';canvas.style.display='block';
    window.dispatchEvent(new CustomEvent('regi:hq-ready'));
    if (status) status.textContent='3D REAL · REGI TOWER';
    resize(); refresh(); setActive();
    fetch('./regi-org-catalog-v1.json').then(r=>r.json()).then(c=>{departments=c.departments||[];refresh();}).catch(()=>{panel.textContent='No se pudo cargar el catálogo de departamentos.';});
  } catch (error) {
    console.warn('Sede 3D no disponible:', error);
    canvas.style.display='none';
    if (status) status.textContent = 'VISTA ARQUITECTÓNICA';
    host.classList.remove('regi-3d-ready');window.dispatchEvent(new CustomEvent('regi:hq-unavailable'));
  }
})();
