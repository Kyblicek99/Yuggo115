// Okna nabídky Statická studie: nosníky, panely, sloupy a základy, zdivo, skladby všech konstrukcí, postup stavby a co ověřit.
// Aplikace je veřejná, proto jsou tu jen rozměry a popis. Síly, posudky a výpočet sem nepatří.
import {DILY} from './konstrukce.js';
import {ETAPY} from './postup.js';
import {ZAHRADA,ZS,NOSNIKY,N7,N9,PANELY,PATKY} from './nastavba.js';
const B=k=>DILY[k].b,INK='var(--ink)',MUT='var(--mute)',p=h=>`<p>${h}</p>`;
const t=(x,y,s,e='')=>`<text x="${x}" y="${y}" font-size="11" fill="${INK}" ${e}>${s}</text>`;
const tab=R=>`<div class="stT">${R.map(([a,b])=>`<div><span>${a}</span><b>${b}</b></div>`).join('')}</div>`;

// svislý řez skladbou v měřítku, k každé vrstvě popis
const VR={pod:'#b98a55',anh:'#d9d4c8',vat:'#f2d774',bet:'#a9adb0',str:'#c9c9c4',om:'#efece4',mez:'none',kac:'#b7b1a6',cih:'#c98f6b',yto:'#efece4',eps:'#9aa1a6',dla:'#8f8a83',fol:'#4f5c63',vip:'#c3ccd3',dvl:'#a9804c',ple:'#7d858b',zem:'#b79f7c'};
function skladba(L,k,popis){
  let y=8,o='',last=-20;
  for(const [mm,c,txt,nos] of L){const h=mm*k;o+=`<rect x="1" y="${y}" width="112" height="${h}" fill="${VR[c]}" stroke="#77777a" stroke-width=".7"${c==='mez'?' stroke-dasharray="4 3"':''}/>`;
    if(nos===2)for(const x of [20,56,92])o+=`<rect x="${x-5}" y="${y}" width="10" height="${h}" fill="${VR.pod}"/>`;else if(nos)for(const x of [28,84])o+=`<path d="M${x-15} ${y}h30v5h-12.500v${h-10}h12.500v5h-30v-5h12.500v-${h-10}h-12.500z" fill="${B('rost')}"/>`;
    const c0=y+h/2,ty=Math.max(c0+4,last+14);last=ty;o+=`<path d="M114 ${c0} 126 ${ty-4}" stroke="${MUT}" stroke-width=".8" fill="none"/>`+t(130,ty,txt);y+=h;}
  return `<svg viewBox="0 0 328 ${Math.ceil(Math.max(y,last)+8)}" width="100%" role="img" aria-label="${popis}">${o}</svg>`;}
const VRCH=[[5,'pod','vinyl a lepidlo 5 mm'],[50,'anh','anhydrit s topením 50 mm'],[35,'vat','fólie a vata proti kroku 35 mm']];
// vodorovný řez stěnou: vlevo venku, vpravo uvnitř; vrstvy jsou očíslované a vypsané pod obrázkem
function stena(L,popis,kraj=['venku','uvnitř']){const c=L.reduce((a,l)=>a+l[0],0),k=Math.min(.55,300/c);let x=(328-c*k)/2,px=-99,o=t(4,13,kraj[0])+t(324,13,kraj[1],'text-anchor="end"');
  L.forEach(([mm,b],i)=>{const w=mm*k,m=x+w/2;o+=`<rect x="${x}" y="20" width="${w}" height="54" fill="${VR[b]}" stroke="#77777a" stroke-width=".7"${b==='mez'?' stroke-dasharray="4 3"':''}/>`;o+=w>16?t(m,51,i+1,'text-anchor="middle" font-weight="600" style="fill:#2b2622"'):`<path d="M${m} 74L${px=Math.max(m,px+11)} 81" stroke="${MUT}" stroke-width=".8"/>`+t(px,91,i+1,'text-anchor="middle"');x+=w;});
  return `<svg viewBox="0 0 328 96" width="100%" role="img" aria-label="${popis}">${o}</svg>`+tab(L.map(([mm,,n],i)=>[`${i+1} · ${n}`,mm+' mm']));}
