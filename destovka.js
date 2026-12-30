// Návrh nádrže na dešťovku: svod z ploché střechy kolem zahradního sloupu, filtr, nádrž pod trávníkem, přepad a napojení na závlahu.
// Data počítá zdroje/scripts/destovka.py do modely/destovka.json. Je to návrh, ne projekt.
const MO='#2f7fd6',DILY={
  svod:{b:MO,t:'Svod ze střechy',d:'Trubka ø 10 cm z ploché střechy. Římsy se v jejím místě vyříznou. Pod převislou částí uhne o 13 cm zpět a jde těsně před kulatým sloupem u čísla 117. Do sloupu se nevrtá, objímky jsou na nerezovém pásku kolem něj.'},
  natok:{b:MO,t:'Potrubí k nádrži',d:'Trubka ø 11 cm asi 60 cm pod povrchem se spádem 1 %. Vede za zídkou u dvorku a kmeny habrů obchází aspoň o metr.'},
  filtr:{b:'#f0a63a',t:'Filtrační šachta',d:'Zachytí listí a nečistoty dřív, než se dostanou do nádrže. Šachta je v záhonu vedle habru, v trávníku nic není. Pod revizním poklopem je koš, čistí se na jaře, na podzim a po opadu listí.'},
  nadrz:{b:'#35b6c9',t:'Nádrž pod trávníkem',d:''},
  sachta:{b:'#8a8f96',t:'Šachta s čerpadlem',d:'Šachta s revizním poklopem je v záhonu, s nádrží ji spojuje trubka u dna. Ponorné čerpadlo asi 12 l/min při 4 barech. Když v nádrži dojde voda, dopustí se sem pitná voda volným výtokem nad hladinu.'},
  prepad:{b:'#8a6bd1',t:'Přepad',d:'Přebytek teče do kanalizační šachty za opěrnou zdí rampy, se zpětnou klapkou. Hloubka šachty je odhad. Napojení musí povolit vodárny.'},
  cerp:{b:'#ff9500',t:'Voda k závlaze',d:'Trubka 32 mm z nádrže k šachtě s ventily závlahy. S pitnou vodou se nesmí nikde spojit, ani přes ventil.'}};
