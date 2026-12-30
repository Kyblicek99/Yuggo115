// Okna nabídky Statická studie: skladby podlah, nosníky, panely, sloupy a základy, zdivo a co ověřit.
// Aplikace je veřejná, proto jsou tu jen rozměry a popis. Síly, posudky a výpočet sem nepatří.
import {DILY} from './konstrukce.js';
const B=k=>DILY[k].b,INK='var(--ink)',MUT='var(--mute)',p=h=>`<p>${h}</p>`;
const t=(x,y,s,e='')=>`<text x="${x}" y="${y}" font-size="11" fill="${INK}" ${e}>${s}</text>`;
const tab=R=>`<div class="stT">${R.map(([a,b])=>`<div><span>${a}</span><b>${b}</b></div>`).join('')}</div>`;

// svislý řez skladbou v měřítku, k každé vrstvě popis
const VR={pod:'#b98a55',anh:'#d9d4c8',vat:'#f2d774',bet:'#a9adb0',str:'#c9c9c4',om:'#efece4',mez:'none',kac:'#b7b1a6'};
function skladba(L,k,popis){
  let y=8,o='',last=-20;
  for(const [mm,c,txt,nos] of L){const h=mm*k;o+=`<rect x="1" y="${y}" width="112" height="${h}" fill="${VR[c]}" stroke="#77777a" stroke-width=".7"${c==='mez'?' stroke-dasharray="4 3"':''}/>`;
    if(nos===2)for(const x of [20,56,92])o+=`<rect x="${x-5}" y="${y}" width="10" height="${h}" fill="${VR.pod}"/>`;else if(nos)for(const x of [28,84])o+=`<path d="M${x-15} ${y}h30v5h-12.500v${h-10}h12.500v5h-30v-5h12.500v-${h-10}h-12.500z" fill="${B('rost')}"/>`;
    const c0=y+h/2,ty=Math.max(c0+4,last+14);last=ty;o+=`<path d="M114 ${c0} 126 ${ty-4}" stroke="${MUT}" stroke-width=".8" fill="none"/>`+t(130,ty,txt);y+=h;}
  return `<svg viewBox="0 0 328 ${Math.ceil(Math.max(y,last)+8)}" width="100%" role="img" aria-label="${popis}">${o}</svg>`;}
const VRCH=[[15,'pod','podlaha 15 mm'],[50,'anh','anhydrit s topením 50 mm'],[35,'vat','vata proti kroku 35 mm']];

// půdorys nosníků při pohledu shora: vlevo zahrada, vpravo ulice, nahoře (sever) č. 117; y se měří od č. 113
function pudorys(){
  const s=26,X=x=>30+(x+1)*s,Y=y=>22+(8.48-y)*s,L=(a,b,c,d,w,k='rost')=>`<path d="M${X(a)} ${Y(b)}L${X(c)} ${Y(d)}" stroke="${B(k)}" stroke-width="${w}" fill="none"/>`,
    R=(x,y,w,h,f,e='')=>`<rect x="${X(x)}" y="${Y(y+h)}" width="${w*s}" height="${h*s}" fill="${f}" ${e}/>`,
    C=(x,y,n)=>`<circle cx="${X(x)}" cy="${Y(y)}" r="8" fill="var(--card)" stroke="${INK}" stroke-width="1"/><text x="${X(x)}" y="${Y(y)+4}" font-size="11" font-weight="600" text-anchor="middle" fill="${INK}">${n}</text>`;
  let o=R(0,0,9.12,.18,B('bok'))+R(0,8.3,9.42,.18,B('bok'))+R(5.55,6.35,3.5,1.9,'none',`stroke="${MUT}" stroke-dasharray="4 3"`)+t(X(7.3),Y(7.45),'schodiště','text-anchor="middle"');
  o=R(8.7,0,.55,8.48,B('stary'),'opacity=".55"')+o;for(const y of [1.4,2.8,4.2])o+=L(-.85,y,9.19,y,3);for(const y of [5.85,6.16])o+=L(-.85,y,9.19,y,3.5);
  o+=L(-.85,7.25,5.37,7.25,3)+L(5.37,6.16,5.37,8.3,3)+L(-.85,.1,-.85,8.38,3);
  for(const y of [.18,3.83,8.30])o+=`<circle cx="${X(-.85)}" cy="${Y(y)}" r="${.175*s}" fill="${B('zahrada')}"/>`;
  o+=C(3.6,1.4,1)+C(3.6,2.8,1)+C(3.6,4.2,1)+C(3.6,6,2)+C(2.2,7.25,3)+C(5.37,7.45,4)+C(-.85,2.4,5);
  return `<svg viewBox="0 0 328 266" width="100%" role="img" aria-label="Schéma nosníků shora">${o}${t(4,14,'zahrada')}${t(324,14,'ulice','text-anchor="end"')}${t(164,14,'soused č. 117','text-anchor="middle"')}${t(164,260,'soused č. 113','text-anchor="middle"')}</svg>`;}