const blok=(n,h,q='')=>`<div><h3>${n}</h3>${h}${q?p(q):''}</div>`;

// půdorysy shora: vlevo zahrada, vpravo ulice, nahoře (sever) č. 117; rozměry se berou z nastavba.js
const PS=26,PX=z=>30+(ZS-z+1)*PS,PY=x=>22+x*PS,PR=(x0,x1,z0,z1,f,e='')=>`<rect x="${PX(z1)}" y="${PY(x0)}" width="${(z1-z0)*PS}" height="${(x1-x0)*PS}" fill="${f}" ${e}/>`,
  PC=(z,x,n)=>`<circle cx="${PX(z)}" cy="${PY(x)}" r="8" fill="var(--card)" stroke="${INK}" stroke-width="1"/><text x="${PX(z)}" y="${PY(x)+4}" font-size="11" font-weight="600" text-anchor="middle" fill="${INK}">${n}</text>`,
  PO=(o,a,b,l)=>`<svg viewBox="0 0 328 266" width="100%" role="img" aria-label="${l}">${o}${t(4,14,'zahrada')}${t(324,14,'ulice','text-anchor="end"')}${t(164,14,a,'text-anchor="middle"')}${t(164,260,b,'text-anchor="middle"')}</svg>`,
  SCH=PR(.18,2.17,-.3,3.05,'none',`stroke="${MUT}" stroke-dasharray="4 3"`)+t(PX(1.4),PY(1.05),'schodiště','text-anchor="middle"');
function pudorys(){let o=PR(0,8.48,-.55,.02,B('stary'),'opacity=".5"')+PR(0,8.48,8.3,8.73,B('stary'),'opacity=".5"')+PR(0,.18,-.55,8.73,B('bok'))+PR(8.3,8.48,-.55,8.73,B('bok'))+SCH;
  for(const [,s,q,a,b,,,w] of [...NOSNIKY,N7,N9])o+=s==='z'?PR(q-w/2,q+w/2,a,b,B('rost')):PR(a,b,q-w/2,q+w/2,B('rost'));for(const x of ZAHRADA)o+=`<circle cx="${PX(ZS)}" cy="${PY(x)}" r="${.175*PS}" fill="${B('zahrada')}"/>`;
  o+=[7.33,5.78,4.23].map(x=>PC(5.2,x,1)).join('')+PC(5.2,2.47,2)+PC(6.6,1.23,3)+PC(3.375,.75,4)+PC(ZS,6.4,5)+PC(-.1,6.55,6)+PC(-.62,5,7);return PO(o,'soused č. 117','soused č. 113','Schéma nosníků shora');}
function pudorysPanelu(){let o=PR(0,.25,-.59,9.7,B('bok'))+PR(8.23,8.48,-.59,9.7,B('bok'));for(const [a,b,c,d] of PANELY)o+=PR(a,b,c,d,B('panely'),'stroke="var(--card)" stroke-width="1.5"');
  o+=PR(2.42,8.23,6,6.25,B('zdi'))+PR(.25,2.42,4.3,4.76,B('zdi'))+PR(.25,8.23,9.45,9.7,B('zdi'))+PR(.25,8.23,-.6,-.35,B('zdi'))+SCH+t(PX(7.9),PY(5.4),'3,5 m','text-anchor="middle" style="fill:#2b2622"')+t(PX(2.8),PY(5.4),'6,5 m','text-anchor="middle" style="fill:#2b2622"');
  return PO(o,'štít u č. 117','štít u č. 113','Betonové panely shora');}