const cz=(v,d=0)=>v.toFixed(d).replace('.',',').replace(/\B(?=(\d{3})+(?!\d))/g,' '),PODR='<br><button type="button" data-top="destTxt">Podrobně</button>';
export function vytvorDestovku(THREE,D,vyska){
  const grp=new THREE.Group();grp.name='destovka';const M=[],N=D.nadrz;
  const pridej=(d,g,o={})=>{const c=DILY[d].b,a=new THREE.Mesh(g,new THREE.MeshStandardMaterial({color:c,roughness:.5})),b=new THREE.Mesh(g,new THREE.MeshBasicMaterial({color:c,transparent:true,opacity:o.o||.75,depthWrite:false,depthFunc:THREE.GreaterDepth,toneMapped:false}));
    b.renderOrder=20;b.raycast=()=>{};for(const m of [a,b]){m.name=m.material.name='destovka_'+d;m.userData={d};m.castShadow=m.receiveShadow=false;grp.add(m);}M.push(a);};
  const V=p=>new THREE.Vector3(...p),nahoru=V([0,1,0]),trubka=(d,L,r)=>{for(let i=0;i<L.length;i++){const a=V(L[i]);if(i&&i<L.length-1)pridej(d,new THREE.SphereGeometry(r,14,10).translate(a.x,a.y,a.z));if(!i)continue;
    const b=V(L[i-1]),l=a.distanceTo(b),g=new THREE.CylinderGeometry(r,r,l,14).applyQuaternion(new THREE.Quaternion().setFromUnitVectors(nahoru,a.clone().sub(b).divideScalar(l)));g.translate((a.x+b.x)/2,(a.y+b.y)/2,(a.z+b.z)/2);pridej(d,g);}};
  const k=D.svod.findIndex(p=>p[1]<1);trubka('svod',D.svod.slice(0,k+1),.05);trubka('natok',[...D.svod.slice(k),...D.natok.slice(1)],.055);trubka('prepad',D.prepad,.055);trubka('cerp',D.cerp,.022);if(D.spoj)trubka('sachta',D.spoj,.055);
  const PO=D.poklopy||[],Y=(x,z)=>PO.find(p=>Math.hypot(p.x-x,p.z-z)<.05)?.y??(vyska&&vyska(x,z))??1.41,sachta=(d,[x,z],r,dno)=>{const y=Y(x,z)+.02;pridej(d,new THREE.CylinderGeometry(r,r,y-dno,28).translate(x,(y+dno)/2,z));};
  sachta('filtr',D.filtr,.2,D.svod[D.svod.length-1][1]-.35);sachta('sachta',D.sachta,.2,N.y0);sachta('prepad',D.kanal,.2,.15);
  // nádrž v jednom kuse: zaoblené tělo s žebry, nahoře hrdlo zakryté pod trávníkem
  const X=(N.x1-N.x0)/2,Yn=N.vyska/2,Zn=(N.z1-N.z0)/2,cx=(N.x0+N.x1)/2,cy=(N.y0+N.y1)/2,cz0=(N.z0+N.z1)/2,obl=(x,y,z)=>{const n=5,k=(Math.abs(x)**n+Math.abs(y)**n+Math.abs(z)**n)**(-1/n),u=x*k,f=(Math.abs(u)<.86&&Math.cos(u*Math.PI*6)<-.2)?.965:1;return [cx+u*X,cy+y*k*Yn*f,cz0+z*k*Zn*f];};
  const te=new THREE.BoxGeometry(2,2,2,72,16,16),tp=te.attributes.position;for(let i=0;i<tp.count;i++)tp.setXYZ(i,...obl(tp.getX(i),tp.getY(i),tp.getZ(i)));te.computeVertexNormals();pridej('nadrz',te,{o:.42});
  pridej('nadrz',new THREE.CylinderGeometry(.36,.36,N.kryti-.2,32).translate(cx,N.y1+(N.kryti-.2)/2-.02,cz0),{o:.42});pridej('nadrz',new THREE.CylinderGeometry(.40,.40,.04,32).translate(cx,N.y1+N.kryti-.2,cz0));
  const E=[];for(const x of [-.92,-.5,-1/6,1/6,.5,.92]){const q=[];for(let i=0;i<48;i++){const a=i/48*Math.PI*2,c=Math.cos(a),s=Math.sin(a),m=Math.max(Math.abs(c),Math.abs(s));q.push(obl(x,s/m,c/m));}q.forEach((a,i)=>E.push(...a,...q[(i+1)%48]));}
  const l=new THREE.LineSegments(new THREE.BufferGeometry().setAttribute('position',new THREE.Float32BufferAttribute(E,3)),new THREE.LineBasicMaterial({color:'#fff',transparent:true,opacity:.6,depthTest:false,toneMapped:false}));l.name='destovka_hrany';l.renderOrder=21;l.raycast=()=>{};grp.add(l);
  return {grp,on:false,vyber(ray){const t=ray.intersectObjects(M,false);return t.length?t[0].object.userData:null;},
    popis({d}){const c=D.cisla.vybrano;return `<b>${DILY[d].t}</b><br>${d==='nadrz'?`Plastová nádrž v jednom kuse na ${cz(N.objem*1000)} l, 245 × 210 × 134 cm, asi 240 kg, ${cz(N.kryti*100)} cm pod trávníkem. Na zahradu ji dá jeřáb. Víko má 20 cm pod trávníkem, otevírá se jen výjimečně.<br><span class="mute">Pokryje asi ${c.kacirek.kryti} % potřeby závlahy.</span>`:DILY[d].d}${PODR}`;},
    prehled:()=>`<b>Nádrž na dešťovku, návrh</b><div style="display:flex;flex-wrap:wrap;gap:4px 14px;margin:5px 0 4px;font-size:13px">${['svod','filtr','nadrz','sachta','prepad','cerp'].map(k=>`<span style="display:flex;align-items:center;gap:6px"><i style="flex:none;width:10px;height:10px;border-radius:3px;background:${DILY[k].b}"></i>${DILY[k].t}</span>`).join('')}</div><span class="mute">Klikněte na díl.</span>${PODR}`};}