// půdorys betonových panelů nad 3. NP při pohledu shora, stejná orientace jako nosníky
function pudorysPanelu(){const s=26,X=x=>30+(x+1)*s,Y=y=>22+(8.48-y)*s,R=(x,y,w,h,f,e='')=>`<rect x="${X(x)}" y="${Y(y+h)}" width="${w*s}" height="${h*s}" fill="${f}" ${e}/>`;
  let o='';for(let k=0;k<8;k++){const a=-.9+k*1.2,w=Math.min(1.2,8.3-a),h=a>5.0?6.3:8.36;o+=R(a,.06,w,h,B('panely'),'stroke="var(--card)" stroke-width="1.5"');}
  o+=R(-.9,0,9.7,.25,B('bok'))+R(-.9,8.23,9.7,.25,B('bok'))+R(5.1,6.36,3.2,1.87,'none',`stroke="${MUT}" stroke-dasharray="4 3"`)+t(X(6.7),Y(7.15),'schodiště','text-anchor="middle"')+`<path d="M${X(1.5)} ${Y(.6)}V${Y(7.9)}M${X(1.5)-4} ${Y(.6)-7}L${X(1.5)} ${Y(.6)}L${X(1.5)+4} ${Y(.6)-7}M${X(1.5)-4} ${Y(7.9)+7}L${X(1.5)} ${Y(7.9)}L${X(1.5)+4} ${Y(7.9)+7}" stroke="${INK}" stroke-width="1.2" fill="none"/>`+t(X(1.5)+8,Y(4.2),'asi 8 m');
  return `<svg viewBox="0 0 328 266" width="100%" role="img" aria-label="Betonové panely shora">${o}${t(4,14,'zahrada')}${t(324,14,'ulice','text-anchor="end"')}${t(164,14,'štít u č. 117','text-anchor="middle"')}${t(164,260,'štít u č. 113','text-anchor="middle"')}</svg>`;}

// řez základem v ulici: vlevo dům, vpravo ulice; metry nad ±0,000
function rezUlice(){const s=82,X=x=>118+x*s,Y=y=>14+(.75-y)*s,R=(x0,x1,y0,y1,f,e='')=>`<rect x="${X(x0)}" y="${Y(y1)}" width="${(x1-x0)*s}" height="${(y1-y0)*s}" fill="${f}" ${e}/>`,
    V=(x,y,tx,ty,n)=>`<path d="M${X(x)} ${Y(y)}L${tx-3} ${ty-4}" stroke="${MUT}" stroke-width=".8" fill="none"/>`+t(tx,ty,n);
  const z=-1.6,o=R(.0,1.05,-3.95,z,'#b79f7c','opacity=".35"')+R(-1.1,0,-3.95,-2.9,'#b79f7c','opacity=".35"')+R(-.45,0,-2.5,.75,'#c98f6b')+R(-1.1,-.45,-2.9,-2.5,'#c9c9c4')+R(-.55,0,-3.04,-2.5,B('stary'))+R(-.55,.5,-3.84,-3.04,B('zaklad'))+R(0,.2,z,.75,'#f2d774');
  return `<svg viewBox="0 0 328 402" width="100%" role="img" aria-label="Řez základem v ulici">${o}<path d="M${X(.2)} ${Y(z)}H${X(1.05)}" stroke="${INK}" stroke-width="1.5"/>${t(X(-1.1),26,'dům')}${t(212,26,'ulice')}${V(-.2,.2,212,80,'dnešní zeď')}${V(.1,-.6,212,118,'zateplení')}${t(212,Y(z)-5,'terén')}${V(-.3,-2.8,212,Y(-2.75)+4,'dnešní základ')}${V(.4,-3.4,212,Y(-3.4)+4,'nový základ')}${t(X(-1.1),Y(-2.5)-5,'sklep')}</svg>`;}