// řez základem v ulici: vlevo dům, vpravo ulice; metry nad ±0,000
function rezUlice(){const s=82,X=x=>118+x*s,Y=y=>14+(.75-y)*s,R=(x0,x1,y0,y1,f,e='')=>`<rect x="${X(x0)}" y="${Y(y1)}" width="${(x1-x0)*s}" height="${(y1-y0)*s}" fill="${f}" ${e}/>`,
    V=(x,y,tx,ty,n)=>`<path d="M${X(x)} ${Y(y)}L${tx-3} ${ty-4}" stroke="${MUT}" stroke-width=".8" fill="none"/>`+t(tx,ty,n);
  const z=-1.6,o=R(.0,1.05,-3.95,z,'#b79f7c','opacity=".35"')+R(-1.1,0,-3.95,-2.9,'#b79f7c','opacity=".35"')+R(-.45,0,-2.5,.75,'#c98f6b')+R(-1.1,-.45,-2.9,-2.5,'#c9c9c4')+R(-.55,0,-3.04,-2.5,B('stary'))+R(-.55,.5,-3.84,-3.04,B('zaklad'))+R(0,.2,z,.75,'#f2d774');
  return `<svg viewBox="0 0 328 402" width="100%" role="img" aria-label="Řez základem v ulici">${o}<path d="M${X(.2)} ${Y(z)}H${X(1.05)}" stroke="${INK}" stroke-width="1.5"/>${t(X(-1.1),26,'dům')}${t(212,26,'ulice')}${V(-.2,.2,212,80,'dnešní zeď')}${V(.1,-.6,212,118,'zateplení')}${t(212,Y(z)-5,'terén')}${V(-.3,-2.8,212,Y(-2.75)+4,'dnešní základ')}${V(.35,-3.4,212,Y(-3.4)+4,'nový základ')}${t(X(-1.1),Y(-2.5)-5,'sklep')}</svg>`;}
// půdorys patek při pohledu shora: nahoře dům, dole zahrada, vlevo (sever) č. 117
function patky(){const s=36,X=x=>10+x*s,Y=z=>30+(z-8.2)*s,R=(x0,x1,z0,z1,f,e='')=>`<rect x="${X(x0)}" y="${Y(z0)}" width="${(x1-x0)*s}" height="${(z1-z0)*s}" fill="${f}" ${e}/>`;
  let o=R(0,8.48,8.2,8.75,B('stary'));for(const [a,b,z0,z] of PATKY)o+=R(a,b,z0,z,B('zaklad'));
  for(const [a,b,z] of [[.6,1,10.75],[3,3.4,10.75],[5.9,6.3,12],[7.5,7.9,12]])o+=R(a,b,8.75,z,B('zidky'),'opacity=".6"');for(const x of [8.30,4.65,.18])o+=`<circle cx="${X(x)}" cy="${Y(9.575)}" r="${.175*s}" fill="${B('zahrada')}"/>`;
  return `<svg viewBox="0 0 328 192" width="100%" role="img" aria-label="Patky na zahradě shora">${t(10,20,'č. 117')}${t(X(4.24),20,'dnešní základ domu','text-anchor="middle"')}${t(316,20,'č. 113','text-anchor="end"')}${o}${t(X(6.9),Y(10.6),'rampa','text-anchor="middle"')}${t(X(1.72),Y(9.7),'dvorek','text-anchor="middle"')}${t(X(4.6),Y(11.15),'zahrada','text-anchor="middle"')}</svg>`;}

