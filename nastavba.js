// Společné rozměry nosné konstrukce nástavby. Berou si je konstrukce.js (zobrazení nosných dílů) i stavba.js (postup stavby).
// Souřadnice scény v metrech: x od č. 117 (0) k č. 113 (8,48), z od ulice (záporné) k zahradě, y od podlahy sklepa (±0,000 = 2,40).
export const ZAHRADA=[8.30,4.65,.18],ZS=9.575;                         // tři sloupy na zahradě
export const PUDA=8.35,NOS=8.78,DESKA=8.88,POD3=8.98,PAN0=11.55,PAN1=11.75,POD4=11.84,TRAM=14.41;   // strop 2. NP bez násypu, horní líc nosníků, deska, podlaha 3. NP, panely, podlaha 4. NP, spodek trámů
// ocelové nosníky: jméno, osa (z = od zahrady k ulici, x = napříč), poloha, od, do, horní líc, výška, šířka
export const NOSNIKY=[['N5','x',ZS,.02,8.48,NOS,.40,.18],['N1a','z',7.33,-.47,9.46,NOS,.40,.18],['N1b','z',5.78,-.47,9.48,NOS,.40,.18],['N1c','z',4.23,-.47,9.48,NOS,.40,.18],
  ['N2','z',2.63,-.47,9.48,NOS,.40,.18],['N2','z',2.32,-.64,9.48,NOS,.40,.18],['N4','x',3.375,.18,2.23,NOS,.22,.22],['N3','z',1.23,3.375,9.48,NOS,.22,.22]];
export const N7=['N7','x',-.17,1.92,8.48,8.36,.22,.22],N6=['N6','x',2.975,.10,2.50,PAN0,.22,.22];    // nosník v koruně uliční zdi, výměna panelů u schodiště
// příčný nosník na koncích hlavních nosníků v ulici: průčelí 3. NP stojí celé před dnešní zdí (její líc je z −0,31), nese ho on
export const N9=['N9','x',-.475,2.42,8.46,NOS,.18,.18];
// předpjaté panely nad 3. NP od zahrady k ulici: x od, do, z od, do
export const PANELY=[];{const X=[8.30,7.1,5.9,4.7,3.5,2.5];for(let i=0;i<5;i++){PANELY.push([X[i+1]+.008,X[i]-.008,6.135,9.69]);}for(let i=0;i<5;i++)PANELY.push([X[i+1]+.008,X[i]-.008,-.59,6.115]);
  for(const [a,b] of [[1.34,2.5],[.18,1.34]])PANELY.push([a+.008,b-.008,4.54,9.69]);for(const [a,b] of [[1.34,2.5],[.18,1.34]])PANELY.push([a+.008,b-.008,2.87,4.52]);}
// zdi: materiál, x, z, y a otvory [od, do, spodek, vršek] po délce zdi
export const ZDI3=[['aku',8.23,8.48,-.3,9.7,8.6,PAN0],['aku',0,.25,-.59,9.7,8.6,PAN0],['aku',2.17,2.42,-.35,3.05,DESKA,11.35],['blok',.25,2.42,4.30,4.76,DESKA,11.35],
  ['ytong',2.42,8.22,-.6,-.35,DESKA,11.35,[[3.06,3.86,9.48,11.18],[5.18,7.58,9.48,11.18]]],['ytong',.26,2.42,-.59,-.35,8.42,PAN0,[[.54,1.84,8.42,9.41],[.54,1.84,10.84,PAN0]]],
  ['ytong',.26,8.22,9.45,9.70,DESKA,11.35,[[.37,2.01,9.61,11.18],[3.82,6.22,9.48,11.18],[6.83,7.63,9.48,11.18]]],['ytong',2.42,8.22,6.0,6.25,DESKA,11.35,[[2.42,3.36,DESKA,11.05]]],
  ['aku',8.23,8.48,-.6,-.3,NOS,PAN0]];   // konec štítu před dnešní zdí leží na příčném nosníku N9
// šikmá část střechy do ulice: vnější líc plechu ve výšce sikma(z), nad vikýři mírnější vikyr(z); LOM = kde přechází do ploché střechy
export const sikma=z=>13.68+1.065*z,vikyr=z=>14.2+.31*z,LOM=1.22,VIKYRE=[[2.98,4.05],[5.1,7.77]];
export const ZDI4=[['aku',8.23,8.48,.69,9.7,PAN0,14.31],['aku',0,.25,.69,9.7,PAN0,14.31],['aku',2.17,2.42,.76,2.95,PAN1,14.21],['blok',.26,2.17,4.55,4.75,PAN1,14.9],
  ['ytong',.26,2.42,-.59,-.35,PAN0,12.42,[[.54,1.84,PAN0,12.42]]],['ytong',2.42,8.22,.41,.66,PAN1,13.6,[[3.12,3.92,PAN1,13.6],[5.23,7.63,PAN1,13.6]]],...[[2.95,3.12],[3.92,4.08],[5.07,5.23],[7.63,7.79]].map(([a,b])=>['ytong',a,b,.41,.66,13.6,14.04]),
  ['ytong',.26,8.22,9.45,9.70,PAN1,14.21,[[.88,3.28,12.34,14.04],[5.21,7.61,12.34,14.04]]],['ytong',.26,8.22,4.30,4.55,PAN1,14.21,[[2.68,3.48,PAN1,13.95],[5.03,5.83,PAN1,13.95]]]];
