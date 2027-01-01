// Povrchy společného schodiště: stupně, podstupnice, podesty a soklíky mají v modelu materiál int_schod a tady se přepínají v shaderu.
// Textury jsou z bytu (MAPY kuchyně), terrazzo a žulu kreslí KAMEN přímo v prohlížeči, souřadnice uv drží každý stupeň zvlášť: x běží podél hrany, y napříč, v jednotkách 1,2 m. Povrchy bez spár se kladou podle polohy v domě.
// Volba: [název, skupina, poznámka, {t: textura, s: velikost v metrech, c: barva, r: drsnost, d: 1 = kresba podél hrany stupně, k: 1 = každý stupeň z jednoho kusu, m: síla kresby}]
const L='Lité',K='Z jednoho kusu',M='Měkké';
export const POVRCHY=[
  ['Terrazzo světlé',L,'Lité a broušené přímo na schodech. Točité stupně nemají žádnou spáru a hrana je ze stejné hmoty. Nejodolnější, ale nejpracnější.',{t:'terazzo',s:1,r:.3}],
  ['Terrazzo tmavé',L,'Stejné provedení s tmavým pojivem. Méně je na něm vidět prach z ulice než na lesklém kameni, víc než na světlém terrazzu.',{t:'terazzo_t',s:1,r:.28}],
  ['Stěrka světlá',L,'Cementová stěrka silná asi 3 mm, bez spár i přes točité stupně. Hrany se vyztuží lištou ve stěrce, lak se časem obnovuje.',{t:'int_beton',s:2.4,c:'#e9dfcf',r:.55,m:.45}],
  ['Stěrka šedá',L,'Stejná stěrka v odstínu betonu. Hrany se vyztuží lištou ve stěrce, lak se časem obnovuje.',{t:'int_beton',s:2.4,c:'#b9b5ae',r:.55,m:.6}],
  ['Travertin',K,'Každý stupeň je jedna deska uříznutá podle šablony, takže spára je jen pod hranou dalšího stupně. Kámen se musí napustit.',{t:'int_travertin',s:1.6,r:.48,k:1}],
  ['Žula tmavá',K,'Každý stupeň je jedna deska podle šablony. Tvrdá, na zimní boty a sůl nejlepší. Povrch musí být opálený nebo broušený, leštěný klouže.',{t:'zula_s',s:.5,r:.55,k:1}],
  ['Dub světlý',K,'Masivní stupnice podle šablony, vlákna běží podél hrany i na točitých stupních. Hořlavost na společném schodišti musí povolit požární specialista.',{t:'int_dub',s:1.2,r:.45,d:1,k:1}],
  ['Dub mořený',K,'Stejné stupnice v tmavším odstínu. Hořlavost na společném schodišti musí povolit požární specialista.',{t:'int_dub',s:1.2,c:'#98806c',r:.48,d:1,k:1}],
  ['Linoleum béžové',M,'Přírodní linoleum z jednoho kusu na stupeň, tiché a levnější. Hrany kryje kovová lišta. Třídu reakce na oheň určí výrobek.',{t:'int_beton',s:.5,c:'#d8c6a8',r:.6,m:.5,k:1}],
  ['Linoleum olivové',M,'Přírodní linoleum z jednoho kusu na stupeň, tiché a levnější. Hrany kryje kovová lišta. Třídu reakce na oheň určí výrobek.',{t:'int_beton',s:.5,c:'#8d8c6c',r:.6,m:.5,k:1}],
  ['Koberec šedohnědý',M,'Zátěžový koberec nejvíc tlumí kroky, ale u vchodu z ulice se rychle ušpiní. Hodil by se až od 1. patra.',{t:'int_koberec',s:.5,c:'#a59a8b',r:1,m:.9}]];