export const OKNA={
  stSkl:['Skladby podlah',()=>[
    blok('Podlaha 3. NP',skladba([...VRCH,[10,'mez','vyrovnání 10 mm'],[100,'bet','beton na trapézovém plechu 100 mm'],[400,'vat','nosníky 400 mm, vata 100 mm',1],[65,'mez','mezera asi 65 mm'],[260,'str','dnešní strop, asi 260 mm']],.27,'Řez podlahou 3. NP')),
    p('<b>Pod nosníky</b> je vzduch, dnešního stropu se nedotýkají. Kreslená vata vyplňuje celou výšku jen kvůli přehlednosti, ve skutečnosti je 10 cm silná. Mezeru nesmí nic přemostit.'),
    blok('Strop 3. NP a podlaha 4. NP',skladba([...VRCH,[200,'bet','předpjaté betonové panely 200 mm'],[40,'mez','rezerva 40 mm na rozvody'],[10,'om','omítka nebo podhled 10 mm']],.42,'Řez podlahou 4. NP')),
    blok('Podlaha v koupelnách',skladba([[10,'dla','dlažba 10 mm'],[8,'om','lepidlo a hydroizolační stěrka 8 mm'],[45,'anh','potěr s topením 45 mm'],[35,'vat','fólie a vata proti kroku 35 mm'],[200,'bet','nosný strop']],.5,'Řez podlahou koupelny'),'V rozích a u odtoku patří do stěrky těsnicí pásky. Potěr je v koupelně o něco tenčí, aby nevznikl práh. Do sprchy se hodí cementový potěr, anhydrit vlhko nesnáší.'),
    blok('Schody',skladba([[5,'pod','vinyl, do 3. NP dlažba'],[3,'om','stěrka'],[168,'bet','železobetonový stupeň'],[140,'bet','deska ramene asi 140 mm'],[10,'om','omítka 10 mm']],.5,'Řez schodištěm'),'Do 3. NP je 20 stupňů po 17,4 cm, do 4. NP 17 stupňů po 16,8 cm. Ramena se od stěn bytu oddělí pružným uložením.'),
    `<div><h3>Výšky nad ±0,000</h3>${tab([['Kačírek','+12,580'],['Střešní fólie','+12,530'],['Strop 4. NP','+11,940'],['Podlaha 4. NP','+9,440'],['Strop 3. NP','+9,100'],['Podlaha 3. NP','+6,600'],['Dnešní podlaha půdy','+6,100']])}</div>`,
    p('<b>Světlá výška</b> je v obou patrech 2,50 m. Ve 3D modelu je 3. NP o 2 cm níž než v této tabulce, na pohled to není poznat.'),
    p('<b>Rezerva v podlaze:</b> trubky topení se do anhydritu vejdou. Elektrika, voda a hlavně odpady ve 4. NP musí vést ve stěnách, v šachtě nebo pod stropem 3. NP. Prostupy v panelech se navrhují předem, na stavbě se do nich nesmí řezat bez souhlasu výrobce.')]],
  stStr:['Skladby střechy a terasy',()=>[
    blok('Plochá střecha u ulice',skladba([[50,'kac','kačírek 16/32, 50 mm'],[8,'fol','ochranná textilie a střešní fólie'],[250,'eps','izolace se spádem, u ulice 250 mm'],[25,'pod','dřevěný záklop 25 mm'],[240,'vat','lepené trámy 240 mm, mezi nimi vata',2],[45,'mez','parozábrana a rošt 45 mm'],[25,'om','dva sádrokartony 25 mm']],.3,'Řez střechou u ulice')),
    p('<b>Spád</b> asi 2 % k zahradě tvoří izolace, tam se zeslabí na 80 mm. Střecha potřebuje i pojistný přepad pro případ ucpané vpusti.'),
    p('<b>Parozábrana</b> musí být souvislá a slepená na stěny. Dřevo zavřené mezi parozábranou a fólií špatně vysychá, vlhkost v téhle skladbě proto musí posoudit projektant. Bezpečnější je dát celou izolaci nad záklop.'),
    blok('Zkosená střecha do ulice',skladba([[4,'ple','falcovaný plech'],[25,'pod','dřevěný záklop 25 mm'],[40,'mez','větraná mezera 40 mm'],[4,'fol','pojistná fólie'],[60,'dvl','dřevovláknitá deska 60 mm'],[160,'vat','krokve 160 mm, mezi nimi vata',2],[60,'vat','vata pod krokvemi 60 mm'],[25,'om','parozábrana a sádrokarton 25 mm']],.42,'Řez zkosenou střechou'),'Sklon je 45°, nad vikýři mírnější. Krokve vedou z uliční zdi k ocelovému nosníku v místě zlomu, ten leží na štítech a na stěně ke schodišti. Dřevovláknitá deska zlepší izolaci v zimě a v létě zpomalí průchod tepla. Skladba je asi o 16 cm silnější než v modelu. Nosník i skladbu musí potvrdit statik a projekt.'),
    blok('Terasa 4. NP',skladba([[20,'dla','dlažba na terčích 20 mm'],[10,'mez','nízké terče, u dveří 10 mm'],[8,'fol','ochranná textilie a fólie'],[46,'vip','vakuová izolace 46 mm'],[4,'fol','parozábrana'],[25,'om','spádová vrstva, u dveří 25 mm'],[200,'bet','betonové panely 200 mm'],[10,'om','omítka stropu 3. NP']],.42,'Řez terasou'),'Pod terasou je vytápěný pokoj. Tenká vakuová izolace zmenší rozdíl proti podlaze uvnitř z 9 cm asi na 2 cm. Panely se nesmějí řezat ani vrtat, zábradlí se proto kotví mimo ně a jejich rozložení se kreslí předem. U dveří bude odvodňovací žlábek s mřížkou, protože fólie tam má nízké vytažení. Detail prahu a tepelné mosty u okrajů musí vyřešit projekt.'),
    blok('Atika',stena([[8,'om','omítka se síťkou'],[190,'eps','polystyren'],[250,'yto','Ytong s věncem nahoře'],[8,'fol','fólie vytažená na atiku']],'Řez atikou',['ulice','střecha']),'Nahoře plech se spádem do střechy. S kačírkem bude okraj nejspíš muset být asi o 10 až 15 cm vyšší než v modelu.'),
    blok('Podhled vyložení do zahrady',skladba([[100,'bet','podlaha 3. NP'],[400,'vat','nosníky 400 mm, vata mezi nimi',1],[200,'vat','minerální vata 200 mm'],[8,'om','omítka se síťkou 8 mm']],.3,'Řez podhledem vyložení'),'Zateplení musí navázat na zahradní průčelí i na boky, jinak by v rozích promrzalo.')]],
  stSte:['Skladby stěn',()=>[
    blok('Nová průčelí',stena([[8,'om','omítka se síťkou'],[190,'eps','šedý polystyren'],[250,'yto','Ytong'],[10,'om','vnitřní omítka']],'Nové průčelí')),
    blok('Štíty k sousedům',stena([[8,'om','omítka se síťkou'],[190,'vat','minerální vata'],[250,'cih','akustická cihla'],[15,'om','vnitřní omítka']],'Štít',['soused','uvnitř']),'Zateplení je jen nad střechou souseda a přesahuje hranici, je proto potřeba dohoda. Pod ní štíty jen dělí spára.'),
    blok('Dnešní průčelí do ulice a zahrady',stena([[8,'om','omítka se síťkou'],[190,'eps','šedý polystyren'],[450,'cih','dnešní cihelná zeď, asi'],[15,'om','dnešní omítka']],'Dnešní průčelí'),'Před lepením se ověří, že je zeď suchá a stará omítka drží. U země patří nenasákavý polystyren, nad okna a k sousedům pásy z minerální vaty podle požárního řešení.'),
    blok('Stěna ke společnému schodišti',stena([[15,'om','omítka'],[250,'cih','akustická cihla'],[15,'om','omítka']],'Stěna ke schodišti',['schodiště','byt']),'Do této stěny nepatří zásuvky proti sobě ani potrubí, zhoršily by tlumení hluku.'),
    blok('Vnitřní nosná zeď',stena([[10,'om','omítka'],[250,'yto','Ytong'],[10,'om','omítka']],'Vnitřní nosná zeď',['pokoj','pokoj'])),
    blok('Příčka',stena([[10,'om','omítka'],[150,'yto','Ytong, u šatny 100 mm'],[10,'om','omítka']],'Příčka',['pokoj','pokoj']),'Nahoře 1 až 2 cm pružné spáry, aby na ni strop nesedl.'),
    blok('Obklad v koupelně',stena([[10,'om','omítka'],[150,'yto','Ytong'],[10,'om','vyrovnání'],[8,'fol','hydroizolační stěrka a lepidlo'],[10,'dla','obklad']],'Stěna koupelny',['pokoj','sprcha']))]],
  stNos:['Nosníky a panely',()=>[
    `<div><h3>Nosníky pod podlahou 3. NP</h3>${pudorys()}</div>`,
    `<div>${tab([['1 · Hlavní nosníky','3 × IPE 400, 9,9 m'],['2 · Dvojice u schodiště','2 × IPE 400, asi 10 m'],['3 · Krátký nosník','HEB 220, 6,2 m'],['4 · Výměna u schodiště','HEB 220, 2,1 m'],['5 · Kraj na zahradě','IPE 400, 8,5 m'],['6 · V koruně uliční zdi','HEB 220, 6,6 m'],['7 · Pod zdí obýváku do ulice','HEB 180, 6 m']])}</div>`,
    p('<b>Celkem</b> asi 5,9 tuny oceli S355. Další krátký HEB 220 je u schodiště pod panely nad 3. NP. Profily jsou předběžné, potvrdí je statik.'),
    p('<b>Uložení:</b> v ulici leží nosníky na dnešní zdi a asi o 16 cm ji přesahují. Zeď obýváku je celá předsazená před dnešní zeď, do líce části u schodiště. Stojí na příčném nosníku 7, který je připojený na jejich koncích. V zahradě leží na krajním nosníku a sloupech. Jen nosník u č. 113 leží na zahradní zdi. Ostatní nad ní procházejí s mezerou 4 až 5 cm.'),
    p('<b>Spolupráce s betonem:</b> deska podlahy 3. NP je s nosníky spojená trny. Bez toho by se prohýbaly víc, je to podmínka návrhu.'),
    p('<b>Skladba nosníku:</b> ocel, základní nátěr z dílny a požární nátěr nebo obklad. Tloušťku určí požární specialista. Na stavbě se opraví jen poškozená místa a spoje.'),
    `<div><h3>Panely nad 3. NP</h3>${pudorysPanelu()}${tab([['Tloušťka','200 mm'],['Šířka panelu','1,2 m'],['Nejdelší rozpětí','asi 6,5 m'],['Směr','od zahrady k ulici']])}</div>`,
    p('<b>Panely</b> leží na obou průčelích a uprostřed na příčné zdi mezi ložnicí a obývacím pokojem. Na štítech neleží, boční zdi domu tak nesou méně. Přesné kladení určí výrobce.')]],
  stZak:['Sloupy a základy',()=>[
    `<div>${tab([['Sloupy na zahradě','3 × beton, průměr 35 cm'],['Sloupy v ulici','žádné'],['Základ v ulici','rozšířený na 1,3 m'],['Balkony','zůstávají dnešní']])}</div>`,
    `<div><h3>Ulice, řez základem</h3>${rezUlice()}</div>`,
    p('<b>Základ v ulici</b> se podbetonuje a rozšíří jen ven. Dělá se zvenku po úsecích asi 1 m, nikdy dva sousední najednou. Nový beton se opře o podlahu sklepa. Do sklepa se nezasahuje.'),
    `<div><h3>Zahrada, patky shora</h3>${patky()}${tab([['Prostřední sloup','asi 2,5 × 1,8 m'],['Sloup u č. 113','asi 0,56 × 2,1 m'],['Sloup u č. 117','asi 1,0 × 1,8 m']])}</div>`,
    blok('Skladba patky',skladba([[700,'bet','železobeton 700 mm'],[60,'bet','podkladní beton 60 mm'],[150,'zem','rostlý jíl, dno převezme geolog']],.12,'Řez patkou'),'Dno je ve stejné rovině jako základy opěrných zídek. Zídky se nepodkopávají, provrtají se a spojí s patkami výztuží. Výkop se nesmí nechat zmoknout, jíl by změkl.'),
    p('<b>Sloup:</b> železobeton o průměru 35 cm, výztuž krytá asi 3 cm betonu, povrch s ochranným nátěrem proti vodě. K domu je kotvený v úrovni stropů.'),
    p('<b>Prostup balkonem:</b> otvor asi 45 cm, pružná výplň, pod deskou límec, nahoře hydroizolace s manžetou a oprava dlažby. Dokud je balkon oříznutý, musí být podepřený.'),
    p('<b>Zpevnění uliční zdi:</b> jen zvenku, do bytů ani sklepa se nezasahuje. Na úzký úsek zdi u okna schodiště přijde 10 cm vyztuženého betonu kotveného do cihel, na úsek mezi okny v 1. NP jen když to ukáže zkouška cihel. Beton stojí na rozšířeném základu a schová se do zateplení. Způsob musí potvrdit statik.')]],
  stZdi:['Zdivo nástavby',()=>[
    `<div>${tab([['Štíty','akustická cihla 25 cm'],['Stěna ke schodišti','akustická cihla 25 cm'],['Průčelí','Ytong 25 cm'],['Vnitřní nosné zdi','Ytong 25 cm'],['Příčky','Ytong 10 a 15 cm']])}</div>`,
    p('<b>Štíty</b> stojí přes betonový věnec na bočních zdech domu a nesou jen samy sebe. Podlahy se jich svisle nedotýkají, drží je jen vodorovné kotvy a mezi nimi je pružná spára.'),
    p('<b>Průčelí a příčná zeď ve 3. NP</b> nesou betonové panely a přes ně 4. NP se střechou. Stojí na betonové desce s nosníky. Průčelí do ulice má pod sebou příčný nosník, protože je předsazené před dnešní zeď.'),
    p('<b>Věnce:</b> železobeton po obvodu pod panely a pod střešními trámy. Zdi drží pohromadě a rozloží váhu.'),
    p('<b>Zeď mezi pokoji a chodbou ve 4. NP</b> podpírá střešní trámy uprostřed. Trámy vedou od zahrady k ulici.'),
    p('<b>Zateplení:</b> na průčelích šedý polystyren, na štítech a pod vyložením minerální vata. Polystyren potvrdí požární specialista.'),
    p('<b>Počítáno s</b> Porotherm 25 AKU Z Profi na štítech a 25 AKU SYM u schodiště. Jde o příklad, poslouží i jiná cihla s podobnou hmotností.')]],
  stPos:['Postup stavby',()=>[
    p('Celá stavba potrvá nejspíš kolem roku, část prací běží souběžně. Pořadí je běžný technologický postup, <b>délky jsou odhad</b> a přestávky upřesní projekt, zkoušky betonu a počasí.'),
    ...ETAPY.map((e,i)=>`<div><h3>${i+1}. ${e.t}</h3>${p(`<b>Odhadem ${e.d}.</b> ${e.p}${e.z?` <b>Přestávka:</b> ${e.z}`:''}`)}</div>`),
    p('<b>Kdy zavolat statika:</b> dno výkopů, výztuž každého základu a sloupu, uložení ocelových nosníků, výztuž desky a věnců a uložení panelů. Vždy dřív, než se to zakryje.'),
    p('<b>Po celou stavbu</b> se měří sedání domu i sousedů. Když se pohyb zrychlí, práce se zastaví a rozhodne statik.')]],
  stOver:['Co ověřit na místě',()=>[
    p('Je to předběžný návrh, ne projekt. Před dalším krokem je potřeba zjistit:'),
    p('<b>Uliční zeď:</b> pevnost cihel a malty. Rozhodne o zpevnění zdi u oken.'),
    p('<b>Základy a zemina:</b> šířka a hloubka dnešních základů, vrt a zkoušky. Rozhodnou o základu v ulici i o velikosti patek.'),
    p('<b>Balkony:</b> jak jsou desky uchycené v domě a kudy v nich vede výztuž, než se do nich vyřízne otvor.'),
    p('<b>Kanalizační šachta</b> u prostřední patky: hloubka dna a směr potrubí.'),
    p('<b>Půda:</b> tloušťka mazaniny a násypu, výška nosného stropu a jestli na něm nevisí krov.'),
    p('<b>Boční zdi:</b> jestli patří jen k tomuto domu a z čeho jsou.'),
    p('<b>Schody:</b> 20 stupňů do 3. NP jde bez podesty. Jestli to norma dovolí, potvrdí architekt.'),
    p('<b>Požár a hluk:</b> požadavky podle toho, jestli se dům posuzuje jako rodinný, nebo bytový.'),
    p('<b>Konečný návrh</b> i dočasné konstrukce musí spočítat a orazítkovat autorizovaný statik.')]]};
export function vytvorOkna(cards,O=OKNA){const X='<button type="button" class="mx" aria-label="Zavřít"><svg viewBox="0 0 24 24" width="14" height="14" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round"><path d="M6 6l12 12M18 6 6 18"/></svg></button>';
  for(const [k,[n,f]] of Object.entries(O))cards.insertAdjacentHTML('beforeend',`<div data-c="${k}" hidden><section class="mute"><div class="mh"><h2>${n}</h2>${X}</div><div class="pg">${(typeof f==='function'?f():f).join('')}</div></section></div>`);}
