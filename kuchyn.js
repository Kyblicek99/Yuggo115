// Barvy a materiály kuchyně: každá plocha má v modelu bytu vlastní materiál int_kuchyn_* a tady se přebarvuje v shaderu.
// Vzory dřeva, kamene a obkladů se berou z textur, které byt už má nahrané, a kladou se podle polohy v metrech. Mramor a žula se kreslí tady.
// Volba: [název, {t: textura nebo kámen, s: velikost v metrech, c: barva, r: drsnost, k: kovovost}, skupina]. Barvy jsou o něco světlejší než vzorník, osvětlený byt je ztmaví.
import {VYCH} from './vychozi.js';
const N='Neoklasicistní',MO='Moderní',DR='Dřevo',D='Další',vz=(sk,L,r)=>L.map(([n,c])=>[n,{c,...(r?{r}:{})},sk]),ze=(sk,...L)=>L.map(([n,o])=>[n,o,sk]);
const DREVO={dub:['Světlý dub',{t:'int_dub',s:1.2,r:.45}],dubo:['Olejovaný dub',{t:'int_stul',s:1.2,r:.42}],orech:['Ořech',{t:'int_dub',s:1.2,c:'#a4938c',r:.42}],mor:['Tmavě mořený dub',{t:'int_dub',s:1.2,c:'#716866',r:.5}]};
const KAMEN={mramor:['Mramor Carrara',{t:'mramor',s:1.6,r:.16}],zlaty:['Mramor Calacatta',{t:'calacatta',s:1.7,r:.16}],mzel:['Zelený mramor',{t:'mzeleny',s:1.6,r:.14}],mcer:['Černý mramor',{t:'mcerny',s:1.6,r:.14}],zula:['Černá žula',{t:'zula',s:.7,r:.16}],travertin:['Travertin',{t:'int_travertin',s:1.6,r:.5}],beton:['Beton',{t:'int_beton',s:1,r:.45}],terazo:['Terazzo',{t:'int_terazo',s:.8,r:.3}]};
const SKRINE=[...vz(N,[['Lomená bílá','#f0ebe1'],['Slonovinová','#eee3cb'],['Greige','#cfc6b8'],['Perlově šedá','#d0d1cd'],['Holubičí šedá','#a9adad'],['Pudrově modrá','#c2cbd1'],['Šedomodrá','#99a2a9'],['Půlnoční modrá','#525e6e'],['Šalvějová','#abb5a2'],['Tlumená olivová','#92937c'],['Lahvově zelená','#58675d'],['Starorůžová','#d6bab0'],['Burgundská','#7d4a4d'],['Grafitová','#5b5d60']]),
  ...vz(MO,[['Bílá','#f1f1ef'],['Světle šedá','#c4c5c2'],['Písková','#d9c6a5'],['Hořčicová','#c9a45f'],['Terakota','#bd8a70'],['Čokoládová','#6d574b'],['Petrolejová','#4c6e73'],['Antracit','#4b4d50']]),['Černá matná',{c:'#1e1e1f',r:.6},MO],...ze(DR,DREVO.dub,DREVO.dubo,DREVO.orech,DREVO.mor)];
