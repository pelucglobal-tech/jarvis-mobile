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

  let renderer, controls, frameActive = false, disposed = false;
  let lastFrameAt = 0;
  const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const scene = new THREE.Scene();
  scene.background = new THREE.Color(0x071226);
  scene.fog = new THREE.FogExp2(0x071226, 0.012);
  const camera = new THREE.PerspectiveCamera(43, 1, 0.1, 180);
  camera.position.set(19, 13.5, 25);
  camera.lookAt(0, 3.2, 0);

  const ambient = new THREE.HemisphereLight(0x9bdcff, 0x11172e, 2.0);
  scene.add(ambient);
  const key = new THREE.DirectionalLight(0xffd5a0, 2.2);
  key.position.set(-12, 22, 10);
  key.castShadow = false;
  scene.add(key);
  const cyanLight = new THREE.PointLight(0x19bfff, 48, 48, 2);
  cyanLight.position.set(0, 6, 0);
  scene.add(cyanLight);
  const violetLight = new THREE.PointLight(0x8c55ff, 32, 36, 2);
  violetLight.position.set(-13, 5, -8);
  scene.add(violetLight);

  const mats = {
    floor: new THREE.MeshStandardMaterial({color:0x101c32,metalness:.78,roughness:.28}),
    dark: new THREE.MeshStandardMaterial({color:0x091426,metalness:.7,roughness:.3}),
    glass: new THREE.MeshPhysicalMaterial({color:0x4caeff,metalness:.15,roughness:.12,transparent:true,opacity:.105,side:THREE.DoubleSide,depthWrite:false}),
    frame: new THREE.MeshStandardMaterial({color:0x243b59,metalness:.88,roughness:.24}),
    gold: new THREE.MeshStandardMaterial({color:0xc38a43,metalness:.82,roughness:.22,emissive:0x4a2608,emissiveIntensity:.35}),
    cyan: new THREE.MeshStandardMaterial({color:0x4deaff,metalness:.38,roughness:.2,emissive:0x078acb,emissiveIntensity:2.2}),
    violet: new THREE.MeshStandardMaterial({color:0xa27bff,metalness:.35,roughness:.22,emissive:0x4820ad,emissiveIntensity:1.6}),
    screen: new THREE.MeshStandardMaterial({color:0x0b3453,metalness:.35,roughness:.16,emissive:0x0877c9,emissiveIntensity:1.4}),
    white: new THREE.MeshStandardMaterial({color:0xd9eaff,metalness:.35,roughness:.35})
  };

  const marble = new THREE.MeshStandardMaterial({color:0x26364b,metalness:.24,roughness:.22});
  const paleStone = new THREE.MeshStandardMaterial({color:0x9caebe,metalness:.12,roughness:.3});
  const brushedMetal = new THREE.MeshStandardMaterial({color:0x65788c,metalness:.92,roughness:.2});
  const warmLight = new THREE.MeshStandardMaterial({color:0xffd9a0,emissive:0xffa94d,emissiveIntensity:1.35,roughness:.22});
  const glassEdge = new THREE.MeshStandardMaterial({color:0x8ddfff,metalness:.55,roughness:.12,emissive:0x1d8fc4,emissiveIntensity:.42});
  const upholstery=new THREE.MeshStandardMaterial({color:0x263b50,roughness:.82});
  const leather=new THREE.MeshStandardMaterial({color:0x8b684b,roughness:.62});
  const make = (geometry, material, x=0, y=0, z=0, parent=scene) => {
    const mesh = new THREE.Mesh(geometry, material);
    mesh.position.set(x,y,z);
    parent.add(mesh);
    return mesh;
  };
  // Reuse immutable geometry for repeated architectural modules.
  const geometryCache = new Map();
  const cachedGeometry = (key, factory) => {
    let geometry = geometryCache.get(key);
    if (!geometry) { geometry = factory(); geometryCache.set(key, geometry); }
    return geometry;
  };
  const box = (w,h,d,mat,x,y,z,parent=scene) => {
    const key = "box:" + [w,h,d].map(v=>Number(v).toFixed(4)).join(":");
    return make(cachedGeometry(key,()=>new THREE.BoxGeometry(w,h,d)),mat,x,y,z,parent);
  };
  const cylinder = (r1,r2,h,mat,x,y,z,segments=64,parent=scene) => {
    const key = "cylinder:" + [r1,r2,h,segments].map(v=>Number(v).toFixed(4)).join(":");
    return make(cachedGeometry(key,()=>new THREE.CylinderGeometry(r1,r2,h,segments)),mat,x,y,z,parent);
  };
  const torus = (r,t,mat,x,y,z,rx=0,parent=scene) => {
    const key = "torus:" + [r,t,12,120].map(v=>Number(v).toFixed(4)).join(":");
    const mesh=make(cachedGeometry(key,()=>new THREE.TorusGeometry(r,t,12,120)),mat,x,y,z,parent);
    mesh.rotation.x=rx;
    return mesh;
  };

  // Procedural stone surface: generated locally, with no external texture service.
  const stoneCanvas=document.createElement('canvas');
  stoneCanvas.width=256;stoneCanvas.height=256;
  const stoneCtx=stoneCanvas.getContext('2d');
  const stonePixels=stoneCtx.createImageData(256,256);
  for(let y=0;y<256;y++)for(let x=0;x<256;x++){
    const vein=Math.pow(Math.max(0,Math.sin(x*.038+Math.sin(y*.025)*2.1+Math.sin((x+y)*.012)*1.3)),18);
    const grain=(Math.sin(x*12.7+y*5.3)+Math.sin(y*17.1-x*3.7))*3.2;
    const n=118+grain-vein*42;
    const k=(y*256+x)*4;
    stonePixels.data[k]=Math.max(0,Math.min(255,n*.91));
    stonePixels.data[k+1]=Math.max(0,Math.min(255,n*.98));
    stonePixels.data[k+2]=Math.max(0,Math.min(255,n*1.08));
    stonePixels.data[k+3]=255;
  }
  stoneCtx.putImageData(stonePixels,0,0);
  const stoneTexture=new THREE.CanvasTexture(stoneCanvas);
  stoneTexture.wrapS=stoneTexture.wrapT=THREE.RepeatWrapping;
  stoneTexture.repeat.set(5,5);
  stoneTexture.colorSpace=THREE.SRGBColorSpace;
  mats.floor.map=stoneTexture;mats.floor.bumpMap=stoneTexture;mats.floor.bumpScale=.055;
  mats.floor.roughness=.34;mats.floor.needsUpdate=true;

  const premiumStone=new THREE.MeshStandardMaterial({map:stoneTexture,bumpMap:stoneTexture,bumpScale:.035,color:0xffffff,metalness:.18,roughness:.31});
  const darkGlass=new THREE.MeshPhysicalMaterial({color:0x17334b,metalness:.32,roughness:.12,transparent:true,opacity:.22,transmission:.22,thickness:.35,side:THREE.DoubleSide,depthWrite:false});
  const walnut=new THREE.MeshStandardMaterial({color:0x573c2b,metalness:.12,roughness:.46});
  const warmIvory=new THREE.MeshStandardMaterial({color:0xd9d0bd,metalness:.08,roughness:.62});
  const officeScreen=new THREE.MeshStandardMaterial({color:0x0b263c,emissive:0x0d6a9c,emissiveIntensity:1.05,metalness:.35,roughness:.18});
  const brass=new THREE.MeshStandardMaterial({color:0xb78a52,metalness:.92,roughness:.22});
  const makeRingDeck=(outer,inner,y)=>{
    const shape=new THREE.Shape();
    shape.absarc(0,0,outer,0,Math.PI*2,false);
    const hole=new THREE.Path();
    hole.absarc(0,0,inner,0,Math.PI*2,true);
    shape.holes.push(hole);
    const mesh=make(new THREE.ExtrudeGeometry(shape,{depth:.28,bevelEnabled:true,bevelSegments:2,steps:1,bevelSize:.09,bevelThickness:.06}),premiumStone,0,y,0);
    mesh.rotation.x=-Math.PI/2;
    return mesh;
  };
  const makeTube=(points,radius,material)=>{
    const curve=new THREE.CatmullRomCurve3(points);
    return make(new THREE.TubeGeometry(curve,Math.max(48,points.length*3),radius,8,false),material);
  };
  // Two real annular galleries preserve the dramatic open atrium void.
  makeRingDeck(25.15,17.4,4.35);
  makeRingDeck(25.15,17.4,10.05);
  [4.78,10.48].forEach(y=>{
    torus(24.65,.075,brass,0,y,0);
    torus(17.65,.045,mats.cyan,0,y+.04,0);
    for(let i=0;i<64;i++){
      const a=i/64*Math.PI*2,x=Math.sin(a)*24.6,z=Math.cos(a)*24.6;
      const post=box(.075,1.08,.075,brushedMetal,x,y+.55,z);post.rotation.y=-a;
      const glassPanel=box(2.35,.86,.045,darkGlass,x,y+.56,z);glassPanel.rotation.y=-a;
    }
  });
  // Executive offices and research suites, furnished with desks, task chairs and live display walls.
  const addSuite=(a,y,variant)=>{
    const group=new THREE.Group();
    const radius=21.15;
    group.position.set(Math.sin(a)*radius,y,Math.cos(a)*radius);
    group.rotation.y=-a;
    scene.add(group);
    const floor=box(5.15,.12,4.35,variant%2?walnut:premiumStone,0,.2,0,group);
    const rear=box(5.1,2.65,.12,mats.frame,0,1.52,-2.08,group);
    box(4.35,1.72,.055,darkGlass,0,1.55,-1.98,group);
    box(1.75,1.05,.08,officeScreen,0,1.8,-1.91,group);
    box(5.1,.12,.12,brass,0,2.88,-2.08,group);
    box(.12,2.5,4.15,brushedMetal,-2.52,1.45,0,group);
    box(.12,2.5,4.15,brushedMetal,2.52,1.45,0,group);
    box(2.45,.16,1.1,walnut,0,1.05,.1,group);
    box(2.25,.075,.94,brass,0,1.17,.1,group);
    box(1.45,.06,.65,mats.dark,0,1.27,.1,group);
    box(.12,.72,.12,brushedMetal,-.95,.68,-.18,group);
    box(.12,.72,.12,brushedMetal,.95,.68,-.18,group);
    const chair=make(new THREE.CylinderGeometry(.42,.48,.16,24),brass,0,.55,1.28,group);
    box(.78,.75,.2,upholstery,0,.98,1.48,group);
    box(.12,.72,.12,brushedMetal,-.31,.56,1.28,group);
    box(.12,.72,.12,brushedMetal,.31,.56,1.28,group);
    for(let n=0;n<3;n++){
      const lamp=make(new THREE.SphereGeometry(.07,10,8),warmLight,-1.85+n*1.85,2.7,-1.95,group);
    }
    const pendant=make(new THREE.CylinderGeometry(.08,.2,.08,20),warmLight,0,2.72,.1,group);
    return group;
  };
  const suiteCount=window.innerWidth<620?4:8;
  for(let level=0;level<2;level++){
    const y=level===0?4.55:10.25;
    for(let i=0;i<suiteCount;i++)addSuite(i*Math.PI*2/suiteCount+Math.PI/8,y,i+level*suiteCount);
  }
  // Twin sculptural staircases wind between the lower gallery and mezzanine.
  for(let side=0;side<2;side++){
    const phase=side*Math.PI;
    const railA=[],railB=[];
    const stairSteps=window.innerWidth<620?24:38;
    for(let step=0;step<stairSteps;step++){
      const t=step/(stairSteps-1),a=phase+t*Math.PI*1.42,r=13.2;
      const x=Math.sin(a)*r,z=Math.cos(a)*r,y=.55+t*3.75;
      const tread=box(1.45,.13,.72,premiumStone,x,y,z);
      tread.rotation.y=-a;
      const brassNose=box(1.42,.035,.07,brass,x,y+.08,z+.29);
      brassNose.rotation.y=-a;
      railA.push(new THREE.Vector3(Math.sin(a)*(r-.82),y+.92,Math.cos(a)*(r-.82)));
      railB.push(new THREE.Vector3(Math.sin(a)*(r+.82),y+.92,Math.cos(a)*(r+.82)));
    }
    makeTube(railA,.055,brass);makeTube(railB,.055,brass);
  }
  // Panoramic city beyond the curtain wall: layered towers, illuminated windows and distant skyline.
  const cityMaterials=[
    new THREE.MeshStandardMaterial({color:0x243b54,metalness:.55,roughness:.35,emissive:0x081b31,emissiveIntensity:.45}),
    new THREE.MeshStandardMaterial({color:0x3a4659,metalness:.48,roughness:.32,emissive:0x101a2b,emissiveIntensity:.42}),
    new THREE.MeshStandardMaterial({color:0x192f48,metalness:.64,roughness:.28,emissive:0x0b2740,emissiveIntensity:.62})
  ];
  const cityWindowMats=[new THREE.MeshBasicMaterial({color:0xffd69a}),new THREE.MeshBasicMaterial({color:0x6ecdf4}),new THREE.MeshBasicMaterial({color:0x9bafff})];
  const skylineCount=window.innerWidth<620?16:34;
  for(let i=0;i<skylineCount;i++){
    const a=i/skylineCount*Math.PI*2+(i%3)*.035;
    const radius=48+(i%6)*3.1,height=10+(i*17%22),width=2.2+(i%4)*.7,depth=2+(i%3)*.55;
    const x=Math.sin(a)*radius,z=Math.cos(a)*radius;
    const tower=box(width,height,depth,cityMaterials[i%3],x,height/2-1.5,z);
    tower.rotation.y=-a;
    for(let floor=0;floor<Math.floor(height/2.1);floor++){
      const windowStrip=box(width*.7,.055,.035,cityWindowMats[(i+floor)%3],x,floor*2.1+1,z);
      windowStrip.rotation.y=-a;
    }
    const crownLine=box(width*1.12,.12,depth*1.12,brass,x,height-1.5,z);
    crownLine.rotation.y=-a;
  }

  // Grand circular atrium floor and concentric architectural inlays.
  cylinder(25,25,.5,mats.floor,0,-.28,0,96);
  cylinder(23.8,23.8,.08,mats.dark,0,.02,0,96);
  torus(22.8,.055,mats.cyan,0,.1,0);
  torus(18.5,.045,mats.violet,0,.13,0);
  for(let i=0;i<48;i++){
    const a=i/48*Math.PI*2;
    const mark=box(.08,.025,1.3,mats.frame,Math.cos(a)*20,.1,Math.sin(a)*20);
    mark.rotation.y=-a;
  }

  // Panoramic curved glass curtain wall, structural mullions and skyline.
  const windowWall=make(new THREE.CylinderGeometry(27,27,13,96,1,true,0,Math.PI*2),mats.glass,0,7,0);
  windowWall.material.side=THREE.DoubleSide;
  cylinder(27.15,27.15,.22,mats.frame,0,13.55,0,96);
  cylinder(27.15,27.15,.18,mats.frame,0,.55,0,96);
  for(let i=0;i<48;i++){
    const a=i/48*Math.PI*2;
    const x=Math.sin(a)*26.95, z=Math.cos(a)*26.95;
    const mullion=box(.16,13,.22,mats.frame,x,7,z);
    mullion.rotation.y=a;
  }
  for(let i=0;i<40;i++){
    const a=i/40*Math.PI*2;
    const radius=34+(i%3)*1.8;
    const height=4+(i*7%11);
    const width=1.3+(i%4)*.42;
    const building=box(width,height,width*.8,cityMaterials[i%cityMaterials.length],Math.sin(a)*radius,height/2-1,Math.cos(a)*radius);
    building.rotation.y=-a;
    for(let w=0;w<3;w++){
      const strip=box(width*.7,.045,.025,mats.cyan,building.position.x,height*(w+1)/4-1,building.position.z);
      strip.rotation.y=-a;
    }
  }

  // Suspended ceiling ring, mezzanine balconies and glass railings.
  torus(25.5,.32,mats.frame,0,13.4,0);
  torus(24.7,.045,mats.cyan,0,13.48,0);
  cylinder(20,20,.32,mats.dark,0,8.2,0,96);
  torus(20,.09,mats.gold,0,8.38,0);
  torus(19.2,.045,mats.cyan,0,8.42,0);
  for(let i=0;i<32;i++){
    const a=i/32*Math.PI*2;
    const x=Math.sin(a)*19.8,z=Math.cos(a)*19.8;
    cylinder(.07,.07,1.25,mats.glass,x,8.85,z,8);
  }

  // Central command dais: stepped black stone, luminous brass rim and glass core.
  cylinder(8.1,8.7,.65,mats.dark,0,.55,0,96);
  cylinder(7.7,8.1,.18,mats.gold,0,.94,0,96);
  cylinder(6.7,7.1,.42,mats.floor,0,1.2,0,96);
  torus(7.2,.11,mats.gold,0,1.39,0);
  torus(6.3,.07,mats.cyan,0,1.46,0);
  cylinder(4.8,5.5,2.4,mats.glass,0,2.65,0,64);
  cylinder(3.9,4.6,.18,mats.cyan,0,3.9,0,64);
  cylinder(2.4,2.8,.7,mats.dark,0,4.32,0,64);
  torus(4.6,.065,mats.violet,0,4.0,0);
  torus(3.5,.055,mats.cyan,0,4.62,0);
  const core=make(new THREE.IcosahedronGeometry(1.35,2),new THREE.MeshPhysicalMaterial({
    color:0x65eaff,metalness:.22,roughness:.12,transparent:true,opacity:.78,
    emissive:0x0879d6,emissiveIntensity:2.4,transmission:.25,thickness:1
  }),0,5.6,0);
  const coreWire=make(new THREE.IcosahedronGeometry(1.75,1),new THREE.MeshBasicMaterial({color:0x76efff,wireframe:true,transparent:true,opacity:.42}),0,5.6,0);
  const coreGroup=new THREE.Group();
  scene.add(coreGroup);
  for(let i=0;i<3;i++){
    const ring=torus(2.1+i*.7,.025,i===1?mats.violet:mats.cyan,0,5.6+i*.24,0,Math.PI/2+i*.34,coreGroup);
    ring.rotation.z=i*.6;
  }

  // Four spokes, radial collaboration desks, console banks and chairs.
  const deskGroup=new THREE.Group();
  scene.add(deskGroup);
  for(let sector=0;sector<4;sector++){
    const angle=sector*Math.PI/2+Math.PI/4;
    const cx=Math.sin(angle)*13.2, cz=Math.cos(angle)*13.2;
    const group=new THREE.Group();
    group.position.set(cx,0,cz);
    group.rotation.y=-angle;
    deskGroup.add(group);
    box(6.2,.24,2.3,mats.dark,0,1.15,0,group);
    box(5.8,.08,1.95,mats.frame,0,1.31,0,group);
    for(let k=0;k<3;k++){
      const mx=-1.85+k*1.85;
      box(1.45,.95,.1,mats.screen,mx,2.0,-.65,group);
      box(1.5,.07,.12,mats.cyan,mx,2.49,-.65,group);
      box(.09,.5,.1,mats.frame,mx,1.55,-.65,group);
      box(.7,.06,.42,mats.frame,mx,1.46,-.15,group);
    }
    for(let k=0;k<4;k++){
      const sx=-2.2+(k%2)*4.4, sz=k<2?1.65:-1.55;
      cylinder(.42,.42,.18,mats.dark,sx,.68,sz,16,group);
      cylinder(.12,.12,.58,mats.frame,sx,.37,sz,12,group);
    }
  }


  // Four dedicated upper-level studios: visible rooms, glass partitions and workstations.
  // These are architectural spaces, not claims that the corresponding departments are staffed.
  const upperStudios = [
    {name:'INVESTIGACIÓN',color:0x55dff2,angle:Math.PI/4},
    {name:'ESTRATEGIA',color:0xb18aff,angle:3*Math.PI/4},
    {name:'PRODUCCIÓN',color:0x69e4b7,angle:5*Math.PI/4},
    {name:'INNOVACIÓN',color:0xffc978,angle:7*Math.PI/4}
  ];
  upperStudios.forEach((studio,index)=>{
    const a=studio.angle, radius=13.7, x=Math.sin(a)*radius, z=Math.cos(a)*radius;
    const room=new THREE.Group(); room.position.set(x,8.35,z); room.rotation.y=-a; scene.add(room);
    const accent=new THREE.MeshStandardMaterial({color:studio.color,emissive:studio.color,emissiveIntensity:1.15,metalness:.25,roughness:.3});
    box(6.2,.12,5.1,mats.dark,0,.12,0,room);
    box(5.9,.035,4.8,accent,0,.205,0,room);
    // Three glazed sides keep the atrium visually open while clearly defining each studio.
    box(6.0,2.25,.09,mats.glass,0,1.35,-2.48,room);
    box(.09,2.25,4.9,mats.glass,-2.98,1.35,0,room);
    box(.09,2.25,4.9,mats.glass,2.98,1.35,0,room);
    box(2.6,.18,1.05,mats.frame,0,.55,-.25,room);
    box(2.35,.07,.82,mats.screen,0,.68,-.25,room);
    for(let n=0;n<2;n++){
      box(.72,.72,.07,mats.screen,-.8+n*1.6,1.45,-1.7,room);
      box(.76,.035,.08,accent,-.8+n*1.6,1.84,-1.7,room);
    }
    const sign=box(2.45,.42,.08,mats.dark,0,2.25,-2.35,room);
    box(1.7,.045,.025,accent,0,2.26,-2.29,room);
    // Emissive studio accents provide the visual beacon without extra real-time lights.
  });

  // Tall architectural columns around the ring and suspended information panels.
  for(let i=0;i<16;i++){
    const a=i/16*Math.PI*2;
    const x=Math.sin(a)*21.5,z=Math.cos(a)*21.5;
    cylinder(.22,.32,13,mats.frame,x,6.7,z,12);
    cylinder(.27,.27,.12,mats.cyan,x,12.95,z,16);
  }
  const panels=[];
  for(let i=0;i<8;i++){
    const a=i/8*Math.PI*2;
    const panel=new THREE.Group();
    panel.position.set(Math.sin(a)*10.1,5.8,Math.cos(a)*10.1);
    panel.rotation.y=-a;
    scene.add(panel);
    box(2.5,1.35,.09,mats.dark,0,0,0,panel);
    box(2.25,1.08,.035,mats.screen,0,.02,.065,panel);
    for(let j=0;j<4;j++) box(1.55,.035,.02,j===0?mats.violet:mats.cyan,-.1,.34-j*.22,.09,panel);
    panels.push(panel);
  }

  // Interior lounge, sculptural seating and planted accents on the lower level.
  for(let i=0;i<6;i++){
    const a=i/6*Math.PI*2, x=Math.sin(a)*16.8,z=Math.cos(a)*16.8;
    box(2.6,.45,1.05,mats.white,x,.58,z);
    box(2.4,.15,.88,mats.cyan,x,.87,z);
    cylinder(.52,.52,.5,mats.dark,x-1.6,.28,z,20);
    cylinder(.52,.52,.5,mats.dark,x+1.6,.28,z,20);
    const plant=cylinder(.34,.48,.9,new THREE.MeshStandardMaterial({color:0x163b39,roughness:.8}),x,.72,z,12);
    plant.rotation.x=.08;
  }

  // Architectural realism pass: layered materials, real spatial hierarchy and furnished scale.
  // Large stone floor inlays break the toy-like single-surface appearance.
  for(let ring=0;ring<3;ring++){
    const radius=11.2+ring*3.1;
    torus(radius,.018,ring===1?mats.gold:brushedMetal,0,.17+ring*.012,0);
  }
  for(let i=0;i<32;i++){
    const a=i/32*Math.PI*2, r=15.3;
    const tile=box(2.65,.035,.075,i%4===0?mats.gold:brushedMetal,Math.sin(a)*r,.16,Math.cos(a)*r);
    tile.rotation.y=-a;
  }
  // Double-height window mullions, warm architectural reveals and fine ceiling ribs.
  for(let i=0;i<24;i++){
    const a=i/24*Math.PI*2, x=Math.sin(a)*26.72, z=Math.cos(a)*26.72;
    const rib=box(.34,12.7,.34,brushedMetal,x,7,z); rib.rotation.y=a;
    const reveal=box(.045,11.9,.05,glassEdge,x,7,z); reveal.rotation.y=a;
    const sill=box(1.7,.11,.34,paleStone,x,.8,z); sill.rotation.y=a;
  }
  // Sculpted ceiling coffers and suspended ring chandelier above REGI's core.
  torus(10.2,.18,brushedMetal,0,12.25,0);
  torus(9.55,.055,warmLight,0,12.42,0);
  torus(6.7,.12,brushedMetal,0,12.7,0);
  torus(6.25,.045,mats.cyan,0,12.83,0);
  for(let i=0;i<16;i++){
    const a=i/16*Math.PI*2, x=Math.sin(a)*8.1, z=Math.cos(a)*8.1;
    const pendant=make(new THREE.CylinderGeometry(.035,.035,1.15,8),brushedMetal,x,11.65,z);
    const lamp=make(new THREE.SphereGeometry(.16,12,10),warmLight,x,11.05,z);
    // Warm emissive fixtures avoid expensive per-pendant point lights.
  }
  // Premium executive seating clusters: curved lounge tables, armchairs and warm floor lamps.
  const loungeCount=window.innerWidth<620?4:7;
  for(let i=0;i<loungeCount;i++){
    const a=i/loungeCount*Math.PI*2, x=Math.sin(a)*17.2, z=Math.cos(a)*17.2;
    const table=cylinder(.82,.92,.16,marble,x,.72,z,40);
    torus(.78,.025,mats.gold,x,.82,z);
    for(let n=0;n<3;n++){
      const b=a+n*2.094, sx=x+Math.sin(b)*1.65, sz=z+Math.cos(b)*1.65;
      const chair=new THREE.Group();chair.position.set(sx,.48,sz);chair.rotation.y=-b;scene.add(chair);
      box(1.05,.22,.92,leather,0,0,0,chair);
      box(1.05,.72,.16,upholstery,0,.42,-.39,chair);
      box(.12,.52,.78,brushedMetal,-.43,.22,0,chair);
      box(.12,.52,.78,brushedMetal,.43,.22,0,chair);
    }
    const lampPole=make(new THREE.CylinderGeometry(.035,.055,2.4,10),brushedMetal,x+2.7,1.2,z);
    const lampShade=make(new THREE.CylinderGeometry(.25,.42,.3,24),warmLight,x+2.7,2.42,z);
  }
  // Living greenery with visible stems and leaves, replacing primitive column-like plants.
  const foliage=new THREE.MeshStandardMaterial({color:0x315e50,roughness:.86});
  const planterCount=window.innerWidth<620?4:7;
  const leavesPerPlanter=window.innerWidth<620?4:6;
  for(let i=0;i<planterCount;i++){
    const a=i/planterCount*Math.PI*2,x=Math.sin(a)*22.1,z=Math.cos(a)*22.1;
    cylinder(.48,.58,.72,marble,x,.48,z,24);
    for(let leaf=0;leaf<leavesPerPlanter;leaf++){
      const b=leaf/leavesPerPlanter*Math.PI*2;
      const stem=make(new THREE.CylinderGeometry(.018,.035,1.5,6),foliage,x,1.35,z);
      stem.rotation.z=Math.cos(b)*.48;stem.rotation.x=Math.sin(b)*.48;stem.rotation.y=b;
      const blade=make(new THREE.SphereGeometry(.16,8,6),foliage,x+Math.sin(b)*.62,1.95+Math.sin(leaf)*.18,z+Math.cos(b)*.62);
      blade.scale.set(.55,1.8,.38);blade.rotation.y=b;
    }
  }
  // Fine architectural signage and inset screens make the workspaces feel inhabited.
  const signage=[['RESEARCH',Math.PI/4],['STRATEGY',3*Math.PI/4],['STUDIO',5*Math.PI/4],['INNOVATION',7*Math.PI/4]];
  signage.forEach(([label,a])=>{
    const x=Math.sin(a)*13.7,z=Math.cos(a)*13.7;
    const plaque=box(2.7,.52,.1,mats.dark,x,10.85,z);plaque.rotation.y=-a;
    const line=box(2.25,.035,.035,mats.cyan,x,10.88,z);line.rotation.y=-a;
  });

  // Floating holographic route rings.
  const holo=[];
  for(let i=0;i<5;i++){
    const r=5.8+i*1.55;
    const ring=torus(r,.018,i%2?mats.violet:mats.cyan,0,6.8+i*.25,0,Math.PI/2);
    holo.push(ring);
  }


  // Cinematic architectural layer: illuminated ribs, suspended bridges and a crown canopy.
  const crown = new THREE.Group();
  scene.add(crown);
  for(let i=0;i<32;i++){
    const a=i/32*Math.PI*2;
    const x=Math.sin(a)*24.9,z=Math.cos(a)*24.9;
    const rib=box(.22,1.05,.42,mats.gold,x,13.95,z);
    rib.rotation.y=a;
    const beacon=cylinder(.12,.12,.08,mats.cyan,x,14.52,z,12);
    // The cyan beacon mesh is emissive; no extra point light is needed.
  }
  torus(23.8,.12,mats.gold,0,14.05,0);
  torus(22.9,.045,mats.cyan,0,14.16,0);
  // Four monumental light pylons frame the command atrium.
  for(let i=0;i<4;i++){
    const a=i*Math.PI/2+Math.PI/4;
    const x=Math.sin(a)*9.1,z=Math.cos(a)*9.1;
    const pylon=box(.42,9.2,.42,mats.frame,x,5.1,z);
    pylon.rotation.y=-a;
    box(.11,8.5,.1,mats.cyan,x,5.1,z);
    cylinder(.65,.65,.16,mats.gold,x,.35,z,32);
    cylinder(.48,.48,.12,mats.cyan,x,9.78,z,32);
  }
  // Floating orbital navigation arcs and suspended light bridges.
  for(let i=0;i<3;i++){
    const arc=make(new THREE.TorusGeometry(11.5+i*2.6,.035,10,160,Math.PI*1.35),i===1?mats.violet:mats.cyan,0,7.6+i*.55,0);
    arc.rotation.set(Math.PI/2,0,i*Math.PI/3);
  }
  for(let i=0;i<8;i++){
    const a=i/8*Math.PI*2;
    const x=Math.sin(a)*15.2,z=Math.cos(a)*15.2;
    const bridge=box(3.2,.16,.48,mats.frame,x,8.05,z);
    bridge.rotation.y=-a;
    box(2.8,.035,.08,mats.cyan,x,8.16,z);
  }
  // Micro-drones orbit the core as subtle animated points of activity.
  const drones=[];
  for(let i=0;i<6;i++){
    const g=new THREE.Group();
    const body=make(new THREE.SphereGeometry(.16,16,12),mats.white,0,0,0,g);
    const halo=torus(.28,.025,mats.cyan,0,0,0,Math.PI/2,g);
    scene.add(g);drones.push({group:g,phase:i*Math.PI/3,radius:8.6+(i%2)*1.5,height:7.2+(i%3)*.65});
  }
  // Keep drones visibly arranged around the core even when motion is reduced.
  drones.forEach(drone=>{
    drone.group.position.set(Math.sin(drone.phase)*drone.radius,drone.height,Math.cos(drone.phase)*drone.radius);
  });

  let width=0,height=0,lastWidth=-1,lastHeight=-1;
  function resize(){
    const rect=host.getBoundingClientRect();
    width=Math.max(1,rect.width); height=Math.max(1,rect.height);
    if (Math.abs(width-lastWidth)<1 && Math.abs(height-lastHeight)<1) return;
    lastWidth=width; lastHeight=height;
    camera.aspect=width/height; camera.updateProjectionMatrix();
    // Cap render resolution to avoid oversized GPU buffers on high-DPI screens.
    const dpr=Math.min(window.devicePixelRatio||1,width<620?0.85:1.05);
    renderer.setPixelRatio(dpr);
    renderer.setSize(width,height,false);
  }
  try{
    renderer=new THREE.WebGLRenderer({canvas,antialias:false,alpha:false,powerPreference:'low-power',failIfMajorPerformanceCaveat:false});
    renderer.outputColorSpace=THREE.SRGBColorSpace;
    // The architectural lighting is baked into materials; real-time soft shadows
    // were a major source of frame drops on integrated GPUs.
    renderer.shadowMap.enabled=false;
    renderer.physicallyCorrectLights=false;
    renderer.toneMapping=THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure=1.28;
    renderer.setClearColor(0x071226,1);
    controls=new OrbitControls(camera,canvas);
    controls.target.set(0,3.2,0);
    controls.enableDamping=true;
    controls.dampingFactor=.055;
    controls.enablePan=false;
    controls.minDistance=18;
    controls.maxDistance=42;
    controls.minPolarAngle=.48;
    controls.maxPolarAngle=1.38;
    controls.autoRotate=false;
    controls.autoRotateSpeed=.16;
    controls.update();

    // Cinematic floor presets with eased camera travel; OrbitControls remains user-operable.
    const floorViews={
      overview:{position:new THREE.Vector3(31,22,38),target:new THREE.Vector3(0,5.5,0),distance:50},
      ground:{position:new THREE.Vector3(17,9,22),target:new THREE.Vector3(0,3.2,0),distance:28},
      mezzanine:{position:new THREE.Vector3(24,16,29),target:new THREE.Vector3(0,8.1,0),distance:38},
      crown:{position:new THREE.Vector3(18,23,24),target:new THREE.Vector3(0,13.2,0),distance:35},
      research:{position:new THREE.Vector3(19,13,16),target:new THREE.Vector3(9.7,9.3,9.7),distance:22},
      strategy:{position:new THREE.Vector3(16,13,-19),target:new THREE.Vector3(9.7,9.3,-9.7),distance:22},
      production:{position:new THREE.Vector3(-19,13,-16),target:new THREE.Vector3(-9.7,9.3,-9.7),distance:22},
      innovation:{position:new THREE.Vector3(-16,13,19),target:new THREE.Vector3(-9.7,9.3,9.7),distance:22}
    };
    let cameraFlight=null;
    const selectFloor=(name)=>{
      const preset=floorViews[name];if(!preset)return;
      cameraFlight={from:camera.position.clone(),to:preset.position.clone(),targetFrom:controls.target.clone(),targetTo:preset.target.clone(),started:performance.now(),duration:1250};
      controls.autoRotate=false;
      document.querySelectorAll('[data-regi-floor]').forEach(button=>{
        const active=button.dataset.regiFloor===name;
        button.classList.toggle('is-active',active);
        button.setAttribute('aria-pressed',String(active));
      });
    };
    document.querySelectorAll('[data-regi-floor]').forEach(button=>{
      button.addEventListener('click',()=>selectFloor(button.dataset.regiFloor));
    });
    selectFloor('overview');

    resize();
    const resizeObserver=new ResizeObserver(resize);
    resizeObserver.observe(host);
    const render=(now=performance.now())=>{
      if(disposed||!frameActive)return;
      // Limit the live 3D scene to ~30 FPS: smoother on modest GPUs and laptops.
      if(now-lastFrameAt<33)return;
      lastFrameAt=now;
      controls.update();

      if(cameraFlight){
        const raw=Math.min(1,(performance.now()-cameraFlight.started)/cameraFlight.duration);
        const eased=raw<.5?4*raw*raw*raw:1-Math.pow(-2*raw+2,3)/2;
        camera.position.lerpVectors(cameraFlight.from,cameraFlight.to,eased);
        controls.target.lerpVectors(cameraFlight.targetFrom,cameraFlight.targetTo,eased);
        if(raw>=1)cameraFlight=null;
      }
      if(!reducedMotion){
        drones.forEach((drone,i)=>{
          const t=performance.now()*.00042+drone.phase;
          drone.group.position.set(Math.sin(t)*drone.radius,drone.height+Math.sin(t*2)*.35,Math.cos(t)*drone.radius);
          drone.group.rotation.y=t;
        });
        const t=performance.now()*.00035;
        core.rotation.y=t; coreWire.rotation.y=-t*.8; coreWire.rotation.x=t*.55;
        coreGroup.rotation.y=-t*.4;
        holo.forEach((r,i)=>{r.rotation.z=t*(i%2?-.12:.12);});
        panels.forEach((p,i)=>{p.position.y=5.8+Math.sin(t*2+i)*.12;});
      }
      renderer.render(scene,camera);
    };
    const observer=new IntersectionObserver(entries=>{
      frameActive=entries.some(e=>e.isIntersecting)&&!document.hidden;
      if(frameActive)renderer.setAnimationLoop(render);else renderer.setAnimationLoop(null);
    },{threshold:.04});
    observer.observe(host);
    // The tower lives in a tab hidden with display:none until the owner opens Sede 3D.
    // Re-measure and resume the render loop explicitly after that tab becomes visible.
    window.addEventListener('regi:sede-visible',()=>{
      if(disposed||document.hidden)return;
      resize();
      frameActive=true;
      renderer.setAnimationLoop(render);
    });
    document.addEventListener('visibilitychange',()=>{
      frameActive=!document.hidden&&host.getBoundingClientRect().bottom>0&&host.getBoundingClientRect().top<window.innerHeight;
      renderer.setAnimationLoop(frameActive?render:null);
    });
    host.classList.add('regi-3d-ready');
    if(status)status.textContent='3D INTERACTIVO · ACTIVO';
    canvas.addEventListener('webglcontextlost',event=>{
      event.preventDefault();frameActive=false;renderer.setAnimationLoop(null);
      if(status)status.textContent='3D · RECUPERANDO GPU';
    },false);
    canvas.addEventListener('webglcontextrestored',()=>{
      if(status)status.textContent='3D INTERACTIVO · ACTIVO';
      frameActive=true;renderer.setAnimationLoop(render);
    },false);
  }catch(error){
    console.warn('REGI Tower 3D no disponible; se mantiene la vista arquitectónica alternativa.',error);
    if(status)status.textContent='VISTA ARQUITECTÓNICA';
    if(renderer){renderer.dispose();}
    canvas.style.display='none';
  }
})();
