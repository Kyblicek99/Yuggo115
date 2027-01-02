// Plynulost: nic pomalého se neděje uprostřed snímku a co není vidět, to se nekreslí.

// ---- hlídač: nová věc se ukáže, až když má přeložený program a nahrané textury ----
// Překlad programu grafické karty trvá ve Windows i stovky milisekund. Kdyby začal až při prvním nakreslení, obraz by na tu dobu stál.
// Hlídač proto každou ještě nepoužitou dvojici materiál + druh sítě na chvíli schová (vrstvy), nechá ji přeložit stranou a pak ji vrátí.
export function vytvorHlidace(THREE,{renderer,scene,cam,cil,zap=()=>true}){
  const HOT=new Set(),F=[],T=new WeakSet();let bezi=0;const I={fronta:F,pocet:0,hotovo:0};
  const env=m=>m.envMap?m.envMap.image&&m.envMap.image.height||1:0;
  const klic=(o,m)=>m.uuid+(o.isBatchedMesh?'b':o.isInstancedMesh?'i':o.isSkinnedMesh?'s':'')+(o.receiveShadow?1:0)+(o.instanceColor?'c':'')+(o.isBatchedMesh&&o._colorsTexture?'d':'')+env(m)+'|'+Object.keys(o.geometry.attributes).join()+(o.geometry.morphAttributes.position?'m':'');
  const jeHot=o=>{const m=o.material;if(Array.isArray(m)){for(const q of m)if(!HOT.has(klic(o,q)))return false;return true;}return HOT.has(klic(o,m));};
  const pridej=o=>{for(const q of [].concat(o.material))HOT.add(klic(o,q));o.__hot=o.material;};
  const kreslitelne=o=>(o.isMesh||o.isLine||o.isPoints||o.isSprite)&&o.material&&o.geometry;
  const PREKL=new Set(),pust=o=>{I.hotovo++;if(o.layers.mask===o.__drz)o.layers.mask|=1;o.__drz=undefined;};
  async function davka(q){bezi++;try{const nic={traverse:f=>q.forEach(f),traverseVisible(){}},t=renderer.getRenderTarget();let c=null;try{renderer.setRenderTarget(cil());c=renderer.compileAsync(nic,cam,scene);}catch(e){console.warn('program',e);}finally{renderer.setRenderTarget(t);}
      await Promise.race([c,new Promise(r=>setTimeout(r,8000))]);
      for(const o of q)for(const m of [].concat(o.material))for(const k in m){const x=m[k];if(x&&x.isTexture&&!x.isRenderTargetTexture&&!T.has(x)&&x.image){T.add(x);if(!renderer.properties.get(x).__webglInit){renderer.initTexture(x);await new Promise(r=>requestAnimationFrame(r));}}}}
    catch(e){console.warn('program',e);}finally{bezi--;for(const o of q){pridej(o);PREKL.delete(o.__kl);pust(o);}}}
  // rychlá prohlídka viditelné scény; známé věci stojí jen jedno porovnání
  const projdi=o=>{if(!o.visible)return;if(o.__hot!==o.material&&o.layers.mask&1&&kreslitelne(o)){if(jeHot(o))o.__hot=o.material;else{o.__drz=o.layers.mask&=~1;I.pocet++;F.push(o);}}const c=o.children;for(let i=0;i<c.length;i++)projdi(c[i]);};
  I.tick=()=>{if(!zap())return;projdi(scene);if(!F.length)return;
    // stejný díl se překládá jen jednou, ostatní kusy se ukážou hned po prvním
    for(let i=F.length;i--;)if(jeHot(F[i])){const o=F[i];F.splice(i,1);pust(o);}
    while(F.length&&bezi<3){const q=[];for(let i=0;i<F.length&&q.length<4;){const k=[].concat(F[i].material).map(m=>klic(F[i],m)).join();if(PREKL.has(k)){i++;continue;}PREKL.add(k);F[i].__kl=k;q.push(F.splice(i,1)[0]);}if(!q.length)break;davka(q);}};
  // všechno, co je ve scéně teď (i skryté), se přeložilo během úvodní obrazovky
  I.vseHotove=()=>scene.traverse(o=>{if(kreslitelne(o))pridej(o);});
  return I;}

