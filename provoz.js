// Život na ulici: chodci na chodnících a v parku, pán se psem na vodítku a projíždějící auta.
// Trasy jsou v modely/provoz.json (zdroje/scripts/provoz.py), postavy v modely/lide/ (zdroje/scripts/clovek.py), pes v modely/pes.bin (zdroje/scripts/pes.py).
// Auta používají stejné modely jako zaparkovaná. Všichni se vyhýbají sobě i procházejícímu se návštěvníkovi, auta dávají přednost na přechodech.
import {clone} from 'three/addons/utils/SkeletonUtils.js';
import {stinZem} from './postavy.js';
import {vytvorKocky} from './kocky.js';
export function vytvorProvoz(THREE,{lod=null,data,lide,pes,modely,barvy,slunce,jenDen,klid=false,mobil=false}){
  const grp=new THREE.Group();grp.name='provoz';const V3=THREE.Vector3,mez=(v,a,b)=>Math.min(b,Math.max(a,v)),nah=(a,b)=>a+Math.random()*(b-a),uhel=a=>Math.atan2(Math.sin(a),Math.cos(a));
  const {stin}=stinZem(THREE,slunce),F=new THREE.Frustum(),PM=new THREE.Matrix4(),KA=new V3(),v0=new V3(),v1=new V3();
  const vidi=(x,y,z,r)=>F.intersectsSphere({center:v0.set(x,y+1,z),radius:r});
  const body=P=>{const D=[0];for(let i=1;i<P.length;i++)D.push(D[i-1]+Math.hypot(P[i][0]-P[i-1][0],P[i][2]-P[i-1][2]));return D;};
  // bod na lomené čáře ve vzdálenosti s: [x, y, z, směr x, směr z]
  function bod(P,D,s){let a=0,b=D.length-1;s=mez(s,0,D[b]);while(b-a>1){const m=(a+b)>>1;if(D[m]<=s)a=m;else b=m;}const l=D[b]-D[a]||1,f=(s-D[a])/l,p=P[a],q=P[b];return [p[0]+(q[0]-p[0])*f,p[1]+(q[1]-p[1])*f,p[2]+(q[2]-p[2])*f,(q[0]-p[0])/l,(q[2]-p[2])/l];}

  // ---- chodci ----
  const CH=data.chodniky.map(e=>({...e,D:body(e.c)})),UZ={};CH.forEach((e,i)=>{e.L=e.D[e.D.length-1];(UZ[e.a]??=[]).push(i);(UZ[e.b]??=[]).push(i);});
  const LI=[],AU=[];
  function chodec(jm,ton,rych){const g=lide[jm];if(!g)return null;const o=clone(g.scene),mix=new THREE.AnimationMixer(o),A={},ST=[],tv={value:new THREE.Color(...ton)};
    o.traverse(q=>{if(!q.isMesh)return;q.name='clovek_ulice';q.frustumCulled=false;q.castShadow=false;q.receiveShadow=true;q.raycast=()=>{};const m=q.material=q.material.clone();m.emissive.set(0xffffff);m.emissiveMap=m.map;m.emissiveIntensity=.05;jenDen(m);
      m.onBeforeCompile=s=>{s.uniforms.uLat=tv;s.fragmentShader='uniform vec3 uLat;\n'+s.fragmentShader.replace('#include <map_fragment>','#include <map_fragment>\ndiffuseColor.rgb*=mix(vec3(1.),uLat,step(.5,vMapUv.x)*step(vMapUv.y,.5));');};m.customProgramCacheKey=()=>'chodec';ST.push(q);});
    const stiny=ST.map(q=>stin(q,q.parent));for(const a of g.animations){const c=A[a.name]=mix.clipAction(a);c.play();c.setEffectiveWeight(0);c.time=Math.random()*a.duration;}
    const ch=(g.scene.userData.rychlosti||{}).chuze||1;grp.add(o);const p={o,telo:ST,vid:false,mix,A,ch,stiny,jm,vm:rych||ch*nah(1.0,1.18),v:0,x:0,y:0,z:0,h:0,e:0,sm:1,s:0,dalsi:null,off:0,offC:nah(.3,.9),stoj:0,w:1,teple:/pan2|pan3|pani3/.test(jm),ruka:null,pes:null,i:LI.length};o.traverse(q=>{if(q.name==='k_wrist_L')p.ruka=q;});LI.push(p);return p;}
  const bodE=(k,sm,s)=>{const e=CH[k],b=bod(e.c,e.D,sm>0?s:e.L-s);if(sm<0){b[3]=-b[3];b[4]=-b[4];}return b;};
  function vyber(p){const e=CH[p.e],u=p.sm>0?e.b:e.a,K=UZ[u].filter(k=>k!==p.e);if(!K.length)return [p.e,-p.sm];const w=K.map(k=>{const q=CH[k];if(q.p)return e.p?.05:.5;const b=bodE(k,q.a===u?1:-1,1),a=bodE(p.e,p.sm,e.L);return .35+1.2*Math.max(0,a[3]*b[3]+a[4]*b[4]);});let r=Math.random()*w.reduce((a,b)=>a+b,0),i=0;while((r-=w[i])>0&&i<K.length-1)i++;return [K[i],CH[K[i]].a===u?1:-1];}
  function umistiCh(p,zac){for(let t=0;t<60;t++){let r=Math.random()*CH.reduce((a,e)=>a+(e.p?0:e.L),0),k=0;while(CH[k].p||(r-=CH[k].L)>0)k++;k=Math.min(k,CH.length-1);const s=Math.random()*CH[k].L,b=bodE(k,1,s),dc=Math.hypot(b[0]-KA.x,b[2]-KA.z),dd=Math.hypot(b[0]-4,b[2]+6);
      if(t<50&&(zac?dd>(p.i<4?45:110):dd>170||dc<28||dc>135||dc<75&&vidi(b[0],b[1],b[2],1.5)))continue;if(LI.some(q=>q!==p&&Math.hypot(q.x-b[0],q.z-b[2])<3))continue;
      p.e=k;p.sm=Math.random()<.5?1:-1;p.s=p.sm>0?s:CH[k].L-s;p.x=b[0];p.y=b[1];p.z=b[2];p.h=Math.atan2(b[3]*p.sm,b[4]*p.sm);p.dalsi=null;p.v=0;p.stoj=0;if(p.pes)kPanovi(p);return;}}
  function kPanovi(p){const c=p.pes;c.x=p.x+Math.cos(p.h)*.45+Math.sin(p.h)*.8;c.z=p.z-Math.sin(p.h)*.45+Math.cos(p.h)*.8;c.h=p.h;c.vr=p.v;c.cich=0;c.cichT=Math.max(c.cichT||0,5);}
  const autoBlizko=(x,z)=>{for(const a of AU){if(!a.jede)continue;const dx=x-a.x,dz=z-a.z,d=Math.hypot(dx,dz),k=(dx*a.dx+dz*a.dz)/(d||1);if(d<4||a.v>.8&&k>.35&&d<6+a.v*3.2)return true;}return false;};
  function krokCh(p,dt,nav){const e=CH[p.e];if(!p.dalsi)p.dalsi=vyber(p);const zb=e.L-p.s,D=CH[p.dalsi[0]];let vc=p.vm;
    if(D.p&&!e.p&&zb<1.1&&autoBlizko(...(b=>[b[0],b[2]])(bod(D.c,D.D,D.L/2))))vc=0;                 // před přechodem počkat na auto
    if(p.stoj>0){p.stoj-=dt;vc=0;}
    // vpravo podle šířky chodníku; kolem protijdoucích a stojících se uhne
    let cil=(e.p?.15:e.s)*p.offC;const fx=Math.sin(p.h),fz=Math.cos(p.h);
    p.zas=vc>0&&p.v<.4?(p.zas||0)+dt:0;if(p.zas>2.5){p.ign=4;p.zas=0;}p.ign=(p.ign||0)-dt;const uhni=(x,z,vv,r)=>{const dx=x-p.x,dz=z-p.z,d=Math.hypot(dx,dz);if(d>4.6||d<.01)return;const k=(dx*fx+dz*fz)/d,bok=-dx*fz+dz*fx;if(k<.25)return;if(Math.abs(bok)<r){if(vv<.25)cil=bok>.04?-Math.max(e.s,.42):Math.max(e.s,.5);if(Math.abs(bok)>.4||p.ign>0)return;if(d<.95)vc=Math.min(vc,vv<.2?.12:vv*.9);else if(d<1.7&&vv>.2)vc=Math.min(vc,vv);}};
    for(const q of LI)if(q!==p&&q.vid){if(q.i<p.i&&Math.hypot(q.x-p.x,q.z-p.z)<.75&&Math.cos(q.h-p.h)>.5&&q.v>.3)vc=Math.min(vc,q.v*.55);uhni(q.x,q.z,(Math.sin(q.h)*fx+Math.cos(q.h)*fz)>0?q.v:0,.55);}if(nav)uhni(nav[0],nav[1],0,.7);if(PREK)for(const q of PREK)uhni(q[0],q[1],0,1.25);
    p.off+=mez(cil-p.off,-.7*dt,.7*dt);
    const pred=.75+.35*p.v;let b;if(p.s+pred<=e.L)b=bodE(p.e,p.sm,p.s+pred);else b=bodE(p.dalsi[0],p.dalsi[1],Math.min(D.L,p.s+pred-e.L));
    const tx=b[0]-b[4]*p.off,tz=b[2]+b[3]*p.off,dh=uhel(Math.atan2(tx-p.x,tz-p.z)-p.h),ot=p.v>.05||vc>0?2.4:0;p.h+=mez(dh,-ot*dt,ot*dt);
    p.v+=mez(vc*Math.max(.2,Math.cos(mez(dh,-1.4,1.4)))-p.v,-2.6*dt,1.3*dt);p.x+=Math.sin(p.h)*p.v*dt;p.z+=Math.cos(p.h)*p.v*dt;
    const t=bodE(p.e,p.sm,p.s);p.s+=Math.max(0,(p.x-t[0])*t[3]+(p.z-t[2])*t[4]);const y=bodE(p.e,p.sm,p.s)[1];p.y+=(y-p.y)*Math.min(1,dt*8);const ke=bodE(p.e,p.sm,e.L),zn=bodE(p.dalsi[0],p.dalsi[1],0),ostre=ke[3]*zn[3]+ke[4]*zn[4]<.35;if(p.s>=e.L-(ostre?Math.min(pred+.1,e.L*.5):.02)){p.s=Math.max(0,p.s-e.L);[p.e,p.sm]=p.dalsi;p.dalsi=null;}}
  function kresliCh(p,dt,den,noc,d){const k=mez(p.v/(p.ch*.45),0,1);p.w+=(k-p.w)*Math.min(1,dt*7);p.A.chuze.setEffectiveWeight(p.w);if(p.A.postoj)p.A.postoj.setEffectiveWeight(1-p.w);p.A.chuze.setEffectiveTimeScale(mez(p.v/p.ch,.5,1.6));p.mix.update(dt);
    p.o.position.set(p.x,p.y,p.z);p.o.rotation.y=p.h;for(const s of p.stiny){s.misto(p.x,p.y,p.z);s.tick(den,d);}}

  // ---- pes na vodítku ----
  let psi=null,VOD=null;const vA=new V3(),vB=new V3(),vQ=new THREE.Quaternion(),vS=new V3(),vM=new THREE.Matrix4(),vY=new V3(0,1,0),SEG=9;
  function psa(p,b){if(!pes)return;psi=psi||vytvorKocky(THREE,{lod,data:pes,vyska:()=>0,pes:true,srst:8,jenDen,klid});if(!psi.grp.parent)grp.add(psi.grp);
    const c=psi.novy(b,0,0,0,1.9);c.co='stoj';c.w={stoj:1,sed:0,lez:0,myti:0,protah:0};c.stranaO=1;c.pan=p;c.cich=0;c.cichT=nah(9,20);c.stin=stin(c.M[0],c.o);p.pes=c;
    const krk=c.B.find(q=>q.name==='krk'),ob=new THREE.Mesh(new THREE.TorusGeometry(.0435,.0045,8,28),new THREE.MeshStandardMaterial({color:0x7a1f1a,roughness:.6}));ob.rotation.x=1.05;ob.position.set(0,.014,.010);ob.raycast=()=>{};krk.add(ob);c.obojek=ob;
    VOD=new THREE.InstancedMesh(new THREE.CylinderGeometry(.0042,.0042,1,6),new THREE.MeshStandardMaterial({color:0x7a1f1a,roughness:.7}),SEG);VOD.frustumCulled=false;VOD.raycast=()=>{};VOD.name='voditko';grp.add(VOD);}
  function psiTick(p,dt,den,d,T){const c=p.pes,fx=Math.sin(p.h),fz=Math.cos(p.h),lx=fz,lz=-fx;
    if((c.cichT-=dt)<0){if(c.cich){c.cich=0;c.cichT=nah(14,34);}else if(p.v>.5&&!CH[p.e].p){c.cich=1;c.cichT=nah(3.5,7);p.stoj=c.cichT+.4;c.cx=p.x+fx*1.0+lx*nah(.35,.6);c.cz=p.z+fz*1.0+lz*nah(.35,.6);}}
    const tx=c.cich?c.cx:p.x+fx*.8+lx*.45,tz=c.cich?c.cz:p.z+fz*.8+lz*.45,ex=tx-c.x,ez=tz-c.z,ed=Math.hypot(ex,ez),pod=ex*Math.sin(c.h)+ez*Math.cos(c.h);
    const ax=tx+fx*.7-c.x,az=tz+fz*.7-c.z,dh=uhel((c.cich?(ed>.12?Math.atan2(ex,ez):c.h):Math.atan2(ax,az))-c.h);c.h+=mez(dh,-2.8*dt,2.8*dt);let vc=c.cich?mez(ed*1.6,0,.8)*(ed>.12?1:0):mez(p.v+pod*1.3,0,2.4);if(!c.cich&&p.v<.08&&ed<.35)vc=0;c.vr=(c.vr||0)+mez(vc-(c.vr||0),-3.2*dt,2.2*dt);
    c.x+=Math.sin(c.h)*c.vr*dt;c.z+=Math.cos(c.h)*c.vr*dt;c.v=c.vr/c.mer;c.faze=(c.faze+c.vr*dt/(c.mer*(.27+.30*mez((c.v-.8)/1.2,0,1))))%1;
    const dol=c.cich&&ed<.4?1:0;c.krkD=(c.krkD||0)+((dol?.95:0)-(c.krkD||0))*Math.min(1,dt*3.5);c.dolu=c.krkD*.35+(dol?.06*Math.sin(T*9):0);c.kk+=((dol?.35*Math.sin(T*1.3):.18*Math.sin(T*.4))-c.kk)*Math.min(1,dt*3);psi.poza(c,T);
    c.o.position.set(c.x,p.y,c.z);c.o.rotation.set(0,c.h,0);c.stin.misto(c.x,p.y,c.z);c.stin.tick(den,d);psi.uroven(c,d);const n=d<3?8:d<7?5:d<14?2:1;c.M.forEach((m,k)=>m.visible=k===0||(n>=8||k%Math.max(1,Math.round(8/n))===0));
    if(VOD&&p.ruka){p.ruka.getWorldPosition(vA);vA.y-=.06;c.obojek.getWorldPosition(vB);vB.y+=.075;const pr=.05+.05*mez(1.3-vA.distanceTo(vB),0,1);let px=vA.x,py=vA.y,pz=vA.z;for(let i=1;i<=SEG;i++){const t=i/SEG,x=vA.x+(vB.x-vA.x)*t,z=vA.z+(vB.z-vA.z)*t,y=Math.max(p.y+.012,vA.y+(vB.y-vA.y)*t-pr*4*t*(1-t));v1.set(x-px,y-py,z-pz);const l=v1.length()||.001;vQ.setFromUnitVectors(vY,v1.divideScalar(l));vM.compose(v0.set((x+px)/2,(y+py)/2,(z+pz)/2),vQ,vS.set(1,l*1.03,1));VOD.setMatrixAt(i-1,vM);px=x;py=y;pz=z;}VOD.instanceMatrix.needsUpdate=true;}}

  // ---- auta ----
  const SI=data.silnice,SU={};SI.forEach((e,i)=>{(SU[e.a]??=[]).push(i);(SU[e.b]??=[]).push(i);});
  const kon=Object.keys(SU).filter(u=>SU[u].length===1&&(q=>Math.hypot(q[0]-4,q[2])>125)((e=>e.a==u?e.l[0]:e.l[e.l.length-1])(SI[SU[u][0]]))),TR=[];
  for(const z of kon)(function jdi(u,ces,byl){for(const k of SU[u]){if(ces.some(c=>c[0]===k))continue;const e=SI[k],sm=String(e.a)===String(u)?1:-1,c=String(sm>0?e.b:e.a);if(byl.has(c))continue;const n=[...ces,[k,sm]];if(kon.includes(c)){TR.push(n);continue;}jdi(c,n,new Set([...byl,c]));}})(z,[],new Set([z]));
  // jízdní dráha: pravé pruhy jednotlivých úseků, v křižovatkách plynulý oblouk
  function draha(ces){const C=[];ces.forEach(([k,sm],i)=>{const e=SI[k];let P=(sm>0?e.r:e.l.slice().reverse()).map(q=>[...q]);const D=body(P),L=D[D.length-1],a=i?Math.min(7,L*.32):0,b=i<ces.length-1?Math.min(7,L*.32):0;const n=Math.max(2,Math.round((L-a-b)/2.5)),R=[];for(let j=0;j<=n;j++)R.push(bod(P,D,a+(L-a-b)*j/n).slice(0,5));
      if(C.length){const p=C[C.length-1],q=R[0],d=Math.hypot(q[0]-p[0],q[2]-p[2])*.42;for(let j=1;j<8;j++){const t=j/8,u=1-t,x=(a0,a1,a2,a3)=>u*u*u*a0+3*u*u*t*a1+3*u*t*t*a2+t*t*t*a3;C.push([x(p[0],p[0]+p[3]*d,q[0]-q[3]*d,q[0]),p[1]*u+q[1]*t,x(p[2],p[2]+p[4]*d,q[2]-q[4]*d,q[2]),0,0]);}}C.push(...R);});
    let P=C.map(q=>[q[0],q[1],q[2]]);for(let k=0;k<3;k++)P=P.map((q,i)=>i&&i<P.length-1?[0,1,2].map(j=>(P[i-1][j]+2*q[j]+P[i+1][j])/4):q);let D=body(P);const L=D[D.length-1],R=[],n=Math.floor(L);for(let i=0;i<=n;i++)R.push(bod(P,D,i).slice(0,3));D=body(R);
    const V=R.map((q,i)=>{const a=R[Math.max(0,i-3)],b=R[Math.min(n,i+3)],h1=Math.atan2(q[0]-a[0],q[2]-a[2]),h2=Math.atan2(b[0]-q[0],b[2]-q[2]),k=i>2&&i<n-2?Math.abs(uhel(h2-h1))/3:0;return Math.min(9.6,Math.sqrt(1.7/Math.max(k,.004)));});for(let i=n-1;i>=0;i--)V[i]=Math.min(V[i],Math.sqrt(V[i+1]**2+2*1.5));
    return {P:R,D,L:D[n],V,dum:R.some(q=>Math.hypot(q[0]-4,q[2]+10)<12)};}
  const DR=TR.map(draha).filter(d=>d.L>130);
  // světla a tma pod autem: malované skvrny
  const skvrna=(w,h,f)=>{const c=document.createElement('canvas');c.width=w;c.height=h;const g=c.getContext('2d'),d=g.createImageData(w,h);for(let y=0;y<h;y++)for(let x=0;x<w;x++){const v=mez(f((x+.5)/w*2-1,(y+.5)/h*2-1),0,1),i=(y*w+x)*4;d.data[i]=d.data[i+1]=d.data[i+2]=255;d.data[i+3]=v*255;}g.putImageData(d,0,0);return new THREE.CanvasTexture(c);};
  const hl=(a,b,x)=>{const t=mez((x-a)/(b-a),0,1);return t*t*(3-2*t);};
  const tPod=skvrna(128,64,(x,y)=>hl(1,.72,Math.abs(x))*hl(1,.62,Math.abs(y))),tSvit=skvrna(128,64,(x,y)=>{const t=(x+1)/2,s=.20+.62*t;return hl(0,.10,t)*(1-hl(.25,1,t))*Math.exp(-2.2*((Math.abs(y)-.16*(1-t))/s)**2);}),tBod=skvrna(64,64,(x,y)=>{const r=Math.hypot(x,y);return Math.exp(-r*r*22)+.28*Math.exp(-r*r*5)*hl(1,.6,r);});
  const mPod=new THREE.MeshBasicMaterial({color:0x000000,map:tPod,transparent:true,opacity:.55,depthWrite:false,polygonOffset:true,polygonOffsetFactor:-2,polygonOffsetUnits:-4}),mSvit=new THREE.MeshBasicMaterial({color:0xfff0d6,map:tSvit,transparent:true,opacity:0,depthWrite:false,blending:THREE.AdditiveBlending,polygonOffset:true,polygonOffsetFactor:-3,polygonOffsetUnits:-6});
  const gPod=new THREE.PlaneGeometry(5.3,2.5).rotateX(-Math.PI/2),gSvit=new THREE.PlaneGeometry(17,8).rotateX(-Math.PI/2),KOLA=new WeakMap();
  // středy kol z obrysu pneumatik
  function kola(ims){let r=KOLA.get(ims);if(r)return r;const P=[];for(const im of ims){const a=im.geometry.attributes.position;for(let i=0;i<a.count;i++)if(a.getY(i)<.72&&Math.abs(a.getZ(i))>.62)P.push([im.material.name,a.getX(i),a.getY(i)]);}
    const dole=P.filter(p=>p[2]<.03),m=dole.length?dole[0][0]:'',st=k=>{const x=dole.filter(p=>p[1]*k>0).map(p=>p[1]),g=x.length?(Math.min(...x)+Math.max(...x))/2:1.4*k;const q=P.filter(p=>p[0]===m&&Math.abs(p[1]-g)<.42&&Math.hypot(p[1]-g,p[2]-.33)<.37&&Math.hypot(p[1]-g,p[2]-.33)>.27);return q.length>5?(Math.min(...q.map(p=>p[1]))+Math.max(...q.map(p=>p[1])))/2:g;};r=[st(1),st(-1)];KOLA.set(ims,r);return r;}
  // jedna síť celého auta pro stín
  const TVAR=new WeakMap();function tvar(ims){if(ims.length<2)return ims[0].geometry;let g=TVAR.get(ims);if(g)return g;let nv=0,ni=0;for(const m of ims){nv+=m.geometry.attributes.position.count;ni+=m.geometry.index?m.geometry.index.count:m.geometry.attributes.position.count;}const P=new Float32Array(nv*3),I=new Uint32Array(ni);let v=0,o=0;for(const m of ims){const a=m.geometry.attributes.position,x=m.geometry.index,n=x?x.count:a.count;for(let i=0;i<n;i++)I[o++]=v+(x?x.getX(i):i);for(let i=0;i<a.count;i++,v++){P[v*3]=a.getX(i);P[v*3+1]=a.getY(i);P[v*3+2]=a.getZ(i);}}g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(P,3));g.setIndex(new THREE.BufferAttribute(I,1));TVAR.set(ims,g);return g;}
  function auto(jm,ci){const o=new THREE.Group(),a={o,jm,ci,uroven:{},v:0,s:0,tw:{value:0},jede:false,ceka:0,x:0,y:0,z:0,dx:1,dz:0,i:AU.length,stani:0,bran:new THREE.Color(.55,.01,.005)};o.name='auto_jede';
    a.pod=new THREE.Mesh(gPod,mPod);a.pod.position.y=.025;a.pod.renderOrder=1;a.svit=new THREE.Mesh(gSvit,mSvit);a.svit.position.set(10.4,.03,0);a.svit.renderOrder=3;
    a.sv=[];for(const [x,y,z,c,r] of [[2.34,.69,.66,0xfff4e0,.62],[2.34,.69,-.66,0xfff4e0,.62],[-2.42,.86,.66,0xff1808,.40],[-2.42,.86,-.66,0xff1808,.40]]){const m=new THREE.SpriteMaterial({map:tBod,color:c,transparent:true,opacity:0,depthWrite:false,blending:THREE.AdditiveBlending}),s=new THREE.Sprite(m);s.position.set(x,y,z);s.scale.setScalar(r);s.userData.sm=Math.sign(x);a.sv.push(s);o.add(s);}
    for(const q of [a.pod,a.svit,...a.sv])q.raycast=()=>{};o.add(a.pod,a.svit);o.visible=false;grp.add(o);AU.push(a);return a;}
  function uroven(a,n){const md=modely()[a.jm];if(!md)return null;while(n!=='min'&&!(md[n]&&md[n].length))n=n==='hi'?'lo':'min';if(!md[n]||!md[n].length)return null;if(!a.uroven[n]){const g=new THREE.Group(),K=n==='min'?null:kola(md[n]);
      for(const im of md[n]){const m=im.material.clone();m.userData={};if(m.name==='p_lak'||n==='min')m.color.setRGB(...barvy[a.ci]);if(m.transparent)m.depthWrite=false;
        if(K&&!/lak|sklo/.test(m.name)){m.onBeforeCompile=s=>{s.uniforms.uKo={value:new THREE.Vector2(...K)};s.uniforms.uTo=a.tw;s.vertexShader='uniform vec2 uKo;uniform float uTo;\n'+s.vertexShader.replace('#include <beginnormal_vertex>',`#include <beginnormal_vertex>
vec2 kC=vec2(position.x>0.?uKo.x:uKo.y,.33),kR=position.xy-kC;float kJe=step(length(kR),.262)*step(.60,abs(position.z)),kCo=cos(uTo),kSi=sin(uTo);mat2 kM=mat2(kCo,-kSi,kSi,kCo);if(kJe>.5)objectNormal.xy=kM*objectNormal.xy;`).replace('#include <begin_vertex>','#include <begin_vertex>\nif(kJe>.5)transformed.xy=kC+kM*kR;');};m.customProgramCacheKey=()=>'kolo';}
        const q=new THREE.Mesh(im.geometry,m);q.name='auto_jede';q.castShadow=false;q.receiveShadow=true;q.raycast=()=>{};g.add(q);}
      a.uroven[n]=g;a.o.add(g);if(n!=='hi'&&!(a.stiny??={})[n])a.stiny[n]=stin(g.children[0],a.o,tvar(md[n]));}
    const sn=n==='hi'?'lo':n;for(const k in a.stiny)a.stiny[k].o.visible=k===sn;a.stin=a.stiny[sn]||Object.values(a.stiny)[0];
    for(const k in a.uroven)a.uroven[k].visible=k===n;return a.uroven[n];}
  function vyjed(a,zac){const w=DR.map(d=>d.dum?3:1);for(let t=0;t<12;t++){let r=Math.random()*w.reduce((x,y)=>x+y,0),k=0;while((r-=w[k])>0&&k<DR.length-1)k++;const d=DR[k];if(!d)return;const s=zac?nah(8,d.L-8):3.2,b=bod(d.P,d.D,s),dc=Math.hypot(b[0]-KA.x,b[2]-KA.z);if(!zac&&dc<160&&vidi(b[0],b[1],b[2],4)&&dc<60)continue;if(AU.some(q=>q!==a&&q.jede&&Math.hypot(q.x-b[0],q.z-b[2])<11))continue;
      a.d=d;a.s=s;a.v=d.V[Math.floor(s)]*.8;a.jede=true;a.stani=0;pozice(a);return;}a.ceka=nah(2,6);}
  function pozice(a){const d=a.d,p=bod(d.P,d.D,a.s+1.38),q=bod(d.P,d.D,a.s-1.38);let hx=p[0]-q[0],hz=p[2]-q[2];const l=Math.hypot(hx,hz)||1;hx/=l;hz/=l;a.dx=hx;a.dz=hz;a.x=(p[0]+q[0])/2;a.z=(p[2]+q[2])/2;a.y=(p[1]+q[1])/2;const sk=Math.atan2(p[1]-q[1],l);a.o.position.set(a.x,a.y,a.z);a.o.rotation.set(0,Math.atan2(-hz,hx),sk,'YZX');a.n=(a.n||new V3()).set(-hx*Math.sin(sk),Math.cos(sk),-hz*Math.sin(sk));if(a.stin)a.stin.misto(a.x,a.y+.01,a.z,a.n);}
  // Pás ulice zabraný přeparkováním: auto, které před ním stihne pohodlně zastavit, zastaví a počká; ostatní ho nejdřív projedou (#314)
  let ZON=null;const usek=d=>{if(d.zo===undefined){let a=-1,b=-1;const [x0,x1,z0,z1]=ZON;for(let s=0;s<=d.L;s+=.5){const q=bod(d.P,d.D,s);if(q[0]>x0&&q[0]<x1&&q[2]>z0&&q[2]<z1){if(a<0)a=s;b=s;}}d.zo=a<0?null:[a,b];}return d.zo;};
  function uZony(a,vc){const z=ZON&&usek(a.d);a.cekaZ=false;if(!z||a.s-2.5>z[1]){a.vZone=false;return vc;}const zb=z[0]-(a.s+2.5)-1.5;if(a.vZone)return vc;if(zb<-.6||a.v>.6&&zb<a.v*a.v/(2*3.4)){a.vZone=true;return vc;}
    if(zb<a.v*a.v/4+8)a.cekaZ=true;return Math.min(vc,Math.sqrt(2*2*Math.max(0,zb-.1)));}
  let PREK=null;   // vlastní auto, když přeparkovává (parkovani.js)
  function krokA(a,dt,nav){const d=a.d;let vc=d.V[Math.min(d.V.length-1,Math.floor(a.s))]*a.tem;const dos=7+a.v*2.1;let mz=1e9;
    for(let q=2.5;q<dos&&mz>1e8;q+=1.4){const b=bod(d.P,d.D,a.s+1.38+q);if(a.s+1.38+q>d.L)break;
      if(a.trp<=0)for(const o of AU){if(o===a||!o.jede)continue;const kde=o.dx*b[3]+o.dz*b[4];if(kde<-.6)continue;if(kde<.5&&o.stani>1&&o.i>a.i&&a.v<.2)continue;for(const k of [-1.5,0,1.5])if(Math.hypot(o.x+o.dx*k-b[0],o.z+o.dz*k-b[2])<1.75)mz=Math.min(mz,q-2.5);}
      for(const p of LI)if(p.vid&&(Math.hypot(p.x-b[0],p.z-b[2])<(CH[p.e].p?1.9:1.25)||p.pes&&Math.hypot(p.pes.x-b[0],p.pes.z-b[2])<1.3))mz=Math.min(mz,q-3.0);
      if(nav&&Math.hypot(nav[0]-b[0],nav[1]-b[2])<1.6)mz=Math.min(mz,q-3.0);if(PREK)for(const p of PREK)if(Math.hypot(p[0]-b[0],p[1]-b[2])<2.05)mz=Math.min(mz,q-3.2);}
    vc=uZony(a,vc);if(mz<1e8)vc=Math.min(vc,Math.sqrt(2*2.6*Math.max(0,mz)));a.brzdi=vc<a.v-.25||vc<.1;a.v+=mez(vc-a.v,-6.5*dt,1.7*dt);if(a.v<.05){a.v=Math.max(0,a.v);a.stani+=dt;}else a.stani=0;a.trp=Math.max(0,a.trp-dt);if(a.stani>14&&!nav&&!ZON){a.trp=3;a.stani=0;}
    a.s+=a.v*dt;a.tw.value=(a.tw.value+a.v*dt/.33)%(Math.PI*2);if(a.s>d.L-3){a.jede=false;a.o.visible=false;a.ceka=nah(2,mobil?14:9);return;}pozice(a);}

  // ---- obsazení ulice ----
  const kdo=mobil?[['pan2',[1,1,1]],['pani1',[1,1,1]],['pani3',[1,1,1]]]:[['pan2',[1,1,1]],['pani1',[1,1,1]],['pani2',[1,1,1]],['pan1',[1,1,1]],['pani3',[1,1,1]],['pan3',[1,1,1]],['pani1',[.62,.78,.92]],['pan2',[.62,.72,.86]],['pani3',[.52,.86,1.05]],['pan1',[1.12,.92,.80]]];
  for(const [j,t] of kdo)chodec(j,t);if(LI[0]&&!mobil){LI[0].vm=LI[0].ch*1.0;psa(LI[0],0);}
  const vuz=mobil?[['p_octavia',1],['p_superb',3]]:[['p_octavia',2],['p_superb3',7],['p_combi',4],['p_superb',1],['p_octavia',3],['p_combi',6]];for(const [j,c] of vuz){const a=auto(j,c);a.tem=nah(.86,1.06);a.trp=0;}
  let zac=false;const st={chodci:LI,auta:AU,trasy:DR,site:CH};
  return {grp,...st,
    // den = síla slunce, noc = 0–1 rozsvícená světla, hyb = smí se hýbat, nav = [x,z] návštěvníka na zemi nebo null
    tick(dt,{den,noc,cam,hyb,zima,nav,cas,auto:pk,zona}){PREK=pk||null;if(!zona&&ZON)for(const a of AU)a.vZone=false;ZON=zona||null;KA.copy(cam.position);F.setFromProjectionMatrix(PM.multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse));if(!zac){zac=true;for(const p of LI)umistiCh(p,true);for(const a of AU)vyjed(a,true);}
      dt=Math.min(dt,.1);const jde=hyb&&!klid,T=performance.now()/1000,pozde=cas>=22||cas<5.5;let n=0;
      for(const p of LI){const chce=(!zima||p.teple)&&!(pozde&&++n>2);const d=Math.hypot(p.x-KA.x,p.z-KA.z);if(chce&&jde&&(d>175||Math.hypot(p.x-4,p.z)>185)){if(!vidi(p.x,p.y,p.z,1.5)||d>150)umistiCh(p);}
        const vid=chce&&d<150&&Math.hypot(d,KA.y-p.y)<170;const zab=vid&&(d<4||vidi(p.x,p.y,p.z,noc>.5?1.6:4.5));p.vid=vid;p.o.visible=zab;if(zab&&lod){const n=lod.podleDalky(d);if(n!==p.lod){p.lod=n;for(const q of p.telo)lod.nastav(q,n);for(const q of p.stiny)lod.nastav(q.o,Math.max(1,n));}}if(p.pes)p.pes.o.visible=zab&&d<90;if(p.pes&&VOD)VOD.visible=zab&&d<30;if(!chce)continue;if(jde)for(let k=0,m=Math.ceil(dt/.05);k<m;k++)krokCh(p,dt/m,nav);if(zab)kresliCh(p,jde?dt:0,den,noc,d);if(p.pes){if(!vid||d>=90)kPanovi(p);else psiTick(p,jde?dt:1e-4,den,d,T);}}
      mSvit.opacity=.10*noc;mPod.opacity=.30+.32*Math.max(den,noc*.6);
      for(const a of AU){if(!a.jede){if(jde&&(a.ceka-=dt)<0)vyjed(a);if(!a.jede)continue;}if(jde)for(let k=0,m=Math.ceil(dt/.05);k<m&&a.jede;k++)krokA(a,dt/m,nav);if(!a.jede)continue;const d=Math.hypot(a.x-KA.x,a.y-KA.y,a.z-KA.z);a.o.visible=d<330&&(d<8||vidi(a.x,a.y,a.z,6));if(!a.o.visible)continue;
        if(!a.uroven.min)uroven(a,'min');uroven(a,mobil?(d<30?'lo':'min'):d<16?'hi':d<65?'lo':'min');if(a.stin){a.stin.misto(a.x,a.y+.01,a.z,a.n);a.stin.tick(den,d,.66);}a.svit.visible=noc>.02&&d<140;
        const cx=(KA.x-a.x)*a.dx+(KA.z-a.z)*a.dz;for(const s of a.sv){const pr=s.userData.sm>0,vz=pr?mez(cx/d,0,1):mez(-cx/d,0,1);s.material.opacity=Math.min(1,(pr?noc*.95+.10*(1-noc):noc*.55+(a.brzdi?.75:0))*Math.sqrt(vz));s.visible=s.material.opacity>.01;s.scale.setScalar((pr?.50+.35*noc:.34)*(1+Math.min(1.6,d/70)));}}}};
}
