// Roční období podle zvoleného data: zima se sněhem, podzim s barevným a padajícím listím.
// Sníh i listí se kreslí přímo v povrchu materiálů (oprav), takže fungují na zemi, střechách, autech i zídkách.
// Kam z nebe dopadne, určuje výšková mapa shora (mapa): pod balkony, v garáži ani pod pergolou nic neleží.
export function obdobi(datum){const [,m,d]=datum.split('-').map(Number),k=m*100+d,x=new Date(Date.UTC(2001,m-1,d)),den=(x-Date.UTC(2001,0,1))/864e5,ram=(a,b)=>{const t=Math.max(0,Math.min(1,(den-a)/(b-a)));return t*t*(3-2*t);};
  const zima=k>=1201||k<=229,podzim=k>=915&&k<=1130;
  const kv=(a,b,c,d)=>Math.min(ram(a,b),1-ram(c,d)),kvet=[kv(97,104,116,123),kv(97,105,115,122),kv(102,110,124,132),kv(84,92,110,118)];   // třešeň a švestka, muchovník, sakura, šácholan
  return {kvet,okv:Math.max(kv(106,112,120,128),kv(114,120,130,138)),mlade:Math.min(ram(92,100),1-ram(135,170)),n:zima?'zima':podzim?'podzim':k<=531?'jaro':'léto',snih:zima?1:0,barva:podzim?ram(260,296):zima?1:0,zem:podzim?ram(276,304):0,opad:zima||den<96?1:den<130?1-ram(96,129):podzim?.03+.92*Math.pow(ram(278,330),1.4):0};}
// barvy listí na podzim podle polí v modely/listi.webp (lineárně, dvojice odstínů); smrk, tis a zerav zůstávají zelené
const PAL=[[.56,.40,.03,.44,.32,.06],[.56,.13,.03,.62,.28,.03],[.42,.29,.08,.30,.19,.07],[.56,.36,.04,.40,.20,.05],[.68,.46,.03,.56,.41,.06],[.42,.32,.06,.27,.17,.05],[.36,.07,.05,.46,.20,.03],[.56,.09,.03,.62,.22,.02],
  [.62,.15,.03,.68,.36,.02],[.55,.44,.06,.36,.34,.08],[.62,.46,.05,.42,.38,.08],[.38,.17,.05,.46,.26,.06],[0,0,0,0,0,0],[0,0,0,0,0,0],[0,0,0,0,0,0],[.60,.19,.03,.64,.35,.03]];
