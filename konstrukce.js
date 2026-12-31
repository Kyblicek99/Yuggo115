// Nosná konstrukce nástavby (úsporná verze): lehčí nosníky nad zachovaným stropem 2. NP, betonové panely nad 3. NP od zahrady k ulici, štíty jen samy pro sebe,
// tři sloupy na zahradě procházející dnešními balkony, základy a uliční čára. Rozměry jsou v nastavba.js.
// Je to předběžná představa, ne projekt. Části schované v domě a pod zemí prosvítají (druhý průchod s obrácenou hloubkou).
import {ZAHRADA,ZS,NOSNIKY,N7,N6,N8,KLINY4,PILIRE,sikma,PANELY,ZDI3,ZDI4,VENCE3,PATKY,kvadry,NOS,DESKA,POD3,PAN0,PAN1,POD4} from './nastavba.js';
export const DILY={
  rost:{b:'#2f7de1',t:'Ocelové nosníky',d:'Tři nosníky IPE 400 a dvojice IPE 400 pod stěnou u schodiště, od zahrady k ulici. Nesou podlahu a zdi 3. NP a přes ně i 4. NP. V ulici leží na dnešní zdi, na zahradě na sloupech, jen krajní u č. 113 na zahradní zdi. Ostatní procházejí nad zahradní zdí s mezerou 4 až 5 cm. U č. 117 je krátký nosník HEB 220, který končí před schodištěm. Dnešního stropu 2. NP se nedotýkají, opravený byt pod nimi zůstane. Další nosník HEB 220 je nahoře v místě, kde se střecha láme do ulice, zatím jako předpoklad.'},
  podl3:{b:'#c9a06a',t:'Podlaha 3. NP',d:'Shora dolů: vinyl s lepidlem a stěrkou 5 mm, anhydrit s podlahovým topením 50 mm, vata proti kroku 35 mm, betonová deska na trapézovém plechu 100 mm, nosníky 400 mm s vatou 100 mm mezi nimi, mezera asi 65 mm. Pod tím zůstává dnešní strop, jen se z půdy odebere asi 15 cm mazaniny a násypu. Betonová deska je s nosníky spojená trny a ztužuje je.'},
  podl4:{b:'#8f9aa3',t:'Podlaha 4. NP',d:'Shora dolů: vinyl s lepidlem a stěrkou 5 mm, anhydrit s podlahovým topením 50 mm, vata proti kroku 35 mm. Leží na betonových panelech. Podlaha 4. NP je na +9,440, světlá výška 2,50 m.'},
  panely:{b:'#a9b3bb',t:'Betonové panely nad 3. NP',d:'Předpjaté betonové panely 200 mm silné a 1,2 m široké, položené od zahrady k ulici. Opírají se o obě průčelí a uprostřed o příčnou zeď mezi ložnicí a obývacím pokojem, u schodiště o blok šachet. Nejdelší mají asi 6,5 m. Na štítech neleží, boční zdi domu tak dostanou méně.'},
  zdi:{b:'#d98a5c',t:'Zdi, které nesou panely',d:'Průčelí do ulice a do zahrady, příčná zeď mezi ložnicí a obývacím pokojem ve 3. NP a blok šachet. Průčelí a vnitřní zdi jsou z Ytongu 25 cm, pod panely mají železobetonový věnec. Průčelí 4. NP do ulice je kvůli terase o metr ustoupené, stojí na panelech a končí nízko pod zkosenou střechou.'},
  bok:{b:'#3f9d5c',t:'Štíty na bočních zdech',d:'Štíty z akustické cihly 25 cm stojí přes železobetonový věnec přímo na bočních zdech domu a nesou jen samy sebe. Podlahy je drží vodorovně kotvami, svisle se jich nedotýkají, mezi nimi je pružná spára. Stejná cihla je i ve stěně ke společnému schodišti.'},
  zahrada:{b:'#e08a1e',t:'Sloupy na zahradě',d:'Tři kulaté betonové sloupy o průměru 35 cm před zahradní zdí, každý s vlastní patkou v úrovni základů opěrných zídek. Dva z nich procházejí dnešními balkony. Jiné sloupy nástavba nemá.'},
  balkon:{b:'#16a08a',t:'Prostupy v balkonech',d:'Balkony v 1. a 2. NP zůstávají dnešní, asi 4,2 × 1,2 m. Pro dva sloupy se v nich vyřízne kruhový otvor o průměru asi 45 cm. Mezera kolem sloupu je pružná, aby se sloup a balkon mohly pohybovat nezávisle, a shora utěsněná proti vodě. Při řezání musí být balkony podepřené. Jak jsou desky dnes uchycené, musí ověřit statik.'},
  zaklad:{b:'#8d8779',t:'Nové základy',d:'Bez mikropilot a bez zásahu do sklepa. Na zahradě má každý sloup vlastní patku, souvislý pás tam není. V ulici se dnešní základ po metrových úsecích podbetonuje a rozšíří na 1,3 m, jen směrem ven. Nový beton se opře o podlahu sklepa. '},
  pilire:{b:'#c8402c',t:'Zpevnění uliční zdi u oken',d:'Žádné nové sloupy. Jsou to užší úseky dnešní cihlové zdi vedle oken, na kterých se sejde nejvíc váhy. Na jejich hrany přijdou ocelové úhelníky spojené pásky a schovají se pod zateplení a omítku. Úsek mezi oknem schodiště a sousedním oknem v 1. a 2. NP vychází jako nutný. Úsek mezi okny v 1. NP jen když to ukáže zkouška cihel.'},
  stary:{b:'#5f7f96',t:'Dnešní základy',d:'Základy uliční a zahradní zdi, jak je předpokládá pasport: šířka asi 60 cm, spodní hrana −3,04. Skutečný rozměr ukáže sonda.'},
  zidky:{b:'#e6c23a',t:'Základy zídek',d:'Základy opěrných zídek 40 cm široké a 80 cm hluboké, všechny ve stejné rovině. Zídky zůstanou stát. Prostřední patka se vejde mezi zídku u dvorku a zídku u rampy, základy obou se provrtají a spojí s ní výztuží. Stejně se spojí patka u č. 117 se zídkou dvorku. Přesnou polohu je nutné ověřit sondou.'},
  cara:{b:'#c2189a',t:'Uliční čára',d:'Líc fasády se zateplením 20 cm. 3. NP lícuje s částí u schodiště, nad zapuštěnou částí průčelí ji přesahuje o 28 cm.'}};

