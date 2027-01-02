import test from "node:test";
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";

const source = await readFile(new URL("../preview/v0835/regi-tower-3d.js", import.meta.url), "utf8");

test("REGI tower caps rendering cost for mobile and integrated GPUs", () => {
  assert.match(source, /antialias:true/);
  assert.match(source, /powerPreference:'low-power'/);
  assert.match(source, /const dpr=Math\.min\(window\.devicePixelRatio\|\|1,width<620\?1\.45:1\.80\)/);
  assert.match(source, /renderer\.shadowMap\.enabled=false/);
  assert.match(source, /adaptiveRatio=\.82/);
  assert.match(source, /if\(now-lastFrameAt<33\)return/);
});

test("REGI tower pauses rendering when hidden and resumes when the 3D area is visible", () => {
  assert.match(source, /new ResizeObserver\(resize\)/);
  assert.match(source, /new IntersectionObserver\(/);
  assert.match(source, /document\.addEventListener\('visibilitychange'/);
  assert.match(source, /regi:sede-visible/);
  assert.match(source, /renderer\.setAnimationLoop\(frameActive&&!motionPaused\?render:null\)/);
});

test("REGI tower respects reduced-motion preference and recovers from WebGL context loss", () => {
  assert.match(source, /prefers-reduced-motion: reduce/);
  assert.match(source, /motionPaused=reducedMotion/);
  assert.match(source, /webglcontextlost/);
  assert.match(source, /webglcontextrestored/);
});

test("REGI tower keeps a non-WebGL architectural fallback", () => {
  assert.match(source, /if \(status\) status\.textContent = 'VISTA ARQUITECTÓNICA'/);
  assert.match(source, /canvas\.style\.display='none'/);
});

test("REGI tower disables ambient drone and core animation when reduced motion is requested", () => {
  assert.match(source, /if\(!reducedMotion&&!motionPaused\)\{\s*drones\.forEach/);
  assert.match(source, /Keep a static scene while rotation is paused or reduced motion is requested/);
  assert.match(source, /drone\.group\.position\.set\(Math\.sin\(drone\.phase\)/);
  assert.match(source, /core\.rotation\.y=t/);
  assert.match(source, /button\.disabled=reducedMotion/);
  assert.match(source, /controls\.autoRotate=!motionPaused/);
});


test("architectural model has six cutaway floors, 42 suites, a bilateral brain and no overlay blocking the canvas", () => {
  assert.match(source, /for\(let level=0;level<LEVELS;level\+\+\)/);
  assert.match(source, /LEVELS=6, ROOMS_PER_LEVEL=7/);
  assert.match(source, /brainHemisphere\(-1\),brainHemisphere\(1\)/);
  assert.match(source, /new THREE\.InstancedMesh/);
  assert.match(source, /host\.insertAdjacentElement\("afterend",panel\)/);
  assert.match(source, /\.\/vendor\/three-regi-0\.187\.0\.js/);
});

test("the local model constructs six floors, forty-two selectable suites and a brain with real Three.js geometry", async () => {
  const vm=await import('node:vm');
  const {THREE:real}=await import('../preview/v0835/vendor/three-regi-0.187.0.js');
  const state={renders:0,scene:null,errors:[],panel:null,loop:null};
  let rafId=0;const frames=new Map();const requestAnimationFrame=fn=>{frames.set(++rafId,fn);return rafId};const cancelAnimationFrame=id=>frames.delete(id);const flushFrames=()=>{const pending=[...frames.values()];frames.clear();pending.forEach(fn=>fn(240));};
  const listeners=new Map();const classSet=new Set();
  const context2d={fillText(){},createLinearGradient:()=>({addColorStop(){}}),fillRect(){},beginPath(){},moveTo(){},lineTo(){},stroke(){}};
  const make=tag=>({tagName:tag.toUpperCase(),style:{},children:[],textContent:'',hidden:false,setAttribute(k,v){this[k]=v},addEventListener(){},append(...nodes){this.children.push(...nodes)},replaceChildren(...nodes){this.children=nodes},getContext:()=>context2d});
  const host={clientWidth:360,clientHeight:405,classList:{add:x=>classSet.add(x),remove:x=>classSet.delete(x),contains:x=>classSet.has(x)},insertAdjacentElement(_,node){state.panel=node},append(node){state.roomLabel=node}};
  const canvas=make('canvas'),status=make('div'),canvasListeners=new Map();canvas.addEventListener=(name,fn)=>canvasListeners.set(name,fn);
  const document={querySelector:()=>host,getElementById:id=>id==='regi-tower-3d'?canvas:status,createElement:make,head:{appendChild(){}},addEventListener(){},hidden:false};
  const window={WebGLRenderingContext:function(){},matchMedia:()=>({matches:false}),devicePixelRatio:3,REGI_HQ_DIRECTORY:{summarize:d=>d.map(r=>({...r,pending:[]}))},addEventListener:(name,fn)=>listeners.set(name,fn),dispatchEvent:e=>{(state.events??=[]).push(e.type);listeners.get(e.type)?.(e)}};
  class Renderer {constructor(){this.shadowMap={};}setPixelRatio(value){state.pixelRatio=value}setSize(){}getContext(){return {isContextLost:()=>!!state.glLost}}setAnimationLoop(fn){state.loop=fn;if(fn)fn(200)}render(scene,camera){state.camera=camera;state.scene=scene;state.renders++;scene.updateMatrixWorld(true)}}
  class Controls {constructor(camera){this.camera=camera;this.target=new real.Vector3();state.controls=this}update(){this.camera.lookAt(this.target);this.camera.updateMatrixWorld(true)}addEventListener(){}}
  class Observer {constructor(){}observe(){}}
  class Event {constructor(type,values={}){this.type=type;this.detail=values.detail}}
  const departments=Array.from({length:42},(_,i)=>({id:`D${String(i+1).padStart(2,'0')}`,name:`D${i+1}`,purpose:'test'}));
  const sandbox={requestAnimationFrame,cancelAnimationFrame,THREE:{...real,WebGLRenderer:Renderer},OrbitControls:Controls,document,window,ResizeObserver:Observer,IntersectionObserver:Observer,CustomEvent:Event,localStorage:{getItem:()=>null},fetch:async()=>({json:async()=>({departments})}),console:{warn:(...x)=>state.errors.push(x)}};
  vm.runInNewContext(source.replace(/^import[^;]+;\s*$/m,''),sandbox,{filename:'regi-tower-simulation.js'});
  await new Promise(resolve=>setImmediate(resolve));
  assert.equal(state.errors.length,0,JSON.stringify(state.errors));
  assert.ok(classSet.has('regi-3d-ready'));assert.ok(state.renders>0);
  assert.equal(state.pixelRatio,1.45);assert.equal(status.textContent,'3D REAL · REGI TOWER');
  let pickable=0,furniture=0,architecture=0,originalBoxes=0,plaza=false,landscapeInstances=0;
  state.scene.traverse(obj=>{
    if(obj.isMesh&&obj.material?.visible===false)pickable++;
    if(obj.isInstancedMesh){
      if(obj.name==='Arquitectura estática agrupada'){
        architecture++;originalBoxes+=obj.count;
        assert.equal(obj.material.transparent,false);
        assert.ok(obj.boundingSphere.radius>0);
        const m=new real.Matrix4(),v=new real.Vector3(),q=new real.Quaternion(),scale=new real.Vector3();
        for(let i=0;i<obj.count;i++){
          obj.getMatrixAt(i,m);m.decompose(v,q,scale);
          assert.ok(scale.x>0&&scale.y>0&&scale.z>0);
          if(obj.parent.name==='REGI floor 1'&&v.z>10&&scale.x>28)plaza=true;
        }
      } else if(obj.name.startsWith('Campus · '))landscapeInstances+=obj.count;else furniture++;
    }
  });
  const lights=state.scene.children.filter(c=>c.isLight);
  assert.equal(lights.length,4,'no additional lights or shadow passes');
  assert.equal(state.scene.getObjectByName('Luz general REGI').intensity,1.65);
  assert.equal(state.scene.getObjectByName('Luz principal REGI').color.getHex(),0xffe6be);
  assert.equal(state.scene.getObjectByName('Luz de contorno REGI').color.getHex(),0xa88dff);
  assert.equal(state.scene.getObjectByName('Luz de acceso REGI').color.getHex(),0xffc894);
  assert.equal(state.scene.getObjectByName('Luz de acceso REGI').position.z,18);
  assert.equal(state.scene.fog.color.getHex(),0x070d20);
  const pelucSign=state.scene.getObjectByName('Identidad arquitectónica · PELUC GLOBAL GROUP');
  const regiSign=state.scene.getObjectByName('Identidad arquitectónica · REGI');
  assert.equal(pelucSign.parent.name,'REGI floor 1');assert.equal(regiSign.parent.name,'REGI central brain core');
  for(const sign of [pelucSign,regiSign]){assert.equal(sign.geometry.type,'PlaneGeometry');assert.equal(sign.material.map.image.width,512);assert.equal(sign.material.map.image.height,128);assert.equal(sign.material.toneMapped,false);}
  const brain=state.scene.getObjectByName('REGI cerebro bilateral');
  assert.equal(brain.children.length,3);
  assert.deepEqual(brain.children.slice(0,2).map(o=>o.name),['REGI hemisferio azul','REGI hemisferio violeta']);
  const connections=brain.getObjectByName('REGI conexiones decorativas');assert.equal(connections.type,'LineSegments');assert.equal(connections.geometry.attributes.position.count,18);
  const brainBounds=new real.Box3().setFromObject(brain),brainSize=brainBounds.getSize(new real.Vector3());
  assert.ok(brainSize.x>4&&brainSize.x<4.7&&brainSize.y>2.65&&brainSize.y<3.2,'cortex prominence remains in glass shaft');
  for(const [i,lobe] of brain.children.slice(0,2).entries()){
    assert.equal(lobe.children.length,8,'one shell and seven cortical paths per lobe');
    assert.equal(lobe.getObjectByName('REGI corteza').material.color.getHex(),i===0?0x1750c9:0x7029b9);
    assert.ok(lobe.children.slice(1).every(o=>o.geometry.type==='TubeGeometry'&&o.geometry.parameters.radius===.065));
  }
  for(let i=1;i<=6;i++){
    const ring=state.scene.getObjectByName('REGI anillo magenta planta '+i);
    assert.equal(ring.geometry.parameters.radius,2.45);assert.equal(ring.material.color.getHex(),0xee46f8);
    assert.ok(state.scene.getObjectByName('REGI anillo azul planta '+i));
  }
  assert.equal(state.scene.getObjectByName('REGI cilindro transparente').material.opacity,.10);
  assert.equal(state.scene.getObjectByName('REGI halo cerebral').geometry.parameters.radius,2.38);
  assert.equal(pickable,42);assert.equal(furniture,36);assert.equal(landscapeInstances,84);
  assert.ok(state.scene.getObjectByName('Terreno continuo ilustrativo').material.map);assert.equal(state.scene.children.filter(c=>c.type==='GridHelper').length,0);
  const campus=state.scene.getObjectByName('REGI campus exterior');
  assert.ok(campus.visible);
  const envelope=new real.Box3().setFromObject(campus);
  assert.ok(envelope.max.x>=23.9&&envelope.min.x<=-23.9);
  assert.ok(envelope.max.z>=21.9&&envelope.min.z<=-17.9);
  assert.ok(campus.children.length<=15, 'campus draw groups should remain bounded');
  assert.equal(campus.getObjectByName('Campus · troncos').count,12);
  assert.equal(campus.getObjectByName('Campus · copas').count,36);assert.equal(campus.getObjectByName('Campus · arbustos').count,36);
  const foliage=campus.getObjectByName('Campus · copas'),leafA=new real.Color(),leafB=new real.Color();foliage.getColorAt(0,leafA);foliage.getColorAt(3,leafB);assert.notEqual(leafA.getHex(),leafB.getHex());
  const urban=state.scene.getObjectByName('REGI entorno urbano ilustrativo');
  assert.ok(urban.visible&&urban.children.length<=12);
  const contextBounds=new real.Box3().setFromObject(urban);
  assert.ok(contextBounds.min.x<-35&&contextBounds.max.x>35&&contextBounds.min.z<-34&&contextBounds.max.z>30);
  assert.ok(contextBounds.max.y-contextBounds.min.y<6.2,'context buildings should remain low');
  let contextBoxes=0;urban.traverse(o=>{if(o.isInstancedMesh)contextBoxes+=o.count});
  assert.ok(contextBoxes>60);
  console.log('HQ urban context: '+urban.children.length+' mesh groups, '+contextBoxes+' grouped static pieces; height '+(contextBounds.max.y-contextBounds.min.y).toFixed(2));
  console.log('HQ campus envelope '+JSON.stringify(envelope.getSize(new real.Vector3()).toArray())+'; '+campus.children.length+' mesh groups; 12 trees, 3 crowns each, 36 shrubs.');
  assert.ok(architecture>=18&&architecture<=80);
  for(const floor of state.scene.children.filter(c=>c.name.startsWith('REGI floor '))){
    const violet=floor.children.find(c=>c.isInstancedMesh&&c.material.emissive?.getHex()===0xc15bf4);
    const warm=floor.children.find(c=>c.isInstancedMesh&&c.material.emissive?.getHex()===0xffd4a0);
    assert.ok(violet?.count>=7&&warm?.count===14);
  }assert.ok(originalBoxes>=architecture*3);assert.ok(plaza);
  console.log('HQ architecture: '+originalBoxes+' static opaque boxes grouped into '+architecture+' instanced meshes');assert.ok(state.panel.children[0].textContent.includes('REGI TOWER'));
  assert.ok(state.panel.children[1].textContent.includes('42 departamentos · 6 plantas de 7 salas'));
  const floors=state.scene.children.filter(x=>x.name.startsWith('REGI floor '));
  assert.equal(floors.length,6);
  assert.deepEqual(floors.map(f=>f.scale.x),[1,.98,.94,.90,.86,.82]);
  assert.ok(floors.every(f=>f.scale.y===1&&f.scale.z===f.scale.x));
  const widthsByFloor=floors.map(f=>new real.Box3().setFromObject(f).getSize(new real.Vector3()).x);
  assert.ok(widthsByFloor.slice(1).every((w,i)=>w<widthsByFloor[i]),'actual stepped silhouette narrows at each floor');
  const crown=state.scene.getObjectByName('REGI corona arquitectónica');assert.equal(crown.geometry.parameters.radius,3.35);
  for(const floor of floors){
    let count=0;floor.traverse(o=>{if(o.isMesh&&o.material?.visible===false)count++});assert.equal(count,7);
    assert.deepEqual([...new Set(floor.userData.suiteVariants)].sort(),['biblioteca','descanso','estaciones','laboratorio','reunión']);
    assert.equal(floor.userData.suiteVariants.length,7);
    const bats=floor.children.filter(o=>o.name.startsWith('REGI mobiliario · '));
    assert.equal(bats.length,6);assert.ok(bats.reduce((n,o)=>n+o.count,0)<=105);
    const seats=bats.find(o=>o.name.endsWith('Asientos')), bookMatrix=new real.Matrix4(),bookPosition=new real.Vector3(),bookRotation=new real.Quaternion(),bookSize=new real.Vector3();
    let books=0;for(let i=0;i<seats.count;i++){seats.getMatrixAt(i,bookMatrix);bookMatrix.decompose(bookPosition,bookRotation,bookSize);if(Math.abs(bookSize.x-.16)<.001&&Math.abs(bookSize.z-.30)<.001)books++;}
    assert.equal(books,18,'each floor has actual 18 colored book volumes in the existing furniture batch');
    const tops=bats.find(o=>o.name.endsWith('Mesas')),m=new real.Matrix4(),v=new real.Vector3(),q=new real.Quaternion(),sc=new real.Vector3();
    const widths=[];for(let i=0;i<tops.count;i++){tops.getMatrixAt(i,m);m.decompose(v,q,sc);widths.push(sc.x);}
    assert.ok(new Set(widths.map(x=>x.toFixed(2))).size>=5,'five or more distinct dimensions, including bookshelves');
  }
  assert.notEqual(brain.scale.x,1,'live architectural pulse changes the scale only with animation');
  assert.match(state.panel.children[2].textContent,/decorativos/);
  const buttons=()=>state.panel.children.at(-1).children;
  assert.equal(buttons().length,10);assert.equal(buttons()[0]['aria-pressed'],'true');
  buttons()[7].onclick();assert.deepEqual(floors.map(f=>f.visible),[false,false,false,false,false,true]);assert.equal(campus.visible,false);assert.equal(urban.visible,false);assert.equal(buttons()[7]['aria-pressed'],'true');
  window.dispatchEvent(new Event('regi:hq-selected',{detail:{id:'D08',source:'directory'}}));
  assert.deepEqual(floors.map(f=>f.visible),[false,true,false,false,false,false]);assert.equal(campus.visible,false);assert.equal(urban.visible,false);assert.equal(state.panel.children[0].textContent,'D8');assert.equal(state.panel.children[1].textContent,'Planta 2 · Sala 1');
  buttons()[0].onclick();assert.ok(floors.every(f=>f.visible));assert.equal(campus.visible,true);assert.equal(urban.visible,true);
  const panoramicDistance=state.camera.position.length();
  const fit=(bounds)=>{state.camera.updateMatrixWorld(true);for(const x of [bounds.min.x,bounds.max.x])for(const y of [bounds.min.y,bounds.max.y])for(const z of [bounds.min.z,bounds.max.z]){
    const v=new real.Vector3(x,y,z).project(state.camera);assert.ok(Math.abs(v.x)<1&&Math.abs(v.y)<1,JSON.stringify(v.toArray()));
  }};
  const actualTower=new real.Box3();for(const obj of [...floors,state.scene.getObjectByName('REGI central brain core')])actualTower.union(new real.Box3().setFromObject(obj));
  const surroundings=envelope.clone().union(contextBounds),combined=actualTower.clone().union(surroundings);
  function orbitFit(targetBounds,boundsList){
    const target=state.controls.target.clone(),original=state.camera.position.clone(),offset=original.clone().sub(target),distance=offset.length();
    const oldSphere=targetBounds.getBoundingSphere(new real.Sphere());
    const vertical=real.MathUtils.degToRad(state.camera.fov/2),horizontal=Math.atan(Math.tan(vertical)*state.camera.aspect);
    const oldDistance=oldSphere.radius*1.08/Math.sin(Math.min(vertical,horizontal));
    assert.ok(distance<oldDistance*.97, 'tight framing should improve old bounding sphere');
    for(let i=0;i<24;i++){state.camera.position.copy(target).add(offset.clone().applyAxisAngle(new real.Vector3(0,1,0),i*Math.PI/12));state.camera.lookAt(target);for(const b of boundsList)fit(b);}
    state.camera.position.copy(original);state.camera.lookAt(target);state.camera.updateMatrixWorld(true);
    console.log('HQ overview distance '+distance.toFixed(2)+' vs old sphere '+oldDistance.toFixed(2));
  }
  // Reconstruct ALL actual urban instance bounds independently of the camera
  // calculation; phantom corners of the combined AABB are not visible geometry.
  const realUrbanBoxes=[];
  urban.traverse(o=>{if(o.isInstancedMesh){const m=new real.Matrix4(),world=new real.Matrix4();o.geometry.computeBoundingBox();for(let i=0;i<o.count;i++){o.getMatrixAt(i,m);world.multiplyMatrices(o.matrixWorld,m);realUrbanBoxes.push(o.geometry.boundingBox.clone().applyMatrix4(world));}}else if(o.isMesh){realUrbanBoxes.push(new real.Box3().setFromObject(o));}});
  assert.equal(realUrbanBoxes.length,contextBoxes);
  for(const b of realUrbanBoxes)fit(b);
  orbitFit(combined,[actualTower,envelope,...realUrbanBoxes]);
  assert.ok(state.camera.position.distanceTo(state.controls.target)<112.04*.97,'campus must improve actual .97 framing by at least 3%');
  buttons()[1].onclick();assert.ok(floors.every(f=>f.visible));assert.equal(campus.visible,false);assert.equal(urban.visible,false);assert.ok(state.camera.position.length()<panoramicDistance);orbitFit(actualTower,[actualTower]);
  assert.equal(buttons().filter(b=>b['aria-pressed']==='true').length,1);buttons()[0].onclick();assert.equal(campus.visible,true);assert.equal(urban.visible,true);
  const motion=()=>state.panel.children.find(n=>n.tagName==='BUTTON'&&/movimiento/i.test(n.textContent));
  motion().onclick();assert.equal(state.loop,null);assert.equal(frames.size,1);
  flushFrames();const pausedRenders=state.renders;assert.equal(frames.size,0);assert.equal(brain.scale.x,1);assert.equal(connections.material.opacity,.66);
  buttons()[2].onclick();assert.equal(frames.size,1);flushFrames();
  assert.ok(state.renders>pausedRenders);assert.equal(frames.size,0);
  window.dispatchEvent(new Event('regi:hq-selected',{detail:{id:'D16',source:'directory'}}));flushFrames();
  assert.equal(state.panel.children[0].textContent,'D16');
  const roomButtons=()=>state.panel.children.filter(n=>n.tagName==='BUTTON');
  const findRoomButton=label=>roomButtons().find(n=>n.textContent===label);
  const selectedMesh=[];floors[2].traverse(obj=>{if(obj.isMesh&&obj.material?.visible===false)selectedMesh.push(obj)});
  const roomTarget=selectedMesh[1].getWorldPosition(new real.Vector3());
  findRoomButton('Enfocar sala seleccionada').onclick();assert.equal(frames.size,1);flushFrames();
  assert.equal(state.panel['data-regi-camera-focus'],'D16');assert.equal(state.roomLabel.textContent,'D16 · D16');assert.equal(state.roomLabel.hidden,false);assert.equal(state.roomLabel.role,'note');
  assert.equal(findRoomButton('Enfocar sala seleccionada')['aria-pressed'],'true');
  assert.ok(Math.abs(state.camera.position.distanceTo(roomTarget)-16)<.001);
  const projected=roomTarget.clone().project(state.camera);assert.ok(Math.abs(projected.x)<.001&&Math.abs(projected.y)<.001);
  assert.equal(state.loop,null);assert.equal(frames.size,0);
  findRoomButton('Volver al encuadre de planta').onclick();assert.equal(frames.size,1);flushFrames();
  assert.equal(state.panel['data-regi-camera-focus'],'');assert.equal(state.roomLabel.hidden,true);assert.equal(state.roomLabel.textContent,'');assert.equal(state.panel.children[0].textContent,'D16');
  assert.equal(findRoomButton('Enfocar sala seleccionada')['aria-pressed'],'false');assert.ok(state.camera.position.distanceTo(roomTarget)>16);
  assert.equal(state.loop,null);assert.equal(frames.size,0);
  findRoomButton('Enfocar sala seleccionada').onclick();flushFrames();
  window.dispatchEvent(new Event('regi:hq-selected',{detail:{id:'D17',source:'directory'}}));flushFrames();
  assert.equal(state.panel['data-regi-camera-focus'],'');assert.equal(state.roomLabel.hidden,true);assert.equal(state.roomLabel.textContent,'');assert.equal(state.panel.children[0].textContent,'D17');
  assert.equal(state.loop,null);assert.equal(frames.size,0);
  findRoomButton('Enfocar sala seleccionada').onclick();flushFrames();
  assert.equal(state.roomLabel.textContent,'D17 · D17');
  findRoomButton('Cerrar').onclick();flushFrames();assert.equal(state.roomLabel.hidden,true);
  motion().onclick();assert.equal(typeof state.loop,'function');assert.equal(frames.size,0);
  // Context-loss state machine keeps the same renderer inactive until a
  // restored (non-lost) GL context and an explicit loader mode event.
  state.glLost=true;let prevented=false;
  canvasListeners.get('webglcontextlost')({preventDefault(){prevented=true}});
  assert.equal(prevented,true);assert.equal(state.loop,null);assert.equal(frames.size,0);assert.equal(classSet.has('regi-3d-ready'),false);
  const lostRenders=state.renders;
  canvasListeners.get('webglcontextrestored')();assert.equal(state.events.filter(x=>x==='regi:hq-context-restored').length,0);
  state.glLost=false;canvasListeners.get('webglcontextrestored')();
  assert.equal(state.events.filter(x=>x==='regi:hq-context-restored').length,1);assert.equal(state.loop,null);assert.equal(classSet.has('regi-3d-ready'),false);assert.equal(state.renders,lostRenders);
  canvasListeners.get('webglcontextrestored')();assert.equal(state.events.filter(x=>x==='regi:hq-context-restored').length,1);
  classSet.add('regi-3d-ready');window.dispatchEvent(new Event('regi:hq-render-mode',{detail:{interactive:true}}));
  assert.equal(typeof state.loop,'function');assert.ok(state.renders>lostRenders);

});