// ---- stíny: nehybná scéna se kreslí zřídka, lidé a auta se do hotové mapy jen přikreslí ----
// pohyb(): skupiny, které se hýbou samy; predem(ano): věci, které mají pro stín jiný tvar (květiny)
export function vytvorStiny(THREE,{renderer,scene,sh,pohyb,bez,predem}){
  const sm=renderer.shadowMap,rs=sm.render,S={zmena:false,plne:0,jen:0};let Z=null,platne=null;
  const fb=rt=>renderer.properties.get(rt).__webglFramebuffer,gl=renderer.getContext();
  const kopie=(a,b)=>{const t=renderer.getRenderTarget();renderer.setRenderTarget(b);gl.bindFramebuffer(gl.READ_FRAMEBUFFER,fb(a));gl.disable(gl.SCISSOR_TEST);gl.blitFramebuffer(0,0,a.width,a.height,0,0,b.width,b.height,gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT,gl.NEAREST);gl.bindFramebuffer(gl.READ_FRAMEBUFFER,fb(b));renderer.setRenderTarget(t);};
  // schová všechno kromě vybraných skupin, nebo naopak jen je
  const jenTy=D=>{const P=new Set(),L=[];for(const d of D)for(let p=d.parent;p;p=p.parent)P.add(p);const jdi=o=>{for(const c of o.children){if(D.has(c))continue;if(P.has(c))jdi(c);else if(c.visible){c.visible=false;L.push(c);}}};jdi(scene);return L;};
  const beze=D=>{const L=[];for(const d of D)if(d.visible){d.visible=false;L.push(d);}return L;};
  sm.render=function(...q){if(!sm.autoUpdate&&!sm.needsUpdate)return;if(!q[0].length||q[1]!==scene)return rs.apply(this,q);if(!sh.needsUpdate&&!S.zmena)return;
    const D=new Set(pohyb().filter(Boolean));
    if(bez()||sm.type===THREE.VSMShadowMap){if(!sh.needsUpdate){S.zmena=false;return;}predem(true);rs.apply(this,q);predem(false);platne=null;S.zmena=false;return;}
    const plne=sh.needsUpdate||platne!==sh.map||!Z;
    if(plne){const L=beze(D);predem(true);sh.needsUpdate=true;rs.apply(this,q);predem(false);for(const o of L)o.visible=true;S.plne++;
      const m=sh.map;if(!m){S.zmena=false;return;}if(Z&&(Z.width!==m.width||Z.height!==m.height)){Z.dispose();Z=null;}if(!Z){Z=new THREE.WebGLRenderTarget(m.width,m.height,{minFilter:THREE.NearestFilter,magFilter:THREE.NearestFilter});renderer.initRenderTarget(Z);}
      kopie(m,Z);platne=m;}
    S.zmena=false;
    const V=new Set([...D].filter(d=>d.visible));if(!V.size&&plne)return;
    const L=jenTy(V),c=renderer.clear;renderer.clear=plne?()=>{}:()=>kopie(Z,sh.map);sh.needsUpdate=true;S.jen++;
    try{rs.apply(this,q);}finally{renderer.clear=c;for(const o of L)o.visible=true;sh.needsUpdate=false;}};
  return S;}