export function vytvorKonstrukci(THREE){
  const grp=new THREE.Group();grp.name='konstrukce';const G={};for(const k in DILY)G[k]={p:[],n:[],i:[]};
  const pridej=(k,g)=>{const s=G[k],o=s.p.length/3,P=g.attributes.position,N=g.attributes.normal;s.p.push(...P.array);s.n.push(...N.array);for(const i of g.index.array)s.i.push(i+o);g.dispose();};
  const kv=(k,x0,x1,y0,y1,z0,z1)=>{const g=new THREE.BoxGeometry(Math.abs(x1-x0),Math.abs(y1-y0),Math.abs(z1-z0));g.translate((x0+x1)/2,(y0+y1)/2,(z0+z1)/2);pridej(k,g);};
  const nosnik=(k,[,o,p,a,b,y1,h,w])=>{const q=(u,v,c,d)=>o==='z'?kv(k,p+u,p+v,c,d,a,b):kv(k,a,b,c,d,p+u,p+v),t=.018;q(-w/2,w/2,y1-t,y1);q(-w/2,w/2,y1-h,y1-h+t);q(-.007,.007,y1-h+t,y1-t);};
  for(const n of [...NOSNIKY,N7,N6,N8])nosnik('rost',n);
  for(const [x,a] of [[.09,-.35],[8.39,-.06]])kv('bok',x-.09,x+.09,8.35,8.6,a,8.6);   // věnec pod štíty na bočních zdech
  for(const w of [...ZDI3,...ZDI4.filter(w=>w[0]==='aku')])for(const [a,b,c,d,e,f] of kvadry(w))kv(w[0]==='aku'?'bok':'zdi',a,b,c,d,e,f);   // ze 4. NP jen štíty a stěna ke schodišti
  for(const [a,b,zl,zi,y0,y1] of PILIRE){for(const [x,s] of [[a,1],[b,-1]])for(const [z,q] of [[zl,1],[zi,-1]]){kv('pilire',x,x+s*.08,y0,y1,z-q*.02,z);kv('pilire',x-s*.004,x+s*.012,y0,y1,z,z+q*.08);}
    for(let y=y0+.1;y<y1;y+=.5)for(const [z,q] of [[zl,1],[zi,-1]])kv('pilire',a,b,y,y+.06,z-q*.028,z-q*.004);}
  for(const [,a,b,c,d,y,o] of KLINY4){const g=new THREE.BoxGeometry(b-a,1,d-c),P=g.attributes.position;g.translate((a+b)/2,0,(c+d)/2);for(let i=0;i<P.count;i++)P.setY(i,P.getY(i)>0?sikma(P.getZ(i))-o:y);g.computeVertexNormals();pridej('bok',g);}   // seříznuté podle šikmé střechy
  for(const [a,b,c,d] of VENCE3)kv('zdi',a,b,11.352,PAN0-.002,c,d);
  // zahrada: základy opěrných zídek (všechny ve stejné rovině) a samostatné patky, spojené se základy zídek výztuží
  for(const [x0,x1,b] of [[.6,1,10.75],[3,3.4,10.75],[5.9,6.3,13.9],[7.5,7.9,13.9]])kv('zidky',x0,x1,-.8,0,8.8,b);
  for(const [a,b,z0,z] of PATKY)kv('zaklad',a,b,-.8,-.1,z0,z);
  for(const [a,b] of [[3.05,3.9],[5.4,6.25],[.1,.95]])for(const y of [-.68,-.22])for(let z=9.2;z<10.6;z+=.25)kv('rost',a,b,y-.012,y+.012,z-.012,z+.012);
  for(const x of ZAHRADA){const g=new THREE.CylinderGeometry(.18,.18,8.48,40);g.translate(x,4.14,ZS);pridej('zahrada',g);}   // o 5 mm silnější než sloupy v modelu domu, ať barva neproblikává
  for(const y of [2.4,5.5])for(const x of [ZAHRADA[1],ZAHRADA[0]]){const g=new THREE.CylinderGeometry(.225,.225,.26,40);g.translate(x,y-.11,ZS);pridej('balkon',g);}
  for(const [a,b,c,d] of PANELY)kv('panely',a,b,PAN0,PAN1,c,d);
  // podlahy: skladba nad deskou nebo panely, s otvorem pro schodiště
  for(const [k,y0,y1,z0] of [['podl3',NOS,POD3,-.33],['podl4',PAN1,POD4,.68]]){kv(k,2.42,8.20,y0,y1,z0,9.43);kv(k,.27,2.42,y0,y1,3.05,9.43);}
  kv('zaklad',2.56,8.48,-1.44,-.64,-.81,.24);kv('zaklad',0,2.56,-1.44,-.64,-1.10,.24);   // ulice: podbetonovaný a rozšířený základ
  kv('stary',2.56,8.48,-.64,-.1,-.3,.24);kv('stary',0,2.56,-.64,-.1,-.59,.24);kv('stary',0,8.48,-.64,-.1,8.2,8.75);
  // uliční čára: zalomená linka na zemi, pod roštem a nahoře, svislice na okrajích a v zalomení
  const A=-.51,B=-.79,x1=2.56,r=.022;for(const y of [.95,8.25,14.34]){kv('cara',x1,8.5,y-r,y+r,A-r,A+r);kv('cara',0,x1,y-r,y+r,B-r,B+r);kv('cara',x1-r,x1+r,y-r,y+r,B,A);}
  for(const [x,z] of [[0,B],[x1,B],[8.5,A]])kv('cara',x-r,x+r,.95,14.34,z-r,z+r);
  const BLIZ={value:0},STRED=new THREE.Vector3(4.25,5,4.7),_v=new THREE.Vector3(),M=[];for(const k in G){const s=G[k],g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(s.p,3));g.setAttribute('normal',new THREE.Float32BufferAttribute(s.n,3));g.setIndex(s.i);
    const m=new THREE.MeshStandardMaterial({color:DILY[k].b,roughness:.55,metalness:k==='rost'?.25:0});m.name='konstrukce_'+k;const o=new THREE.Mesh(g,m);o.name='konstrukce_'+k;o.userData.dil=k;grp.add(o);M.push(o);
    const q=new THREE.MeshStandardMaterial({color:DILY[k].b,emissive:DILY[k].b,emissiveIntensity:.25,roughness:.8,transparent:true,opacity:k==='zaklad'?.6:k==='stary'?.35:k.startsWith('podl')?.16:k==='zdi'||k==='bok'?.2:.62,depthWrite:false,depthFunc:THREE.GreaterDepth});q.name='konstrukce_skrz_'+k;
    q.onBeforeCompile=sh=>{sh.uniforms.uBliz=BLIZ;sh.fragmentShader='uniform float uBliz;\n'+sh.fragmentShader.replace('#include <opaque_fragment>','diffuseColor.a*=mix(1.,.28,smoothstep(0.,11.,vViewPosition.z-uBliz));\n#include <opaque_fragment>');};q.customProgramCacheKey=()=>'kon_skrz';   // vzdálenější díly jsou slabší, aby bylo poznat, co je vpředu
    const w=new THREE.Mesh(g,q);w.userData.dil=k;w.renderOrder=20;w.onBeforeRender=(_r,_s,cam)=>{BLIZ.value=Math.max(0,_v.setFromMatrixPosition(cam.matrixWorld).distanceTo(STRED)-6);};w.raycast=()=>{};grp.add(w);}
  // náznak terénu, vidět jen v zobrazení Jen konstrukce (vrstva 6): ulice, vjezd do garáže, záhony, rampa a dvorek
  // zapisuje hloubku, jinak ho přes oblohu překreslí mraky
  {const P=[],pl=(x0,x1,z0,z1,y,y2=y)=>P.push(x0,y,z0,x0,y2,z1,x1,y2,z1,x0,y,z0,x1,y2,z1,x1,y,z0);pl(0,2.56,-3,-.59,.88);pl(2.56,5.1,-3,-.3,.86);pl(5.1,8.48,-3,-.3,0);pl(5.1,5.1001,-3,-.3,0);
    pl(0,.6,8.73,13.9,1.32);pl(1,3,8.73,10.75,.5);pl(.6,3.4,10.75,13.9,1.32);pl(3.4,5.9,8.73,13.9,1.32);pl(7.9,8.48,8.73,13.9,1.32);pl(6.3,7.5,8.73,9.6,0);pl(6.3,7.5,9.6,13.9,0,1.32);
    const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(P,3));g.computeVertexNormals();const o=new THREE.Mesh(g,new THREE.MeshStandardMaterial({color:'#7f9a5c',roughness:1,transparent:true,opacity:.34,side:THREE.DoubleSide}));o.name='konstrukce_teren';o.layers.set(6);o.renderOrder=21;o.raycast=()=>{};grp.add(o);}
  const pozn='<br><span class="mute">Předběžná představa, ověřit ji musí autorizovaný statik.</span>';
  const KARTA={rost:'stNos',podl3:'stSkl',podl4:'stSkl',panely:'stNos',zdi:'stZdi',bok:'stZdi',zahrada:'stZak',zaklad:'stZak',pilire:'stZak',zidky:'stZak',stary:'stZak',balkon:'stZak'},vid={};
  return {grp,on:false,videt:L=>L.some(k=>vid[k]!==false),ukaz(L,on){for(const k of L){vid[k]=on;grp.children.forEach(o=>{if(o.userData.dil===k)o.visible=on;});}},
    vyber:ray=>ray.intersectObjects(M.filter(o=>o.visible),false)[0]?.object.userData.dil||null,
    popis:k=>`<b>${DILY[k].t}</b><br>${DILY[k].d}${pozn}${KARTA[k]?`<br><button type="button" data-kon="${KARTA[k]}">Podrobně</button>`:''}`,
    prehled:()=>`<b>Nosná konstrukce</b><div style="display:flex;flex-wrap:wrap;gap:4px 14px;margin:5px 0 4px;font-size:13px">${Object.values(DILY).map(d=>`<span style="display:flex;align-items:center;gap:6px"><i style="flex:none;width:10px;height:10px;border-radius:3px;background:${d.b}"></i>${d.t}</span>`).join('')}</div><span class="mute">Kliknutím na díl se ukáže popis. Předběžná představa, ověřit ji musí statik.</span>`};
}