// půdorys patek při pohledu shora: nahoře dům, dole zahrada, vlevo (sever) č. 117
function patky(){const s=36,X=x=>10+x*s,Y=z=>30+(z-8.2)*s,R=(x0,x1,z0,z1,f,e='')=>`<rect x="${X(x0)}" y="${Y(z0)}" width="${(x1-x0)*s}" height="${(z1-z0)*s}" fill="${f}" ${e}/>`;
  let o=R(0,8.48,8.2,8.75,B('stary'));for(const [a,b,z0,z] of [[3.4,5.9,9.025,10.125],[7.92,8.48,8.8,10.7],[0,1,8.95,10.2]])o+=R(a,b,z0,z,B('zaklad'));
  for(const [a,b,z] of [[.6,1,10.75],[3,3.4,10.75],[5.9,6.3,12],[7.5,7.9,12]])o+=R(a,b,8.75,z,B('zidky'),'opacity=".6"');for(const x of [8.30,4.65,.18])o+=`<circle cx="${X(x)}" cy="${Y(9.575)}" r="${.175*s}" fill="${B('zahrada')}"/>`;
  return `<svg viewBox="0 0 328 186" width="100%" role="img" aria-label="Patky na zahradě shora">${t(10,20,'č. 117')}${t(X(4.24),20,'dnešní základ domu','text-anchor="middle"')}${t(316,20,'č. 113','text-anchor="end"')}${o}${t(X(6.9),Y(10.6),'rampa','text-anchor="middle"')}${t(X(1.72),Y(9.7),'dvorek','text-anchor="middle"')}${t(X(4.6),Y(10.85),'zahrada','text-anchor="middle"')}</svg>`;}