const f3=v=>v.map(x=>x.toFixed(3)).join();
const HL=`uniform vec4 uDst;uniform vec4 uSz;uniform vec4 uSzO;uniform vec2 uSzY;uniform sampler2D tSzV,tSzK;
float szH(vec2 p){p=fract(p*vec2(.1031,.1030));p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.x);}
float szN2(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(szH(i),szH(i+vec2(1.,0.)),f.x),mix(szH(i+vec2(0.,1.)),szH(i+vec2(1.,1.)),f.x),f.y);}
vec2 szUv(vec2 p){return (p-uSzO.xy)*uSzO.z;}
float szIn(vec2 q){vec2 e=min(q,1.-q);return step(.002,min(e.x,e.y));}
float szTop(vec2 q){return uSzY.x-texture2D(tSzV,vec2(q.x,1.-q.y)).r*uSzY.y;}
float szKor(vec2 q){return szIn(q)>.5?texture2D(tSzK,q).r:.22;}
`;
const LIST=`vec3 szPal(float r){return r<.30?vec3(.56,.38,.04):r<.50?vec3(.44,.22,.05):r<.66?vec3(.58,.17,.03):r<.80?vec3(.27,.14,.05):r<.92?vec3(.50,.42,.07):vec3(.40,.06,.03);}
`;
export function vytvorSezonu(THREE,{renderer,scene,mobil=false,klid=false,vitr}){
  const VEL=170,PX=mobil?1024:2048,Y1=60,Y0=-14,CX=4,CZ=8;
  const jedna=(v)=>{const t=new THREE.DataTexture(new Uint8Array([v,v,v,255]),1,1);t.needsUpdate=true;return t;};
  const uni={uDst:{value:new THREE.Vector4()},uJar:{value:new THREE.Vector4()},uMla:{value:0},uPet:{value:0},tSzKv:{value:jedna(0)},uSz:{value:new THREE.Vector4(0,0,0,0)},uSzO:{value:new THREE.Vector4(CX-VEL/2,CZ-VEL/2,1/VEL,1/PX)},uSzY:{value:new THREE.Vector2(Y1,Y1-Y0)},tSzT:{value:jedna(0)},uSzTO:{value:new THREE.Vector2()},uSzTS:{value:new THREE.Vector2()},tSzU:{value:jedna(0)},uSzUO:{value:new THREE.Vector2()},uSzUS:{value:new THREE.Vector2()},tSzV:{value:jedna(255)},tSzK:{value:jedna(40)}};   // uSz: sníh, listí na zemi, barva listí, opadané koruny
  const S={uni,on:true,o:null,cil:null,grp:new THREE.Group(),pripraveno:false};S.grp.name='sezona';S.grp.visible=false;scene.add(S.grp);

  // ---- výšková mapa: hloubka pohledu kolmo dolů, bez zeleně, lidí a vnitřku domu ----
  let rt=null;const kam=new THREE.OrthographicCamera(-VEL/2,VEL/2,VEL/2,-VEL/2,0,Y1-Y0);kam.position.set(CX,Y1,CZ);kam.up.set(0,0,-1);kam.lookAt(CX,0,CZ);kam.updateMatrixWorld(true);
  const prazdny=new THREE.MeshBasicMaterial({side:THREE.DoubleSide,colorWrite:false});
  S.mapa=(skryj)=>{if(!rt){rt=new THREE.WebGLRenderTarget(PX,PX,{depthBuffer:true,minFilter:THREE.NearestFilter,magFilter:THREE.NearestFilter});rt.depthTexture=new THREE.DepthTexture(PX,PX,THREE.UnsignedIntType);}
    const L=[],A=[],h=o=>{if(o&&o.visible){o.visible=false;L.push(o);}};skryj.forEach(h);
    scene.traverse(o=>{if(o.isLOD&&o.autoUpdate){o.autoUpdate=false;A.push(o);}if(o.isSprite||o.isPoints||o.isLine)h(o);else if(o.isMesh&&o.material){const n=(o.material.name||'')+' '+o.name;if(/pletivo|zabradli|lampa|travnik|zahon|stromy_|kere_|svetla|obloha/.test(n)||o.material.isShaderMaterial)h(o);}});
    const t=renderer.getRenderTarget(),sa=renderer.shadowMap.autoUpdate,sn=renderer.shadowMap.needsUpdate,bg=scene.background,ov=scene.overrideMaterial;renderer.shadowMap.autoUpdate=false;renderer.shadowMap.needsUpdate=false;scene.background=null;scene.overrideMaterial=prazdny;
    renderer.setRenderTarget(rt);renderer.clear();renderer.render(scene,kam);renderer.setRenderTarget(t);
    scene.overrideMaterial=ov;scene.background=bg;renderer.shadowMap.autoUpdate=sa;renderer.shadowMap.needsUpdate=sn;L.forEach(o=>o.visible=true);A.forEach(o=>o.autoUpdate=true);uni.tSzV.value=rt.depthTexture;};
  // ---- kde padá listí: pod korunami nejvíc, po větru o kus dál ----
  S.koruny=L=>{const n=512,c=document.createElement('canvas');c.width=c.height=n;const x=c.getContext('2d'),k=n/VEL;x.fillStyle='rgb(26,26,26)';x.fillRect(0,0,n,n);x.globalCompositeOperation='lighter';
    for(const t of L){const r=Math.max(1.2,t.r)*2.1*k,X=(t.x+.6-CX+VEL/2)*k,Z=(t.z+.25-CZ+VEL/2)*k;if(X<-r||Z<-r||X>n+r||Z>n+r)continue;const g=x.createRadialGradient(X,Z,0,X,Z,r),v=Math.round(80+110*Math.min(1,t.h/9));g.addColorStop(0,`rgb(${v},${v},${v})`);g.addColorStop(.45,`rgb(${v*.75|0},${v*.75|0},${v*.75|0})`);g.addColorStop(1,'rgb(0,0,0)');x.fillStyle=g;x.fillRect(X-r,Z-r,2*r,2*r);}
    const t=new THREE.CanvasTexture(c);t.flipY=false;t.colorSpace=THREE.NoColorSpace;t.generateMipmaps=false;t.minFilter=THREE.LinearFilter;if(S._k)S._k.dispose();S._k=uni.tSzK.value=t;};

  // ---- sníh a spadané listí v povrchu materiálu ----
  const hotove=new WeakSet(),VYN=/sklo|glass|lens|zaclona|zaluzie|interier|svetl|light|lampa|pletivo|obloha|clovek|kocka|motyl|castice|statika|konstrukce|^kon_|voda_/i;
  S.oprav=m=>{if(m.name==='zahon_rostliny'&&!hotove.has(m)){S.trvalky(m);return true;}if(hotove.has(m)||!m.isMeshStandardMaterial||m.transparent||VYN.test(m.name||''))return false;hotove.add(m);
    const n=(m.name||'').toLowerCase(),mekke=/trav|teren|zahon|mulc|hlin|hneda|kura|stromy|kere|listi/.test(n),druh=/vozovka|asfalt/.test(n)?1:/chodnik|zula|^dlazba|mustek/.test(n)?2:/kura|stromy_drevo/.test(n)?3:m.userData.listi?(m.userData.listi[0]===3?4:5):0;
    const pred=m.onBeforeCompile,klic=m.customProgramCacheKey;
    m.onBeforeCompile=(s,r)=>{if(pred)pred.call(m,s,r);if(s.fragmentShader.includes('vSzW'))return;Object.assign(s.uniforms,uni);
      s.vertexShader='varying vec3 vSzW;\n'+s.vertexShader.replace('#include <project_vertex>','#include <project_vertex>\n{vec4 q=vec4(transformed,1.);\n#ifdef USE_BATCHING\nq=batchingMatrix*q;\n#endif\n#ifdef USE_INSTANCING\nq=instanceMatrix*q;\n#endif\nvSzW=(modelMatrix*q).xyz;}');
      s.fragmentShader='varying vec3 vSzW;\n'+HL+LIST+`float szKryt(vec3 p,float r){vec2 q=szUv(p.xz);if(szIn(q)<.5)return 1.;vec2 t=q/uSzO.w-.5,i=floor(t),f=smoothstep(0.,1.,t-i);i=(i+.5)*uSzO.w;float a=uSzO.w,y=p.y+.20;
float s=mix(mix(step(szTop(i),y),step(szTop(i+vec2(a,0.)),y),f.x),mix(step(szTop(i+vec2(0.,a)),y),step(szTop(i+vec2(a)),y),f.x),f.y);return s;}
// jedna vrstva spadaných listů: v každém políčku nejvýš jeden, natočený a jinak barevný
vec4 szList(vec2 p,float hu){vec2 i=floor(p),f=fract(p)-.5;float r=szH(i+3.1),r2=szH(i+71.7),r3=szH(i.yx+19.3);if(r>hu)return vec4(0.);f-=(vec2(r2,r3)-.5)*.34;float a=r3*6.283;f=mat2(cos(a),-sin(a),sin(a),cos(a))*f;
float y=f.y/.33,w=(.16+.07*r2)*sqrt(max(0.,1.-y*y))*(1.-.35*y);float d=w-abs(f.x);if(abs(y)>1.||d<0.)return vec4(0.);
return vec4(szPal(fract(r*7.3+r2))*(.72+.5*r3)*(1.-.30*smoothstep(.02,.0,abs(f.x))),1.);}
`+s.fragmentShader.replace('#include <emissivemap_fragment>',`float szS=0.;
if(uSz.x+uSz.y${druh===4?'+uSz.z':''}>.001){vec3 szG=normalize(cross(dFdx(vSzW),dFdy(vSzW)));if(dot(szG,vSzW-cameraPosition)>0.)szG=-szG;float szU=szG.y,szD=length(vSzW-cameraPosition);
${druh===4?'{float L=dot(diffuseColor.rgb,vec3(.3,.6,.1)),q=szN2(vSzW.xz*1.3+vSzW.y);diffuseColor.rgb=mix(diffuseColor.rgb,mix(vec3(.60,.36,.05),vec3(.42,.20,.06),max(q,uSz.x))*clamp(L*5.5,.12,1.15),uSz.z*(.12+.42*smoothstep(.35,.75,q)));}':''}
#ifndef SZ_BEZ
if(uSz.y>.001&&szU>.80){float kr=szKryt(vSzW,2.);if(kr>0.){vec2 p=vSzW.xz;float sh=szN2(p*.55)*.65+szN2(p*1.9)*.35,hu=uSz.y*szKor(szUv(p))*(.35+1.5*smoothstep(.28,.75,sh))*kr*smoothstep(.80,.95,szU)${druh===1?'*.55':''};
float fw=max(length(dFdx(p)),length(dFdy(p))),dal=smoothstep(.012,.045,fw);vec3 blz=diffuseColor.rgb;float k=0.;
if(dal<1.){for(int i=0;i<4;i++){float fi=float(i);vec2 q=mat2(.8,-.6,.6,.8)*(p+fi*3.17);if(i==1||i==3)q=q.yx;vec4 l=szList(q*(11.5+1.3*fi)+fi*17.3,hu);if(l.a>0.){blz=l.rgb;k=1.;}}}
vec3 dl=mix(diffuseColor.rgb,mix(vec3(.40,.24,.05),vec3(.50,.32,.05),sh),clamp(hu*.65,0.,.7));diffuseColor.rgb=mix(blz,dl,dal);roughnessFactor=mix(roughnessFactor,.72,max(k,hu*dal));}}
if(uSz.x>.001&&szU>.12){vec2 p=vSzW.xz;float n1=szN2(p*.31),n2=szN2(p*2.1),n3=szN2(p*9.+vSzW.y*7.);
${druh===3?'float k=smoothstep(.30,.75,szU+(n3-.5)*.5)*smoothstep(.15,.45,n2+.15);':'float k=smoothstep(.34,.62,szU+(n2-.5)*.22)*szKryt(vSzW,1.6);'}
k*=smoothstep(0.,.35,uSz.x*1.35-n1*.35);vec3 sn=mix(vec3(.86,.88,.92),vec3(.94,.95,.96),n2*.6+n1*.4);
${druh===1?`{float st=0.;if(abs(p.x-10.)<140.&&p.y<-9.&&p.y>-22.){float z=p.y+15.6+(n1-.5)*.5;st=max(1.-smoothstep(.16,.42,abs(abs(z+1.5)-.78)),1.-smoothstep(.16,.42,abs(abs(z-1.5)-.78)));}
k*=1.-.80*st*(.55+.45*n2);sn=mix(sn,vec3(.55,.56,.58),.30*(1.-n1)+.25*st);}`:druh===2?'k*=.30+.70*smoothstep(.34,.60,n1*.45+n2*.35+n3*.20);':''}
float zr=pow(szH(floor(vSzW.xz*420.)+floor(vSzW.y*420.)),60.)*(1.-smoothstep(1.5,7.,szD));
diffuseColor.rgb=mix(diffuseColor.rgb,sn,k);roughnessFactor=mix(roughnessFactor,mix(.88,.25,zr),k);metalnessFactor*=1.-k;szS=k;
vec2 e=vec2(.05,0.);float b=szN2(p*3.1)+.35*szN2(p*8.7),bx=szN2((p+e.xy)*3.1)+.35*szN2((p+e.xy)*8.7),bz=szN2((p+e.yx)*3.1)+.35*szN2((p+e.yx)*8.7);
vec3 wn=normalize(szG-vec3(bx-b,0.,bz-b)*.55*(1.-smoothstep(8.,40.,szD)));${druh===3?'':'normal=normalize(mix(normal,normalize((viewMatrix*vec4(wn,0.)).xyz),k*.9));'}}
#endif
}
if(uDst.x>.001){vec3 mG=normalize(cross(dFdx(vSzW),dFdy(vSzW)));if(dot(mG,vSzW-cameraPosition)>0.)mG=-mG;float mU=mG.y,mK=szKryt(vSzW,1.6)*smoothstep(-.15,.45,mU+.12)*uDst.x*(1.-szS);
if(mK>.002){vec2 p=vSzW.xz;float n1=szN2(p*.37+5.3),n2=szN2(p*1.45+1.7),mD=length(vSzW-cameraPosition),kv=min(1.,mK*(.75+.5*n2));
#ifndef USE_CLEARCOAT
diffuseColor.rgb*=mix(vec3(1.),vec3(.58,.59,.61),kv*(1.-metalnessFactor*.8));roughnessFactor=mix(roughnessFactor,min(roughnessFactor,.34+.20*n2),kv*.9);
#endif
${mekke?'':`float lo=smoothstep(.55,.66,n1*.72+n2*.28)*smoothstep(.985,.998,mU)*uDst.w*smoothstep(.25,.9,mK);vec3 mN=mG;
if(mU>.9&&uDst.y>.01&&mD<26.){vec2 w=vec2(0.);for(int i=0;i<2;i++){float fi=float(i);vec2 q=p*(3.1+fi*1.7)+fi*7.7,c=floor(q),f=fract(q)-.5;float r=szH(c+fi*31.),t=fract(uDst.z*(.85+.5*r)+r*9.);vec2 o=(vec2(szH(c+3.),szH(c+9.))-.5)*.4;f-=o;float l=length(f)+1e-4,g=(l-t*.42);w+=f/l*sin(g*46.)*exp(-g*g*190.)*(1.-t)*step(r,.35+.6*uDst.y);}
mN=normalize(mG+vec3(w.x,0.,w.y)*(.10+.30*lo)*(1.-smoothstep(9.,26.,mD)));}
diffuseColor.rgb*=1.-.55*lo;roughnessFactor=mix(roughnessFactor,.035,lo);metalnessFactor*=1.-lo;normal=normalize(mix(normal,normalize((viewMatrix*vec4(mN,0.)).xyz),max(lo,.35*kv*step(.9,mU))));`}}}
#include <emissivemap_fragment>`).replace('#include <lights_physical_fragment>','#include <lights_physical_fragment>\n#ifdef USE_CLEARCOAT\nmaterial.clearcoat*=1.-szS;\n#endif');};
    m.customProgramCacheKey=()=>(klic?klic.call(m):'')+'|sz'+druh;m.needsUpdate=true;return true;};

  // ---- koruny: podzimní barvy podle druhu, opadávání po větévkách, sníh na jehličí ----
  const OPAD=`uniform vec4 uSz,uJar;varying float vSzS;varying float vSzK;varying vec3 vSzP;float szKarta(){return fract(sin(float(gl_VertexID/4)*12.9898+4.1)*43758.5453);}
`,opad=(uv)=>`{vec2 c=floor(${uv}*4.);float ix=c.x+(3.-c.y)*4.;vSzS=ix>11.5&&ix<14.5?1.:0.;float r=szKarta(),o=uSz.w;float kt=ix==15.||ix==6.?1.:ix==7.?2.:ix==1.?3.:ix==2.?4.:0.,km=kt==1.?uJar.x:kt==2.?uJar.y:kt==3.?uJar.z:kt==4.?uJar.w:0.;vSzK=fract(r*7.77)<km*.93?kt:0.;
if(vSzS<.5&&vSzK<.5&&r<o)gl_Position=vec4(2.,2.,2.,1.);}`;
  S.listi=(m,dm)=>{for(const M of [m,dm]){const pred=M.onBeforeCompile,stin=M===dm;M.onBeforeCompile=(s,r)=>{if(pred)pred.call(M,s,r);s.uniforms.uSz=uni.uSz;s.uniforms.uJar=uni.uJar;s.uniforms.uDst=uni.uDst;s.uniforms.uMla=uni.uMla;s.uniforms.tSzKv=uni.tSzKv;
      const VP='#ifdef USE_INSTANCING\nvSzP=(modelMatrix*instanceMatrix*vec4(transformed,1.)).xyz;\n#else\nvSzP=(modelMatrix*vec4(transformed,1.)).xyz;\n#endif\n';
      s.vertexShader=OPAD+s.vertexShader.replace(/\}\s*$/,VP+opad('uv')+'}');
      if(stin)return;
      s.fragmentShader=`uniform vec4 uSz,uDst;uniform float uMla;uniform sampler2D tSzKv;varying float vSzS;varying float vSzK;varying vec3 vSzP;const vec3 SZA[16]=vec3[16](${PAL.map(p=>`vec3(${f3(p.slice(0,3))})`).join()});const vec3 SZB[16]=vec3[16](${PAL.map(p=>`vec3(${f3(p.slice(3))})`).join()});
float szH(vec3 p){p=fract(p*.1031);p+=dot(p,p.zyx+31.32);return fract((p.x+p.y)*p.z);}float szN3(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(mix(szH(i),szH(i+vec3(1,0,0)),f.x),mix(szH(i+vec3(0,1,0)),szH(i+vec3(1,1,0)),f.x),f.y),mix(mix(szH(i+vec3(0,0,1)),szH(i+vec3(1,0,1)),f.x),mix(szH(i+vec3(0,1,1)),szH(i+vec3(1,1,1)),f.x),f.y),f.z);}
`+s.fragmentShader.replace('#include <color_fragment>',`float szL=dot(diffuseColor.rgb,vec3(.25,.65,.10));
#include <color_fragment>
if(vSzK>.5){float k=floor(vSzK-.5);vec2 f=fract(vMapUv*4.);f=clamp(f,.004,.996);vec4 q=textureGrad(tSzKv,vec2(mod(k,2.)+f.x,1.-floor(k*.5)+f.y)*.5,dFdx(vMapUv)*2.,dFdy(vMapUv)*2.);
#if defined( USE_COLOR ) || defined( USE_COLOR_ALPHA )
float sv=clamp(dot(vColor.rgb,vec3(.25,.65,.10))*1.05,.45,1.05);
#else
float sv=1.;
#endif
diffuseColor=vec4(q.rgb*sv,q.a);}
else if(uMla>.001&&vSzS<.5){float l=dot(diffuseColor.rgb,vec3(.25,.65,.10));diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.84,1.20,.30)*l*1.32,uMla*.66);}
`).replace('#include <roughnessmap_fragment>',`#include <roughnessmap_fragment>
if(uDst.x>.001){diffuseColor.rgb*=1.-.20*uDst.x;roughnessFactor=mix(roughnessFactor,.42,uDst.x*.8);}
if(uSz.z>.001&&vSzS<.5){vec2 c=floor(vMapUv*4.);int ix=int(clamp(c.x+(3.-c.y)*4.,0.,15.));float L=dot(diffuseColor.rgb,vec3(.25,.65,.10)),a=szN3(vSzP*.23),b=szN3(vSzP*1.7+9.);
vec3 t=mix(SZA[ix],SZB[ix],smoothstep(.30,.70,b*.7+a*.3))*clamp(L*7.,.10,1.35);diffuseColor.rgb=mix(diffuseColor.rgb,t,smoothstep(0.,.45,uSz.z*1.45-a*.75-b*.20));if(uSz.x>.5)diffuseColor.rgb=vec3(.16,.11,.075)*(.5+b);}
`).replace('#include <emissivemap_fragment>',`if(uSz.x>.001){vec3 w=normalize((vec4(normal,0.)*viewMatrix).xyz);float k=smoothstep(.10,.80,w.y+(szN3(vSzP*2.6)-.5)*1.1)*uSz.x*(vSzS>.5?.72:.6);diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.84,.88,.94),k);roughnessFactor=mix(roughnessFactor,.9,k);}
#include <emissivemap_fragment>`);};
      const kl=M.customProgramCacheKey;M.customProgramCacheKey=()=>(kl?kl.call(M):'')+'|szl';M.needsUpdate=true;hotove.add(M);}};
  // trvalky: na podzim zlátnou, v zimě stojí suché a zasněžené
  S.trvalky=m=>{if(hotove.has(m))return;hotove.add(m);const pred=m.onBeforeCompile,kl=m.customProgramCacheKey;m.onBeforeCompile=(s,r)=>{pred.call(m,s,r);s.uniforms.uSz=uni.uSz;
      s.vertexShader='uniform vec4 uSz;varying vec3 vSzP;varying float vSzV;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nvSzV=position.y;transformed.y*=1.-.38*uSz.x;transformed.xz*=1.-.16*uSz.x;vSzP=(modelMatrix*instanceMatrix*vec4(transformed,1.)).xyz;');
      s.fragmentShader='uniform vec4 uSz;varying vec3 vSzP;varying float vSzV;\n'+HL.slice(HL.indexOf('float szH'),HL.indexOf('vec2 szUv'))+s.fragmentShader.replace('#include <emissivemap_fragment>',`if(uSz.z>.001){float L=dot(diffuseColor.rgb,vec3(.3,.6,.1)),q=szN2(vSzP.xz*1.6),z=max(0.,diffuseColor.g-max(diffuseColor.r,diffuseColor.b)*.95);
vec3 t=mix(vec3(.46,.31,.12),vec3(.30,.17,.08),q)*clamp(L*4.5+.12,.2,1.2);diffuseColor.rgb=mix(diffuseColor.rgb,t,max(uSz.x*.93,uSz.z*.72*smoothstep(.15,.65,q+uSz.z*.25)*smoothstep(0.,.03,z)));
if(uSz.x>.001){vec3 w=normalize((vec4(normal,0.)*viewMatrix).xyz);float k=smoothstep(.15,.75,abs(w.y)+(szN2(vSzP.xz*23.+vSzP.y*17.)-.5)*.7)*uSz.x*.9;k=max(k,(1.-smoothstep(.0,.07,vSzV))*uSz.x);diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.86,.89,.94),k);}}
#include <emissivemap_fragment>`);};m.customProgramCacheKey=()=>(kl?kl.call(m):'')+'|szt';m.needsUpdate=true;};

  // ---- částice: vločky, letící listí a listí ležící kolem kamery ----
  let sd=17;const rnd=()=>{sd=(sd*16807)%2147483647;return sd/2147483647;};const pu={uT:{value:0},uV:{value:new THREE.Vector3()},uPx:{value:900},uJas:{value:new THREE.Color(1,1,1)},uK:{value:0}};
  const pridej=o=>{o.frustumCulled=false;o.raycast=()=>{};o.userData.lo=true;o.castShadow=false;S.grp.add(o);return o;};
  let vlocky=null,leti=null,lezi=null;
  // vločky a letící listí nesmějí do domu (místnosti po patrech)
  const DUM='bool szDum(vec3 p){return p.x>.1&&p.x<8.4&&(p.y<8.6?p.z>.1&&p.z<8.35&&p.y>-1.:p.y<11.4?p.z>-.4&&p.z<9.45:p.y<14.4&&p.z>.6&&p.z<9.45);}\n';
  function vyrob(){
    {const N=mobil?2600:20000,P=new Float32Array(N*4);for(let i=0;i<N*4;i++)P[i]=rnd();const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(new Float32Array(N*3),3));g.setAttribute('aR',new THREE.BufferAttribute(P,4));
      vlocky=pridej(new THREE.Points(g,new THREE.ShaderMaterial({transparent:true,depthWrite:false,uniforms:{...uni,...pu},vertexShader:HL.replace('uniform vec4 uSz;','')+DUM+`attribute vec4 aR;uniform float uT,uPx,uK;uniform vec3 uV;varying float vA;
void main(){float vel=aR.w<.35?1.:aR.w<.75?2.3:5.;vec3 K=vec3(15.,10.,15.)*vel;float r=fract(aR.w*17.3);
vec3 w=aR.xyz*K+uV*(.75+.5*r)+vec3(sin(uT*(.7+r)+aR.x*40.),0.,cos(uT*(.6+r)+aR.z*40.))*.28;vec3 p=cameraPosition+mod(w-cameraPosition,K)-K*.5;
vec4 m=viewMatrix*vec4(p,1.);gl_Position=projectionMatrix*m;float d=length(m.xyz),z=(.014+.016*r*r)*(vel>4.?2.4:vel>2.?1.5:1.)*uPx/max(-m.z,.05);gl_PointSize=clamp(z,1.7,${mobil?'14.':'20.'});
vec3 e=abs(p-cameraPosition)/(K*.5);vA=uK*min(1.,.35+z/2.6)*smoothstep(.25,1.1,d)*(1.-smoothstep(.75,1.,max(e.x,max(e.y,e.z))));
vec2 q=szUv(p.xz);if(szIn(q)>.5&&p.y<szTop(q)-.02||szDum(p))vA=0.;if(vA<.01)gl_Position=vec4(2.,2.,2.,1.);}`,
        fragmentShader:'uniform vec3 uJas;varying float vA;void main(){float r=length(gl_PointCoord-.5)*2.;float a=vA*(1.-smoothstep(.35,1.,r))*.92;if(a<.01)discard;gl_FragColor=vec4(uJas,a);}'})));vlocky.name='sezona_vlocky';vlocky.renderOrder=3;}
    // list: zkroucená ploška ve tvaru listu, tvar ořezává shader
    const plocha=()=>{const g=new THREE.InstancedBufferGeometry(),p=[],u=[],I=[];for(let j=0;j<=3;j++)for(let i=0;i<=2;i++){p.push(i/2-.5,0,j/3-.5);u.push(i/2,j/3);}for(let j=0;j<3;j++)for(let i=0;i<2;i++){const a=j*3+i;I.push(a,a+3,a+1,a+1,a+3,a+4);}
      g.setAttribute('position',new THREE.Float32BufferAttribute(p,3));g.setAttribute('normal',new THREE.Float32BufferAttribute(p.map((_,i)=>i%3===1?1:0),3));g.setAttribute('uv',new THREE.Float32BufferAttribute(u,2));g.setIndex(I);g.boundingSphere=new THREE.Sphere(new THREE.Vector3(),1e4);return g;};
    const TVAR='varying vec2 vLu;varying vec3 vLb;\n',tvar=`{vec2 q=vLu*2.-1.;float t=q.y,s=sin(vLu.y*34.)*.045;float w=.72*sqrt(max(0.,1.-t*t))*(1.-.30*t)+s*(1.-abs(t));if(abs(q.x)>w&&!(abs(q.x)<.05&&t>.8))discard;diffuseColor.rgb=vLb*(1.-.28*(1.-smoothstep(.02,.09,abs(q.x))))*(.86+.28*smoothstep(0.,1.,abs(sin(t*9.+abs(q.x)*5.))));}`;
    const mat=(jm,vert)=>{const m=new THREE.MeshStandardMaterial({side:THREE.DoubleSide,roughness:.7,metalness:0,alphaTest:.5});m.name=jm;hotove.add(m);m.onBeforeCompile=s=>{Object.assign(s.uniforms,uni,pu);s.vertexShader=HL+DUM+LIST+TVAR+'attribute vec4 aL;uniform sampler2D tSzT,tSzU;uniform vec2 uSzTO,uSzTS,uSzUO,uSzUS;uniform float uT,uK,uPet;uniform vec3 uV;\n'+s.vertexShader.replace('#include <beginnormal_vertex>',vert).replace('#include <begin_vertex>','vec3 transformed=lp;');
        s.fragmentShader=TVAR+s.fragmentShader.replace('#include <map_fragment>',tvar).replace('#include <alphatest_fragment>','').replace('#include <opaque_fragment>','outgoingLight+=diffuseColor.rgb*.10*vec3(1.,.9,.5);\n#include <opaque_fragment>');};m.customProgramCacheKey=()=>jm;return m;};
    const instance=(N)=>{const a=new Float32Array(N*4);for(let i=0;i<N*4;i++)a[i]=rnd();return new THREE.InstancedBufferAttribute(a,4);};
    const TV='float r1=fract(aL.w*13.7),r2=fract(aL.w*91.3),r3=fract(aL.w*37.1);vLu=uv;vLb=mix(szPal(r1)*(.75+.5*r2),mix(vec3(.90,.86,.86),vec3(.88,.58,.68),step(.55,r2)),uPet);float vel=(.055+.045*r3)*(1.-.62*uPet);vec3 a=vec3(position.x*vel*.8,0.,position.z*vel);a.y=vel*(abs(position.x)*(.5*r1)+position.z*position.z*(.9*r2-.2));vec3 nn=normalize(vec3(-sign(position.x)*.5*r1,1.,-position.z*1.2*r2));\n';
    {const N=mobil?150:900,g=plocha();g.setAttribute('aL',instance(N));g.instanceCount=N;
      leti=pridej(new THREE.Mesh(g,mat('sezona_leti',TV+`vec3 K=vec3(26.,8.,26.);float ry=uT*(1.3+2.2*r1)+r2*6.28,rx=sin(uT*(1.6+r3)+r1*9.)*1.25+uT*step(.6,r3)*2.6;
vec3 w=aL.xyz*K+uV*vec3(.6+.9*r1,.55+.8*r2,.6+.9*r1)+vec3(sin(uT*(1.1+r2)+r1*20.),.35*sin(uT*(1.7+r1)+r2*17.),cos(uT*(.9+r3)+r2*20.))*(.35+.5*r3);vec3 p=cameraPosition+mod(w-cameraPosition,K)-K*.5;
mat3 R=mat3(cos(ry),0.,-sin(ry),0.,1.,0.,sin(ry),0.,cos(ry))*mat3(1.,0.,0.,0.,cos(rx),sin(rx),0.,-sin(rx),cos(rx));vec2 q=szUv(p.xz);float kde=clamp(.30+szKor(q)*1.3,0.,1.),d=distance(p,cameraPosition);
float z=uK*step(aL.w,kde*(1.-.55*uPet))*smoothstep(.4,1.1,d)*(1.-smoothstep(10.,13.,max(abs(p.x-cameraPosition.x),abs(p.z-cameraPosition.z))));if(szIn(q)>.5&&p.y<szTop(q)+.03||szDum(p))z=0.;vec3 lp=p+R*a*z;vec3 objectNormal=R*nn;\n`)));leti.name='sezona_leti';leti.receiveShadow=true;}
    {const N=mobil?2600:21000,B=mobil?11:26,g=plocha();g.setAttribute('aL',instance(N));g.instanceCount=N;
      lezi=pridej(new THREE.Mesh(g,mat('sezona_lezi',TV+`vec2 K=vec2(${B.toFixed(1)}),c=cameraPosition.xz,p=c+mod(aL.xy*K-c,K)-K*.5,q=szUv(p);float d=distance(p,c),y=szTop(q),yx=szTop(q+vec2(uSzO.w,0.)),yz=szTop(q+vec2(0.,uSzO.w));vec2 sk=vec2(yx-y,yz-y)*uSzO.z/uSzO.w*${(1).toFixed(1)};
float sh=szN2(p*.55)*.65+szN2(p*1.9)*.35,hu=uSz.y*szKor(q)*(.35+1.5*smoothstep(.28,.75,sh));float z=step(aL.z,hu*1.15)*(1.-smoothstep(K.x*.36,K.x*.5,d))*step(abs(sk.x)+abs(sk.y),.9)*szIn(q);
float ry=r2*6.283;mat3 R=mat3(cos(ry),0.,-sin(ry),0.,1.,0.,sin(ry),0.,cos(ry));vec2 tq=(p-uSzTO)*uSzTS;float szTr=szIn(tq)>.5?texture2D(tSzT,tq).g:0.;tq=(p-uSzUO)*uSzUS;if(szIn(tq)>.5)szTr=max(szTr,texture2D(tSzU,tq).g);vec3 b=R*a*z;b.y+=dot(sk,b.xz);vec3 lp=vec3(p.x,y+.006+.022*r3*r3+szTr*(.022+.018*r3),p.y)+b;vec3 objectNormal=normalize(R*nn-vec3(sk.x,0.,sk.y));if(z<.02)lp=vec3(0.,-500.,0.);\n`)));lezi.name='sezona_lezi';lezi.receiveShadow=true;}
  }
  // ---- řízení ----
  let odkdy=0,fronta=[],mapaT=0,sig='',projdi=0;
  S.nastav=(datum)=>{const o=obdobi(datum);if(S.prsi)o.snih=0;if(o.kvet.some(v=>v>0)&&!S.kv){S.kv=1;new THREE.TextureLoader().load((window.ot||(x=>x))('modely/kvety.webp'),t=>{t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=4;uni.tSzKv.value=t;S.kv=2;S.zmenaKv&&S.zmenaKv();});}odkdy=performance.now();S.o=o;S.zmena=true;return o;};
  S.aktivni=()=>!!S.o&&S.on&&(S.o.snih>0||S.o.barva>0||S.o.zem>0||S.o.okv>0||S.prsi||uni.uDst.value.x>.001);
  const VYNECH=o=>o.name==='interier'||o.name==='sezona';
  // skryj = co do výškové mapy nepatří; stromy = seznam listnáčů; leaf = zobrazené listí
  S.tick=(dt,{cam,sig:sg,travnik,skryj,stromy,dite,pozdrz,jas,vitr:v,smer,px,castice})=>{const a=S.aktivni(),u=uni.uSz.value,o=S.o||{snih:0,zem:0,barva:0,opad:0};
    u.w=S.listy===false?1:o.opad;{const k=S.on&&S.kv===2&&o.kvet&&S.listy!==false?1:0,q=o.kvet||[0,0,0,0];uni.uJar.value.set(q[0]*k,q[1]*k,q[2]*k,q[3]*k);uni.uMla.value=S.on?o.mlade||0:0;uni.uPet.value=o.okv>0?1:0;}if(!a&&!S.pripraveno){u.z=o.barva&&S.on?o.barva:0;return;}
    if(a&&!pozdrz){if(!S.pripraveno){S.pripraveno=true;vyrob();travnik.forEach((t,i)=>{if(!t)return;const k='TU'[i];uni['tSz'+k].value=t.uMask.value;uni['uSz'+k+'O'].value=t.uO.value;uni['uSz'+k+'S'].value=t.uS.value;});S.koruny(stromy());S._st=stromy();}
      if(S._st!==stromy()){S._st=stromy();S.koruny(S._st);}
      // nové materiály (dlaždice se načítají za chůze) se upravují po několika, aby obraz neztuhl
      if((projdi-=dt)<=0){projdi=1.2;const M=new Set(),jdi=q=>{if(VYNECH(q)||dite&&dite(q))return;if(q.isMesh)for(const m of Array.isArray(q.material)?q.material:[q.material])if(m&&!hotove.has(m))M.add(m);q.children.forEach(jdi);};jdi(scene);fronta=[...M];if(sg!==sig){sig=sg;mapaT=0;}}
      for(let i=0,k=0;fronta.length&&k<(S.hned?1e3:mobil?2:5)&&i<400;i++)if(S.oprav(fronta.shift()))k++;
      if((mapaT-=dt)<=0){mapaT=1e9;S.mapa(skryj());}}
    const c={x:a&&(!fronta.length||u.x>0||performance.now()-odkdy>6000)?o.snih:0,y:a?o.zem:0,z:a?o.barva:0},r=klid||S.hned?1:Math.min(1,dt*1.1);if(!a||!pozdrz){u.x+=(c.x-u.x)*r;u.y+=(c.y-u.y)*r;u.z+=(c.z-u.z)*r;for(const k of 'xyz')if(Math.abs(u[k]-c[k])<.002)u[k]=c[k];}
    if(!vlocky)return;S.grp.visible=a&&castice!==null;if(!S.grp.visible)return;
    pu.uT.value=(pu.uT.value+(klid?0:dt))%3600;const V=pu.uV.value;if(!klid){V.x+=smer.x*(.12+v*(o.snih?.9:1.9))*dt;V.z+=smer.y*(.12+v*(o.snih?.9:1.9))*dt;V.y-=(o.snih?.95:.62)*dt;}
    pu.uPx.value=px;pu.uK.value=1;pu.uJas.value.copy(jas);vlocky.visible=o.snih>0&&castice;leti.visible=(o.zem>0||o.okv>.15)&&castice&&!klid&&!S.prsi;lezi.visible=u.y>.01;};
  return S;}