export const KLINY4=[['aku',8.23,8.48,.41,.69,PAN0,.10],['aku',0,.25,-.59,.69,PAN0,.10],['aku',2.17,2.42,-.35,.76,PAN1,.28]];                  // konce zdí seříznuté podle střechy: x, z, spodek, o kolik pod plechem
export const N8=['N8','x',1.1,.12,8.36,TRAM+.22,.22,.22];                    // nosník v lomu střechy, na štítech a na stěně ke schodišti
export const PRICKY3=[['pricka',.26,2.17,5.64,5.79,DESKA,11.5],['pricka',2.17,2.32,6.65,9.45,DESKA,11.5],['pricka',3.37,3.52,6.25,6.9,DESKA,11.5],['pricka',2.32,3.37,6.75,6.9,DESKA,11.5,[[2.47,3.27,DESKA,11.05]]],['pricka',6.55,6.65,6.25,8.69,DESKA,11.5]];
export const PRICKY4=[['pricka',4.17,4.33,4.55,9.45,PAN1,14.36],['pricka',2.42,6.12,2.80,2.95,PAN1,14.36,[[3.27,3.97,PAN1,13.95]]],['pricka',4.52,4.67,.66,.95,PAN1,14.05],['pricka',4.52,4.67,.95,2.80,PAN1,14.36],['pricka',5.97,6.12,2.95,4.30,PAN1,14.36,[[3.22,4.02,PAN1,13.95]]]];
export const VENCE3=[[2.42,8.22,-.6,-.35],[.26,8.22,9.45,9.70],[2.42,8.22,6.0,6.25],[.26,2.42,4.30,4.76],[2.17,2.42,-.35,3.05]];            // pod panely, y 11,35 až 11,55
export const VENCE4=[[.26,8.22,9.45,9.70],[.26,8.22,4.30,4.55],[2.17,2.42,.76,2.95],[2.42,2.95,.41,.66,13.6,13.84],[4.08,5.07,.41,.66,13.6,13.84],[7.79,8.22,.41,.66,13.6,13.84],
  [2.95,4.08,.41,.66,14.04,14.22],[5.07,7.79,.41,.66,14.04,14.22],[.26,2.42,-.59,-.35,12.42,12.76]];   // pod trámy y 14,21 až 14,41, jinak vlastní výška; nad okny vikýřů jsou to překlady
// okna: x od, do, spodek, vršek, z středu rámu, dělení
export const OKNA3=[[3.06,3.86,9.48,11.18,-.56,1],[5.18,7.58,9.48,11.18,-.56,3],[.54,1.84,7.52,9.41,-.56,2],[.37,2.01,9.61,11.18,9.66,2],[3.82,6.22,9.48,11.18,9.66,3],[6.83,7.63,9.48,11.18,9.66,1]];
export const OKNA4=[[3.12,3.92,11.86,14.04,.43,1],[5.23,7.63,11.86,14.04,.43,3],[.54,1.84,10.84,12.40,-.56,2],[.88,3.28,12.34,14.04,9.66,3],[5.21,7.61,12.34,14.04,9.66,3]];
// nové základy: patky na zahradě a úseky podbetonování v ulici
export const PATKY=[[3.4,5.9,9.025,10.825],[7.92,8.48,8.8,10.9],[0,1,8.95,10.75]];
export const ULICE=[[0,2.56,-1.10],[2.56,8.48,-.81]];                   // x od, do, vnější líc rozšířeného základu
// zeď rozdělí na kvádry kolem otvorů: [x0,x1,y0,y1,z0,z1]
export function kvadry([,x0,x1,z0,z1,y0,y1,O]){const X=x1-x0>z1-z0,a=X?x0:z0,b=X?x1:z1,R=[],q=(u,v,c,d)=>{if(v-u>.01&&d-c>.01)R.push(X?[u,v,c,d,z0,z1]:[x0,x1,c,d,u,v]);};
  if(!O){q(a,b,y0,y1);return R;}
  const H=[...new Set([a,b,...O.flatMap(o=>[o[0],o[1]])])].sort((m,n)=>m-n);
  for(let i=0;i+1<H.length;i++){const u=H[i],v=H[i+1],T=O.filter(o=>o[0]<v-.001&&o[1]>u+.001).sort((m,n)=>m[2]-n[2]);let y=y0;for(const o of T){q(u,v,y,o[2]);y=Math.max(y,o[3]);}q(u,v,y,y1);}
  return R;}
// zpevnění dnešní uliční zdi u oken jen zvenku: 10 cm vyztuženého betonu v tloušťce zateplení, stojí na rozšířeném základu. x od, do, vnější líc zdi, y od, do, začátek v animaci
export const PILIRE=[[1.86,2.56,-.59,-.64,8.1,.05],[2.56,2.80,-.31,-.64,8.1,.12],[4.2,5.38,-.31,-.64,5.6,.45]];