const DESKY=[...ze(N,KAMEN.mramor,KAMEN.zlaty,KAMEN.mzel,KAMEN.mcer,KAMEN.travertin),...ze(DR,DREVO.dub,DREVO.orech,DREVO.mor),...ze(D,KAMEN.zula,KAMEN.beton,KAMEN.terazo,['Bílá',{c:'#efeeea',r:.25}],['Greige',{c:'#cfc6b8',r:.3}],['Nerez',{c:'#c3c5c8',r:.32,k:.9}])];
const KOVY=[['Leštěná mosaz',{c:'#d3b06a',r:.2,k:1}],['Patinovaná mosaz',{c:'#b08f5e',r:.42,k:.9}],['Nikl',{c:'#c9c3b8',r:.22,k:1}],['Nerez',{c:'#c3c5c8',r:.32,k:.9}],['Měď',{c:'#c88d6d',r:.28,k:1}],['Bronz',{c:'#a3806a',r:.34,k:1}],['Černá',{c:'#202022',r:.45,k:.1}],['Bílá',{c:'#efeeea',r:.2}]];
const LATKY=[...vz(N,[['Lomená bílá','#ebe6da'],['Slonovinová','#e8dcc3'],['Greige','#c5bbab'],['Perlově šedá','#c4c5c2'],['Pudrově modrá','#b5bfc7'],['Šalvějová','#9aa68f'],['Lahvově zelená','#58675d'],['Starorůžová','#cfaca1'],['Burgundská','#7d4a4d'],['Zlatá','#c2a468']],.9),...vz(MO,[['Bílá','#eeeeea'],['Šedá','#8f9091'],['Antracit','#4b4d50'],['Modrá','#56697f'],['Terakota','#bd8a70']],.95),['Koňaková kůže',{c:'#a27a5c',r:.5},MO],['Černá kůže',{c:'#232223',r:.45},MO]];
const bez=(L,...n)=>L.filter(o=>!n.includes(o[0]));
// klíč: poslední písmeno materiálu; 'z' = kresba na svislých plochách běží podél desky, jinak svisle
export const PLOCHY=[['d','Spodní skříňky',SKRINE],['h','Horní a vysoké skříňky',SKRINE],['o','Ostrůvek',SKRINE],['p','Pracovní deska linky',DESKY,'z'],['q','Deska ostrůvku',DESKY,'z'],
  ['z','Obklad za linkou',[...ze(N,KAMEN.mramor,KAMEN.zlaty,KAMEN.mzel,KAMEN.mcer,['Krémový glazovaný',{t:'int_kremove',s:.75,r:.12}],['Zelený glazovaný',{t:'int_zelene',s:.75,r:.12}],['Slonovinová',{c:'#eee3cb',r:.3}]),...ze(D,KAMEN.zula,KAMEN.beton,KAMEN.terazo,DREVO.dubo,['Bílá',{c:'#efeeea',r:.25}],['Antracit',{c:'#4b4d50',r:.35}])]],
  ['s','Dřez',bez(KOVY,'Nerez','Bronz')],['b','Baterie',bez(KOVY,'Bronz')],['k','Sedáky židlí',LATKY],['n','Nohy židlí',[DREVO.orech,DREVO.mor,['Bílá',{c:'#ecebe6',r:.4}],['Černá',{c:'#202022',r:.45}],['Leštěná mosaz',{c:'#d3b06a',r:.2,k:1}]]]];
const SKUP={dho:['Všechny skříňky',['d','h','o']],pq:['Obě pracovní desky',['p','q']]};

