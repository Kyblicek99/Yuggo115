// Návrh vytápění celého domu (#239): kotelna ve sklepě, stoupačky v šachtě v rohu u č. 117, radiátory v 1. a 2. NP, podlahové topení ve 3. a 4. NP.
// Data počítá zdroje/scripts/topeni.py do modely/topeni.json. Je to předběžný návrh, ne projekt.
const CV='#d9482b',MO='#2f6fc4';
export const DILY={
  kotel:{s:'kotelna',b:'#e4e6e9',t:'Kotel',d:'Jeden závěsný kondenzační plynový kotel asi 24 kW pro celý dům. Vzduch si bere zvenku, ne z kotelny. Kotel ve 2. NP se zruší.'},
  zasobnik:{s:'kotelna',b:'#f0a63a',t:'Zásobník teplé vody',d:'300 litrů pro všechny byty, průměr asi 62 cm a výška 1,7 m. Kotel ho ze studené vody ohřeje asi za 45 minut.'},
  rozdelovac:{s:'kotelna',b:'#8a8f96',t:'Rozdělovač se třemi okruhy',d:'Sklep a 1. NP, 2. NP, podlahy ve 3. a 4. NP. Každý okruh má vlastní čerpadlo a teplotu, podlahy navíc směšovací ventil.'},
  cerpadlo:{s:'kotelna',b:'#c0392b',t:'Oběhové čerpadlo',d:'Každý ze tří okruhů má vlastní, řízené podle potřeby.'},
  expanze:{s:'kotelna',b:'#b04a3a',t:'Expanzní nádoba',d:'Jedna pro topnou vodu, druhá pro teplou vodu. Vyrovnávají tlak, když se voda ohřeje.'},
  kour:{s:'kotelna',b:'#6b7078',t:'Odkouření',d:'Plastová vložka 80 mm v jednom z pěti průduchů ve střední zdi až nad střechu. Průduch musí předem prohlédnout kominík.'},
  priv:{s:'rozvody',b:CV,t:'Přívod k radiátorům',d:'Dnes nejvýš 70 °C, po zateplení stačí asi 55 °C. Do 1. a 2. NP vede dnešní šachtou stoupaček v rohu u č. 117, strop se nebourá.'},
  zpet:{s:'rozvody',b:MO,t:'Zpátečka od radiátorů',d:'Ochlazená voda zpět do kotle. Čím je chladnější, tím úsporněji kotel běží.'},
  ppriv:{s:'rozvody',b:'#f08a3c',t:'Přívod k podlahovému topení',d:'Asi 38 °C, smíchané už v kotelně. Vede stejnou šachtou do 3. NP a dál do 4. NP.'},
  pzpet:{s:'rozvody',b:'#5fa8dc',t:'Zpátečka od podlahového topení',d:'Asi 31 °C zpět do kotelny.'},
  sachta:{s:'rozvody',b:'#cfd3d8',t:'Šachta stoupaček',d:'V rohu u č. 117. Dnes vede od kotelny do 3. NP, do 4. NP se prodlouží. Zabere asi 50 × 20 cm.'},
  tv:{s:'rozvody',b:'#e0559a',t:'Teplá voda',d:'Ze zásobníku stejnou šachtou do všech koupelen a kuchyní.'},
  cirk:{s:'rozvody',b:'#b583d6',t:'Cirkulace teplé vody',d:'Tenké potrubí, díky kterému teče teplá voda i ve 4. NP hned. Spíná se podle času.'},
  sv:{s:'rozvody',b:'#35b6c9',t:'Studená voda',d:'Přívod do zásobníku přes pojistný ventil.'},
  radiator:{s:'radiatory',b:'#f4f1ea',t:'Radiátor',d:''},
  rozpodl:{s:'podlaha',b:'#9aa0a8',t:'Rozdělovač podlahového topení',d:'Skříňka ve stěně u schodiště. Každá místnost má vlastní smyčku, ventil a termostat.'},
  smycka:{s:'podlaha',b:'#e8743a',t:'Smyčka podlahového topení',d:''}};