export const OKNA={
  stSkl:['Podlahy a střecha',()=>[
    `<div><h3>Podlaha 3. NP, 63 cm</h3>${skladba([...VRCH,[100,'bet','beton na trapézovém plechu 100 mm'],[340,'vat','nosníky 280 až 340 mm, mezi nimi vata',1],[90,'mez','mezera nejméně 90 mm'],[260,'str','dnešní strop, asi 260 mm']],.3,'Řez podlahou 3. NP')}</div>`,
    `<div><h3>Strop 3. NP a podlaha 4. NP, 36 cm</h3>${skladba([...VRCH,[200,'bet','předpjaté betonové panely 200 mm'],[50,'mez','rezerva 50 mm na rozvody'],[10,'om','omítka nebo podhled 10 mm']],.42,'Řez podlahou 4. NP')}</div>`,
    `<div><h3>Strop 4. NP a střecha, 64 cm</h3>${skladba([[50,'kac','kačírek 16/32, 50 mm'],[5,'om','střešní fólie 5 mm'],[250,'vat','izolace se spádem, u ulice 250 mm'],[25,'pod','dřevěný záklop 25 mm'],[240,'vat','lepené trámy 240 mm, mezi nimi vata',2],[70,'om','rošt a dva sádrokartony, 70 mm']],.3,'Řez střechou u ulice')}</div>`,
    p('<b>Střecha</b> klesá k zahradě asi o 2 %, izolace se spádem se tam zeslabí na 80 mm. Na fólii leží 5 cm kačírku s ochrannou textilií, zelená střecha nebude. Okraj střechy je v modelu jen 5 cm nad fólií, s kačírkem bude nejspíš muset být asi o 10 až 15 cm vyšší. Rozhodne projekt.'),
    `<div><h3>Výšky nad ±0,000</h3>${tab([['Kačírek','+12,580'],['Střešní fólie','+12,530'],['Strop 4. NP','+11,940'],['Podlaha 4. NP','+9,440'],['Strop 3. NP','+9,080'],['Podlaha 3. NP','+6,580'],['Dnešní podlaha půdy','+6,100']])}</div>`,
    p('<b>Světlá výška</b> je v obou patrech 2,50 m. Výšky v modelu zůstaly stejné: menší nosníky a tenčí strop ušetřily asi 11 cm, ty zatím zůstávají jako rezerva na rozvody.'),
    p('<b>Dnešní strop nad 2. NP</b> zůstává a nová podlaha se ho nikde nedotýká. Z půdy se odebere mazanina a násyp, počítá se s 15 cm. Když to nepůjde, bude všechno o 15 cm výš.'),
    p('<b>Hluk:</b> mezi 3. a 4. NP tlumí betonové panely s plovoucí podlahou, dřevěný strop se kvůli hluku nepoužije. Vata pod anhydritem musí být oddělená i od stěn. Mezeru pod nosníky nesmí nic přemostit.'),
    p('<b>Rezerva v podlaze:</b> 10 cm vyjde těsně. Trubky topení se do 50 mm anhydritu vejdou, elektrika a voda ale musí vést ve stěnách, jinak podlaha naroste o 3 až 5 cm.'),
    p('<b>Koupelny:</b> dlažba s lepidlem a hydroizolací má podobnou tloušťku jako podlaha v pokojích. Odpady 3. NP se vejdou mezi nosníky, odpad ze 4. NP potřebuje šachtu nebo snížený podhled. Prostupy v panelech se musí navrhnout předem.'),
    p('<b>Schody</b> do 3. NP mají 20 stupňů po 17,4 cm, mezi 3. a 4. NP je 17 stupňů po 16,8 cm.')]],
  stNos:['Nosníky a panely',()=>[
    `<div><h3>Nosníky pod podlahou 3. NP</h3>${pudorys()}</div>`,
    `<div>${tab([['1 · Hlavní nosníky','3 × HEB 280, 10 m'],['2 · Dvojice u schodiště','2 × HEB 340, 10 m'],['3 · Krátký nosník','HEB 220, 6,2 m'],['4 · Výměna u schodiště','HEB 220, 2,1 m'],['5 · Kraj na zahradě','HEB 280, 8,5 m']])}</div>`,
    p('<b>Celkem</b> asi 8,1 tuny oceli, dvojice z S235 a ostatní z S355. Dřívější návrh měl i se sloupy v ulici asi 16 tun. Profily jsou zatím odhad, upřesní je statik.'),
    p('<b>Co nesou:</b> jen podlahu a stěny 3. NP. Na zahradě leží na betonových sloupech, v ulici na dnešní zdi. Ocelové sloupy v zateplení už nejsou potřeba.'),
    p('<b>Dvojice u schodiště</b> nese stěnu mezi bytem a schodištěm. Krátký nosník končí před schodištěm u výměny.'),
    p('<b>Spolupráce s betonem:</b> deska podlahy 3. NP je s nosníky spojená trny. Bez toho by se nosníky prohýbaly víc, je to proto podmínka návrhu.'),
    `<div><h3>Panely nad 3. NP</h3>${pudorysPanelu()}${tab([['Tloušťka','200 mm'],['Šířka panelu','1,2 m'],['Rozpětí','asi 8 m'],['Počet','asi 8']])}</div>`,
    p('<b>Panely</b> leží napříč domem na štítech u č. 113 a č. 117. Nesou podlahu i stěny 4. NP. Oproti plné desce váží asi polovinu, proto stačí menší nosníky.'),
    p('<b>Montáž:</b> panely uloží jeřáb na hotové zdi 3. NP a spáry se zalijí betonem. Strop nad 2. NP se nesmí podpírat ani zatížit, podlaha 3. NP se proto betonuje na plech. Nosníky potřebují požární ochranu.')]],
  stZak:['Sloupy a základy',()=>[
    `<div>${tab([['Sloupy na zahradě','3 × beton, průměr 35 cm'],['Sloupy v ulici','žádné'],['Základ v ulici','rozšíření asi o 0,5 m ven'],['Štíty','věnec na bočních zdech']])}</div>`,
    `<div><h3>Ulice, řez základem</h3>${rezUlice()}</div>`,
    `<div><h3>Zahrada, patky shora</h3>${patky()}${tab([['Prostřední sloup','asi 2,5 × 1,1 m'],['Sloup u č. 113','asi 0,56 × 1,9 m'],['Sloup u č. 117','asi 1,0 × 1,25 m']])}</div>`,
    p('<b>Zahrada:</b> sloupy stojí přímo pod zahradní stěnou 3. NP. Prostřední je ve volném rohu balkonů místo dnešního cihlového pilíře a s krajním u č. 113 je nese.'),
    p('<b>Patky na zahradě</b> jsou tři samostatné, vysoké 0,7 m, asi 2 m pod záhonem. Jsou menší než v předchozím návrhu, protože 4. NP a střecha teď leží na štítech. Souvislý pás není potřeba. Spodek mají ve stejné rovině jako základy opěrných zídek, zídky se proto nepodkopávají.'),
    p('<b>Spojení se zídkami:</b> prostřední patka leží mezi zídkou dvorku a zídkou u rampy, patka u č. 117 navazuje na zídku dvorku z druhé strany. Základy zídek se provrtají a spojí s patkami výztuží. Za zídku u dvorku prostřední patka nesahá.'),
    p('<b>Krajní patky</b> nejde vystředit pod sloup, protože by zasahovaly k sousedům. Sloupy jsou proto silněji vyztužené a přikotvené k domu v úrovni stropů.'),
    p('<b>Ulice:</b> nosníky leží na dnešní uliční zdi přes betonový věnec. Zateplení 20 cm zůstává, ale žádné sloupy v něm nejsou.'),
    p('<b>Základ v ulici</b> ponese víc než dnes. Návrh proto počítá s jeho podbetonováním a rozšířením asi o půl metru ven. Nový beton se opře o podlahu sklepa, jinak by rozšíření nepomohlo.'),
    p('<b>Podbetonování</b> se dělá zvenku, po úsecích asi 1 m. Do sklepa se nezasahuje a mikropiloty nejsou potřeba.'),
    p('<b>Štíty</b> stojí na bočních zdech domu a nesou i panely se 4. NP a střechu. Boční zdi a jejich základy jsou proto nejdůležitější místo k ověření. Vnitřní zdi z nástavby nenesou nic.')]],
  stZdi:['Zdivo nástavby',()=>[
    `<div>${tab([['Obvod a štíty','cihla 25 cm, akustická'],['Vnitřní nosné stěny','cihla 25 cm, akustická'],['Stěny ke schodišti','cihla 25 cm, akustická'],['Zateplení','minerální vata 20 cm']])}</div>`,
    p('<b>4. NP</b> stojí na betonových panelech nad 3. NP. Ty leží na štítech, které předávají váhu bočním zdem domu. Ostatní zdi 3. NP stojí na ocelových nosnících.'),
    p('<b>Střecha</b> se počítá dřevěná, trámy vedou také od štítu ke štítu. Betonová by přitížila celou konstrukci.'),
    p('<b>Počítáno s</b> Porotherm 25 AKU Z Profi na obvodu a 25 AKU SYM uvnitř. Jde o příklad, stejně poslouží jiná cihla s podobnou hmotností.'),
    p('<b>Stěna ke schodišti</b> je v návrhu 3. NP jen 15 cm. Kvůli hluku má mít 25 cm, nebo předstěnu.'),
    p('<b>Minerální vata</b> místo polystyrenu, protože polystyren zvukovou izolaci zdi zhoršuje.')]],
  stOver:['Co ověřit na místě',()=>[
    p('Je to předběžný návrh, ne projekt. Před dalším krokem je potřeba zjistit:'),
    p('<b>Základy:</b> kopané sondy ke všem zdem, šířka, hloubka a materiál.'),
    p('<b>Zemina:</b> geologický vrt se zkouškou. Rozhodne o základech bočních zdí, o základu v ulici i o velikosti patek na zahradě.'),
    p('<b>Boční zdi:</b> jestli patří jen k tomuto domu, z čeho jsou, jak jsou pevné a na čem stojí. Kdyby nestačily, panely se podepřou ještě uprostřed, na stěně u schodiště a silnější dvojici nosníků.'),
    p('<b>Panely:</b> únosnost na rozpětí 8 m a otvor u schodiště potvrdí výrobce.'),
    p('<b>Půda:</b> tloušťka mazaniny a násypu, jestli na stropu nevisí krov.'),
    p('<b>Schody:</b> 20 stupňů do 3. NP jde bez podesty. Jestli to norma dovolí, potvrdí architekt.'),
    p('<b>Světlá výška 2,50 m</b> a požadavky na hluk a požár podle toho, jestli se dům posuzuje jako rodinný, nebo bytový.'),
    p('<b>Konečný návrh</b> musí spočítat a orazítkovat autorizovaný statik.')]]};
export function vytvorOkna(cards,O=OKNA){const X='<button type="button" class="mx" aria-label="Zavřít"><svg viewBox="0 0 24 24" width="14" height="14" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round"><path d="M6 6l12 12M18 6 6 18"/></svg></button>';
  for(const [k,[n,f]] of Object.entries(O))cards.insertAdjacentHTML('beforeend',`<div data-c="${k}" hidden><section class="mute"><div class="mh"><h2>${n}</h2>${X}</div><div class="pg">${(typeof f==='function'?f():f).join('')}</div></section></div>`);}
