// Kreslení uvnitř domu jen skrz okna: z místnosti je okolí vidět pouze otvory v obvodové zdi, takže se to, co je za zdmi, vůbec nekreslí.
// Otvory a to, ze které místnosti jsou vidět, počítá zdroje/interier/pruhledy.py (modely/pruhledy.json).
// three.js vybírá věci podle zorného pole ve Frustum.intersectsObject/intersectsSphere. Uvnitř domu se k tomu přidá druhá podmínka: věc venku musí zasahovat do jehlanu z oka některým z otvorů.
const VYSKY={S:[-3,2.3],A:[2.3,5.3],B:[5.3,8.7],C:[8.7,11.65],D:[11.65,16]};
// Velké sítě domu a interiéru jsou sloučené přes všechna patra. Uvnitř se u nich proto střídají kratší seznamy trojúhelníků: jen patro, kde člověk je, schodiště a strany domu, na které je z místnosti vidět.
export function vytvorPruhledy(THREE,{scene,renderer,venku,zahrada,ulice,zap,cam,dvere}){
  const I={data:null,on:false,stin:false,vse:false,pocet:0},DUM=new THREE.Box3(new THREE.Vector3(-.3,-3,-1.3),new THREE.Vector3(8.8,15.5,10)),V3=THREE.Vector3;
  let M=[],O=[],bez=false,mist=null;const akt=[],oko=new V3(),fr=new THREE.Frustum(),m4=new THREE.Matrix4(),sp=new THREE.Sphere(),skryte=[],a=new V3(),b=new V3();
  I.nacti=D=>{O=D.otvory.map(([x0,y0,x1,y1,z],i)=>({bit:1<<i,z,r:[[x0,y0],[x1,y0],[x1,y1],[x0,y1]].map(q=>new V3(q[0],q[1],z)),s:new THREE.Sphere(new V3((x0+x1)/2,(y0+y1)/2,z),Math.hypot(x1-x0,y1-y0)/2+.1),p:[0,1,2,3].map(()=>new THREE.Plane())}));
    M=Object.entries(D.mistnosti).map(([k,m])=>({k,y:VYSKY[k[0]],r:m.r,v:m.sch?[-1,-1]:m.v,sch:!!m.sch,dv:null}));I.data=D;};
  // místnost, kde je oko; ve dveřích a na schodišti se počítá se všemi otvory
  const maska=p=>{const m=mist=M.find(m=>p.y>m.y[0]&&p.y<m.y[1]&&m.r.some(q=>p.x>q[0]&&p.x<q[2]&&p.z>q[1]&&p.z<q[3]));if(!m)return -1;m.dv??=dvere().filter(d=>!d.maly&&!d.gauc&&d.stred.y>m.y[0]&&d.stred.y<m.y[1]&&m.r.some(q=>d.stred.x>q[0]-.35&&d.stred.x<q[2]+.35&&d.stred.z>q[1]-.35&&d.stred.z<q[3]+.35));return m.v[m.dv.some(d=>d.t>0)?1:0];};   // zavřenými dveřmi vidět není
  const jehlan=s=>{for(const o of akt){if((s.center.z-o.z)*o.sm<-s.radius)continue;let v=true;for(const p of o.p)if(p.distanceToPoint(s.center)<-s.radius){v=false;break;}if(v)return true;}return false;};
  const uDomu=s=>s.radius<14&&DUM.containsPoint(s.center);
  function zacni(cam){I.on=false;if(!I.data||!zap())return;oko.setFromMatrixPosition(cam.matrixWorld);const uv=DUM.containsPoint(oko),bity=uv?maska(oko):-1;
    fr.setFromProjectionMatrix(m4.multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse),cam.coordinateSystem);akt.length=0;
    for(const o of O){if(!(o.bit&bity)||!fr.intersectsSphere(o.s))continue;const h=o.z-oko.z;if(Math.abs(h)<.45&&uv)return;o.sm=Math.sign(h);
      for(let i=0;i<4;i++){a.copy(o.r[i]).sub(oko);b.copy(o.r[(i+1)%4]).sub(oko);const p=o.p[i];p.normal.crossVectors(a,b).normalize();p.constant=-p.normal.dot(oko);if(p.distanceToPoint(o.s.center)<0)p.negate();}akt.push(o);}
    I.pocet=akt.length;I.on=true;const zah=akt.some(o=>o.z>4),ul=akt.some(o=>o.z<4),skryj=L=>{for(const g of L)if(g&&g.visible){g.visible=false;skryte.push(g);}};if(!zah&&!ul)skryj(venku());if(!zah)skryj(zahrada());if(!ul)skryj(ulice());}
  const konec=()=>{I.on=false;for(const g of skryte)g.visible=true;skryte.length=0;};
  const F=THREE.Frustum.prototype,io=F.intersectsObject,is=F.intersectsSphere;
  F.intersectsObject=function(o){if(!I.on||I.stin)return io.call(this,o);bez=true;const r=io.call(this,o);bez=false;if(!r)return false;
    if(o.isBatchedMesh)return true;   // sloučené sítě se vybírají po kusech níž
    if(o.boundingSphere!==undefined){if(!o.boundingSphere)return true;sp.copy(o.boundingSphere);}else{if(!o.geometry.boundingSphere)return true;sp.copy(o.geometry.boundingSphere);}sp.applyMatrix4(o.matrixWorld);return uDomu(sp)||jehlan(sp);};
  F.intersectsSphere=function(s){const r=is.call(this,s);return r&&I.on&&!I.stin&&!bez?uDomu(s)||jehlan(s):r;};
  const b0=scene.onBeforeRender,k0=scene.onAfterRender;let hl=0;   // vnořené kreslení (sondy uvnitř průchodu) nesmí stav pokazit
  scene.onBeforeRender=function(r,s,cam,rt){b0.call(this,r,s,cam,rt);if(!hl++)zacni(cam);};scene.onAfterRender=function(...q){if(!--hl)konec();k0.apply(this,q);};
  // ---- patra: každý vrchol ví, ve kterém je patře a na které straně domu; trojúhelník se kreslí, když do vybrané části zasahuje ----
  const PATRO=y=>y<2.25?0:y<5.32?1:y<8.75?2:y<11.68?3:4,S=[];let stav='';
  I.pripoj=o=>{const g=o.geometry;if(!g.index||o.isSkinnedMesh||o.isInstancedMesh||o.isBatchedMesh||o.userData.kusy||g.index.count<900||/~/.test(o.name)||o.userData.auto)return;o.updateWorldMatrix(true,false);
    const P=g.attributes.position,n=P.count,B=new Uint8Array(n),v=new V3();let y0=9,y1=0;for(let i=0;i<n;i++){v.fromBufferAttribute(P,i).applyMatrix4(o.matrixWorld);const l=PATRO(v.y),c=v.y>8.8;y0=Math.min(y0,l);y1=Math.max(y1,l);
      B[i]=l|(v.x<2.35&&v.z<3.15&&v.z>-.75?8:0)|(v.z<(c?-.3:.35)?16:0)|(v.z>(c?9.35:8.35)?32:0);}
    if(o.userData.lod===undefined&&!g.userData.lod)g.userData.lod=[g];o.userData.kusy={g,B,V:new Map()};const rc=o.raycast;o.raycast=function(a,b){const q=this.geometry;if(!q.userData.kus){rc.call(this,a,b);return;}this.geometry=g;rc.call(this,a,b);this.geometry=q;};S.push(o);};
  function vyrob(o,L,ul,zah,sch){const {g,B}=o.userData.kusy,X=g.index.array,n=X.length,ven=new X.constructor(n);let k=0;
    for(let i=0;i<n;i+=3){const a=B[X[i]],b=B[X[i+1]],c=B[X[i+2]],s=a|b|c,p=a&7,q=b&7,r=c&7,lo=p<q?p<r?p:r:q<r?q:r,hi=p>q?p>r?p:r:q>r?q:r;
      if(s&16&&!(ul||!(a&b&c&16)&&lo<=L&&hi>=L)||s&32&&!(zah||!(a&b&c&32)&&lo<=L&&hi>=L))continue;
      if(!(s&48)&&!(lo<=L&&hi>=L)&&!(a&b&c&8&&lo<=L+(sch?4:1)&&hi>=L-(sch?4:1)))continue;ven[k]=X[i];ven[k+1]=X[i+1];ven[k+2]=X[i+2];k+=3;}
    const m=new THREE.BufferGeometry();for(const j in g.attributes)m.setAttribute(j,g.attributes[j]);m.morphAttributes=g.morphAttributes;m.setIndex(new THREE.BufferAttribute(ven.slice(0,k),1));m.boundingBox=g.boundingBox;m.boundingSphere=g.boundingSphere;m.userData={lod:g.userData.lod,kus:1};return m;}
  const cele=()=>{for(const o of S)if(o.geometry.userData.kus)o.geometry=o.userData.kusy.g;};
  I.stav=()=>({stav,siti:S.length,jen:S.filter(o=>o.geometry.userData.kus).length,mist:mist&&mist.k,tri:S.reduce((a,o)=>a+o.geometry.index.count/3,0)|0,vse:S.reduce((a,o)=>a+o.userData.kusy.g.index.count/3,0)|0});
  // jednou za snímek podle polohy člověka
  I.patra=()=>{let k='';if(I.data&&zap()){oko.setFromMatrixPosition(cam.matrixWorld);const b=maska(oko),m=mist;if(m){let ul=0,zah=0;for(const o of O)if(o.bit&b)o.z>4?zah=1:ul=1;if(!m.sch)k=PATRO(oko.y)+'|'+ul+'|'+zah;}}
    if(k===stav){if(k)for(const o of S)if(!o.geometry.userData.kus&&o.geometry===o.userData.kusy.g)o.geometry=o.userData.kusy.V.get(k)||o.geometry;return;}stav=k;if(!k){cele();return;}
    const [L,ul,zah]=k.split('|').map(Number);for(const o of S){const V=o.userData.kusy.V;let g=V.get(k);if(!g)V.set(k,g=vyrob(o,L,ul,zah,false));if(o.geometry===o.userData.kusy.g||o.geometry.userData.kus)o.geometry=g;}};
  // stíny slunce se počítají pro celou scénu
  const sm=renderer.shadowMap,rs=sm.render;sm.render=function(...q){if(!sm.autoUpdate&&!sm.needsUpdate){rs.apply(this,q);return;}I.stin=true;const L=skryte.slice(),k=stav;for(const g of L)g.visible=true;if(k)cele();rs.apply(this,q);if(k)I.patra();for(const g of L)g.visible=false;I.stin=false;};
  return I;}