export function vytvorKuchyn(THREE,{zmena}={}){
  const bila=new THREE.DataTexture(new Uint8Array([255,255,255,255]),1,1);bila.needsUpdate=true;
  const K={volba:{},vyber:'dho',U:{},on:false},MAPY={},M=new Set();for(const [k] of PLOCHY){K.volba[k]=0;K.U[k]={uKuM:{value:0},uKuB:{value:new THREE.Color(1,1,1)},uKuT:{value:bila},uKuS:{value:1},uKuR:{value:.4},uKuK:{value:0},uKuZ:{value:0}};}
  const L=k=>PLOCHY.find(p=>p[0]===k)[2],klice=v=>SKUP[v]?SKUP[v][1]:[v];
  // mramor a žula: opakovatelný obrázek nakreslený při prvním použití. Mramor: podklad, mraky, hlavní a tenké žíly, [druhá barva žil]
  const MRAMOR={mramor:['#eeedea','150,152,158','104,107,116'],calacatta:['#f2efe8','176,168,152','120,116,112','176,138,82'],mzeleny:['#34483d','86,112,96','196,208,196'],mcerny:['#1d1d1f','52,52,56','214,210,202']};
  function kamen(d){const n=768,c=document.createElement('canvas');c.width=c.height=n;const g=c.getContext('2d');let sd={zula:11,mramor:7,calacatta:23,mzeleny:41,mcerny:77}[d];const r=()=>(sd=sd*16807%2147483647)/2147483647;for(let i=0;i<5;i++)r();const Q=MRAMOR[d];g.fillStyle=Q?Q[0]:'#1b1b1d';g.fillRect(0,0,n,n);
    const okolo=f=>{for(const i of [-n,0,n])for(const j of [-n,0,n]){g.save();g.translate(i,j);f();g.restore();}};
    if(!Q)for(let q=0;q<9000;q++){const x=r()*n,y=r()*n,v=.6+r()*1.6,s=r(),b=s>.93?150+r()*70:s>.6?52+r()*34:8+r()*14;g.fillStyle=`rgba(${b},${b},${b*1.03},${.35+r()*.5})`;g.beginPath();g.arc(x,y,v,0,7);g.fill();}
    else{const tm=d==='mzeleny'||d==='mcerny';for(let q=0;q<34;q++){const x=r()*n,y=r()*n,v=80+r()*170,a=(tm?.10:.06)+r()*.09;okolo(()=>{const s=g.createRadialGradient(x,y,0,x,y,v);s.addColorStop(0,`rgba(${Q[1]},${a})`);s.addColorStop(1,`rgba(${Q[1]},0)`);g.fillStyle=s;g.fillRect(x-v,y-v,2*v,2*v);});}
      const zila=(x,y,u,w,a,L,b,h)=>{const B=[[x,y,0]];let v=w;for(let i=0;i<L;i++){u+=(r()-.5)*.5;u+=(.75-u)*.06;x+=Math.cos(u)*8;y+=Math.sin(u)*8;v+=(w*(.3+1.4*r())-v)*.35;B.push([x,y,v*Math.min(1,i/12,(L-i)/12)]);if(h&&r()<.045)zila(x,y,u+(r()<.5?-1:1)*(.3+r()*.4),w*.5,a*.7,18+r()*26,b,h-1);}
        okolo(()=>{g.lineCap=g.lineJoin='round';for(const [m,z] of [[16,.035],[9,.05],[4.5,.08]]){g.strokeStyle=`rgba(${b},${a*z*2})`;g.lineWidth=w*m;g.beginPath();B.forEach((p,i)=>i?g.lineTo(p[0],p[1]):g.moveTo(p[0],p[1]));g.stroke();}
          g.lineCap='butt';for(let i=1;i<B.length;i++){g.strokeStyle=`rgba(${b},${a})`;g.lineWidth=Math.max(.3,B[i][2]);g.beginPath();g.moveTo(B[i-1][0],B[i-1][1]);g.lineTo(B[i][0],B[i][1]);g.stroke();}});};
      const hl=d==='calacatta'?4:5;for(let q=0;q<hl+8;q++){const H=q<hl;zila(r()*n,r()*n,.4+r()*.7,H?(d==='calacatta'?3:1.8)+r()*1.4:.5+r()*.5,H?(tm?.42:.4):.2,H?86:44,Q[3]&&q%2?Q[3]:Q[2],H?1:0);}}
    const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.wrapS=t.wrapT=THREE.RepeatWrapping;t.anisotropy=4;return t;}
  const mapa=t=>MAPY[t]||(MRAMOR[t]||t==='zula'?MAPY[t]=kamen(t):null);
  function pouzij(){K.on=false;for(const [k] of PLOCHY){const o=K.volba[k]?L(k)[K.volba[k]-1][1]:null,u=K.U[k];if(!o){u.uKuM.value=0;continue;}K.on=true;const t=o.t&&mapa(o.t);
      u.uKuM.value=t?2:1;u.uKuB.value.set(o.c||(o.t&&!t?'#b9a68c':'#ffffff'));u.uKuT.value=t||bila;u.uKuS.value=1/(o.s||1);u.uKuR.value=o.r??.4;u.uKuK.value=o.k||0;}
    VYCH.pis('jug115_kuchyn',K.on?JSON.stringify(K.volba):null);zmena?.();}
  K.mapa=mapa;
  // napojení na načtený byt; volá se po načtení interiéru
  K.navaz=obj=>{obj.traverse(o=>{if(!o.isMesh)return;const m=o.material;if(m.map&&/^int_/.test(m.name)&&!MAPY[m.name])MAPY[m.name]=m.map;const k=/^int_kuchyn_([a-z])$/.exec(m.name)?.[1];if(!K.U[k]||M.has(m))return;M.add(m);
      const u=K.U[k],osa=PLOCHY.find(p=>p[0]===k)[3]==='z',pred=m.onBeforeCompile,klic=m.customProgramCacheKey;
      m.onBeforeCompile=(s,r)=>{pred.call(m,s,r);Object.assign(s.uniforms,u);s.fragmentShader='uniform float uKuM,uKuS,uKuR,uKuK,uKuZ;uniform vec3 uKuB;uniform sampler2D uKuT;\n'+s.fragmentShader
        .replace('#include <map_fragment>',`#include <map_fragment>
if(uKuM>.5){diffuseColor.rgb=uKuB;if(uKuM>1.5){vec3 kx=dFdx(vPw),ky=dFdy(vPw),kn=abs(cross(kx,ky));vec2 a,b,c;
if(kn.y>max(kn.x,kn.z)){a=vPw.xz;b=kx.xz;c=ky.xz;}else if(kn.x>kn.z){a=vPw.${osa?'yz':'zy'};b=kx.${osa?'yz':'zy'};c=ky.${osa?'yz':'zy'};}else{a=vPw.xy;b=kx.xy;c=ky.xy;}
diffuseColor.rgb*=textureGrad(uKuT,a*uKuS,b*uKuS,c*uKuS).rgb;}}
diffuseColor.rgb=mix(diffuseColor.rgb,vec3(1.,.62,.25),uKuZ);`)
        .replace('#include <roughnessmap_fragment>','#include <roughnessmap_fragment>\nif(uKuM>.5)roughnessFactor=uKuR;').replace('#include <metalnessmap_fragment>','#include <metalnessmap_fragment>\nif(uKuM>.5)metalnessFactor=uKuK;');};
      m.customProgramCacheKey=()=>klic.call(m)+'|ku'+(osa?1:0);m.needsUpdate=true;});pouzij();};
  // která plocha je na paprsku: věci stojící na desce a spotřebiče nechají projít na skříňku za nimi
  K.najdi=(ray,obj)=>{const H=ray.intersectObject(obj,true).filter(h=>h.object.visible);if(!H.length)return null;for(const h of H){if(h.distance>H[0].distance+.5)break;const k=/^int_kuchyn_([a-z])$/.exec(h.object.material.name)?.[1];if(K.U[k])return k;}return null;};
  // krátké probliknutí vybrané plochy, ať je vidět, co se mění
  let b=0;K.blikni=v=>{const t0=performance.now(),i=++b,J=klice(v);for(const [k] of PLOCHY)K.U[k].uKuZ.value=0;const f=()=>{if(i!==b)return;const t=(performance.now()-t0)/700,z=t<1?.55*Math.sin(Math.PI*t):0;for(const k of J)K.U[k].uKuZ.value=z;if(t<1)requestAnimationFrame(f);};f();};
  K.vyberPlochu=v=>{if(SKUP[v]||K.U[v]){K.vyber=v;K.skupina=null;K.blikni(v);}};
  K.nastav=i=>{for(const k of klice(K.vyber))K.volba[k]=i;pouzij();};K.vrat=()=>{for(const k in K.volba)K.volba[k]=0;pouzij();};
  const nacti=q=>{for(const k in K.volba)K.volba[k]=0;K.on=false;try{const v=JSON.parse(q||'null');if(v)for(const [k,,O] of PLOCHY)if(Number.isInteger(v[k])&&v[k]>0&&v[k]<=O.length){K.volba[k]=v[k];K.on=true;}}catch(e){}};nacti(VYCH.cti('jug115_kuchyn'));K.obnov=q=>{nacti(q);pouzij();};
  const NAH={};function nahled(o){const id=(o.t||'')+(o.c||'');if(!o.t)return o.k>.5?`linear-gradient(135deg,#fff8,#0000 45%,#0003),${o.c}`:o.c;if(NAH[id])return NAH[id];const t=mapa(o.t);if(!t||!t.image)return '#b9a68c';
    try{const c=document.createElement('canvas');c.width=c.height=72;const g=c.getContext('2d'),i=t.image,q=Math.min(i.width,i.height)*.45;g.drawImage(i,0,0,q,q,0,0,72,72);if(o.c){g.globalCompositeOperation='multiply';g.fillStyle=o.c;g.fillRect(0,0,72,72);}return NAH[id]=`url(${c.toDataURL('image/jpeg',.8)}) center/cover`;}catch(e){return '#b9a68c';}}
  const SOUC={d:'#d5cdbe',h:'#d5cdbe',o:'#d5cdbe',p:{t:'int_stul'},q:{t:'int_stul'},z:{t:'int_travertin'},s:'#c3c5c8',b:'#a3806a',k:'#bfb29d',n:{t:'int_dub'}};
  // karta: plocha, skupiny vzorků (jen když jich má plocha víc) a vzorky
  K.skupina=null;
  K.karta=()=>{const J=klice(K.vyber),O=L(J[0]),v=K.volba[J[0]],st=J.every(k=>K.volba[k]===v)?v:-1,s=SOUC[J[0]],G=[...new Set(O.map(o=>o[2]).filter(Boolean))];
    if(!G.includes(K.skupina))K.skupina=(st>0&&O[st-1][2])||G[0]||null;
    const V=[['Současná',s.t?s:{c:s},0],...O.map(([n,o,g],i)=>[n,o,i+1,g]).filter(o=>!K.skupina||o[3]===K.skupina)];
    return `<select id="kuP" aria-label="Plocha kuchyně">${[...Object.entries(SKUP).map(([k,[n]])=>[k,n]),...PLOCHY].map(([k,n])=>`<option value="${k}"${k===K.vyber?' selected':''}>${n}</option>`).join('')}</select>${G.length>1?`<div class="kuG">${G.map(g=>`<button type="button" data-kug="${g}" aria-pressed="${g===K.skupina}">${g}</button>`).join('')}</div>`:''}<div class="kuV">${V.map(([n,o,i])=>`<button type="button" data-ku="${i}" aria-pressed="${st===i}"><i style="background:${nahled(o)}"></i><span>${n}</span></button>`).join('')}</div><button type="button" data-kuv class="dal"${K.on?'':' disabled'}>Vrátit celou kuchyň</button>`;};
  return K;}
