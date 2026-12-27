// Nosná konstrukce nástavby: pět nosníků nad zachovaným stropem 2. NP, štíty na bočních zdech domu, sloupy na zahradě a v uličním zateplení, základy a uliční čára.
// Je to předběžná představa, ne projekt. Části schované v domě a pod zemí prosvítají (druhý průchod s obrácenou hloubkou).
export const DILY={
  rost:{b:'#2f7de1',t:'Ocelové nosníky',d:'Tři nosníky HEB 400 a dvojice HEM 360 pod stěnou u schodiště, všechny vysoké 40 cm, od zahrady k ulici. Schodištěm žádný neprochází, vedle něj je jen krátký nosník do příčné výměny. Leží nad dnešním stropem 2. NP a nedotýkají se ho, opravený byt pod nimi tak zůstane. Pracují společně s betonovou deskou podlahy 3. NP.'},
  podl3:{b:'#c9a06a',t:'Podlaha 3. NP',d:'Shora dolů: podlaha 15 mm, anhydrit s podlahovým topením 50 mm, minerální vata proti kroku 35 mm, betonová deska na trapézovém plechu 100 mm, nosníky 400 mm s vatou mezi nimi, mezera 30 mm. Pod tím zůstává dnešní strop, jen se z půdy odebere asi 15 cm mazaniny a násypu. Podlaha bude 48 cm nad dnešní půdou (+6,580), světlá výška 2,60 m.'},
  podl4:{b:'#8f9aa3',t:'Strop 3. NP a podlaha 4. NP',d:'Shora dolů: podlaha 15 mm, anhydrit s podlahovým topením 50 mm, minerální vata proti kroku 35 mm, železobetonová deska 250 mm, omítka 10 mm. Dohromady 36 cm. Podlaha 4. NP je na +9,540, světlá výška 2,60 m.'},
  bok:{b:'#3f9d5c',t:'Štíty na bočních zdech',d:'Cihlové štíty nástavby stojí přes železobetonový věnec přímo na bočních zdech domu, ne na nosnících. Vnitřní zdi z nástavby nenesou nic. Je nutné ověřit, že zdi patří jen k tomuto domu.'},
  zahrada:{b:'#e08a1e',t:'Sloupy na zahradě',d:'Tři betonové sloupy 30 × 30 cm před zahradní zdí. Prostřední stojí v pilíři mezi okny, krajní u sousedů.'},
  balkon:{b:'#16a08a',t:'Nosníky balkonů',d:'Přední hrana balkonů v 1. a 2. NP leží na sloupech, přímo pod okrajem nástavby. Balkony tak nezatěžují starou zahradní zeď celou vahou.'},
  ulice:{b:'#d6362b',t:'Sloupy v zateplení',d:'Čtyři ploché ocelové sloupy 20 × 12 cm přiložené zvenku k dnešní uliční zdi. Schovají se do zateplení, před sloupem zbude asi 7 cm účinnější izolace. Vzhled domu se nezmění.'},
  zaklad:{b:'#8d8779',t:'Nové základy',d:'Bez mikropilot. Na ulici se dnešní základ po částech podbetonuje a rozšíří asi o půl metru ven. Na zahradě je betonový pás v úrovni základů zídek, vložený po dílech mezi ně. Do sklepa se nezasahuje.'},
  zidky:{b:'#e6c23a',t:'Základy zídek',d:'Základy opěrných zídek 40 cm široké a 80 cm hluboké. Zídky zůstanou stát, jejich základ se jen provrtá a výztuží spojí s novým pásem. Přesnou polohu je nutné ověřit sondou.'},
  cara:{b:'#c2189a',t:'Uliční čára',d:'Líc fasády se zateplením 20 cm. 3. NP lícuje s částí u schodiště, nad zapuštěnou částí průčelí ji přesahuje o 28 cm.'}};
const ULICE=[[8.3,-.365],[4.85,-.365],[2.66,-.365],[.18,-.655]],ZAHRADA=[8.35,4.15,.25],ZS=9.575,Y1=8.35;   // sloupy: x (jih), z (západ, ulice záporná)

