// Dvě britské krátkosrsté kočky na zahradě. Tvar, kosti a zbarvení jsou v modely/kocka.bin (zdroje/scripts/kocka.py), pohyb a srst se počítají tady.
export function rozbalKocku(u){const n=new DataView(u.buffer,u.byteOffset).getUint32(0,true),h=JSON.parse(new TextDecoder().decode(u.subarray(4,4+n)));let o=4+n;const v=h.v;
  const vez=(T,k)=>{const a=new T(u.slice(o,o+k*T.BYTES_PER_ELEMENT).buffer);o+=k*T.BYTES_PER_ELEMENT;o+=(4-o%4)%4;return a;};
  return {...h,p:vez(Int16Array,v*3),nor:vez(Int16Array,v*3),c:[vez(Uint8Array,v*3),vez(Uint8Array,v*3)],si:vez(Uint8Array,v*4),sw:vez(Uint8Array,v*4),len:vez(Uint8Array,v),ix:vez(Uint16Array,h.f*3)};}
export function vytvorKocky(THREE,{data,vyska,stin,slunce,srst=12,klid=false,jenDen,pes=false,lod=null,osvit=null}){   // pes = stejná kostra a pohyb, jen tmavé oči bez vousků a žádné kočky na zahradě
  const grp=new THREE.Group(),dum=new THREE.Group(),L=[];grp.name='kocky';dum.name='kocky_doma';dum.visible=false;const V3=THREE.Vector3,Q=THREE.Quaternion,mez=(v,a,b)=>Math.min(b,Math.max(a,v)),nah=(a,b)=>a+Math.random()*(b-a),hl=t=>t*t*(3-2*t),uhel=a=>Math.atan2(Math.sin(a),Math.cos(a));
  const jm=data.kosti.map(k=>k[0]),I=Object.fromEntries(jm.map((k,i)=>[k,i])),J=data.kosti.map(k=>new V3(...k[2])),K=Object.fromEntries(Object.entries(data.konce).map(([k,a])=>[k,new V3(...a)])),nv=data.v;
  const pos=new Float32Array(nv*3),nor=new Float32Array(nv*3),len=new Float32Array(nv);for(let i=0;i<nv*3;i++){pos[i]=data.p[i]/20000;nor[i]=data.nor[i]/32000;}for(let i=0;i<nv;i++)len[i]=data.len[i]/20000;
  const lin=c=>{c/=255;return c<.04045?c/12.92:((c+.055)/1.055)**2.4;};
  const geo=b=>{const g=new THREE.BufferGeometry(),c=new Float32Array(nv*3);for(let i=0;i<nv*3;i++)c[i]=lin(data.c[b][i]);g.setAttribute('position',new THREE.BufferAttribute(pos,3));g.setAttribute('normal',new THREE.BufferAttribute(nor,3));g.setAttribute('color',new THREE.BufferAttribute(c,3));g.setAttribute('aLen',new THREE.BufferAttribute(len,1));g.setAttribute('skinIndex',new THREE.BufferAttribute(new Uint16Array(data.si),4));g.setAttribute('skinWeight',new THREE.BufferAttribute(data.sw,4,true));g.setIndex(new THREE.BufferAttribute(data.ix,1));return g;};
  // srst: několik slupek nad kůží, každý chlup zůstává na svém místě a směrem ke špičce se ztrácí
  function srstMat(t,doma=false){const m=new THREE.MeshStandardMaterial({color:0xffffff,vertexColors:true,roughness:.92,metalness:0,envMapIntensity:.9});m.name=doma?'kocka_dum':'kocka';if(doma)osvit(m);else if(jenDen)jenDen(m);const pred=m.onBeforeCompile;
    m.onBeforeCompile=(s,r)=>{pred&&pred.call(m,s,r);s.vertexShader='attribute float aLen;varying vec3 vKl;varying vec3 vKn;\n'+s.vertexShader.replace('#include <begin_vertex>',`#include <begin_vertex>
vKl=position;vKn=normal;vec3 cs=normalize(vec3(0.,-.55,-1.)-normal*dot(normal,vec3(0.,-.55,-1.))+1e-4);transformed+=(normal*${(.80*t).toFixed(3)}+cs*${(.62*t*t).toFixed(3)})*aLen;`);
      s.fragmentShader='varying vec3 vKl,vKn;\nfloat kh(vec3 p){p=fract(p*.3183099+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}\n'+s.fragmentShader.replace('#include <color_fragment>',`#include <color_fragment>
{vec3 q=vKl/.00115;q+=.5*sin(q.yzx*.7);vec3 c=floor(q),f=fract(q)-.5;f-=vKn*dot(f,vKn);float h=kh(c),d=length(f);${t>0?`if(h<${(t*.86).toFixed(3)}||d>${(.62-.34*t).toFixed(3)})discard;`:''}float w=sin(vKl.x*61.+vKl.z*37.)*sin(vKl.y*53.-vKl.z*71.);diffuseColor.rgb*=${(.70+.40*t).toFixed(3)}*(.90+.18*h)*(1.+.05*w);}`);};
    m.customProgramCacheKey=()=>(doma?'kockaD':'kocka')+t.toFixed(3);return m;}
  const MAT=[srstMat(0)];for(let i=1;i<=srst;i++)MAT.push(srstMat(i/srst));
  // oči: měděné, s úzkou zorničkou
  const oko=(()=>{const c=document.createElement('canvas');c.width=c.height=128;const g=c.getContext('2d'),r=g.createRadialGradient(64,64,6,64,64,64);r.addColorStop(0,'#8a4a10');r.addColorStop(.35,'#d07a18');r.addColorStop(.72,'#e09a2c');r.addColorStop(.86,'#7a4310');r.addColorStop(.95,'#120a06');g.fillStyle=r;g.fillRect(0,0,128,128);g.strokeStyle='rgba(90,45,8,.35)';for(let i=0;i<70;i++){const a=i*.0898;g.beginPath();g.moveTo(64+18*Math.cos(a),64+18*Math.sin(a));g.lineTo(64+50*Math.cos(a),64+50*Math.sin(a));g.stroke();}g.fillStyle='#050404';g.beginPath();g.ellipse(64,64,11,31,0,0,7);g.fill();const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;return t;})();
  const mOko=new THREE.MeshStandardMaterial({...(pes?{color:0x1a0d07}:{map:oko}),roughness:.05,envMapIntensity:1.2}),gOko=new THREE.SphereGeometry(.0122*data.mira,20,14);{const P=gOko.attributes.position,U=gOko.attributes.uv;for(let i=0;i<P.count;i++)U.setXY(i,P.getZ(i)>0?.5+P.getX(i)/(.0235*data.mira):.12,.5+P.getY(i)/(.0235*data.mira));}
  const gVic=new THREE.SphereGeometry(.0131*data.mira,18,8,0,Math.PI*2,0,Math.PI/2),mVic=[0,1].map(b=>{const i=(()=>{let k=0,m=1e9;for(let j=0;j<nv;j++){const d=Math.hypot(pos[j*3]-data.oko[0]-.012,pos[j*3+1]-data.oko[1]-.018,pos[j*3+2]-data.oko[2]+.004);if(d<m){m=d;k=j;}}return k;})();const m=new THREE.MeshStandardMaterial({roughness:.9,side:THREE.DoubleSide});m.color.setRGB(lin(data.c[b][i*3])*.8,lin(data.c[b][i*3+1])*.76,lin(data.c[b][i*3+2])*.76);return m;});   // víčka
  const mVous=new THREE.LineBasicMaterial({color:0xf4f1ea,transparent:true,opacity:.7});
  function kocka(b,x,z,h,mer){const o=new THREE.Group(),B=jm.map((n,i)=>{const q=new THREE.Bone();q.name=n;const p=data.kosti[i][1];q.position.copy(J[i]);if(p!=null)q.position.sub(J[p]);return q;});data.kosti.forEach((k,i)=>k[1]==null?o.add(B[i]):B[k[1]].add(B[i]));o.updateMatrixWorld(true);
    const sk=new THREE.Skeleton(B),g=geo(b),M=[],VI=[];MAT.forEach((m,i)=>{const q=new THREE.SkinnedMesh(g,m);q.name='kocka_srst';q.bind(sk,new THREE.Matrix4());q.frustumCulled=false;q.castShadow=false;q.receiveShadow=true;q.raycast=()=>{};if(i)q.renderOrder=1;o.add(q);M.push(q);});
    for(const s of [1,-1]){const e=new THREE.Mesh(gOko,mOko);e.position.set(data.oko[0]*s,data.oko[1],data.oko[2]).sub(J[I.hlava]);e.rotation.set(-.04,.36*s,0);e.raycast=()=>{};B[I.hlava].add(e);const vi=new THREE.Mesh(gVic,mVic[b]);vi.raycast=()=>{};e.add(vi);VI.push(vi);if(pes){vi.visible=false;continue;}const w=[];for(let i=0;i<5;i++){const [vx,vy,vz]=data.vous,y=vy-.002*i,a=.12-.13*i;w.push(vx*s,y,vz,(vx+.026)*s,y+.012*Math.sin(a),vz+.004,(vx+.026)*s,y+.012*Math.sin(a),vz+.004,(vx+.054)*s,y+.03*Math.sin(a)-.004,vz-.008);}const lg=new THREE.BufferGeometry();lg.setAttribute('position',new THREE.Float32BufferAttribute(w,3));const l=new THREE.LineSegments(lg,mVous);l.position.copy(J[I.hlava]).negate();l.raycast=()=>{};B[I.hlava].add(l);}
    o.scale.setScalar(mer);grp.add(o);const st=stin?stin(M[0],o):null,c={o,B,M,VI,st,x,z,h,v:0,mer,faze:Math.random(),t:nah(0,3),s:Math.random()*10,co:'sed',w:{stoj:0,sed:1,lez:0,myti:0,protah:0},kouka:0,kk:0,dom:[x,z]};L.push(c);return c;}
  // ---- póza: výška a sklon trupu, tlapky, hlava, ocas; nohy se dopočítají, aby tlapky stály na zemi ----
  const _a=new V3,_b=new V3,_c=new V3,_d=new V3,_q=new Q,_p=new Q,_e=new THREE.Euler(),X=new V3(1,0,0);
  const PO={stoj:{py:0,pz:0,sk:0,zad:0,hr:0,kr:0,hl:0,oc:[-.45,-.12,.08,.16,.18],pr:[0,0,0],za:[0,0,0]},
    sed:{py:-.128,pz:-.005,sk:-.80,zad:-.02,hr:.18,kr:.18,hl:.46,oc:[.70,.05,-.05,0,0],pr:[0,0,-.052],za:[.006,0,.085]},
    lez:{py:-.112,pz:0,sk:.0,zad:0,hr:-.02,kr:-.12,hl:.10,oc:[-.62,.22,.22,.12,.04],pr:[-.006,-.008,.145],za:[.016,.004,.075]},
    myti:{py:-.128,pz:-.005,sk:-.80,zad:.06,hr:.30,kr:.62,hl:.72,oc:[.70,.05,-.05,0,0],pr:[0,0,-.052],za:[.006,0,.085]},
    protah:{py:.012,pz:-.03,sk:.52,zad:.12,hr:-.10,kr:-.52,hl:-.25,oc:[.55,.2,.1,-.1,-.15],pr:[0,0,.125],za:[0,0,-.01]}};
  const mix=(c,k,i)=>{let s=0;for(const n in c.w){const q=PO[n][k];s+=c.w[n]*(i==null?q:q[i]);}return s;};
  const QW=jm.map(()=>new Q);   // natočení kostí v soustavě kočky
  function dej(c,n,q){const i=I[n],p=data.kosti[i][1];QW[i].copy(q);c.B[i].quaternion.copy(p==null?q:_p.copy(QW[p]).invert().multiply(q));}
  function rot(c,n,rx,ry,rz){const i=I[n],p=data.kosti[i][1];_q.setFromEuler(_e.set(rx,ry,rz,'YXZ'));c.B[i].quaternion.copy(_q);QW[i].copy(p==null?_q:_p.copy(QW[p]).multiply(_q));}
  const mis=(c,i,v)=>{const p=data.kosti[i][1];if(p==null)return v.copy(c.B[i].position);const r=_d.clone().copy(c.B[i].position).applyQuaternion(QW[p]);return mis(c,p,v).add(r);};
  function noha(c,jmena,cil,ohyb,konec){const [a,b,e]=jmena.map(n=>I[n]),A=mis(c,a,new V3),l1=J[a].distanceTo(J[b]),l2=J[b].distanceTo(J[e]);_a.copy(cil).sub(A);let d=mez(_a.length(),.04,l1+l2-.0008);_a.normalize();const ca=mez((l1*l1+d*d-l2*l2)/(2*l1*d),-1,1),an=Math.acos(ca);
    const os=_b.set(0,_a.z,-_a.y).normalize();   // kolmo k noze v rovině předozadní
    const k=new V3().copy(_a).multiplyScalar(Math.cos(an)*l1).addScaledVector(os,Math.sin(an)*l1*ohyb).add(A),z=new V3().copy(_a).multiplyScalar(d).add(A);
    const sm=(i,j,P,R)=>{_c.copy(J[j]).sub(J[i]).normalize();const q=new Q().setFromUnitVectors(_c,_d.copy(R).sub(P).normalize());dej(c,jm[i],q);};sm(a,b,A,k);sm(b,e,k,z);dej(c,jm[e],new Q().setFromAxisAngle(X,konec));}
  function poza(c,T){const g=c.v>.02?c.v:0,k=mez(c.v/.5,0,1),be=mez((c.v-.8)/1.2,0,1),f=c.faze*Math.PI*2,d=Math.sin(T*1.9+c.s)*.0012,dl=.078+.045*be,B0=c.B[0];
    const bob=k*(.004+.016*be)*Math.sin(f*2+.6),sk=mix(c,'sk')+be*.10*Math.sin(f+.3);B0.position.set(0,J[0].y+mix(c,'py')+bob+d*.4-.010*be,J[0].z+mix(c,'pz'));
    const kyv=k*.05*Math.sin(f);rot(c,'panev',sk,kyv,k*.03*Math.sin(f));rot(c,'zada',mix(c,'zad')-be*.20*Math.sin(f+.3),-kyv+c.kk*.10,0);rot(c,'hrud',mix(c,'hr')+(c.krkD||0)*.35+d*4,-kyv*.8+c.kk*.12,0);
    const my=c.w.myti*(c.w.myti>.6?1:0),liz=my*Math.sin(T*7)*.10,ky=c.kk*(1-my);rot(c,'krk',mix(c,'kr')+(c.krkD||0)+.03*Math.sin(f*2)*k-.10*k,ky*.38,-ky*.08);rot(c,'hlava',mix(c,'hl')+liz+.10*k+(c.dolu||0),ky*.52+my*.18,ky*.05);
    const mrk=Math.max(0,1-Math.abs(((T+c.s*1.7)%4.6)-.12)/.12),pri=c.w.lez*.45+c.w.myti*.8;for(const q of c.VI)q.rotation.x=-.86+1.63*Math.min(1,Math.max(mrk,pri));   // mrkání, vleže přivřené oči
    const u=Math.max(0,Math.sin(T*.9+c.s*3)-.93)*9;rot(c,'uchoL',0,.35*u,-.1*u);rot(c,'uchoP',0,-.35*Math.max(0,Math.sin(T*.7+c.s*5)-.93)*9,0);
    const svih=(1-.55*k)*(.10+.12*Math.max(0,Math.sin(T*.35+c.s))),sed=c.w.sed+c.w.myti+c.w.lez;for(let i=0;i<5;i++)rot(c,'ocas'+i,mix(c,'oc',i)+k*(1-.75*be)*(i===0?1.35:i===1?.45:i<4?-.10:-.3),(i>1?1:.5)*svih*Math.sin(T*1.4-i*.75+c.s)+sed*.34*c.stranaO,0);
    const FZ={LP:0};for(const [s,x,p0,h0] of [['L',1,0,.5],['P',-1,.5,0]]){
      const krokf=(o)=>{const q=(c.faze+o)%1,st=.62-.18*be;return q<st?[dl*(.5-q/st),0]:[dl*(-.5+hl((q-st)/(1-st))),(.022+.018*be)*Math.sin((q-st)/(1-st)*Math.PI)];};
      const a=krokf(be>.5?(x>0?.0:.12):p0+.28),b=krokf(be>.5?(x>0?.5:.6):h0),zP=J[I['zapesti'+s]],zH=J[I['hlezno'+s]];
      const cp=new V3(zP.x+x*(mix(c,'pr',0)),zP.y+mix(c,'pr',1)+a[1]*k,zP.z+mix(c,'pr',2)+a[0]*k);let ko=k*(a[1]*16);
      if(x>0&&my>.02){const m=my*hl(mez((c.w.myti-.6)/.4,0,1));cp.lerp(_d.set(.018,.205+.012*Math.sin(T*3.5),.155),m);ko=ko*(1-m)-1.5*m;}
      noha(c,['rameno'+s,'loket'+s,'zapesti'+s],cp,1,ko);
      const ch=new V3(zH.x+x*mix(c,'za',0),zH.y+mix(c,'za',1)+b[1]*k-(sed)*.034,zH.z+mix(c,'za',2)+b[0]*k);noha(c,['kycel'+s,'koleno'+s,'hlezno'+s],ch,-1,k*b[1]*14-sed*1.15);}}
  function umisti(c){if(c.doma){c.o.position.set(c.x,c.y,c.z);c.o.rotation.set(0,c.h,0);return;}const y=vyska(c.x,c.z);c.o.position.set(c.x,y,c.z);const e=.18;_e.set(0,0,0);c.o.rotation.set(0,c.h,0);const p=(vyska(c.x-Math.sin(c.h)*e,c.z-Math.cos(c.h)*e)-vyska(c.x+Math.sin(c.h)*e,c.z+Math.cos(c.h)*e))/(2*e);c.o.rotateX(mez(p,-.5,.5));if(c.st)c.st.misto(c.x,y,c.z);}
  // ---- chování: sedí, myjí se, leží, protáhnou se, přejdou jinam, občas se proženou; před člověkem uhnou ----
  const MISTA=[[4.4,27.95],[5.3,26.4],[5.9,28.6],[4.9,29.6],[6.2,27.2],[4.5,25.2]];
  // doma (#338): od podvečera, v zimě a za deště jsou v bytě č. 3. Chodí jen mezi sousedními body cesty obývákem, v noci spí na pohovce a na posteli.
  const DOMA=[[5.7,2.2],[4.7,2.5],[4.2,3.0],[4.25,4.0],[4.2,4.95],[5.6,5.15],[6.4,5.0]],PODL=8.985,SPI=[[6.1,9.405,3.35,-.5],[5.05,9.545,8.05,1.9]];let MATD=null;
  function latky(c,doma){if(doma&&!MATD)MATD=MAT.map((_,i)=>srstMat(i/Math.max(1,srst),true));c.M.forEach((m,i)=>m.material=(doma?MATD:MAT)[i]);c.o.traverse(q=>{if(q.isMesh&&!q.isSkinnedMesh){const u=q.userData;if(!u.v){u.v=q.material;const k=q.material;k.userData.dum||=(()=>{const n=k.clone();osvit(n);return {m:n};})();u.d=k.userData.dum.m;}q.material=doma?u.d:u.v;}});}
  function presun(c,i,doma){c.doma=doma;c.v=0;c.spi=false;latky(c,doma);(doma?dum:grp).add(c.o);if(doma){c.k=i?5:2;[c.x,c.z]=DOMA[c.k];c.y=PODL;}else [c.x,c.z]=c.dom;c.co=i?'lez':'sed';c.t=nah(3,9);if(c.st)c.st.o.visible=false;umisti(c);}
  function spanek(c,i,on){if(c.spi===on)return;c.spi=on;if(on){[c.x,c.y,c.z,c.h]=SPI[i];c.v=0;c.co='lez';c.t=1e9;c.w={stoj:0,sed:0,lez:1,myti:0,protah:0};c.kouka=c.kk=0;}else{c.y=PODL;c.k=i?5:2;[c.x,c.z]=DOMA[c.k];c.t=nah(2,6);}}
  function dalsi(c,d){const r=Math.random();c.stranaO=c.stranaO||1;if(c.co==='jdi'){c.co=r<.5?'sed':r<.75?'lez':'stoj';c.t=c.co==='stoj'?nah(2,5):nah(9,20);if(Math.random()<.5)c.stranaO*=-1;}
    else if(c.co==='sed'&&r<.45){c.co='myti';c.t=nah(6,12);}else if((c.co==='lez')&&r<.6){c.co='protah';c.t=2.6;}
    else if(c.doma){let k=c.k+(Math.random()<.5?-1:1);if(k<0||k>=DOMA.length)k=2*c.k-k;if(d&&Math.abs(d.k-k)<1){c.co='sed';c.t=nah(4,9);return;}c.k=k;c.co='jdi';c.cil=DOMA[k];c.rych=nah(.42,.6);c.t=30;}
    else {c.co='jdi';let m;do m=MISTA[Math.random()*MISTA.length|0];while(d&&Math.hypot(m[0]-d.x,m[1]-d.z)<.7||Math.hypot(m[0]-c.x,m[1]-c.z)<.6);c.cil=[m[0]+nah(-.25,.25),m[1]+nah(-.25,.25)];c.rych=Math.random()<.18?1.9:nah(.42,.62);c.t=30;}}
  function krok(c,d,dt,lide,T){c.t-=dt;if(c.t<=0)dalsi(c,d);let bl=null,bd=1.0;for(const [x,z,r] of lide){const q=Math.hypot(x-c.x,z-c.z);if(q<bd*r){bd=q/r;bl=[x,z];}}
    if(bl&&c.doma){if(c.co!=='jdi'){const V=[c.k-1,c.k+1].filter(k=>k>=0&&k<DOMA.length),r=k=>Math.hypot(DOMA[k][0]-bl[0],DOMA[k][1]-bl[1]);c.k=V.reduce((a,b)=>r(b)>r(a)?b:a);c.co='jdi';c.cil=DOMA[c.k];c.rych=1.1;c.t=8;}}
    else if(bl&&(c.co!=='jdi'||c.rych<1)){c.co='jdi';c.rych=1.5;let m=MISTA[0],s=-1;for(const q of MISTA){const e=Math.hypot(q[0]-bl[0],q[1]-bl[1]);if(e>s){s=e;m=q;}}c.cil=[m[0]+nah(-.3,.3),m[1]+nah(-.3,.3)];c.t=8;}
    let vc=0;if(c.co==='jdi'){let vx=c.cil[0]-c.x,vz=c.cil[1]-c.z;const l=Math.hypot(vx,vz);if(l<.10){dalsi(c,d);}else{vx/=l;vz/=l;if(d){const ex=c.x-d.x,ez=c.z-d.z,e=Math.hypot(ex,ez)||.01;if(e<.45){vx+=ex/e*1.2-ez/e*.6;vz+=ez/e*1.2+ex/e*.6;}}const dh=uhel(Math.atan2(vx,vz)-c.h);c.h+=mez(dh,-2.6*dt,2.6*dt);vc=c.rych*mez(l/.35,.35,1)*Math.max(.12,Math.cos(mez(dh,-1.5,1.5)))*mez((c.w.stoj-.35)/.5,0,1);}}
    c.v+=mez(vc-c.v,-3*dt,1.6*dt);c.x+=Math.sin(c.h)*c.v*dt;c.z+=Math.cos(c.h)*c.v*dt;c.faze=(c.faze+c.v*dt/(c.mer*(.27+.30*mez((c.v-.8)/1.2,0,1))))%1;
    const cil=c.co==='jdi'?'stoj':c.co;let s=0;for(const n in c.w){c.w[n]+=((n===cil?1:0)-c.w[n])*(1-Math.exp(-dt*(n==='myti'||cil==='myti'?3:2.6)));s+=c.w[n];}for(const n in c.w)c.w[n]/=s;
    if((c.tk=(c.tk||0)-dt)<0){c.tk=nah(1.5,5);c.kouka=Math.random()<.35&&d?mez(uhel(Math.atan2(d.x-c.x,d.z-c.z)-c.h),-1.1,1.1):nah(-.8,.8);}c.kk+=((c.co==='jdi'?0:c.kouka)-c.kk)*(1-Math.exp(-dt*3));}
  const LD=(c,d)=>{const n=!lod||!lod.je()?0:d<2.6?0:d<13?1:2;if(!lod||c.lod===n)return;c.lod=n;for(const m of c.M)lod.nastav(m,n);const st=c.st||c.stin;if(st&&st.o)lod.nastav(st.o,Math.max(1,n));};
  if(pes)return {grp,L,novy:kocka,poza,data,uroven:LD};
  kocka(0,4.4,27.95,1.9,1);kocka(1,5.25,28.35,-2.2,.94);L.forEach((c,i)=>{c.stranaO=i?-1:1;c.co=i?'lez':'sed';c.w=i?{stoj:0,sed:0,lez:1,myti:0,protah:0}:c.w;umisti(c);poza(c,0);});
  const LI=[];return {grp,dum,L,poza,
    tick(dt,T,den,kam,hyb,lide,D={}){const kl=!hyb||klid,dm=!!D.kocky&&!!osvit;dt=Math.min(dt,.05);dum.visible=!!D.videt;L.forEach((c,i)=>{if(!!c.doma!==dm)presun(c,i,dm);if(dm)spanek(c,i,!!D.spi);const d=kam.distanceTo(c.o.position);c.o.visible=dm?d<(D.rez<90?60:14)&&!!D.videt&&c.y+.3<D.rez:d<60;if(!c.o.visible)return;LD(c,d);const n=d<3?srst:d<7?Math.ceil(srst*.6):d<14?3:1;c.M.forEach((m,k)=>m.visible=k===0||(n>=srst||k%Math.max(1,Math.round(srst/n))===0));c.o.traverse(q=>{if(q.isLineSegments)q.visible=d<5;});
      if(!kl){LI.length=0;if(!dm)for(const q of lide)if(!q.doma)LI.push([q.x,q.z,.75]);if(Math.abs(kam.y-1.6-c.o.position.y)<1)LI.push([kam.x,kam.z,.6]);if(!c.spi)krok(c,L[1-i],dt,LI,T);poza(c,T);umisti(c);}if(c.st){if(dm)c.st.o.visible=false;else c.st.tick(den,d);}});}};
}
