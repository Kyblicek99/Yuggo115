// Nosná konstrukce nástavby: ocelový rošt nad 2. NP, sloupy na zahradě a v uliční zdi, hlavice s mikropilotami a uliční čára.
// Je to předběžná představa, ne projekt. Části schované v domě a pod zemí prosvítají (druhý průchod s obrácenou hloubkou).
export const DILY={
  rost:{b:'#2f7de1',t:'Ocelový rošt',d:'Pět nosníků od zahrady k ulici a dva krajní. Přenáší celou nástavbu na sloupy, vnitřní zdi ani sklep nezatěžuje. Podlaha 3. NP by se kvůli němu zvedla asi o 0,3 až 0,5 m, v modelu zatím zvednutá není.'},
  zahrada:{b:'#e08a1e',t:'Sloupy na zahradě',d:'Tři sloupy před zahradní zdí. Prostřední stojí v pilíři mezi okny, krajní u sousedů.'},
  balkon:{b:'#16a08a',t:'Nosníky balkonů',d:'Přední hrana balkonů v 1. a 2. NP leží na sloupech, přímo pod okrajem nástavby. Balkony tak nezatěžují starou zahradní zeď celou vahou.'},
  ulice:{b:'#d6362b',t:'Sloupy v uliční zdi',d:'Čtyři ocelové sloupy v drážkách zasekaných zvenku. Zakryje je izolace a omítka, před dnešní omítku nevystoupí.'},
  zaklad:{b:'#8d8779',t:'Hlavice a mikropiloty',d:'Základy vrtané ze zahrady a z předprostoru. Do sklepa se kvůli nim nezasahuje. Hloubka je jen orientační.'},
  cara:{b:'#c2189a',t:'Uliční čára',d:'Rovina dnešní omítky. Zateplení a uliční stěna 3. NP jsou v návrhu před ní, v dalším kroku se musí posunout.'}};
const ULICE=[[8.3,-.18],[4.85,-.18],[2.42,-.47],[.18,-.47]],ZAHRADA=[8.35,4.15,.25],ZS=9.575,Y1=8.3;   // sloupy: x (jih), z (západ, ulice záporná)