export function vytvorKonstrukci(THREE){
  const grp=new THREE.Group();grp.name='konstrukce';const G={};for(const k in DILY)G[k]={p:[],n:[],i:[]};
  const pridej=(k,g)=>{const s=G[k],o=s.p.length/3,P=g.attributes.position,N=g.attributes.normal;s.p.push(...P.array);s.n.push(...N.array);for(const i of g.index.array)s.i.push(i+o);g.dispose();};
  const kv=(k,x0,x1,y0,y1,z0,z1)=>{const g=new THREE.BoxGeometry(Math.abs(x1-x0),Math.abs(y1-y0),Math.abs(z1-z0));g.translate((x0+x1)/2,(y0+y1)/2,(z0+z1)/2);pridej(k,g);};
  // hlavní nosníky HEB 400 a HEM 360 s mezerou 3 cm nad stropem, krajní HEB 260 na zahradě a HEB 200 v ulici (u schodiště až nad oknem)
  for(const [x,z0] of [[7.04,-.365],[5.64,-.365],[4.24,-.365],[2.63,-.365],[2.32,-.64],[1.23,3.36]]){const b=ZS-.13,h=.4,y=Y1+.03,t=x<3&&x>2?.04:.025;kv('rost',x-.15,x+.15,y,y+t,z0,b);kv('rost',x-.15,x+.15,y+h-t,y+h,z0,b);kv('rost',x-.01,x+.01,y+t,y+h-t,z0,b);}
  {const y=Y1+.03,z=3.36;kv('rost',.18,2.17,y,y+.02,z-.13,z+.13);kv('rost',.18,2.17,y+.38,y+.4,z-.13,z+.13);kv('rost',.18,2.17,y+.02,y+.38,z-.006,z+.006);}   // výměna u schodiště
  for(const [z,x0,x1,h,v] of [[-.365,2.56,8.48,.2],[-.64,.02,2.56,.2,9.45],[ZS,.02,8.48,.26]]){const w=h/2,y=v||Y1+(h<.25?.1:.07);kv('rost',x0,x1,y,y+.017,z-w,z+w);kv('rost',x0,x1,y+h-.017,y+h,z-w,z+w);kv('rost',x0,x1,y+.017,y+h-.017,z-.006,z+.006);}
  for(const [x,a] of [[.09,-.35],[8.39,-.06]])kv('bok',x-.09,x+.09,Y1,Y1+.25,a,8.6);   // věnec pod štíty na bočních zdech
  // zahrada: pás po dílech mezi základy zídek (rampa u x 6,1 a 7,7, anglický dvorek u x 0,8 a 3,2)
  const ZID=[[.6,1,-.3,.45,10.75],[3,3.4,-.3,.45,10.75],[5.9,6.3,-.8,-.05,13.9],[7.5,7.9,-.8,-.05,13.9]];
  for(const [x0,x1,y0,y1,b] of ZID){if(y0<-.5){kv('zidky',x0,x1,y0,y1,8.95,10.4);kv('zidky',x0,x1,y0+.3,y1+.3,10.4,12);kv('zidky',x0,x1,y0+.6,y1+.6,12,b);}else kv('zidky',x0,x1,y0,y1,8.95,b);}
  kv('zaklad',0,5.9,-.8,-.32,ZS-.5,ZS+.5);for(const [a,b] of [[0,.6],[1,3],[3.4,5.9]])kv('zaklad',a,b,-.32,-.1,ZS-.5,ZS+.5);for(const [a,b] of [[6.3,7.5],[7.9,8.48]])kv('zaklad',a,b,-.8,-.1,ZS-.5,ZS+.5);
  for(const x of ZAHRADA)kv('zahrada',x-.15,x+.15,-.1,Y1+.07,ZS-.15,ZS+.15);
  for(const y of [2.2,5.3])kv('balkon',ZAHRADA[1]+.15,ZAHRADA[0]-.15,y-.02,y+.18,ZS-.06,ZS+.06);   // přední hrana balkonů mezi krajním a prostředním sloupem
  for(const [x,z] of ULICE)kv('ulice',x-.1,x+.1,-.64,x<3?9.45:Y1+.1,z-.06,z+.06);
  // podlahy: deska a skladba nad ní, s otvorem pro schodiště
  for(const [k,y0,y1] of [['podl3',Y1+.43,8.98],['podl4',11.58,11.94]]){kv(k,2.17,8.31,y0,y1,k==='podl4'?.45:-.55,9.65);kv(k,.17,2.17,y0,y1,k==='podl4'?2.95:3.18,9.65);}
  kv('zaklad',2.56,8.48,-1.44,-.64,-.8,.24);kv('zaklad',0,2.56,-1.44,-.64,-1.09,.24);   // ulice: podbetonovaný a rozšířený základ
  // uliční čára: zalomená linka na zemi, pod roštem a nahoře, svislice na okrajích a v zalomení
  const A=-.51,B=-.79,x1=2.56,r=.022;for(const y of [.95,8.25,14.54]){kv('cara',x1,8.5,y-r,y+r,A-r,A+r);kv('cara',0,x1,y-r,y+r,B-r,B+r);kv('cara',x1-r,x1+r,y-r,y+r,B,A);}
  for(const [x,z] of [[0,B],[x1,B],[8.5,A]])kv('cara',x-r,x+r,.95,14.54,z-r,z+r);
  const BLIZ={value:0},STRED=new THREE.Vector3(4.25,5,4.7),_v=new THREE.Vector3(),M=[];for(const k in G){const s=G[k],g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(s.p,3));g.setAttribute('normal',new THREE.Float32BufferAttribute(s.n,3));g.setIndex(s.i);
    const m=new THREE.MeshStandardMaterial({color:DILY[k].b,roughness:.55,metalness:k==='rost'||k==='ulice'?.25:0});m.name='konstrukce_'+k;const o=new THREE.Mesh(g,m);o.name='konstrukce_'+k;o.userData.dil=k;grp.add(o);M.push(o);
    const q=new THREE.MeshStandardMaterial({color:DILY[k].b,emissive:DILY[k].b,emissiveIntensity:.25,roughness:.8,transparent:true,opacity:k==='zaklad'?.4:k.startsWith('podl')?.16:.62,depthWrite:false,depthFunc:THREE.GreaterDepth});q.name='konstrukce_skrz_'+k;
    q.onBeforeCompile=sh=>{sh.uniforms.uBliz=BLIZ;sh.fragmentShader='uniform float uBliz;\n'+sh.fragmentShader.replace('#include <opaque_fragment>','diffuseColor.a*=mix(1.,.28,smoothstep(0.,11.,vViewPosition.z-uBliz));\n#include <opaque_fragment>');};q.customProgramCacheKey=()=>'kon_skrz';   // vzdálenější díly jsou slabší, aby bylo poznat, co je vpředu
    const w=new THREE.Mesh(g,q);w.renderOrder=20;w.onBeforeRender=(_r,_s,cam)=>{BLIZ.value=Math.max(0,_v.setFromMatrixPosition(cam.matrixWorld).distanceTo(STRED)-6);};w.raycast=()=>{};grp.add(w);}
  const pozn='<br><span class="mute">Předběžná představa, ověřit ji musí autorizovaný statik.</span>';
  return {grp,on:false,vyber:ray=>ray.intersectObjects(M,false)[0]?.object.userData.dil||null,
    popis:k=>`<b>${DILY[k].t}</b><br>${DILY[k].d}${pozn}`,
    prehled:()=>`<b>Nosná konstrukce</b><div style="display:flex;flex-wrap:wrap;gap:4px 14px;margin:5px 0 4px;font-size:13px">${Object.values(DILY).map(d=>`<span style="display:flex;align-items:center;gap:6px"><i style="flex:none;width:10px;height:10px;border-radius:3px;background:${d.b}"></i>${d.t}</span>`).join('')}</div><span class="mute">Kliknutím na díl se ukáže popis. Předběžná představa, ověřit ji musí statik.</span>`};
}