// kámen se zrny: [podklad, barvy zrn, počet, nejmenší a největší poloměr v bodech]; obrázek 1024 × 1024 na sebe na okrajích navazuje
const KAMEN={terazzo:['#d3ccbf',['#8f8677','#b9a78c','#f0ebe0','#6f6a63','#c9b9a0','#a39a8e','#e6ddcc'],2600,3,15],terazzo_t:['#57534e',['#8d877e','#b4aa9a','#3a3835','#726b62','#c8c0b2','#9a8d7b'],2600,3,15],zula_s:['#5e5d5c',['#3b3b3c','#8b8988','#2c2c2e','#a5a29f','#6f6d6c','#484849'],15000,2,7]};
function kamen(THREE,k){const [z,B,n,a,b]=KAMEN[k],N=1024,c=document.createElement('canvas');c.width=c.height=N;const g=c.getContext('2d');let s=k.length*7919+13;const R=()=>(s=(s*48271)%2147483647)/2147483647;g.fillStyle=z;g.fillRect(0,0,N,N);
  for(let i=0;i<n;i++){const x=R()*N,y=R()*N,r=a+(b-a)*R()**3,m=5+(R()*3|0),f=R()*6.3,P=[];for(let j=0;j<m;j++){const u=f+j/m*6.283+R()*.5,q=r*(.65+.5*R());P.push([Math.cos(u)*q,Math.sin(u)*q]);}g.fillStyle=B[R()*B.length|0];g.globalAlpha=.75+.25*R();
    for(const dx of x<2*r?[0,N]:x>N-2*r?[0,-N]:[0])for(const dy of y<2*r?[0,N]:y>N-2*r?[0,-N]:[0]){g.beginPath();P.forEach(([u,v],j)=>j?g.lineTo(x+dx+u,y+dy+v):g.moveTo(x+dx+u,y+dy+v));g.fill();}}
  const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.wrapS=t.wrapT=THREE.RepeatWrapping;t.anisotropy=8;return t;}