export function vytvorKonstrukci(THREE){
  const grp=new THREE.Group();grp.name='konstrukce';const G={};for(const k in DILY)G[k]={p:[],n:[],i:[]};
  const pridej=(k,g)=>{const s=G[k],o=s.p.length/3,P=g.attributes.position,N=g.attributes.normal;s.p.push(...P.array);s.n.push(...N.array);for(const i of g.index.array)s.i.push(i+o);g.dispose();};
  const kv=(k,x0,x1,y0,y1,z0,z1)=>{const g=new THREE.BoxGeometry(Math.abs(x1-x0),Math.abs(y1-y0),Math.abs(z1-z0));g.translate((x0+x1)/2,(y0+y1)/2,(z0+z1)/2);pridej(k,g);};
  const pilota=(x,z,y0,y1)=>{const g=new THREE.CylinderGeometry(.085,.085,y1-y0,12);g.translate(x,(y0+y1)/2,z);pridej('zaklad',g);};
  // hlavní nosníky HEB 600 a krajní HEB 400
  for(const x of [8.25,6.25,4.25,2.25,.25]){const a=-.2,b=ZS-.15,h=.6;kv('rost',x-.15,x+.15,Y1,Y1+.03,a,b);kv('rost',x-.15,x+.15,Y1+h-.03,Y1+h,a,b);kv('rost',x-.01,x+.01,Y1+.03,Y1+h-.03,a,b);}
  for(const z of [-.3,ZS]){const h=.4;kv('rost',.02,8.48,Y1,Y1+.024,z-.15,z+.15);kv('rost',.02,8.48,Y1+h-.024,Y1+h,z-.15,z+.15);kv('rost',.02,8.48,Y1+.024,Y1+h-.024,z-.008,z+.008);}
  for(const x of ZAHRADA){kv('zahrada',x-.15,x+.15,.1,Y1,ZS-.15,ZS+.15);const c=Math.min(7.9,Math.max(.6,x));kv('zaklad',c-.6,c+.6,-.6,.1,ZS-.55,ZS+.65);for(const a of [-.4,.4])for(const b of [-.35,.45])pilota(c+a,ZS+b,-8.6,-.6);}
  for(const y of [2.2,5.3])kv('balkon',ZAHRADA[1]+.15,ZAHRADA[0]-.15,y-.02,y+.18,ZS-.06,ZS+.06);   // přední hrana balkonů mezi krajním a prostředním sloupem
  for(const [x,z] of ULICE){kv('ulice',x-.06,x+.06,-.15,Y1,z-.06,z+.06);const c=Math.min(8.05,Math.max(.45,x));kv('zaklad',c-.42,c+.42,-.75,-.15,z-1.95,z+.15);for(const a of [-.25,.25])for(const b of [-.45,-1.65])pilota(c+a,z+b,-8.7,-.75);}
  // uliční čára: zalomená linka na zemi, pod roštem a nahoře, svislice na okrajích a v zalomení
  const A=-.31,B=-.6,x1=2.56,r=.022;for(const y of [.95,Y1-.05,13.9]){kv('cara',x1,8.5,y-r,y+r,A-r,A+r);kv('cara',0,x1,y-r,y+r,B-r,B+r);kv('cara',x1-r,x1+r,y-r,y+r,B,A);}
  for(const [x,z] of [[0,B],[x1,B],[8.5,A]])kv('cara',x-r,x+r,.95,13.9,z-r,z+r);
  const BLIZ={value:0},STRED=new THREE.Vector3(4.25,5,4.7),_v=new THREE.Vector3(),M=[];for(const k in G){const s=G[k],g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(s.p,3));g.setAttribute('normal',new THREE.Float32BufferAttribute(s.n,3));g.setIndex(s.i);
    const m=new THREE.MeshStandardMaterial({color:DILY[k].b,roughness:.55,metalness:k==='rost'||k==='ulice'?.25:0});m.name='konstrukce_'+k;const o=new THREE.Mesh(g,m);o.name='konstrukce_'+k;o.userData.dil=k;grp.add(o);M.push(o);
    const q=new THREE.MeshStandardMaterial({color:DILY[k].b,emissive:DILY[k].b,emissiveIntensity:.25,roughness:.8,transparent:true,opacity:k==='zaklad'?.4:.62,depthWrite:false,depthFunc:THREE.GreaterDepth});q.name='konstrukce_skrz_'+k;
    q.onBeforeCompile=sh=>{sh.uniforms.uBliz=BLIZ;sh.fragmentShader='uniform float uBliz;\n'+sh.fragmentShader.replace('#include <opaque_fragment>','diffuseColor.a*=mix(1.,.28,smoothstep(0.,11.,vViewPosition.z-uBliz));\n#include <opaque_fragment>');};q.customProgramCacheKey=()=>'kon_skrz';   // vzdálenější díly jsou slabší, aby bylo poznat, co je vpředu
    const w=new THREE.Mesh(g,q);w.renderOrder=20;w.onBeforeRender=(_r,_s,cam)=>{BLIZ.value=Math.max(0,_v.setFromMatrixPosition(cam.matrixWorld).distanceTo(STRED)-6);};w.raycast=()=>{};grp.add(w);}
  const pozn='<br><span class="mute">Předběžná představa, ověřit ji musí autorizovaný statik.</span>';
  return {grp,on:false,vyber:ray=>ray.intersectObjects(M,false)[0]?.object.userData.dil||null,
    popis:k=>`<b>${DILY[k].t}</b><br>${DILY[k].d}${pozn}`,
    prehled:()=>`<b>Nosná konstrukce</b><div style="display:flex;flex-wrap:wrap;gap:4px 14px;margin:5px 0 4px;font-size:13px">${Object.values(DILY).map(d=>`<span style="display:flex;align-items:center;gap:6px"><i style="flex:none;width:10px;height:10px;border-radius:3px;background:${d.b}"></i>${d.t}</span>`).join('')}</div><span class="mute">Kliknutím na díl se ukáže popis. Předběžná představa, ověřit ji musí statik.</span>`};
}