// ---- zákryt: co je celé schované za domy, se nekreslí ----
// modely/zakryt.bin říká, kde je plný dům a do jaké výšky. Z místa oka se do všech směrů spočítá, jak vysoko domy zakrývají obzor v které vzdálenosti.
export function vytvorZakryt({N=640,K=.5,O=-160}={}){
  const AZ=720,PR=80,KR=2,H=new Float32Array(AZ*PR),S=new Float32Array(AZ),C=new Float32Array(AZ);for(let i=0;i<AZ;i++){S[i]=Math.sin(i/AZ*6.2831853);C[i]=Math.cos(i/AZ*6.2831853);}
  let B=null,ox=1e9,oy=0,oz=0;const Z={on:false,ver:0,RUCH:.4,cas:0};
  Z.nacti=u=>{if(u.length===N*N)B=u;};Z.je=()=>!!B;
  Z.oko=(p,zap)=>{const on=!!B&&zap&&p.x>O+2&&p.x<-O-2&&p.z>O+2&&p.z<-O-2;if(on!==Z.on){Z.on=on;Z.ver++;ox=1e9;}if(!on||Math.hypot(p.x-ox,p.y-oy,p.z-oz)<Z.RUCH-.05)return;
    const t=performance.now();ox=p.x;oy=p.y;oz=p.z;Z.ver++;
    for(let a=0;a<AZ;a++){const s=S[a],c=C[a],o=a*PR;let m=-1e9,r=0;for(let d=1,k=.5;d<PR*KR;d+=k){if(d>40)k=1;const n=d/KR|0;while(r<=n&&r<PR)H[o+r++]=m;
        const i=(ox+s*d-O)/K|0,j=(oz+c*d-O)/K|0;if(i<0||j<0||i>=N||j>=N)break;const b=B[j*N+i];if(b){const q=(b/4-12-oy)/d;if(q>m)m=q;}}
      while(r<PR)H[o+r++]=m;}
    Z.cas=performance.now()-t;};
  // válec kolem věci: střed, poloměr a výška vršku; n = o kolik se oko smělo od výpočtu posunout
  Z.skryto=(x,z,r,y,n=Z.RUCH)=>{if(!Z.on)return false;r+=n;y+=n;const dx=x-ox,dz=z-oz,d=Math.hypot(dx,dz);if(d<r*1.2+2)return false;const k=Math.min(PR-1,(d-r)/KR|0);if(k<1)return false;
    const t=(y-oy)/(y>oy?d-r:d+r),h=Math.asin(r/d)/6.2831853*AZ,a=Math.atan2(dx,dz)/6.2831853*AZ,a0=Math.floor(a-h),a1=Math.ceil(a+h);for(let i=a0;i<=a1;i++)if(H[((i%AZ+AZ)%AZ)*PR+k]<t)return false;return true;};
  return Z;}

// ---- textury se rozbalují mimo hlavní vlákno a do grafické karty jde nejvýš jedna za snímek ----
export function nactiObraz(url){return fetch(window.ot?window.ot(url):url).then(r=>{if(!r.ok)throw new Error(url+' '+r.status);return r.blob();}).then(b=>createImageBitmap(b,{imageOrientation:'none',premultiplyAlpha:'none',colorSpaceConversion:'none'}));}

// ---- statistika snímků do hlášení: bez ní není poznat, jestli se model seká pořád, nebo jen někdy ----
export function vytvorMereni(){const D=new Float32Array(600);let n=0,t=0,z=[];return {tik(kde){const a=performance.now(),d=a-t;t=a;if(document.hidden||d>3000)return;D[n++%600]=d;if(d>70){z.push([Math.round(d),kde]);if(z.length>12)z.shift();}},
  stav(){const L=[...D.subarray(0,Math.min(n,600))].sort((a,b)=>a-b),q=k=>L.length?+L[Math.min(L.length-1,Math.floor(L.length*k))].toFixed(1):0;return {snimku:L.length,ms_bezne:q(.5),ms_95:q(.95),ms_99:q(.99),nejdelsi:q(1),nad_50ms:L.filter(v=>v>50).length,zaseky:z.map(e=>e.join(' ')).join(', ')};}};}
