// Interiér domu z modely/interier.glb (vyrábí zdroje/interier/). Značku, dveře (kreslí je dvere.js)
// a místa pro pohledy čte z extras scény.
import {VYCH} from './vychozi.js';
import {zKresby} from './grafika.js';
try{indexedDB.deleteDatabase('jug115_soubory');}catch(e){}   // do verze 1.0.17 byl interiér soukromý soubor uložený v prohlížeči
const cislo=a=>Array.isArray(a)&&a.every(Number.isFinite);

// stavební povrchy: při studii stěhování zůstanou vidět, všechno ostatní v bytě č. 3 zmizí
const STAVBA=new Set(['stena_s','strop','sklep_z','omitka','dlazba','podlaha','obklad_s','stena_b','dlazba_v','obklad_v','podlaha_s','dub','stuk','stena_k','kremove','schod','okno','rimsa','sokl'].map(n=>'int_'+n));
export function vytvorInterier(THREE,{parse,uni,povrch,dvere,zrcadla,skrz,voda}){
  const I={obj:null,data:null,box:new THREE.Box3()};
  // spočítané světlo domu (zdroje/interier/svetlo.py): x = den, z = večer (kolik svítí lampy řízené denní dobou); w = na jaké světlo je zvyklé oko (lx)
  const prazdna=()=>{const t=new THREE.Data3DTexture(new Uint8Array([90,128,128,128]),1,1,1);t.needsUpdate=true;return t;},S={uSv0:{value:prazdna()},uSv1:{value:prazdna()},uSv2:{value:prazdna()},uSvA:{value:new THREE.Vector3()},uSvR:{value:new THREE.Vector3(1,1,1)},uSvK:{value:.2},uSvG:{value:1},uSvP:{value:0},uMiN:{value:-1},uMiA:{value:Array.from({length:12},()=>new THREE.Vector3())},uMiB:{value:Array.from({length:12},()=>new THREE.Vector3())},uSvV:{value:new THREE.Vector4(1,1,0,230)},uVy:{value:null},uTvP:{value:new THREE.Vector3()},uTvB:{value:new THREE.Vector3()},uStO:{value:0},uSt:{value:prazdna()},uStA:{value:new THREE.Vector3()},uStR:{value:new THREE.Vector3(1,1,1)},uStK:{value:.1},uPl:{value:null},uPlA:{value:new THREE.Vector4()},uPlY:{value:new THREE.Vector2(-99,-99)},uGar:{value:0},uKot:{value:0},uPraz:{value:0}};{const t=new THREE.Data3DTexture(new Uint8Array([64,255,0,0]),1,1,1);t.format=THREE.RGBAFormat;t.unpackAlignment=1;t.needsUpdate=true;S.uVy.value=t;}I.svetlo=S;
  I.nactiSvetlo=async buf=>{const u=new Uint8Array(await new Response(new Blob([buf]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()),n=new DataView(u.buffer).getUint32(0,true),h=JSON.parse(new TextDecoder().decode(u.subarray(4,4+n))),[a,b,c]=h.n,L=a*b*c*4;
    for(let i=0;i<3;i++){const t=new THREE.Data3DTexture(u.slice(4+n+i*L,4+n+(i+1)*L),a,b,c);t.format=THREE.RGBAFormat;t.type=THREE.UnsignedByteType;t.minFilter=t.magFilter=THREE.LinearFilter;t.unpackAlignment=1;t.needsUpdate=true;S['uSv'+i].value.dispose();S['uSv'+i].value=t;}
    S.uSvA.value.fromArray(h.a);S.uSvR.value.set(1/(a*h.k),1/(b*h.k),1/(c*h.k));S.uSvK.value=h.k;I.mriz={n:h.n,k:h.k,a:h.a,d:[0,1,2].map(i=>u.subarray(4+n+i*L,4+n+(i+1)*L))};};
  // jemné stíny bytu (modely/stiny.bin): množství světla po 10 cm a na podlaze po 2,5 cm; směr dál určuje hrubá mřížka
  I.nactiStiny=async buf=>{const u=new Uint8Array(await new Response(new Blob([buf]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()),n=new DataView(u.buffer).getUint32(0,true),h=JSON.parse(new TextDecoder().decode(u.subarray(4,4+n))),[a,b,c]=h.n,[p,q]=h.pn,T=new Uint16Array(4096).map((_,i)=>THREE.DataUtils.toHalfFloat(i/4095)),JED=T[4095];
    // 12 bitů na sadu, uložené jako rozdíly v řádcích (dolní a horní bajty zvlášť); osm bitů dělalo v šeru na stěnách skvrny (#242)
    const rgba=(o,m,sir,kam,od)=>{const M=m*3;for(let s=0;s<3;s++)for(let i=0,k=o+s*m,v=0;i<m;i++,k++){if(i%sir===0)v=0;v+=(u[k]|u[k+M]<<8)<<16>>16;kam[(od+i)*4+s]=T[v];}for(let i=0;i<m;i++)kam[(od+i)*4+3]=JED;},V=a*b*c,G=new Uint16Array(V*4),F=new Uint16Array(p*q*8);rgba(4+n,V,a,G,0);rgba(4+n+V*6,p*q,p,F,0);rgba(4+n+V*6+p*q*6,p*q,p,F,p*q);
    const t=new THREE.Data3DTexture(G,a,b,c);t.format=THREE.RGBAFormat;t.type=THREE.HalfFloatType;t.minFilter=t.magFilter=THREE.LinearFilter;t.unpackAlignment=1;t.needsUpdate=true;S.uSt.value.dispose();S.uSt.value=t;
    const f=new THREE.DataTexture(F,p,q*2,THREE.RGBAFormat,THREE.HalfFloatType);f.minFilter=f.magFilter=THREE.LinearFilter;f.needsUpdate=true;S.uPl.value=f;S.uPlA.value.set(h.pa[0],h.pa[1],p*h.pk,q*h.pk);S.uPlY.value.fromArray(h.py);
    S.uStA.value.fromArray(h.a);S.uStR.value.set(1/(a*h.k),1/(b*h.k),1/(c*h.k));S.uStK.value=h.k;S.uStO.value=1;};
  // průměrné světlo kolem kamery (lx), podle něj se přizpůsobí oko; pořadí a váhy sad jako v shaderu
  I.kolem=p=>{const M=I.mriz;if(!M)return 120;const [a,b,c]=M.n,V=S.uSvV.value,i0=Math.floor((p.x-M.a[0])/M.k),j0=Math.floor((p.y-M.a[1])/M.k),k0=Math.floor((p.z-M.a[2])/M.k);
    const prum=(d,kr)=>{let s=0,n=0;for(let k=-d;k<=d;k+=kr)for(let j=-d;j<=d;j+=kr)for(let i=-d;i<=d;i+=kr){const x=i0+i,y=j0+j,z=k0+k;if(x<0||y<0||z<2||x>=a||y>=b||z>=c-4)continue;const o=(x+a*(y+b*z))*4,m=I.maska;let e=0;for(let q=0;q<3;q++)e+=(q?m?(V.z*m[o+q-1]+m[o+q+1])/255:V.z*(q===1?.25:1):V.x)*Math.pow(M.d[q][o]/255,4)*20000;s+=Math.log(Math.min(e,2500)+3);n++;}return n?s/n:Math.log(120);};
    return Math.exp(.8*prum(1,1)+.2*prum(6,3));};   // hlavně místo, kde kamera stojí, sousední místnosti jen trochu
  // denní světlo otevřenými vraty garáže, v shaderu uGar (#316); garazLux = kolik ho dopadá v hloubce z
  // pracovní světlo v kotelně, svítí jen při ukázce fotovoltaiky; kotelna vlastní svítidlo nemá
  // byt bez nábytku, zůstanou jen stěny, podlahy, schody a zárubně (studie stěhování)
  let stO=null;I.prazdny=on=>{S.uPraz.value=on?1:0;if(on){stO??=S.uStO.value;S.uStO.value=0;}else if(stO!=null){S.uStO.value=stO;stO=null;}};   // bez nábytku nemá být vidět ani jeho stín
  I.kotelna=on=>{S.uKot.value=on?260:0;};
  I.garazLux=z=>S.uGar.value*1.6*Math.max(.12,1/(1+z*.35))/((z+.3)**2+1.6);
  I.nastavSvetlo=(den,vecer,oko,zisk)=>{S.uSvG.value=zisk;S.uSvV.value.set(den,vecer>=0?1:0,Math.max(0,vecer),oko);};
  // uvnitř nesvítí obloha ze všech stran: místo ní je spočítané světlo, přímé slunce oknem zůstává.
  // Při pohledu zvenku se z interiéru kreslí jen místnosti za otevřenými dveřmi (uMi*), jinak by jeho stěny ležely přes fasádu (#175)
  function svit(m,zrcadlo){m.onBeforeCompile=s=>{Object.assign(s.uniforms,S,{uSkN:uni.uSkN,uSkA:uni.uSkA,uSkB:uni.uSkB,uRez:uni.uRez,uStv:{value:STAVBA.has(m.name.replace('dup_',''))?1:0}});s.vertexShader='varying vec3 vPw;\n'+s.vertexShader.replace('#include <project_vertex>','#include <project_vertex>\nvPw=(modelMatrix*vec4(transformed,1.)).xyz;');
    s.fragmentShader=skrz+`varying vec3 vPw;uniform float uRez;uniform highp sampler3D uSv0,uSv1,uSv2,uVy;uniform vec3 uSvA,uSvR;uniform float uSvK,uSvG,uSvP;uniform int uMiN;uniform vec3 uMiA[12],uMiB[12];uniform vec4 uSvV;uniform vec3 uTvP,uTvB;uniform float uStO,uStK;uniform highp sampler3D uSt;uniform vec3 uStA,uStR;uniform sampler2D uPl;uniform vec4 uPlA;uniform vec2 uPlY;uniform float uGar,uKot,uPraz,uStv;
bool zarub(vec3 p){return p.y<11.5?(p.x>2.&&p.x<2.42&&p.z>4.7&&p.z<6.75)||(p.x>2.38&&p.x<3.36&&p.z>6.7&&p.z<7.02):(p.z>2.68&&p.z<3.02&&p.x>3.2&&p.x<4.06)||(p.z>4.34&&p.z<4.7&&((p.x>2.6&&p.x<3.56)||(p.x>4.95&&p.x<5.9)))||(p.x>5.93&&p.x<6.22&&p.z>3.15&&p.z<4.1);}
float svz(int i){vec4 v=texelFetch(uVy,ivec3((vPw-uSvA)*uSvR*vec3(textureSize(uVy,0))),0);float s=i==0?uSvV.z*v.r+v.b:uSvV.z*v.g+v.a;return smoothstep(.103,.118,s)*(.4+.6*min(s,1.));}
float svS(highp sampler3D t,vec3 q,vec3 n){return max(1.+2.*dot(texture(t,q).gba*2.-1.,n),.06);}
vec3 sv4(vec3 r){r*=r;return r*r*20000.;}
float svE(highp sampler3D t,vec3 q,vec3 n){vec4 s=texture(t,q);float e=s.r*s.r;e*=e*20000.;return e*max(1.+2.*dot(s.gba*2.-1.,n),.06);}
`+s.fragmentShader.replace('#include <opaque_fragment>',`if(vPw.y>uRez)discard;if(uPraz>.5&&uStv<.5&&vPw.y>8.93&&!(vPw.x<2.34&&vPw.z<3.25)&&!zarub(vPw))discard;if(uMiN>=0){bool vm=false;for(int i=0;i<12;i++)if(i<uMiN&&all(greaterThan(vPw,uMiA[i]))&&all(lessThan(vPw,uMiB[i])))vm=true;if(!vm&&!skrz(vPw))discard;}{vec3 gn=normalize(cross(dFdx(vPw),dFdy(vPw)));if(dot(gn,cameraPosition-vPw)<0.)gn=-gn;vec3 w=inverseTransformDirection(normal,viewMatrix);if(!(dot(gn,gn)>.5))gn=w;vec3 q=vPw+gn*uSvK*1.25;if(vPw.x>.33&&vPw.x<1.07&&vPw.z>-.01&&vPw.z<2.93&&vPw.y<max(.86,min(.445+.5692*vPw.z,2.11))){q.x=clamp(q.x,.5,.84);q.z=max(q.z,.2);q.y=min(q.y,max(.85,min(.437+.5692*q.z,2.10))-.34);}q=(q-uSvA)*uSvR;   // pod šikmým spodkem schodů nebrat světlo z buněk nad ním

vec4 vy=texture(uVy,q);vec2 sL=uSvV.z*vy.rg+vy.ba;
vec3 e3=vec3(0.),q2=(vPw+gn*uStK*1.25-uStA)*uStR;
if(uStO>.5&&all(greaterThan(q2,vec3(.006)))&&all(lessThan(q2,vec3(.994)))){float pp=gn.y>.9?(abs(vPw.y-uPlY.x-.012)<.035?0.:abs(vPw.y-uPlY.y-.012)<.035?1.:-1.):-1.;vec2 pu=(vPw.xz-uPlA.xy)/uPlA.zw;
if(pp>=0.&&all(greaterThan(pu,vec2(.002)))&&all(lessThan(pu,vec2(.998))))e3=sv4(texture2D(uPl,vec2(pu.x,(pu.y+pp)*.5)).rgb)*mix(1.,clamp(1.+2.*(w.y-1.),.5,1.),.6);
else{e3=sv4(texture(uSt,q2).rgb);if(uSvV.x>.002)e3.x*=svS(uSv0,q,w);if(sL.x>.002)e3.y*=svS(uSv1,q,w);if(sL.y>.002)e3.z*=svS(uSv2,q,w);}}
else{if(uSvV.x>.002)e3.x=svE(uSv0,q,w);if(sL.x>.002)e3.y=svE(uSv1,q,w);if(sL.y>.002)e3.z=svE(uSv2,q,w);}
vec3 E=vec3(1.0,.99,.95)*uSvV.x*e3.x+(vPw.y<2.3?vec3(1.02,1.,.95):vec3(1.10,.99,.84))*sL.x*e3.y+vec3(1.16,.98,.74)*sL.y*e3.z;
if(uTvB.z>.01&&abs(vPw.y-uTvP.y)<1.75&&vPw.x>3.05&&vPw.z<uTvP.z){vec3 dv=uTvP-vPw;float d2=dot(dv,dv);dv/=sqrt(d2);E+=uTvB*max(dot(w,dv)*.85+.15,0.)*max(dv.z,0.)/(d2*.35+.5);}
if(uGar>1.&&vPw.y<2.2&&vPw.x>3.3&&vPw.z>.1&&vPw.z<8.7){vec3 dv=vec3(clamp(vPw.x,5.6,7.8),1.05,.12)-vPw;float d2=dot(dv,dv);dv/=sqrt(d2);E+=vec3(.97,1.,1.04)*uGar*max(dot(w,dv)*.8+.2,0.)*max(-dv.z,.04)*1.6/(d2+1.6);}
if(uKot>0.&&vPw.y<2.2&&vPw.x<2.21&&vPw.z>.4&&vPw.z<4.28&&(vPw.z>2.9||vPw.x<1.07)){vec3 dv=vec3(.95,1.95,3.25)-vPw;float d2=dot(dv,dv);dv/=sqrt(d2);E+=vec3(1.04,1.,.92)*uKot*max(dot(w,dv)*.75+.25,.05)/(d2+.9);}
float l=max(dot(E,vec3(.2126,.7152,.0722)),.01);float kj=uSvG/(l+uSvV.w);E*=kj;
outgoingLight=reflectedLight.directDiffuse+reflectedLight.directSpecular+totalEmissiveRadiance${m.userData.sv?'*svz('+(m.userData.sv==='h'?0:1)+')':''}+reflectedLight.indirectSpecular*mix(min(l*kj*${zrcadlo?'1.6':'.55'}+${zrcadlo?'.08':'0.'},1.),1.,uSvP)+diffuseColor.rgb*(1.-metalnessFactor*.92*uSvP)*E;if(!(dot(outgoingLight,outgoingLight)<1e6))outgoingLight=diffuseColor.rgb*.3;outgoingLight=min(outgoingLight,vec3(12.));}\n#include <opaque_fragment>`);};m.customProgramCacheKey=()=>'pokoj17'+(+zrcadlo||0)+(m.userData.sv||'');}
  // zevnitř se stěny domu z veřejného modelu nekreslí, nahradí je stejné stěny ze souboru (materiály dup_*); zvenku to v místnosti za otevřenými dveřmi zařídí dvere.js
  // odrazy místnosti: okolí sejmuté z místa kamery (sonda) místo oblohy
  // konferenční stolek v obýváku má víc variant, vidět je jen vybraná (#283)
  const STOL=[];I.stul=0;I.stul=+VYCH.cti('jug115_stolek')||0;I.stolek=k=>{I.stul=k;STOL.forEach((L,i)=>L.forEach(o=>{o.visible=i===k;}));VYCH.pis('jug115_stolek',k);};
  // vedle televize stojí lampa, nebo vánoční stromeček (stromecek.js)
  const LAMPA=[];I.strom=false;I.strom=VYCH.cti('jug115_stromek')==='1';I.stromek=on=>{I.strom=on;for(const o of LAMPA)o.visible=!on;VYCH.pis('jug115_stromek',on?1:0);};
  // barové židle: při sednutí se odsunou od ostrůvku a po vstání se vrátí (#337)
  const BZ=[];I.ODSUN=.22;I.ODSK=.42;I.vysunuta=i=>!!(BZ[i]&&BZ[i].drz);   // barové židle se odsunou jen na dobu sezení, křesla u stolů (smer) zůstanou odsunutá, dokud člověk neodejde (#411)
  I.zidle=(dt,na,kde)=>{BZ.forEach((z,i)=>{if(z.smer){if(i===na)z.drz=true;else if(z.drz&&(!kde||Math.hypot(kde.x-z.c.x,kde.z-z.c.z)>4||Math.abs(kde.y-z.c.y)>2.6))z.drz=false;}const c=i===na||z.drz?1:0;if(z.t===c)return;z.t=c?Math.min(1,z.t+dt/.9):Math.max(0,z.t-dt/.9);const k=z.t*z.t*(3-2*z.t),x=z.smer?-z.smer.x*k*I.ODSK:k*I.ODSUN,zz=z.smer?-z.smer.z*k*I.ODSK:0;for(const [o,m] of z.L){o.matrix.copy(m);o.matrix.elements[12]+=x;o.matrix.elements[14]+=zz;o.matrixWorld.copy(o.matrix);o.matrixWorldNeedsUpdate=true;}});};
  const LESK=[];I.lesk=m=>{if(!LESK.includes(m))LESK.push(m);};I.sonda=t=>{for(const m of LESK){if(!m.envMap)m.needsUpdate=true;m.envMap=t;m.envMapIntensity=m.name==='int_sklo'?.5:1;}S.uSvP.value=1;};
  I.osvit=svit;let SK=[];I.okny=on=>{uni.uSkN.value=on?SK.length:0;};
  I.zevnitr=on=>{if(on===I.byl)return;I.byl=on;dvere.jeUvnitr(on);uni.uVnN.value=on&&I.data.vnitrek?1:0;};
  I.uvnitr=p=>!!I.data&&p.x>.05&&p.x<8.6&&p.y>-.6&&p.y<14.85&&p.z>(p.y>11.8&&p.x>2.4?.42:-.42)&&p.z<(p.y>8.3?9.62:8.86);   // jen mezi zdmi, balkon a zahrada u domu jsou venku (#170)
  I.nacti=async buf=>{let g;try{g=await parse(buf);}catch(e){throw new Error('Tohle není 3D model, který umím otevřít.');}
    const x=g.scene.userData||{};if(!x.jug115_interier)throw new Error('V souboru není interiér tohoto domu.');
    const D={vnitrek:cislo(x.vnitrek)&&x.vnitrek.length===6?x.vnitrek:null,dvere:x.dvere||[],sezeni:x.sezeni||[],stul:x.stul||[],tv:x.tv||null,pohledy:(x.pohledy||[]).filter(p=>cislo(p[1])&&cislo(p[2])).slice(0,12)};
    const grp=new THREE.Group(),L=[],DV=[];g.scene.updateMatrixWorld(true);g.scene.traverse(o=>{if(o.isMesh)L.push(o);});
    for(const o of L){o.matrix.copy(o.matrixWorld);o.matrixAutoUpdate=false;const m=o.material;m.side=THREE.DoubleSide;o.geometry.setAttribute('aVnitrni',new THREE.BufferAttribute(new Uint8Array(o.geometry.attributes.position.count).fill(1),1));o.receiveShadow=true;o.castShadow=!/^dup_/.test(m.name)&&/omitka|strop|podlaha|dlazba|sklep|stena|lino$|dub|zelene|kremove|travertin|obklad|kasmir|kuchyn|drevo/.test(m.name);
      svit(m,/zrcadlo/.test(m.name)?1:/rakev/.test(m.name)?2:0);if(m.map){m.map.anisotropy=4;if(!/kuchyn|schod|obraz|tablet|stuk/.test(m.name))zKresby(m);}else if(povrch)povrch(m);
      if(/zrcadlo/.test(m.name)&&zrcadla){zrcadla.sklo(m);zrcadla.pridej(o);zrcadla.hotovo();}
      if(/displej|plamen/.test(m.name)){m.emissive.copy(m.color);m.emissiveIntensity=/plamen/.test(m.name)?2.2:.9;}if(!LESK.includes(m)&&/med|mosaz|bronz|kov|ocel|zrcadlo|keramika|sklo|mramor|hlinik|kuze|cerna|zelene|kremove|travertin|antracit|obklad|terazo|teraco|beton|stul|kasmir|kuchyn|bila|okno|drevo|dub|podlaha|lino|dlazba|rakev|box_p|nerez|pracka|robot|lednice/.test(m.name))LESK.push(m);
      if(m.name==='int_tablet'){m.emissive.setRGB(1,1,1);m.emissiveMap=m.map;m.emissiveIntensity=.55;m.color.setScalar(.25);}
      if(/^int_(sklo|sklo_n|box_p)$/.test(m.name)){m.depthWrite=false;m.envMapIntensity=.5;}
      if(/svetlo|stinidlo/.test(m.name)&&!m.userData.sv){m.userData.sv=/_h$/.test(m.name)?'h':'n';m.emissive.copy(m.color);m.emissiveIntensity=/stinidlo/.test(m.name)?.8:1.5;}
      if(/^d[vpo]\d+~/.test(o.name)){DV.push(o);continue;}if(/^lv0~/.test(o.name)){LAMPA.push(o);o.visible=!I.strom;}const bz=/^bz(\d)~/.exec(o.name);if(bz)(BZ[+bz[1]]??={t:0,L:[]}).L.push([o,o.matrix.clone()]);const st=/^st(\d)~/.exec(o.name);if(st){(STOL[+st[1]]??=[]).push(o);o.visible=+st[1]===I.stul;}grp.add(o);}
    grp.name='interier';I.obj=grp;I.data=D;I.box.setFromObject(grp);I.box.expandByScalar(.05);
    dvere.interier(S);dvere.nacti(D.dvere,DV);if(voda){voda(I).nacti(x.voda);grp.add(voda(I).grp);}grp.add(dvere.grp);
    if(cislo(x.dole)&&x.dole.length===2)uni.uVnD.value.fromArray(x.dole);if(D.vnitrek){uni.uVnA.value.fromArray(D.vnitrek);uni.uVnB.value.fromArray(D.vnitrek,3);}if(cislo(x.balkon)&&x.balkon.length===3)uni.uVnC.value.fromArray(x.balkon);if(cislo(x.nika)&&x.nika.length===4)uni.uVnG.value.fromArray(x.nika);SK=(x.skrz||[]).filter(b=>cislo(b)&&b.length===6).slice(0,12);SK.forEach((b,i)=>{uni.uSkA.value[i].fromArray(b);uni.uSkB.value[i].fromArray(b,3);});// křesla u stolů: každému dílu patří nejbližší místo k sezení
    BZ.forEach((z,i)=>{if(i<5)return;const b=new THREE.Box3();for(const [o] of z.L)b.expandByObject(o);z.c=b.getCenter(new THREE.Vector3());let q=null,n=.4;for(const s of D.sezeni||[])if(s[0]==='židli'){const d=Math.hypot(s[2][0]-z.c.x,s[2][2]-z.c.z);if(d<n&&Math.abs(s[2][1]-z.c.y)<.6){n=d;q=s;}}if(q){z.smer=new THREE.Vector3(q[3][0],0,q[3][1]).normalize();q.kr=i;}});
    I.byl=null;I.zevnitr(false);return grp;};
  return I;}