export function vytvorSchodiste(THREE,{mapa:mapaB,zmena}={}){
  const KT={},mapa=t=>KAMEN[t]?KT[t]??=kamen(THREE,t):mapaB(t);
  const bila=new THREE.DataTexture(new Uint8Array([255,255,255,255]),1,1);bila.needsUpdate=true;
  const S={volba:0,bile:false,skupina:null},U={uScM:{value:0},uScC:{value:new THREE.Color(1,1,1)},uScT:{value:bila},uScS:{value:1},uScR:{value:.5},uScD:{value:0},uScK:{value:0},uScF:{value:1},uScP:{value:new THREE.Color(1,1,1)},uScB:{value:0},uScZ:{value:0}},MT=new Set();
  const stred=t=>{if(t.userData.stred)return t.userData.stred;try{const c=document.createElement('canvas');c.width=c.height=8;const g=c.getContext('2d',{willReadFrequently:true});g.drawImage(t.image,0,0,8,8);const d=g.getImageData(0,0,8,8).data,s=[0,0,0];for(let i=0;i<d.length;i+=4)for(let k=0;k<3;k++)s[k]+=d[i+k]/64/255;return t.userData.stred=new THREE.Color().setRGB(...s,THREE.SRGBColorSpace);}catch(e){return new THREE.Color(.5,.5,.5);}};
  function pouzij(uloz=true){const o=S.volba?POVRCHY[S.volba-1][3]:null;U.uScB.value=S.bile?1:0;
    if(!o)U.uScM.value=0;else{const t=mapa(o.t);U.uScM.value=1;U.uScT.value=t||bila;U.uScC.value.set(o.c||'#ffffff');U.uScS.value=1/o.s;U.uScR.value=o.r;U.uScD.value=o.d||0;U.uScK.value=o.k||0;U.uScF.value=o.m??1;
      // barevné povrchy berou z fotografie jen kresbu, odstín určuje barva
      if(t&&o.m){const p=stred(t);U.uScP.value.setRGB(1/Math.max(.02,p.r),1/Math.max(.02,p.g),1/Math.max(.02,p.b));}else U.uScP.value.setRGB(1,1,1);}
    for(const m of MT)if(m.normalScale)m.normalScale.setScalar(o?0:1);
    if(uloz)try{S.volba||S.bile?localStorage.setItem('jug115_schody',JSON.stringify([S.volba,S.bile?1:0])):localStorage.removeItem('jug115_schody');}catch(e){}zmena?.();}
  S.navaz=obj=>{obj.traverse(q=>{if(!q.isMesh)return;const m=q.material;if(m.name!=='int_schod'||MT.has(m))return;MT.add(m);const pred=m.onBeforeCompile,klic=m.customProgramCacheKey;
      m.onBeforeCompile=(s,r)=>{pred.call(m,s,r);Object.assign(s.uniforms,U);s.fragmentShader='uniform float uScM,uScS,uScR,uScD,uScK,uScF,uScB,uScZ;uniform vec3 uScC,uScP;uniform sampler2D uScT;\n'+s.fragmentShader
        .replace('#include <map_fragment>',`#include <map_fragment>
{vec3 kx=dFdx(vPw),ky=dFdy(vPw),kn=normalize(cross(kx,ky));bool sv=abs(kn.y)<.45;
if(uScM>.5){vec2 a,b,c;if(uScK>.5){a=vMapUv*1.2;b=dFdx(a);c=dFdy(a);if(uScD>.5){a=a.yx;b=b.yx;c=c.yx;}}else if(!sv){a=vPw.xz;b=kx.xz;c=ky.xz;}else if(abs(kn.x)>abs(kn.z)){a=vPw.zy;b=kx.zy;c=ky.zy;}else{a=vPw.xy;b=kx.xy;c=ky.xy;}
vec3 t=textureGrad(uScT,a*uScS,b*uScS,c*uScS).rgb*uScP;diffuseColor.rgb=uScC*(uScF<1.?mix(vec3(1.),t,uScF):t);}
if(uScB>.5&&sv)diffuseColor.rgb=vec3(.80,.78,.74);
diffuseColor.rgb=mix(diffuseColor.rgb,vec3(1.,.62,.25),uScZ);}`)
        .replace('#include <roughnessmap_fragment>','#include <roughnessmap_fragment>\nif(uScM>.5)roughnessFactor=uScR;');};
      m.customProgramCacheKey=()=>klic.call(m)+'|sch';m.needsUpdate=true;});pouzij(false);};
  S.najdi=(ray,obj)=>{const h=ray.intersectObject(obj,true).find(q=>q.object.visible);return !!h&&h.object.material.name==='int_schod';};
  let b=0;S.blikni=()=>{const t0=performance.now(),i=++b,f=()=>{if(i!==b)return;const t=(performance.now()-t0)/700;U.uScZ.value=t<1?.5*Math.sin(Math.PI*t):0;if(t<1)requestAnimationFrame(f);};f();};
  S.nastav=i=>{S.volba=i;pouzij();};S.svisle=on=>{S.bile=on;pouzij();};S.vrat=()=>{S.volba=0;S.bile=false;pouzij();};S.zmeneno=()=>!!S.volba||S.bile;
  try{const v=JSON.parse(localStorage.getItem('jug115_schody')||'null');if(v&&Number.isInteger(v[0])&&v[0]>=0&&v[0]<=POVRCHY.length){S.volba=v[0];S.bile=!!v[1];}}catch(e){}
  const NAH={};function nahled(o){const id=o.t+(o.c||'')+(o.m||'');if(NAH[id])return NAH[id];const t=mapa(o.t);if(!t||!t.image)return o.c||'#b9a68c';
    try{const c=document.createElement('canvas');c.width=c.height=72;const g=c.getContext('2d'),i=t.image,q=Math.min(i.width,i.height)*(o.t==='int_dlazba'?.9:.45);if(o.m){g.fillStyle=o.c;g.fillRect(0,0,72,72);g.globalAlpha=o.m*.35;g.globalCompositeOperation='luminosity';}g.drawImage(i,0,0,q,q,0,0,72,72);if(o.c&&!o.m){g.globalCompositeOperation='multiply';g.fillStyle=o.c;g.fillRect(0,0,72,72);}return NAH[id]=`url(${c.toDataURL('image/jpeg',.85)}) center/cover`;}catch(e){return o.c||'#b9a68c';}}
  S.karta=()=>{const G=[L,K,M];if(!G.includes(S.skupina))S.skupina=S.volba?POVRCHY[S.volba-1][1]:L;const V=[['Dnešní dlažba',null,'',{t:'int_dlazba'},0],...POVRCHY.map((p,i)=>[...p,i+1]).filter(p=>p[1]===S.skupina)];
    const pz=S.volba?POVRCHY[S.volba-1][2]:'Dlaždice s dekorem dubu 15 × 60 cm, stejné jako ve sklepě. Na točitých stupních se řežou do klínů, proto tam spáry nenavazují.';
    return `<div class="kuG">${G.map(g=>`<button type="button" data-scg="${g}" aria-pressed="${g===S.skupina}">${g}</button>`).join('')}</div><div class="kuV">${V.map(([n,,,o,i])=>`<button type="button" data-sc="${i}" aria-pressed="${S.volba===i}"><i style="background:${nahled(o)}"></i><span>${n}</span></button>`).join('')}</div><p class="mute" style="margin:0">${pz}</p><button type="button" data-scb class="dal" aria-pressed="${S.bile}">${S.bile?'Svislé plochy jako stupně':'Svislé plochy bíle'}</button><button type="button" data-scv class="dal"${S.zmeneno()?'':' disabled'}>Vrátit dnešní dlažbu</button>`;};
  return S;}