const PORADI=['kotel','zasobnik','rozdelovac','kour','priv','zpet','ppriv','pzpet','tv','radiator'],cz=(v,d=0)=>v.toFixed(d).replace('.',',').replace(/\B(?=(\d{3})+(?!\d))/g,' '),PATRO={S:'Sklep',A:'1. NP',B:'2. NP',C:'3. NP',D:'4. NP'};
export function vytvorTopeni(THREE,D){
  const grp=new THREE.Group();grp.name='topeni';const vid={kotelna:true,rozvody:true,radiatory:true,podlaha:true},M=[],col=c=>new THREE.Color(c);
  const NIC=new THREE.MeshBasicMaterial({visible:false}),pridej=(d,g,barvy,info,klik)=>{const s=DILY[d].s;g.computeVertexNormals();
    const a=new THREE.Mesh(g,new THREE.MeshStandardMaterial({color:barvy?'#fff':DILY[d].b,vertexColors:!!barvy,roughness:.5}));
    const b=new THREE.Mesh(g,new THREE.MeshBasicMaterial({color:barvy?'#fff':DILY[d].b,vertexColors:!!barvy,transparent:true,opacity:d==='smycka'?.62:.7,depthWrite:false,depthFunc:THREE.GreaterDepth,toneMapped:false}));
    b.renderOrder=20;b.raycast=()=>{};const siroka=klik&&new THREE.Mesh(klik,NIC);if(siroka)a.raycast=()=>{};for(const o of siroka?[a,b,siroka]:[a,b]){o.name='topeni_'+d;if(o!==siroka)o.material.name='topeni_'+d;o.userData={s,d,info};grp.add(o);}M.push(siroka||a);};
  // trubka jako šestiboké hranoly mezi body, barva se může měnit podél trasy
  const trubka=(L,r,n=6,barva)=>{const P=[],C=[],I=[];let cel=0,ted=0;const V=L.map(p=>new THREE.Vector3(...p));for(let i=1;i<V.length;i++)cel+=V[i].distanceTo(V[i-1]);
    const q=new THREE.Quaternion(),h=new THREE.Vector3(0,1,0),v=new THREE.Vector3(),u=new THREE.Vector3();
    for(let i=1;i<V.length;i++){const a=V[i-1],b=V[i],l=a.distanceTo(b);if(l<1e-4)continue;u.copy(b).sub(a).divideScalar(l);q.setFromUnitVectors(h,u);const o=P.length/3;
      for(const [e,s] of [[a,-1],[b,1]]){const t=(ted+(s>0?l:0))/cel,c=barva&&barva(t);for(let k=0;k<n;k++){const w=k/n*6.2832+.5236;v.set(Math.cos(w)*r,s*r*.8,Math.sin(w)*r).applyQuaternion(q).add(e);P.push(v.x,v.y,v.z);if(c)C.push(c.r,c.g,c.b);}}
      for(let k=0;k<n;k++){const m=(k+1)%n;I.push(o+k,o+n+k,o+m,o+m,o+n+k,o+n+m);}for(let k=1;k<n-1;k++)I.push(o,o+k,o+k+1,o+n,o+n+k+1,o+n+k);ted+=l;}
    const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(P,3));if(C.length)g.setAttribute('color',new THREE.Float32BufferAttribute(C,3));g.setIndex(I);return g;};
  const kv=(x0,y0,z0,x1,y1,z1)=>new THREE.BoxGeometry(x1-x0,y1-y0,z1-z0).translate((x0+x1)/2,(y0+y1)/2,(z0+z1)/2);
  for(const t of D.trubky)pridej(t.d,trubka(t.l,Math.max(.015,t.r*1.6)),0,null,trubka(t.l,Math.max(.03,t.r*2),4));
  for(const z of D.zarizeni)if(z.d==='sachta'){const g=kv(...z.kv),o=new THREE.LineSegments(new THREE.EdgesGeometry(g),new THREE.LineBasicMaterial({name:'topeni_sachta',color:0xffffff,transparent:true,opacity:.75,depthTest:false,toneMapped:false}));o.renderOrder=21;o.raycast=()=>{};o.name='topeni_sachta';o.userData={s:'rozvody',d:'sachta'};grp.add(o);}else pridej(z.d,z.kv?kv(...z.kv):new THREE.CylinderGeometry(z.va[3],z.va[3],z.va[4],32).translate(z.va[0],z.va[1]+z.va[4]/2,z.va[2]));
  for(const o of D.radiatory){const [x,y,z]=o.p,t=o.typ==='22'?.05:.033,X=o.osa==='x';
    if(o.typ==='žebřík'){for(let i=0;i<14;i++)pridej('radiator',trubka([[x,y+.06+i*.105,z-o.d/2],[x,y+.06+i*.105,z+o.d/2]],.012),0,o);for(const s of [-1,1])pridej('radiator',trubka([[x,y,z+s*o.d/2],[x,y+o.h,z+s*o.d/2]],.018),0,o);}
    else pridej('radiator',X?kv(x-o.d/2,y,z-t,x+o.d/2,y+o.h,z+t):kv(x-t,y,z-o.d/2,x+t,y+o.h,z+o.d/2),0,o);}
  const a=col('#ff4a1a'),st=col('#f0c04a'),b=col('#2b7de0'),duha=t=>t<.5?a.clone().lerp(st,t*2):st.clone().lerp(b,t*2-1);for(const s of D.smycky){const X=s.l.map(q=>q[0]),Z=s.l.map(q=>q[1]),y=D.Y[s.k[0]]+.012,c=s.c.map(([x,z])=>[x,y,z]),z=c.map(([x,,q])=>[x+.05,y,q+.05]).reverse();pridej('smycka',trubka([...c,...s.l.map(([x,z])=>[x,y,z]),...z],.012,5,duha),1,s,kv(Math.min(...X),y-.01,Math.min(...Z),Math.max(...X),y+.02,Math.max(...Z)));}
  // půdorys místností jen pro pohled bez domu (vrstva 6), aby bylo vidět, kde co je
  {const P=[],E=[];for(const [k,m] of Object.entries(D.mistnosti)){const y=D.Y[k[0]]-.02;for(const [x0,z0,x1,z1] of m.r){P.push(x0,y,z0,x0,y,z1,x1,y,z1,x0,y,z0,x1,y,z1,x1,y,z0);E.push(x0,y,z0,x1,y,z0,x1,y,z0,x1,y,z1,x1,y,z1,x0,y,z1,x0,y,z1,x0,y,z0);}}
    const g=new THREE.BufferGeometry().setAttribute('position',new THREE.Float32BufferAttribute(P,3)),h=new THREE.BufferGeometry().setAttribute('position',new THREE.Float32BufferAttribute(E,3));
    for(const o of [new THREE.Mesh(g,new THREE.MeshBasicMaterial({color:'#fff',transparent:true,opacity:.3,side:THREE.DoubleSide,depthWrite:false})),new THREE.LineSegments(h,new THREE.LineBasicMaterial({color:'#5d6673'}))]){o.name='topeni_pudorys';o.layers.set(6);o.raycast=()=>{};grp.add(o);}}
  grp.traverse(o=>{if(o.isMesh){o.castShadow=false;o.receiveShadow=false;}});
  const mis=k=>`${PATRO[k[0]]}, ${D.mistnosti[k].n.toLowerCase()}`,podr=c=>`<br><button type="button" data-top="${c}">Podrobně</button>`;
  return {grp,on:false,videt:L=>L.some(k=>vid[k]),ukaz(L,on){for(const k of L)vid[k]=on;grp.children.forEach(o=>{if(o.userData.s)o.visible=vid[o.userData.s];});},
    vyber(ray){const h=ray.intersectObjects(M.filter(o=>o.visible),false);return h.length?h[0].object.userData:null;},
    popis({d,info}){const q=DILY[d];
      if(d==='radiator')return `<b>${info.typ==='žebřík'?'Koupelnový žebřík':`Radiátor typ ${info.typ}`}</b><br>${mis(info.k)}<br>${info.typ==='žebřík'?`šířka ${cz(info.d*100)} cm, výška ${cz(info.h*100)} cm`:`délka ${cz(info.d*100)} cm, výška 60 cm`}<br><span class="mute">Výkon ${cz(info.W70)} W při 70/55 °C, ${cz(info.W55)} W při 55/45 °C. Celá místnost potřebuje dnes ${cz(D.mistnosti[info.k].dnes)} W, po zateplení ${cz(D.mistnosti[info.k].po)} W.</span>${podr('toRad')}`;
      if(d==='smycka')return `<b>Smyčka podlahového topení</b><br>${mis(info.k)}<br>trubka 16 × 2 mm, rozteč ${cz(info.s*100)} cm, délka asi ${info.L} m<br><span class="mute">Průtok ${info.q} l/h, tlaková ztráta ${cz(info.dp,1)} kPa. Červený konec je přívod, modrý zpátečka.</span>${podr('toPod')}`;
      return `<b>${q.t}</b><br>${q.d}${podr({kotelna:'toKot',rozvody:'toKomb',podlaha:'toPod'}[q.s])}`;},
    prehled:()=>`<b>Návrh vytápění</b><div style="display:flex;flex-wrap:wrap;gap:4px 14px;margin:5px 0 4px;font-size:13px">${[...PORADI.map(k=>DILY[k]),{b:`linear-gradient(90deg,#ff4a1a,#f0c04a,#2b7de0)`,t:'Podlahové topení'}].map(d=>`<span style="display:flex;align-items:center;gap:6px"><i style="flex:none;width:10px;height:10px;border-radius:3px;background:${d.b};box-shadow:0 0 0 .5px var(--mute)"></i>${d.t}</span>`).join('')}</div><span class="mute">Kliknutím na díl se ukáže popis. Předběžný návrh, potvrdit ho musí projektant vytápění.</span>`};}

// ---- okna nabídky Topení ----
const p=h=>`<p>${h}</p>`,tab=R=>`<div class="stT">${R.map(([a,b])=>`<div><span>${a}</span><b>${b}</b></div>`).join('')}</div>`,INK='var(--ink)',MUT='var(--mute)';
function schema(){const t=(x,y,s,e='')=>`<text x="${x}" y="${y}" font-size="11" fill="${INK}" ${e}>${s}</text>`,r=(x,y,w,h,f='var(--card)')=>`<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="5" fill="${f}" stroke="${MUT}" stroke-width=".8"/>`,c=(d,b)=>`<path d="${d}" fill="none" stroke="${b}" stroke-width="2.4" stroke-linejoin="round"/>`;
  let o='';const Y=[16,62,108,154];
  [['3. a 4. NP','podlahovka','38 / 31 °C','#f08a3c','#5fa8dc'],['2. NP','radiátory','55 / 45 °C',CV,MO],['Sklep a 1. NP','radiátory','55 / 45 °C',CV,MO],['Zásobník 300 l','teplá voda','55 °C',CV,MO]].forEach(([a,b,d,f,g],i)=>{const y=Y[i];
    o+=c(`M92 ${y+13}H196`,f)+c(`M92 ${y+25}H196`,g)+(i<3?`<circle cx="142" cy="${y+13}" r="6.500" fill="var(--card)" stroke="${f}" stroke-width="2"/><path d="M139.500 ${y+10}l5 3-5 3z" fill="${f}"/>`:'')+(i===0?`<path d="M112 ${y+8}l10 10v-10l-10 10z" fill="var(--card)" stroke="${f}" stroke-width="1.5"/>`:'')+r(196,y,130,38)+t(204,y+16,a,'font-weight="600"')+t(204,y+30,b)+t(320,y+30,d,'text-anchor="end"');});
  o+=c('M80 29V167',CV)+c('M86 41V179',MO)+c('M80 29H94M80 75H94M80 121H94M80 167H94',CV)+c('M86 41H94M86 87H94M86 133H94M86 179H94',MO)+c('M58 98H80',CV)+c('M58 112H86',MO)+r(2,76,58,58)+t(31,101,'Kotel','text-anchor="middle" font-weight="600"')+t(31,117,'24 kW','text-anchor="middle"');
  return `<svg viewBox="0 0 328 200" width="100%" role="img" aria-label="Schéma: jeden kotel, tři topné okruhy a zásobník teplé vody">${o}</svg>`;}
export const okna=D=>{const C=D.cisla,R=D.mistnosti,kW=w=>cz(w/1000,1)+' kW',O=C.okruhy;
  const rad=pa=>tab(Object.keys(R).filter(k=>k[0]===pa).map(k=>{const L=D.radiatory.filter(o=>o.k===k);return [R[k].n,L.map(o=>o.typ==='žebřík'?'žebřík 60 × 150':`${o.typ} / ${cz(o.d*100)} cm`).join(' + ')];})),
    pod=pa=>tab(Object.keys(R).filter(k=>k[0]===pa).map(k=>{const L=D.smycky.filter(o=>o.k===k);return [R[k].n,`${L.map(o=>o.L).join(' + ')} m`];}));
  return {
  toKomb:['Radiátory a podlahovka dohromady',[schema(),
    p('<b>Jde to s jedním kotlem.</b> Radiátory potřebují teplejší vodu než podlaha, proto má každá část vlastní okruh, čerpadlo a teplotu.'),
    p('<b>Kotel</b> hřeje jen na tolik, kolik chtějí radiátory. Teplota se řídí podle venkovního čidla.'),
    p('<b>Podlahy ve 3. a 4. NP</b> mají v kotelně směšovací ventil. Do horké vody přimíchává chladnou zpátečku, takže do podlahy jde nejvýš asi 38 °C. Pojistný termostat okruh vypne, kdyby byla voda teplejší.'),
    p('<b>Každý byt</b> má vlastní měřič tepla a termostat, vyúčtování je pak podle skutečné spotřeby.'),
    p('<b>Koupelny</b> ve 3. a 4. NP potřebují k podlaze ještě žebřík na ručníky. Samotná malá plocha podlahy v mrazu na 24 °C nestačí.'),
    p('<b>Do budoucna:</b> po zateplení stačí radiátorům 55 °C a podlaze ještě méně. S tím si poradí i tepelné čerpadlo, okruhy by zůstaly stejné.')]],
  toKot:['Kotelna ve sklepě',[
    p('Místa podle hlášení: zásobník v rohu, kotel na zdi vedle něj, rozdělovač mezi kotlem a dveřmi.'),
    tab([['Kotel','kondenzační, asi 24 kW'],['Zásobník teplé vody','300 l'],['Topné okruhy','3'],['Voda v soustavě',`asi ${cz(C.objem/10)*10} l`],['Expanzní nádoby','topení a teplá voda']]),
    p('<b>Proč 24 kW:</b> na samotné topení stačí po zateplení méně než třetina. O velikosti rozhoduje ohřev teplé vody pro čtyři byty.'),
    p('<b>Šachta stoupaček</b> je v rohu u č. 117. Dnes vede do 3. NP, pro 4. NP se prodlouží o jedno patro. Vejdou se do ní trubky k radiátorům, k podlahám i teplá voda, zabere asi 50 × 20 cm. Opravený strop 2. NP se nemusí bourat.'),
    p('<b>Průduchy ve střední zdi:</b> jeden poslouží na odkouření, ostatní zůstanou volné.'),
    p('<b>Kotel si bere vzduch zvenku.</b> Kotelna má jen asi 2,5 m² a nemá okno, obyčejný kotel by tu být nesměl.'),
    p('<b>Světlá výška</b> je tu asi 2,1 m. Zásobník má i s nohami 1,7 m, projde i dveřmi.')]],
  toVyk:['Kolik tepla dům potřebuje',[
    p('Výkon při −12 °C venku:'),tab([['Sklep',`${kW(C.sklep0)} dnes, ${kW(C.sklep)} potom`],['1. NP',`${kW(C.np1_0)} dnes, ${kW(C.np1)} potom`],['2. NP',`${kW(C.np2_0)} dnes, ${kW(C.np2)} potom`],['3. a 4. NP',`${kW(C.np34)}`],['Celý dům po zateplení',kW(C.po)],['Celý dům bez zateplení starých pater',kW(C.celkem_bez)]]),
    p('„Potom“ znamená 20 cm izolace na fasádě a nástavbu místo studené půdy nad 2. NP.'),
    p('Spotřeba za rok, hrubý odhad:'),tab([['Topení po zateplení',`${cz(C.rok.po)} kWh`],['Topení bez zateplení',`${cz(C.rok.bez)} kWh`],['Teplá voda, 8 lidí',`${cz(C.rok.voda)} kWh`]]),
    p('Počítáno zjednodušeně po místnostech, s vytápěnými sousedními domy a běžným větráním. Skutečné zdi a okna můžou výsledek posunout, klidně o pětinu.')]],
  toRad:['Radiátory ve sklepě, 1. a 2. NP',[
    p('Velikosti jsou zvolené tak, aby stačily dnes při 70 °C a po zateplení při 55 °C. Výška je všude 60 cm. První číslo je typ, druhé délka.'),
    '<h3>Sklep</h3>',rad('S'),'<h3>1. NP</h3>',rad('A'),'<h3>2. NP</h3>',rad('B'),
    p('<b>Dnešní radiátory můžou zůstat,</b> pokud mají aspoň stejný výkon.'),
    p('Trubky jsou nakreslené v liště u podlahy podél venkovních zdí. Ve 2. NP se dají využít i dnešní rozvody, jen se místo zrušeného kotle napojí na stoupačky v šachtě.')]],
  toPod:['Podlahové topení ve 3. a 4. NP',[
    tab([['Teplota vody','38 °C tam, 31 °C zpět'],['Trubka','16 × 2 mm'],['Rozteč','15 cm, koupelny 10 cm'],['Trubek celkem',`asi ${cz(C.trubek)} m`],['Podlaha','anhydrit 50 mm na vatě 35 mm']]),
    '<h3>Délky smyček, 3. NP</h3>',pod('C'),'<h3>Délky smyček, 4. NP</h3>',pod('D'),
    p('Délka je i s přívodem od rozdělovače. Žádná smyčka nepřesahuje 90 m a tlaková ztráta je nízká.'),
    p('Pod kuchyňskou linkou, skříněmi, vanou a sprchou trubky nejsou.'),
    p('Kromě koupelny ve 4. NP má podlaha rezervu, takže voda bude po většinu zimy chladnější než 38 °C.'),
    p('<b>Podlahová krytina</b> musí být vhodná na podlahové topení. Dřevo jen vícevrstvé a celoplošně lepené.')]],
  toOver:['Postup a co ověřit',[
    p('<b>1. Kominík</b> prohlédne kamerou průduch pro odkouření: jestli je průchozí, jak je široký a jestli dnes neslouží jinému kotli.'),
    p('<b>Šachta stoupaček:</b> změřit, kolik je v ní volného místa vedle dnešních trubek, a doplnit izolaci a požární utěsnění v každém stropě.'),
    p('<b>2. Plyn:</b> ověřit, jestli stačí dnešní přípojka a plynoměr, a domluvit sloučení odběrů.'),
    p('<b>3. Projektant vytápění</b> přepočítá ztráty podle skutečných zdí a oken a navrhne kotel, čerpadla a pojistné prvky.'),
    p('<b>4. Kotelna:</b> odtok pro kondenzát, elektřina, studená voda a odvod od pojistných ventilů.'),
    p('<b>5. Přepojení 2. NP</b> mimo topnou sezónu. Dokud nestojí nástavba, vývody pro 3. a 4. NP se jen zaslepí.'),
    p('<b>6. Průchody mezi patry</b> se musí protipožárně utěsnit, zvlášť v průduších.'),
    p('<b>7. Na konci</b> revize plynu a spalinové cesty, tlaková zkouška a vyregulování všech okruhů.'),
    p('Celé je to předběžný návrh. Rozměry místností jsou z modelu, stav komína a dnešních rozvodů se musí ověřit na místě.')]]};};