// revizní poklopy šachet: litinový rám a víko s rastrem, dvě kapsy na zvedání; v zahradě jsou vidět pořád
export function vytvorPoklopy(THREE,D){const g=new THREE.Group();g.name='poklopy';const lit=new THREE.MeshStandardMaterial({name:'poklop',color:0x34373a,roughness:.62,metalness:.55}),tma=new THREE.MeshStandardMaterial({name:'poklop_kapsa',color:0x0b0c0d,roughness:.9}),b=(r,y)=>new THREE.Vector2(r,y),
    ram=new THREE.LatheGeometry([b(.262,-.10),b(.262,.016),b(.256,.022),b(.232,.022),b(.230,.019),b(.230,-.01)],56),vik=new THREE.LatheGeometry([b(.225,-.01),b(.225,.013),b(.222,.0155),b(.196,.0155),b(.193,.0125),b(0,.0125)],56),
    hrb=new THREE.BoxGeometry(.021,.004,.021),kapsa=new THREE.CylinderGeometry(.017,.017,.0015,18),M=new THREE.Matrix4(),q=new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0,1,0),Math.PI/4),K=[];
  for(let i=-5;i<=5;i++)for(let j=-5;j<=5;j++){const x=i*.0345,z=j*.0345;if(Math.hypot(x,z)<.183&&Math.hypot(Math.abs(x)-.138,z)>.034)K.push([x,z]);}
  for(const p of D.poklopy||[]){const o=new THREE.Group();o.name='poklop_'+p.d;o.position.set(p.x,p.y+.035,p.z);o.rotation.y=p.d==='filtr'?.4:-.3;const h=new THREE.InstancedMesh(hrb,lit,K.length);K.forEach(([x,z],i)=>h.setMatrixAt(i,M.makeRotationFromQuaternion(q).setPosition(x,.0142,z)));h.computeBoundingSphere();
    o.add(new THREE.Mesh(ram,lit),new THREE.Mesh(vik,lit),h);for(const s of [-1,1]){const k=new THREE.Mesh(kapsa,tma);k.position.set(s*.138,.0130,0);o.add(k);}o.traverse(m=>{if(m.isMesh){m.receiveShadow=true;m.castShadow=false;m.name='poklop';m.userData.d=p.d;}});g.add(o);}
  return g;}
// okno Nádrž na dešťovku
const p=h=>`<p>${h}</p>`,tab=R=>`<div class="stT">${R.map(([a,b])=>`<div><span>${a}</span><b>${b}</b></div>`).join('')}</div>`;
function rez(){const I='var(--ink)',t=(x,y,s,a='middle')=>`<text x="${x}" y="${y}" font-size="11" fill="${I}" text-anchor="${a}">${s}</text>`,c=(d,b,w=3)=>`<path d="${d}" fill="none" stroke="${b}" stroke-width="${w}" stroke-linejoin="round" stroke-linecap="round"/>`,r=(x,y,w,h,f,e='')=>`<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="${f}" ${e}/>`;
  return `<svg viewBox="0 0 360 236" style="width:100%;height:auto" role="img" aria-label="Řez: svod před sloupem, v záhonu šachta s filtrem a šachta s čerpadlem, nádrž pod trávníkem">`+
    r(0,150,360,86,'#a98b63','opacity=".35"')+r(60,147,122,5,'#6b4a33')+r(182,147,178,4,'#6fa64a')+r(18,10,34,84,'#c9b9a4')+r(8,6,52,6,'#8a8f96')+r(8,94,16,56,'#d9cdbd')+r(34,94,13,92,'#a7a29a')+
    c('M58 12V88L52.500 96V166L62 172L190 179',MO)+r(92,144,18,48,'#f0a63a','rx="2"')+r(236,162,20,16,'#35b6c9','opacity=".55"')+r(233,160,26,3,'#35b6c9')+r(190,176,112,48,'#35b6c9','opacity=".55" rx="9"')+Array.from({length:4},(_,i)=>`<path d="M${212+i*22} 178v44" stroke="#fff" stroke-width=".8"/>`).join('')+
    r(142,144,18,80,'#e9e4da','stroke="#8a8f96" stroke-width="2" rx="2"')+c('M160 217H190','#35b6c9')+r(146,208,10,14,'#1d1d1f','rx="2"')+c('M151 208V160H352','#ff9500',2)+c('M302 186H352','#8a6bd1')+r(89,142,24,3,I)+r(139,142,24,3,I)+
    t(66,52,'svod','start')+t(60,112,'jde před sloupem','start')+t(101,137,'filtr')+t(151,137,'čerpadlo')+t(270,140,'trávník')+t(108,205,'záhon')+t(246,203,'nádrž 5 m³')+t(354,173,'závlaha','end')+t(354,200,'přepad','end')+'</svg>';}
export function destovkaText(D,Z){const c=D.cisla,N=D.nadrz,q=c.vybrano,S=Z?Z.seznam:null;
  return [rez(),p(`<b>Jak to funguje:</b> voda z ploché střechy (asi ${c.strecha} m²) teče svodem na zahradní straně přes filtr do nádrže pod trávníkem. Odtud ji čerpadlo žene do stejných okruhů, které má navržená závlaha.`),
    p('<b>Svod a sloup:</b> svod je u čísla 117. Převislou částí jde po fasádě, pod ní uhne těsně před kulatý sloup a u sloupu zajde do země. Patka sloupu je hlouběji, trubka jde nad ní.'),
    p('<b>Kolik zálivky pokryje</b> střecha s kačírkem:')+tab(D.tabulka.kacirek.map(a=>[`${a.V/1000} m³`,`${a.kryti} %`])),
    p(`<b>Proč ${cz(N.objem)} m³:</b> střecha ji spolehlivě naplní a vejde se pod trávník. V polovině dubna, než začne zálivka, je plná v ${c.jaro.kacirek[5]} % let, nádrž 8 m³ by byla plná v ${c.jaro.kacirek[8]} % a 10 m³ v ${c.jaro.kacirek[10]} % let. V létě ji zálivka vyprazdňuje rychleji, než prší.`),
    p(`Pokryje ${q.kacirek.kryti} % zálivky. V létě plná vystačí asi na ${Math.round(N.objem/c.tyden*7)} dní. Za rok ušetří asi ${cz(q.kacirek.z_nadrze)} m³ pitné vody.`),
    p('<b>Peníze (materiál, hrubě):</b>')+tab([['Nádrž 5 m³ v jednom kuse','30 000 až 51 000 Kč'],['Filtr a šachty','8 000 až 18 000 Kč *'],['Čerpadlo','3 000 až 10 000 Kč'],['Potrubí a svod','8 000 až 12 000 Kč *'],['Celkem bez výkopu a jeřábu','49 000 až 91 000 Kč']]),
    p(`Úspora na vodě je při 110 Kč za m³ asi ${(Math.round(q.kacirek.z_nadrze*1.1)*100).toLocaleString('cs')} Kč ročně, takže penězi se nádrž nevrátí. Větší nádrž ušetří víc vody, ale úspora s velikostí roste čím dál pomaleji.`),
    p('<b>Co se zaplatí:</b> doba, za kterou se vrátí materiál, při 110 Kč za m³:')+tab([['Nadzemní 1 m³ bez čerpadla','7 let'],['Nadzemní 2 m³ bez čerpadla','9 let'],['Nadzemní 2 m³ s čerpadlem','13 let'],['Podzemní 3 m³ v jednom kuse','44 let'],['Podzemní 5 m³, návrh','34–63 let']]),
    p('Penězi dávají smysl jen nadzemní nádrže 1 až 2 m³. Ze střechy naprší tolik vody, že ani obrovská nádrž nemůže ušetřit víc než asi 2 600 Kč ročně.'),
    p('<b>Jak ji dostat na zahradu:</b> jeřábem při stavbě nástavby, výkop musí být hotový předem. Dveřmi ze sklepa (120 × 185 cm) neprojde, nejmenší rozměr má 134 cm.'),
    p('<b>Šachty:</b> filtr i čerpadlo jsou v záhonu mezi habry a trávníkem, každá má revizní poklop asi 45 cm. K oběma se dá dojít z trávníku. Samotná nádrž má ještě vlastní víko, to zůstane 20 cm pod trávníkem.'),
    p('<b>Výkop:</b> asi 2,2 m hluboký, půdorys 2,7 × 2,3 m, kolem 14 m³ zeminy. Stěny je nutné zapažit. Nádrž je 1,2 m od zdi rampy, výkop vedle ní musí posoudit statik.'),
    S?p('<b>Závlaha, materiál:</b>')+tab([['12 postřikovačů s tryskami','5 500 až 6 800 Kč'],['Kapková hadice, 3 role','5 500 Kč'],['5 ventilů','2 400 Kč'],['Filtry a regulátory tlaku','2 000 až 4 000 Kč *'],['Trubky a tvarovky','6 000 až 9 000 Kč *'],['Ovládání a šachta','4 000 až 8 000 Kč *'],['Celkem bez práce','25 000 až 36 000 Kč']]):'',
    p('Ceny bez hvězdičky jsou z českých e-shopů (prosinec 2026), s hvězdičkou je můj odhad.').replace('je můj odhad','jde o odhad'),
    p('<b>Co ověřit:</b> jak hluboko je kanalizační šachta za zdí rampy, souhlas vodáren s přepadem, propustnost jílu, pokud by se přebytek měl vsakovat, a skladbu střechy. Voda z oplechování a přes kačírek je na zálivku v pořádku, na pití ne.'),
    p('Srážky: 513 mm za rok (Brno 1991–2020). Rozložení do dnů je simulované.')];}
