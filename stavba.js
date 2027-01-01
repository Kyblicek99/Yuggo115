// Postup stavby nástavby krok za krokem. Všechno jsou kvádry, pruty a sloupy kreslené po instancích; polohu každého dílu určuje jen čas na posuvníku,
// proto jde přehrávat tam i zpět a skočit kamkoli. Rozměry nosných dílů jsou v nastavba.js, pořadí a texty etap v postup.js.
import {ETAPY,CELKEM} from './postup.js';
import {postavPredek,ZIDKY} from './predek.js';
import {postavStarou,dnesni,OTVORY,ZED_U,ZED_S,ZED_Z} from './starafasada.js';
import {ZAHRADA,ZS,PUDA,NOS,DESKA,POD3,PAN0,PAN1,POD4,TRAM,NOSNIKY,N7,N6,N9,PANELY,ZDI3,ZDI4,PRICKY3,PRICKY4,VENCE3,VENCE4,KLINY4,N8,sikma,vikyr,LOM,VIKYRE,OKNA3,OKNA4,PATKY,ULICE,PILIRE,kvadry} from './nastavba.js';
const uprav=(v,a,b)=>Math.max(a,Math.min(b,v)),mek=k=>k*k*(3-2*k);

const E=Object.fromEntries(ETAPY.map(e=>[e.k,e]));

// materiály: barva, drsnost, kov, průhlednost, vzor zdiva [délka, výška, barva spáry], prosvítá zemí a domem
const MAT={aku:['#b9674a',.95,0,1,[.38,.25,'#d9c9b8']],ytong:['#ece9e1',.95,0,1,[.6,.25,'#c9c4b8']],blok:['#a9a39a',.95,0,1,[.4,.25,'#8d877d']],tvarnice:['#9c9a94',.95,0,1,[.5,.25,'#77746c']],pricka:['#f4f1ea',.95,0,1,[.6,.25,'#d3cec2']],
  beton:['#a7a9a8',.9,0,1],vlhky:['#83888a',.55,0,1],panel:['#b9bdbd',.85,0,1],zaklad:['#9a958a',.9,0,1,null,1],zakladU:['#9a958a',.9,0,1,null,1],vyztuzU:['#6b4a35',.6,.5,1,null,1],vykop:['#6d5138',1,0,.55,null,1],ocel:['#a8482e',.55,.25,1],vyztuz:['#6b4a35',.6,.5,1,null,1],plech:['#c4c9cc',.4,.7,1],
  drevo:['#c79a62',.85,0,1],krov:['#8f6a45',.9,0,1],prkna:['#d8b27c',.9,0,1],dvlak:['#8a6233',1,0,1,[1.8,.58,'#6b4a25']],tasky:['#9a5340',.9,0,1,[.3,.33,'#6e3427']],vata:['#e9cf6a',1,0,1],eps:['#8f959b',.95,0,1,[1,.5,'#75797e']],vatas:['#d8b765',1,0,1,[1,.6,'#b8994d']],folie:['#5d676e',.6,0,1],vip:['#c3ccd3',.35,.6,1,[1,.6,'#8d979e']],modra:['#3f7fbf',.6,0,1],kacirek:['#b7b1a6',1,0,1],
  leseni:['#9aa1a6',.45,.6,1],plachta:['#5f8a7c',.7,0,1],anhydrit:['#ddd6c4',.8,0,1],trubka:['#d2442f',.6,0,1],voda:['#3e7dc4',.6,0,1],odpad:['#7b7f83',.7,0,1],elektro:['#e0a13a',.7,0,1],ram:['#4a3d33',.6,.1,1],sklo:['#a9c6d6',.1,.2,.38],omitka:['#f2ede2',.95,0,1],nasyp:['#8a7257',1,0,1],mazanina:['#b7b2a7',1,0,1],
  jerab:['#e0b02a',.5,.2,1],guma:['#2b2b2d',.9,0,1],lano:['#33363a',.6,.4,1],kontejner:['#c06a2c',.7,.2,1],terc:['#c2189a',.6,0,1],bedneni:['#d9b26d',.8,0,1]};
// kresba z fotografií (druhy jako v grafika.js): 0 dřevo, 2 beton, 3 látka, 4 hrubá omítka a zdivo
const DRUH={drevo:0,krov:0,prkna:0,dvlak:4,bedneni:0,beton:2,vlhky:2,panel:2,zaklad:2,tvarnice:2,blok:2,mazanina:2,anhydrit:2,aku:4,ytong:4,pricka:4,tasky:4,omitka:4,vata:4,vatas:4,nasyp:2,plachta:3};

export function vytvorStavbu(THREE,{scene,uPred,uRez,uRezS,mobil=false,zem=()=>.9,povrch=()=>{}}){
  const grp=new THREE.Group();grp.name='stavba';grp.visible=false;
  const stara=postavStarou(THREE,{mobil});grp.add(stara);   // dnešní průčelí, dokud ho nezakryje zateplení
  const predek=postavPredek(THREE,{mobil});grp.add(predek.dnes,predek.hrube);   // dnešní předprostor a štěrk od zídek až po novou dlažbu
  const D={};   // díly podle materiálu a tvaru
  const zv=(x,z)=>{const y=zem(x,z);return y>.4&&y<1.3?y:.9;};   // lampa ani živý plot nejsou zem
  // čas uvnitř etapy 0..1 -> sekundy
  const cas=(e,f)=>E[e].a+(E[e].s-(E[e].kryt||0))*f;   // kryt = vteřiny na konci etapy, kdy leží plachta
  const pridej=(m,typ,o)=>{(D[m+'|'+typ]||(D[m+'|'+typ]=[])).push(o);return o;};
  // kvádr: m materiál, b [x0,x1,y0,y1,z0,z1], t0..t1 vznik, zp způsob (y roste zdola, z/-z/x/-x roste podél osy, pad z jeřábu, sed dosedne, hned), t2..t3 zánik a jeho způsob
  const kv=(m,b,t0,t1,zp='y',t2=1e9,t3=1e9,zz='y')=>pridej(m,'k',{b,t0,t1,zp,t2,t3,zz});
  const tyc=(m,p,q,w,h,t0,t1,zp='hned',t2=1e9,t3=1e9,zz='hned')=>pridej(m,'t',{p,q,w,h,t0,t1,zp,t2,t3,zz});
  const val=(m,x,z,r,y0,y1,t0,t1,zp='y',t2=1e9,t3=1e9)=>pridej(m,'v',{b:[x-r,x+r,y0,y1,z-r,z+r],t0,t1,zp,t2,t3,zz:'y'});
  const nosnik=(m,[,o,p,a,b,y1,h,w],t0,t1)=>{const T=.018,Z={};for(const [u,v,c,d] of [[-w/2,w/2,y1-T,y1],[-w/2,w/2,y1-h,y1-h+T],[-.008,.008,y1-h+T,y1-T]])Object.assign(kv(m,o==='z'?[p+u,p+v,c,d,a,b]:[a,b,c,d,p+u,p+v],t0,t1,'pad'),{hl:[(o==='z'?p:(a+b)/2),y1,(o==='z'?(a+b)/2:p)],Z});};
  const zed=(w,e,f0,f1)=>{const [m,,,,,y0,y1]=w,t=y=>cas(e,f0+(f1-f0)*uprav((y-y0)/(y1-y0),0,1));for(const b of kvadry(w))kv(m,b,t(b[2]),t(b[3]),'rada');for(const o of w[7]||[])if(o[3]<y1-.02){const X=w[2]-w[1]>w[4]-w[3],c=o[3]+.004,q=[o[0]-.2,o[1]+.2,c,c+.2];kv('beton',X?[q[0],q[1],q[2],q[3],w[3]-.004,w[4]+.004]:[w[1]-.004,w[2]+.004,q[2],q[3],q[0],q[1]],t(c),t(c)+.35,'sed');}};
  const yU=x=>x<5?.88:.05;   // terén před domem: vchod a předzahrádka, vjezd do garáže

  // ---- 1 příprava ----
  {const K='priprava';
   const y=zv(3.6,-7.6)+.02;for(const b of [[2,5.2,0,.1,-8.45,-6.85],[2,5.2,.1,1.2,-8.45,-8.37],[2,5.2,.1,1.2,-6.93,-6.85],[2,2.08,.1,1.2,-8.45,-6.85],[5.12,5.2,.1,1.2,-8.45,-6.85]])kv('kontejner',[b[0],b[1],y+b[2],y+b[3],b[4],b[5]],cas('bourani',0),cas('bourani',.02),'sed',cas('puda',.97),cas('puda',.99));   // kontejner jen po dobu bourání
   for(const [x,y,z] of [[-.35,3.2,-.55],[-.35,6.6,-.55],[8.95,3.2,-.45],[8.95,6.6,-.45],[1.2,3.35,-.86],[4.78,3,-.56]])kv('terc',[x-.09,x+.09,y-.09,y+.09,z-.05,z],cas(K,.78),cas(K,.84),'sed',cas('konec',.8),cas('konec',.85));}

  // ---- 2 základ v ulici po úsecích ----
  {const K='ulice',U=[];for(const [a,b,z] of ULICE){const n=Math.round((b-a)/1.06);for(let i=0;i<n;i++)U.push([a+(b-a)*i/n,a+(b-a)*(i+1)/n,z]);}
   const P=[];for(const s of [0,3,1,2].slice(0,4))for(let i=s;i<U.length;i+=4)P.push(i);   // nikdy dva sousední úseky hned po sobě
   P.forEach((i,j)=>{const [a,b,z]=U[i],q=(K1,K2)=>.05+.9*(j+K1+(K2||0))/P.length,y=yU((a+b)/2);kv('vykop',[a+.03,b-.03,-1.46,y-.02,z-.45,-.3],cas(K,q(0)),cas(K,q(.3)),'-y',cas(K,q(.95)),cas(K,q(1.5)),'-y');
     for(const h of [-1.34,-.74])for(let k=0;k<3;k++)tyc('vyztuzU',[a+.2+k*.3,h,z+.06],[a+.2+k*.3,h,.2],.02,.02,cas(K,q(.3)),cas(K,q(.34)));
     kv('zakladU',[a+.006,b-.006,-1.44,-.64,z,.24],cas(K,q(.42)),cas(K,q(.85)));});}

  // ---- 2b nové opěrné zídky před domem: společný výkop se základem, obklad a dlažba až na konci ----
  {const K='ulice',T=[cas('konec',.16),cas('konec',.16),'hned'];ZIDKY.forEach(([x0,x1,z0,z1,a,b,c],i)=>{const f=.12+i*.05,o=.12,d=z1-z0>x1-x0?[x0-o,x1+o,z0,z1]:[x0,x1,z0-o,z1+o];
    kv('vykop',[d[0]-.12,d[1]+.12,a-.03,b+.45,d[2],d[3]],cas(K,f),cas(K,f+.1),'-y',cas(K,f+.22),cas(K,f+.32),'-y');kv('zakladU',[d[0],d[1],a,b,d[2],d[3]],cas(K,f+.12),cas(K,f+.2),z1-z0>x1-x0?'z':'x');
    kv('tvarnice',[x0,x1,b,c,z0,z1],cas(K,f+.24),cas(K,Math.min(.98,f+.46)),'rada',...T);kv('beton',[x0-.01,x1+.01,c,c+.03,z0-.005,z1+.005],cas(K,Math.min(.98,f+.47)),cas(K,Math.min(.99,f+.5)),'hned',...T);});}

  // ---- 3 zpevnění pilířů ----
  {const K='pilire';for(const [x0,x1,zl,y0,y1,f] of PILIRE){const od=Math.max(y0,.9);
     for(let y=od+.2,i=0;y<y1;y+=.45,i++)for(let x=x0+.12;x<x1;x+=.24)tyc('vyztuz',[x,y,zl+.12],[x,y,zl-.05],.014,.014,cas(K,f+i*.004),cas(K,f+.02+i*.004),'delka');
     for(let x=x0+.06;x<x1;x+=.15)tyc('vyztuz',[x,y0+.05,zl-.05],[x,y1-.05,zl-.05],.012,.012,cas(K,f+.1),cas(K,f+.2),'delka');for(let y=y0+.1;y<y1;y+=.15)tyc('vyztuz',[x0+.03,y,zl-.06],[x1-.03,y,zl-.06],.012,.012,cas(K,f+.15),cas(K,f+.22),'hned');
     kv('beton',[x0,x1,y0,y1,zl-.10,zl],cas(K,f+.26),cas(K,f+.48),'y',cas('fasada',.2),cas('fasada',.24),'hned');}}

  // ---- 4 podepření balkonů, patky ----
  {const K='patky',kon=[cas('sloupy',.93),cas('sloupy',.98)];for(const [y0,y1] of [[.45,2.18],[2.42,5.28]])for(const x of [4.9,6.1,7.3])for(const z of [9.05,9.95]){tyc('leseni',[x,y0,z],[x,y1,z],.06,.06,cas(K,.03+(x-4.9)*.03),cas(K,.07+(x-4.9)*.03),'y',...kon);kv('drevo',[x-.1,x+.1,y1,y1+.02,z-.1,z+.1],cas(K,.14),cas(K,.15),'hned',...kon);}
   for(const y of [2.1,5.2])for(const z of [9.05,9.95])kv('drevo',[4.6,7.7,y,y+.08,z-.05,z+.05],cas(K,.15),cas(K,.2),'x',...kon);
   PATKY.forEach(([a,b,c,d],i)=>{const f=.2+i*.22,yt=i?1.25:1.3;kv('vykop',[a,b,-.86,yt,c,d],cas(K,f),cas(K,f+.09),'-y',cas(K,f+.27),cas(K,f+.33),'-y');kv('beton',[a+.01,b-.01,-.86,-.8,c+.01,d-.01],cas(K,f+.1),cas(K,f+.12));
     for(const y of [-.72,-.2])for(let x=a+.12;x<b-.05;x+=.24)tyc('vyztuz',[x,y,c+.06],[x,y,d-.06],.02,.02,cas(K,f+.12),cas(K,f+.13));for(const y of [-.70,-.22])for(let z=c+.12;z<d-.05;z+=.24)tyc('vyztuz',[a+.05,y,z],[b-.05,y,z],.02,.02,cas(K,f+.13),cas(K,f+.14));
     kv('zaklad',[a+.004,b-.004,-.8,-.1,c+.004,d-.004],cas(K,f+.17),cas(K,f+.25));});}

  // ---- 5 sloupy ----
  {const K='sloupy';ZAHRADA.forEach((x,i)=>{for(let k=0;k<8;k++){const a=k*Math.PI/4;tyc('vyztuz',[x+.13*Math.cos(a),-.1,ZS+.13*Math.sin(a)],[x+.13*Math.cos(a),8.5,ZS+.13*Math.sin(a)],.022,.022,cas(K,.1+i*.02),cas(K,.3+i*.02),'y');}
     for(const [a,b,f] of [[-.1,2.3,.32],[2.3,5.4,.5],[5.4,8.38,.68]]){val('bedneni',x,ZS,.2,Math.max(.5,a),b-.02,cas(K,f+i*.01),cas(K,f+.04+i*.01),'y',cas(K,f+.17+i*.01),cas(K,f+.2+i*.01));val('beton',x,ZS,.175,a,b,cas(K,f+.05+i*.01),cas(K,f+.14+i*.01));}
     if(i<2)for(const y of [2.18,5.28])val('guma',x,ZS,.225,y-.004,y+.226,cas(K,.03),cas(K,.05),'hned');});}

  // ---- 6 lešení: po okap dnešní střechy, další patra až se zdivem, poslední jen u zahrady ----
  const XL=[-.05,2.05,4.2,6.35,8.5],LU=[-1.25,-2.05],LZ=[10.15,10.95];
  {const de=y=>[cas('fasada',.72+.2*(1-y/16)),cas('fasada',.75+.2*(1-y/16))],kdy=j=>j<4?cas('leseni',.03+j*.2):cas(['zdi3','zdi4','strecha'][j-4],0);
   for(const [zv,ys,o,J] of [[LU,x=>yU(x),0,6],[LZ,()=>.4,.3,7]])for(let j=0;j<J;j++){const y=2.95+j*2,t=kdy(j)+o,u=t+.35,dz=de(y);
     for(const x of XL)for(const z of zv)tyc('leseni',[x,j?1+j*2:ys(x),z],[x,3+j*2+(z===zv[1]?1:0),z],.05,.05,t,t+.4,'y',...dz,'hned');
     for(let i=0;i<4;i++){kv('prkna',[XL[i]+.03,XL[i+1]-.03,y-.05,y,Math.min(...zv),Math.max(...zv)],u,u+.3,'x',...dz,'hned');
       for(const h of [.5,1])tyc('leseni',[XL[i],y+h,zv[1]],[XL[i+1],y+h,zv[1]],.035,.035,u,u+.3,'hned',...dz);if(i%3===0)tyc('leseni',[XL[i],y-2,zv[1]],[XL[i+1],y,zv[1]],.035,.035,u,u+.3,'hned',...dz);}}}
  // plachty na konci etap, kdy je dům nahoře otevřený: spád na obě strany, latě, přesah přes zdi a lana k lešení
  for(const [K,zem0,yk,yh] of [['bourani',8.5,8.78,9.65],['puda',PUDA,8.78,9.65],['vence',PUDA,8.85,9.7],['ocel',NOS,8.95,9.75],['zdi3',DESKA,11.72,12.5]]){const t0=E[K].b-E[K].kryt,k=[E[K].b+.05,E[K].b+.25,'hned'],Zm=4.45;
    tyc('drevo',[.1,yh-.07,Zm],[8.4,yh-.07,Zm],.1,.1,t0,t0+.1,'hned',...k);for(const x of [.6,4.24,7.9])tyc('drevo',[x,zem0,Zm],[x,yh-.1,Zm],.1,.1,t0,t0+.1,'hned',...k);
    for(const [ze,s1] of [[-.95,-1],[9.95,1]]){for(let i=0;i<7;i++)tyc('drevo',[.3+i*1.31,yh-.05,Zm],[.3+i*1.31,yk-.05,ze],.06,.05,t0+.08,t0+.18,'hned',...k);
      for(let i=0;i<4;i++){const x=1.075+i*2.11,t=t0+.18+i*.06;tyc('plachta',[x,yh,Zm],[x,yk,ze],2.13,.012,t,t+.4,'delka',...k);tyc('plachta',[x,yk,ze],[x,yk-.5,ze+s1*.03],2.13,.012,t+.38,t+.46,'delka',...k);}
      for(let i=0;i<5;i++)tyc('lano',[.1+i*2.07,yk-.45,ze+s1*.03],[.1+i*2.07,yk-1.75,ze+s1*.28],.015,.015,t0+.75,t0+.8,'hned',...k);}}

  // ---- 7 dnešní střecha a její rozebrání ----
  {const K='bourani',yo=8.62,H=13.05,Z=4.35,zu=-1.02,zz=9.28,naU=y=>zu+(y-yo)/(H-yo)*(Z-zu),naZ=y=>zz-(y-yo)/(H-yo)*(zz-Z),t0=-1;
   const N=12;for(let r=0;r<N;r++){const y0=yo+(H-yo)*r/N,y1=yo+(H-yo)*(r+1)/N,f=.02+.24*(N-1-r)/N;for(let i=0;i<4;i++)for(const s of [naU,naZ]){const a=i*2.12,p=[a+1.06,y0,s(y0)],q=[a+1.06,y1,s(y1)];tyc('tasky',p,q,2.12,.05,t0,t0,'hned',cas(K,f+i*.004),cas(K,f+.05+i*.004),'nahoru');}}
   for(let i=0;i<N*2;i++){const y=yo+.1+(H-yo-.1)*i/(N*2);for(const [s,g] of [[naU,1],[naZ,-1]])tyc('krov',[0,y-.05,s(y)+.03*g],[8.48,y-.05,s(y)+.03*g],.05,.03,t0,t0,'hned',cas(K,.28+.1*(1-i/N/2)),cas(K,.3+.1*(1-i/N/2)),'hned');}
   for(let i=0;i<9;i++){const x=.25+i*1,f=.46+i*.018;for(const s of [naU,naZ])tyc('krov',[x,yo-.05,s(yo)],[x,H-.12,Z],.1,.14,t0,t0,'hned',cas(K,f),cas(K,f+.05),'nahoru');tyc('krov',[x,11,naU(11)+.1],[x,11,naZ(11)-.1],.06,.14,t0,t0,'hned',cas(K,f-.02),cas(K,f),'hned');}
   for(const z of [naU(11)+.15,naZ(11)-.15])tyc('krov',[.1,10.85,z],[8.4,10.85,z],.16,.18,t0,t0,'hned',cas(K,.63),cas(K,.67),'nahoru');for(const z of [-.75,8.95])tyc('krov',[.1,8.58,z],[8.4,8.58,z],.14,.12,t0,t0,'hned',cas(K,.66),cas(K,.7),'nahoru');
   for(const x of [2.6,6])for(const z of [naU(11)+.15,naZ(11)-.15])tyc('krov',[x,8.5,z],[x,10.8,z],.14,.14,t0,t0,'hned',cas(K,.64),cas(K,.68),'nahoru');
   for(const b of [[.35,2.15,8.5,14.15,4.25,4.72],[4.13,5.55,8.5,13.2,2.45,2.95]])for(let i=0;i<8;i++){const h=(b[3]-b[2])/8;kv('aku',[b[0],b[1],b[2]+i*h,b[2]+(i+1)*h,b[4],b[5]],t0,t0,'hned',cas(K,.40+(7-i)*.012),cas(K,.42+(7-i)*.012),'hned');}
   kv('omitka',[.73,2.32,8.9,11,6.75,8.62],t0,t0,'hned',cas(K,.3),cas(K,.34));kv('plech',[.61,2.44,11,11.08,6.45,8.78],t0,t0,'hned',cas(K,.27),cas(K,.3),'nahoru');kv('sklo',[1.03,2.02,9.55,10.75,8.6,8.65],t0,t0,'hned',cas(K,.26),cas(K,.28),'hned');
   for(const x of [0,8.23]){const n=17;for(let i=0;i<n;i++){const h=(H-.1-8.35)/n,y=8.35+i*h,a=Math.max(naU(y+h),-.35),b=Math.min(naZ(y+h),8.73);if(b-a>.1)kv('aku',[x,x+.25,y,y+h,a,b],t0,t0,'hned',cas(K,.72+(n-1-i)*.012),cas(K,.74+(n-1-i)*.012),'hned');}}
   for(const [z,a,b] of [[-.9,-1.02,-.3],[9,8.73,9.28]])kv('omitka',[0,8.48,8.36,8.6,a,b],t0,t0,'hned',cas(K,.92),cas(K,.96));
   kv('drevo',[3.9,4.5,8.6,12,-2.05,-1.3],cas(K,.0),cas(K,.03),'hned',cas(K,.98),cas(K,.99),'hned');}

  // ---- 8 strop nad 2. NP ----
  kv('beton',[0,8.48,7.95,PUDA,3.0,8.73],-1,-1,'hned');kv('beton',[2.2,8.48,7.95,PUDA,-.3,3.0],-1,-1,'hned');kv('beton',[0,2.2,7.95,PUDA,-.59,-.28],-1,-1,'hned');kv('beton',[0,.2,7.95,PUDA,-.3,3],-1,-1,'hned');kv('guma',[.2,2.2,7.6,7.65,-.3,3],-1,-1,'hned');
  {const K='puda';for(let i=0;i<8;i++){const a=.26+i*.995,b=a+.995,z0=b<2.3?3.0:-.05;kv('nasyp',[a,b,PUDA+.001,PUDA+.09,z0,8.7],-1,-1,'hned',cas(K,.22+i*.05),cas(K,.28+i*.05),'-z');kv('mazanina',[a,b,PUDA+.09,PUDA+.15,z0,8.7],-1,-1,'hned',cas(K,.03+i*.05),cas(K,.09+i*.05),'-z');
     kv('modra',[a,b,PUDA+.001,PUDA+.008,z0,8.7],cas(K,.68+i*.025),cas(K,.74+i*.025),'z');}
   kv('prkna',[.2,2.2,PUDA-.04,PUDA+.02,-.28,3.0],cas(K,.55),cas(K,.62),'z',cas('schody',.02),cas('schody',.08),'-z');}

  // ---- 9 věnce na dnešních zdech ----
  {const K='vence';nosnik('ocel',N7,cas(K,.06),cas(K,.22));
   for(const [x,a] of [[0,-.59],[8.30,-.30]]){for(const y of [8.4,8.55])for(const u of [.05,.13])tyc('vyztuz',[x+u,y,a+.05],[x+u,y,8.68],.02,.02,cas(K,.28),cas(K,.31));const X=x?[x,8.48]:[0,.18];kv('bedneni',[x?x-.03:.18,x?x:.21,8.33,8.61,a,8.73],cas(K,.3),cas(K,.38),'z',cas(K,.86),cas(K,.9),'hned');kv('beton',[X[0],X[1],PUDA,8.6,a,8.73],cas(K,.42),cas(K,.62),'z');}
   kv('beton',[2.2,8.30,PUDA,8.372,-.3,.13],cas(K,.62),cas(K,.72),'x');kv('beton',[7.08,7.58,PUDA-.05,8.376,8.35,8.72],cas(K,.74),cas(K,.8));for(const [a,b] of [[2.12,2.83],[4.03,4.43],[5.58,5.98]])kv('beton',[a,b,PUDA,8.36,-.28,.1],cas(K,.8),cas(K,.84));}

  // ---- 10 ocel ----
  {const K='ocel',P=[0,1,2,3,4,5,6,7];P.forEach((n,i)=>nosnik('ocel',NOSNIKY[n],cas(K,.06+i*.09),cas(K,.06+i*.09+.085)));nosnik('ocel',N9,cas(K,.73),cas(K,.79));
   for(const x of [7.33,5.78,4.23,2.63])kv('jerab',[x-.09,x+.09,8.18,8.37,.17,.35],cas(K,.8),cas(K,.82),'hned',cas(K,.93),cas(K,.95),'hned');
   const X=[8.24,7.33,5.78,4.23,2.63];for(let i=0;i<4;i++)kv('vata',[X[i+1]+.1,X[i]-(i?.1:0),8.40,8.50,-.1,9.4],cas(K,.8+i*.035),cas(K,.84+i*.035),'z');kv('vata',[.27,2.2,8.40,8.50,3.5,9.4],cas(K,.94),cas(K,.98),'z');}

  // ---- 11 deska ----
  const PUD=[[2.44,8.21,-.6,9.69],[.27,2.44,3.05,9.69]];
  {const K='deska';for(let i=0;i<9;i++){const z=-.6+i*1.143,a=z<2.7?2.44:.27;kv('plech',[a,8.21,NOS,NOS+.012,z,z+1.13],cas(K,.03+i*.03),cas(K,.05+i*.03),'x');for(let x=a+.1;x<8.15;x+=.4)kv('plech',[x,x+.12,NOS+.012,NOS+.05,z,z+1.13],cas(K,.05+i*.03),cas(K,.06+i*.03),'hned');}
   for(const n of NOSNIKY)if(n[1]==='z')for(let z=n[3]+.3;z<n[4]-.1;z+=.5)kv('ocel',[n[2]-.012,n[2]+.012,NOS+.01,NOS+.085,z-.012,z+.012],cas(K,.32+z*.008),cas(K,.33+z*.008),'hned');
   for(let z=-.5;z<9.6;z+=.3)tyc('vyztuz',[z<3?2.5:.32,NOS+.075,z],[8.18,NOS+.075,z],.012,.012,cas(K,.42+z*.012),cas(K,.43+z*.012));for(let x=.4;x<8.2;x+=.3)tyc('vyztuz',[x,NOS+.087,x<2.5?3.1:-.55],[x,NOS+.087,9.64],.012,.012,cas(K,.46+x*.012),cas(K,.47+x*.012));
   for(const x of [8.205,.255])kv('modra',[x,x+.02,NOS,DESKA+.02,x<1?3.05:-.6,9.69],cas(K,.56),cas(K,.6),'z');
   for(const [a,b,c,d] of PUD)for(let i=0;i<5;i++){const z=c+(d-c)*i/5,q=c+(d-c)*(i+1)/5;kv('vlhky',[a,b,NOS+.013,DESKA-.0005,z,q],cas(K,.62+i*.06),cas(K,.69+i*.06),'z',cas(K,.985),cas(K,.986),'hned');kv('beton',[a,b,NOS+.012,DESKA,z,q],cas(K,.98),cas(K,.981),'hned');}}

  // ---- 12 až 14 zdivo a panely ----
  {const K='zdi3';ZDI3.forEach((w,i)=>zed(w,K,w[0]==='aku'&&(i<2||i>7)?.02:i===5?.1:.12+(i%3)*.05,w[0]==='aku'&&(i<2||i>7)?.78:.8+(i%3)*.06));}
  const vence=(V,Y0,Y1,K,f0,f1)=>V.forEach(([a,b,c,d,y0=Y0,y1=Y1],i)=>{const X=b-a>d-c,t=cas(K,f0+(f1-f0)*.35*i/V.length),L=X?[[a,b,y0-.02,y1,c-.03,c],[a,b,y0-.02,y1,d,d+.03]]:[[a-.03,a,y0-.02,y1,c,d],[b,b+.03,y0-.02,y1,c,d]];
    for(const q of L)kv('bedneni',q,t,t+.3,X?'x':'z',cas(K,f1),cas(K,f1)+.3,'hned');for(const u of [.06,.19])for(const y of [y0+.05,y1-.05])tyc('vyztuz',X?[a+.05,y,c+u]:[a+u,y,c+.05],X?[b-.05,y,c+u]:[a+u,y,d-.05],.018,.018,t+.25,t+.35);
    kv('beton',[a,b,y0,y1,c,d],cas(K,f0+(f1-f0)*(.5+.3*i/V.length)),cas(K,f0+(f1-f0)*(.7+.3*i/V.length)),X?'x':'z');});
  {const K='panely';vence(VENCE3,11.35,PAN0,K,.02,.30);nosnik('ocel',N6,cas(K,.3),cas(K,.37));
   PANELY.forEach((p,i)=>{const t=.40+i*.03;const b=[p[0],p[1],PAN0+.002,PAN1,p[2],p[3]];Object.assign(kv('panel',b,cas(K,t),cas(K,t+.03),'pad'),{hl:[(p[0]+p[1])/2,PAN1,(p[2]+p[3])/2]});});
   for(let i=0;i<PANELY.length;i++){const p=PANELY[i];kv('beton',[p[0]-.03,p[0]+.02,PAN0+.02,PAN1+.002,p[2],p[3]],cas(K,.83),cas(K,.87),'z');}for(const [a,b,c,d] of [[.26,8.22,9.69,9.705],[2.5,8.22,-.605,-.59],[2.44,8.22,6.115,6.135],[.2,2.5,4.52,4.54]])kv('beton',[a,b,PAN0,PAN1+.002,c,d],cas(K,.85),cas(K,.88),'x');
   kv('modra',[2.52,8.2,PAN1+.002,PAN1+.008,-.58,9.68],cas(K,.9),cas(K,.97),'z',cas('strecha',.7),cas('strecha',.71),'hned');kv('modra',[.27,2.52,PAN1+.002,PAN1+.008,2.9,9.68],cas(K,.9),cas(K,.97),'z',cas('strecha',.7),cas('strecha',.71),'hned');}
  // klín zdi pod šikminou se skládá z úzkých sloupců
  const klin=(m,x0,x1,z0,z1,y0,Y,t,...k)=>{const n=Math.ceil((z1-z0)/.045);for(let i=0;i<n;i++){const a=z0+(z1-z0)*i/n,b=z0+(z1-z0)*(i+1)/n,h=Y(a);if(h>y0)kv(m,[x0,x1,y0,h,a,b],t(y0),t(h),'rada',...k);}};
  {const K='zdi4';ZDI4.forEach((w,i)=>zed(w,K,w[5]>13?.62:.02+(i%4)*.04,w[5]>13?.7:.62+(i%4)*.03));for(const [m,a,b,c,d,y,o] of KLINY4)klin(m,a,b,c,d,y,z=>sikma(z)-o,y=>cas(K,.05+.6*uprav((y-PAN0)/(14.31-PAN0),0,1)));vence(VENCE4,14.21,TRAM,K,.72,.98);}

  // ---- 15 střecha ----
  {const K='strecha',Sx=[[0,2.62,-.9],[2.62,2.98,.2],[4.05,5.1,.2],[7.77,8.48,.2],...VIKYRE.map(([a,b])=>[a,b,.75])],
     deska=(m,a,b,Y,z0,z1,d,h,f)=>tyc(m,[(a+b)/2,Y(z0)+d,z0],[(a+b)/2,Y(z1)+d,z1],b-a,h,cas(K,f),cas(K,f+.04),'delka');
   nosnik('ocel',N8,cas(K,.01),cas(K,.05));for(const [a,b] of [[.01,.25],[8.23,8.47]])kv('beton',[a,b,14.31,TRAM,.95,1.25],cas(K,0),cas(K,.01));
   for(let i=0;i<11;i++){const x=.42+i*.77,t=cas(K,.05+i*.012);kv('drevo',[x-.06,x+.06,TRAM,TRAM+.24,LOM,4.42],t,t+.35,'sed');kv('drevo',[x-.06,x+.06,TRAM,TRAM+.24,4.43,9.68],t+.1,t+.45,'sed');}
   // krokve od lomu na věnec uliční zdi, nad okny vikýřů mírnější
   [[.42,-.75],[1.05,-.75],[1.68,-.75],[2.3,-.75],[2.78,.25],[4.25,.25],[4.9,.25],[7.95,.25]].forEach(([x,z],i)=>tyc('drevo',[x,sikma(z)-.23,z],[x,sikma(1.05)-.23,1.05],.1,.16,cas(K,.2+i*.008),cas(K,.22+i*.008),'sed'));
   [3.04,3.5,3.98,5.17,5.8,6.44,7.07,7.7].forEach((x,i)=>tyc('drevo',[x,vikyr(.03)-.13,.03],[x,vikyr(.95)-.13,.95],.08,.1,cas(K,.25+i*.006),cas(K,.27+i*.006),'sed'));
   for(let i=0;i<17;i++){const z=1.02+i*.51;kv('prkna',[.27,8.21,TRAM+.24,TRAM+.265,z,z+.506],cas(K,.3+i*.006),cas(K,.32+i*.006),'x');}
   for(const [a,b,z] of Sx){deska('dvlak',a,b,sikma,z,LOM,-.113,.06,.3);deska('prkna',a,b,sikma,z,LOM,-.05,.025,.36);deska('folie',a,b,sikma,z,LOM,-.03,.012,.42);deska('plech',a,b,sikma,z,LOM,-.01,.014,.6);for(let x=a+.02;x<b;x+=.52)tyc('plech',[x,sikma(z)+.01,z],[x,sikma(LOM)+.01,LOM],.018,.04,cas(K,.65),cas(K,.67),'delka');}
   for(const [a,b] of VIKYRE){deska('dvlak',a,b,vikyr,0,.8,-.09,.055,.32);deska('prkna',a,b,vikyr,0,.8,-.05,.025,.38);deska('folie',a,b,vikyr,0,.8,-.03,.012,.44);deska('plech',a,b,vikyr,0,.8,-.01,.014,.62);
     for(const x of [a,b-.03])for(let i=0;i<12;i++){const z=.2+i*.04;kv('prkna',[x,x+.03,sikma(z)-.05,vikyr(z)-.05,z,z+.04],cas(K,.4),cas(K,.42));}}
   zed(['ytong',.01,8.47,9.46,9.70,14.41,15.08],K,.38,.50);for(const [a,b] of [[.01,.25],[8.23,8.47]]){zed(['ytong',a,b,1.35,9.46,14.31,15.08],K,.38,.50);klin('ytong',a,b,.69,1.35,14.31,z=>sikma(z)-.05,y=>cas(K,.38+.12*(y-14.31)/.77));}
   const P=[[LOM,2.9,.25],[2.9,5.1,.2],[5.1,7.3,.15],[7.3,9.45,.1]];P.forEach(([c,d,h],i)=>{const y=TRAM+.265,a=.26,b=8.22;kv('eps',[a,b,y,y+h,c,d],cas(K,.5+i*.025),cas(K,.54+i*.025),'x');kv('folie',[a,b,y+h,y+h+.008,c,d],cas(K,.64+i*.02),cas(K,.68+i*.02),'x');kv('kacirek',[a+.02,b-.02,y+h+.008,y+h+.055,i?c+.01:1.65,d-.01],cas(K,.84+i*.02),cas(K,.88+i*.02),'z');});
   kv('plech',[.01,8.47,14.925,14.985,LOM-.02,1.65],cas(K,.72),cas(K,.76),'x');
   for(const [a,b,c,d] of [[.25,.26,1.35,9.46],[8.22,8.23,1.35,9.46],[.26,8.22,9.45,9.46]])kv('folie',[a,b,TRAM+.3,15.08,c,d],cas(K,.76),cas(K,.8));
   for(const [a,b,c,d] of [[-.02,8.5,9.44,9.73],[8.21,8.5,1.35,9.44],[-.02,.27,1.35,9.44]])kv('plech',[a,b,15.08,15.10,c,d],cas(K,.8),cas(K,.84),b-a>d-c?'x':'z');
   for(const [x,z] of [[.125,-.9],[8.355,.2]])tyc('plech',[x,sikma(z)+.03,z],[x,sikma(1.35)-.03,1.35],.29,.03,cas(K,.8),cas(K,.84),'delka');
   kv('ram',[2.78,4.98,14.7,15.12,3.22,4.22],cas(K,.42),cas(K,.46),'sed');kv('sklo',[2.88,4.88,15.12,15.15,3.32,4.12],cas(K,.46),cas(K,.48),'sed');for(const [x,z] of [[1,4.6],[1.5,4.6]])val('plech',x,z,.08,14.6,15.75,cas(K,.7),cas(K,.74));
   // terasa do ulice: spádová vrstva, parozábrana, vakuové panely a fólie, dlažbu přinese hotová fasáda
   [['beton',PAN1+.002,PAN1+.018,.5,.55],['folie',PAN1+.018,PAN1+.022,.58,.62],['vip',PAN1+.022,PAN1+.068,.65,.72],['folie',PAN1+.068,PAN1+.076,.75,.8]].forEach(([m,a,b,f,g])=>kv(m,[2.56,8.47,a,b,-.58,.41],cas(K,f),cas(K,g),'x'));
   for(let i=0;i<5;i++)tyc('plech',[.6+i*1.8,14.95,8.9],[.6+i*1.8,15.25,8.9],.03,.03,cas(K,.93),cas(K,.95));tyc('leseni',[.6,15.24,8.9],[7.8,15.24,8.9],.012,.012,cas(K,.95),cas(K,.96));}

  // ---- 16 okna ----
  [...OKNA3,...OKNA4].forEach(([a,b,c,d,z,n],i)=>{const K='okna',t=cas(K,.04+i*.075),r=.07,w=.035;for(const q of [[a,b,c,c+r],[a,b,d-r,d],[a,a+r,c+r,d-r],[b-r,b,c+r,d-r]])kv('ram',[q[0],q[1],q[2],q[3],z-w,z+w],t,t+.4,'sed');for(let k=1;k<n;k++){const x=a+(b-a)*k/n;kv('ram',[x-.05,x+.05,c+r,d-r,z-w,z+w],t,t+.4,'sed');}kv('sklo',[a+r,b-r,c+r,d-r,z-.012,z+.012],t+.2,t+.6,'sed');});

  // ---- 17 schody ----
  {const K='schody',st=(b,f)=>{kv('bedneni',[b[0],b[1],b[2]-.17,b[2]-.14,b[4],b[5]],cas(K,f-.16),cas(K,f-.15),'hned',cas(K,.97),cas(K,.98),'hned');kv('beton',[b[0],b[1],b[2]-.14,b[3],b[4],b[5]],cas(K,f),cas(K,f+.02));};
   for(let i=0;i<4;i++){const y=POD3-.09-(4-i)*.174;st([.26,1.14,y,y+.174,1.95+i*.27,2.22+i*.27],.25+i*.02);}
   for(let i=0;i<8;i++){const y=DESKA+i*.168;st([1.22,2.16,y,y+.168,2.75-i*.27,3.02-i*.27],.38+i*.02);}kv('beton',[.26,2.16,DESKA+8*.168-.14,DESKA+9*.168,-.13,.86],cas(K,.55),cas(K,.6));for(let i=0;i<8;i++){const y=DESKA+(9+i)*.168;st([.26,1.14,y,y+.168,.86+i*.27,1.13+i*.27],.62+i*.02);}}

  // ---- 18 příčky a rozvody ----
  {const K='pricky';for(const w of [...PRICKY3,...PRICKY4])zed(w,K,.03,.42);
   const f=(m,p,q,w,t)=>tyc(m,p,q,w,w,cas(K,t),cas(K,t+.03),'delka');
   for(const y of [DESKA,PAN1]){f('odpad',[1.25,y+.02,4.85],[1.25,y+2.5,4.85],.11,.46);f('voda',[1.5,y+.02,4.82],[1.5,y+2.5,4.82],.03,.5);f('trubka',[1.6,y+.02,4.82],[1.6,y+2.5,4.82],.03,.52);}
   f('odpad',[1.25,PAN1+.06,4.9],[.45,PAN1+.06,8.9],.08,.56);f('voda',[1.5,PAN1+.05,4.85],[4.9,PAN1+.05,2.7],.025,.58);f('trubka',[1.6,PAN1+.05,4.85],[5,PAN1+.05,2.7],.025,.6);
   for(const [x,z,X,Z] of [[2.6,4.6,4.05,4.6],[4.4,4.6,8.1,4.6],[8.19,4.7,8.19,9.3],[.3,4.9,.3,9.3],[2.6,2.76,4.4,2.76],[6.2,.75,8.15,.75],[8.19,.8,8.19,4.2]]){f('elektro',[x,PAN1+.32,z],[X,PAN1+.32,Z],.03,.68);for(let k=0;k<3;k++){const u=.2+k*.3;kv('elektro',[x+(X-x)*u-.04,x+(X-x)*u+.04,PAN1+.28,PAN1+.36,z+(Z-z)*u-.04,z+(Z-z)*u+.04],cas(K,.78+k*.03),cas(K,.8+k*.03),'hned');}}}

  // ---- 19 omítky (tenká vrstva na vnitřním líci) ----
  {const K='omitky';const om=(b,f)=>kv('omitka',b,cas(K,f),cas(K,f+.16),'y');
   [[.26,.272,4.76,9.44],[8.208,8.22,.67,9.44]].forEach(([a,b,c,d],i)=>om([a,b,PAN1,14.2,c,d],.05+i*.05));[[.27,8.21,4.551,4.563],[2.43,8.21,4.287,4.299]].forEach(([a,b,c,d],i)=>{for(const q of kvadry(['',a,b,c,d,PAN1,14.2,[[2.68,3.48,PAN1,13.95],[5.03,5.83,PAN1,13.95]]]))om(q,.2+i*.06);});
   for(const w of PRICKY4){const X=w[2]-w[1]>w[4]-w[3];for(const s of [-1,1]){const q=[...w];if(X){q[3]=s<0?w[3]-.012:w[4];q[4]=q[3]+.012;}else{q[1]=s<0?w[1]-.012:w[2];q[2]=q[1]+.012;}q[6]=Math.min(14.2,w[6]);for(const b of kvadry(q))om(b,.34);}}
   for(const q of kvadry(['',.27,8.21,9.436,9.448,PAN1,14.2,[[.88,3.28,12.34,14.04],[5.21,7.61,12.34,14.04]]]))om(q,.5);for(const q of kvadry(['',2.43,8.21,.662,.674,PAN1,13.84,[[3.12,3.92,PAN1,13.84],[5.23,7.63,PAN1,13.84]]]))om(q,.56);om([2.421,2.433,PAN1,14.2,.68,2.79],.6);}

  // ---- 20 podlahy ----
  {const K='podlahy',M=[[.275,4.165,4.565,9.43],[4.335,8.205,4.565,9.43],[2.435,8.205,2.965,4.285],[2.435,4.515,.68,2.785],[4.68,8.205,.68,2.785],[.275,2.42,3.05,4.285]];
   M.forEach(([a,b,c,d],i)=>{const f=i*.012;for(const q of [[a,a+.012,c,d],[b-.012,b,c,d],[a,b,c,c+.012],[a,b,d-.012,d]])kv('modra',[q[0],q[1],PAN1+.002,POD4+.03,q[2],q[3]],cas(K,.02+f),cas(K,.05+f),'y',cas(K,.97),cas(K,.98),'hned');
     kv('vata',[a+.012,b-.012,PAN1+.002,PAN1+.035,c+.012,d-.012],cas(K,.1+f),cas(K,.17+f),b-a>d-c?'x':'z');kv('folie',[a+.012,b-.012,PAN1+.035,PAN1+.037,c+.012,d-.012],cas(K,.22+f),cas(K,.27+f),b-a>d-c?'x':'z');
     let s=0;const n=Math.floor((d-c-.3)/.15);for(let k=0;k<=n;k++){const z=c+.15+k*.15,t=.33+f+.2*k/Math.max(n,1),x0=a+.15,x1=b-.15;tyc('trubka',s?[x1,PAN1+.05,z]:[x0,PAN1+.05,z],s?[x0,PAN1+.05,z]:[x1,PAN1+.05,z],.018,.018,cas(K,t),cas(K,t+.012),'delka');if(k<n)tyc('trubka',[s?x0:x1,PAN1+.05,z],[s?x0:x1,PAN1+.05,z+.15],.018,.018,cas(K,t+.012),cas(K,t+.014));s=1-s;}
     kv('vlhky',[a+.012,b-.012,PAN1+.037,PAN1+.084,c+.012,d-.012],cas(K,.66+f),cas(K,.78+f),'x',cas(K,.9),cas(K,.901),'hned');kv('anhydrit',[a+.012,b-.012,PAN1+.037,PAN1+.085,c+.012,d-.012],cas(K,.89),cas(K,.895),'hned');});}

  // ---- 21 zateplení: desky na průčelí, potom je po výšce nahradí hotová fasáda ----
  {const K='fasada',kon=[cas(K,.74),cas(K,.75)];const tf=y=>cas(K,.03+.36*uprav((y-.9)/14,0,1)),des=(w,m,konec=kon)=>{for(const b of kvadry(w))kv(m,b,tf(b[2]),tf(b[3])+.1,'rada',...konec,'hned');};
   // desky na dnešních průčelích; když jsou nahoře, objeví se místo nich hotová fasáda
   {const d=[cas(K,.44),cas(K,.44)];des(['',2.56,8.48,ZED_U-.18,ZED_U-.012,.9,8.4,OTVORY.ulice],'eps',d);des(['',0,2.56,ZED_S-.18,ZED_S-.012,.9,8.4,OTVORY.schody],'eps',d);des(['',0,8.48,ZED_Z+.012,ZED_Z+.18,1.3,8.4,OTVORY.zahrada],'eps',d);}
   des(['',2.56,8.5,-.79,-.60,8.4,11.75,[[3.06,3.86,9.48,11.18],[5.18,7.58,9.48,11.18]]],'eps');des(['',0,2.56,-.78,-.60,8.4,12.7,[[.54,1.84,8.4,9.41],[.54,1.84,10.84,12.40]]],'eps');des(['',2.42,8.5,.22,.41,11.86,13.8,[[3.12,3.92,11.86,13.8],[5.23,7.63,11.86,13.8]]],'eps');for(const [a,b] of VIKYRE)des(['',a,b,.22,.41,14.04,14.2],'eps');
   des(['',0,8.5,9.70,9.89,8.4,15,[[.37,2.01,9.61,11.18],[3.82,6.22,9.48,11.18],[6.83,7.63,9.48,11.18],[.88,3.28,12.34,14.04],[5.21,7.61,12.34,14.04]]],'eps');
   for(const [x0,x1,z,y] of [[-.19,0,-.6,9.2],[8.48,8.67,.22,11.75]]){des(['',x0,x1,1.35,9.88,9.2,15],'vatas');klin('vatas',x0,x1,z,1.35,y,z=>sikma(z)-.04,tf,...kon,'hned');}des(['',8.48,8.67,-.6,1.35,9.2,11.75],'vatas');kv('vatas',[.3,8.2,8.2,8.36,8.93,9.88],cas(K,.4),cas(K,.48),'x',...kon,'hned');}

  // ---- jeřáb a jeho rameno ----
  const JZ=-11.9,JX=4.6;
  // jednotlivá tělesa po instancích
  const G={k:new THREE.BoxGeometry(1,1,1),t:new THREE.BoxGeometry(1,1,1),v:new THREE.CylinderGeometry(.5,.5,1,mobil?16:28)},SKUP=[];for(const k in G)dnesni(THREE,G[k]);
  function material(k){const [c,r,m,o,vz,skrz]=MAT[k],M=new THREE.MeshStandardMaterial({color:c,roughness:r,metalness:m,transparent:o<1,opacity:o,depthWrite:o===1,side:k==='plachta'?THREE.DoubleSide:THREE.FrontSide});M.name='stavba_'+k;
    if(vz){const v=new THREE.Color(vz[2]);M.onBeforeCompile=s=>{s.vertexShader='varying vec3 vSt,vSn;\n'+s.vertexShader.replace('#include <project_vertex>','#include <project_vertex>\nvSt=(modelMatrix*instanceMatrix*vec4(transformed,1.)).xyz;vSn=mat3(instanceMatrix)*objectNormal;');
      s.fragmentShader='varying vec3 vSt,vSn;\n'+s.fragmentShader.replace('#include <color_fragment>',`#include <color_fragment>\n{vec3 n=abs(normalize(vSn));float u=n.x>n.z?vSt.z:vSt.x,y=n.y>.7?vSt.z:vSt.y;vec2 B=vec2(${vz[0].toFixed(3)},${vz[1].toFixed(3)});float r=floor(y/B.y);vec2 q=vec2(u+mod(r,2.)*B.x*.5,y)/B,d=min(fract(q),1.-fract(q))*B;float w=fwidth(y)+fwidth(u);float s=1.-smoothstep(.004,.004+w*1.2+.003,min(d.x,d.y));diffuseColor.rgb=mix(diffuseColor.rgb*(.94+.12*fract(sin(dot(floor(q),vec2(12.98,78.23)))*437.5)),vec3(${v.r.toFixed(3)},${v.g.toFixed(3)},${v.b.toFixed(3)}),s*.75*(1.-smoothstep(.02,.12,w)));}`);};M.customProgramCacheKey=()=>'stavba_'+k;}
    povrch(M,DRUH[k]??-1);
    return M;}
  const MM={};
  for(const [kl,L] of Object.entries(D)){const [m,typ]=kl.split('|'),M=MM[m]||(MM[m]=material(m)),o=new THREE.InstancedMesh(G[typ],M,L.length);o.name='stavba_'+m;o.frustumCulled=false;o.castShadow=!/sklo|vykop|modra|terc/.test(m);o.receiveShadow=true;o.raycast=()=>{};grp.add(o);const S={o,L,typ,m,z:null};
    if(MAT[m][5]){const q=new THREE.MeshStandardMaterial({color:MAT[m][0],emissive:MAT[m][0],emissiveIntensity:.3,roughness:.9,transparent:true,opacity:m==='vykop'?.34:.8,depthWrite:false,depthFunc:THREE.GreaterDepth});q.name='stavba_skrz_'+m;const z=new THREE.InstancedMesh(G[typ],q,L.length);z.instanceMatrix=o.instanceMatrix;z.frustumCulled=false;z.renderOrder=m==='vykop'?19:20;z.raycast=()=>{};grp.add(z);S.z=z;}
    SKUP.push(S);}
  const nul=new THREE.Matrix4().makeScale(0,0,0),M4=new THREE.Matrix4(),vp=new THREE.Vector3(),vq=new THREE.Vector3(),vx=new THREE.Vector3(),vy=new THREE.Vector3(),vz=new THREE.Vector3(),NAH=new THREE.Vector3(0,1,0);
  let nese=null;
  const box=(x0,x1,y0,y1,z0,z1)=>{if(x1-x0<1e-4||y1-y0<1e-4||z1-z0<1e-4)return nul;const e=M4.elements;e.fill(0);e[0]=x1-x0;e[5]=y1-y0;e[10]=z1-z0;e[12]=(x0+x1)/2;e[13]=(y0+y1)/2;e[14]=(z0+z1)/2;e[15]=1;return M4;};
  function prut(p,q,w,h,dy=0){vp.fromArray(p);vq.fromArray(q);vz.subVectors(vq,vp);const l=vz.length();if(l<1e-4)return nul;vz.divideScalar(l);vx.crossVectors(Math.abs(vz.y)>.98?vx.set(1,0,0):NAH,vz).normalize();if(Math.abs(vz.y)>.98)vx.set(1,0,0);vy.crossVectors(vz,vx).normalize();M4.makeBasis(vx.multiplyScalar(w),vy.multiplyScalar(h),vz.multiplyScalar(l));M4.setPosition((vp.x+vq.x)/2,(vp.y+vq.y)/2+dy,(vp.z+vq.z)/2);return M4;}
  const VYSKA=9;
  function matice(o,t,cut){if(t<o.t0||t>=o.t3)return nul;let a=o.t1>o.t0?uprav((t-o.t0)/(o.t1-o.t0),0,1):1,b=t>o.t2?uprav((t-o.t2)/Math.max(1e-6,o.t3-o.t2),0,1):0;
    if(o.b){let [x0,x1,y0,y1,z0,z1]=o.b,dy=0;
      if(a<1)switch(o.zp){case 'y':y1=y0+(y1-y0)*a;break;case 'rada':y1=Math.min(y1,y0+Math.ceil((y1-y0)*a/.25)*.25);break;case '-y':y0=y1-(y1-y0)*a;break;case 'x':x1=x0+(x1-x0)*a;break;case 'z':z1=z0+(z1-z0)*a;break;case '-z':z0=z1-(z1-z0)*a;break;
        case 'sed':dy=(1-mek(a))*.7;break;case 'pad':{const q=mek(a);dy=(1-q)*VYSKA;if(o.hl)nese=[o.hl[0],o.hl[1]+dy,o.hl[2],a];}}
      if(b>0)switch(o.zz){case 'hned':break;case 'nahoru':dy+=b*3;break;case '-z':z1=z1-(z1-z0)*b;break;case '-y':y0=y0+(y1-y0)*b;break;default:y1=y1-(y1-y0)*b;}
      y0+=dy;y1+=dy;if(y0>=cut)return nul;return box(x0,x1,y0,Math.min(y1,cut),z0,z1);}
    let p=o.p,q=o.q,dy=0;if(a<1){if(o.zp==='delka'||o.zp==='y')q=[p[0]+(q[0]-p[0])*a,p[1]+(q[1]-p[1])*a,p[2]+(q[2]-p[2])*a];else if(o.zp==='sed')dy=(1-mek(a))*1.2;}
    if(b>0&&o.zz==='nahoru')dy+=b*b*4;if(Math.min(p[1],q[1])+dy>=cut)return nul;return prut(p,q,o.w,o.h,dy);}
  // jeřáb: podvozek stojí v ulici jen v etapách, kdy se zvedá, rameno a lano sledují břemeno
  const jer=new THREE.Group();jer.name='stavba_jerab';const JM=k=>MM[k]||(MM[k]=material(k)),jd=(k,x0,x1,y0,y1,z0,z1)=>{const o=new THREE.Mesh(G.k,JM(k));o.position.set((x0+x1)/2,(y0+y1)/2,(z0+z1)/2);o.scale.set(x1-x0,y1-y0,z1-z0);o.castShadow=true;o.raycast=()=>{};jer.add(o);return o;};
  jd('jerab',-4.4,3.4,.75,1.35,-1.2,1.2);jd('jerab',2.3,4.4,.75,2.7,-1.15,1.15);jd('guma',2.6,4.42,1.75,2.45,-1.0,1.0);for(const x of [-3.6,-2.2,1.2,3.4])for(const z of [-1,1]){const o=new THREE.Mesh(G.v,JM('guma'));o.rotation.x=Math.PI/2;o.scale.set(1.05,.35,1.05);o.position.set(x,.53,z);o.castShadow=true;jer.add(o);}
  for(const x of [-3.9,2])for(const z of [-2.6,2.6]){jd('leseni',x-.12,x+.12,.75,.95,Math.min(0,z),Math.max(0,z));jd('leseni',x-.09,x+.09,.08,.85,z-.09,z+.09);jd('prkna',x-.35,x+.35,0,.08,z-.35,z+.35);}
  jd('jerab',-2.6,.2,1.35,2.6,-1,1);const ram=['jerab','jerab','leseni'].map(k=>{const o=new THREE.Mesh(G.t,JM(k));o.matrixAutoUpdate=false;o.castShadow=true;o.frustumCulled=false;o.raycast=()=>{};grp.add(o);return o;}),lano=new THREE.Mesh(G.t,JM('lano'));lano.matrixAutoUpdate=false;lano.frustumCulled=false;lano.raycast=()=>{};const hak=new THREE.Mesh(G.t,JM('jerab'));hak.matrixAutoUpdate=false;hak.frustumCulled=false;hak.raycast=()=>{};grp.add(jer,lano,hak);
  function jerab(e,t){const on=!!e.jerab&&t<e.b-(e.kryt||0);jer.visible=lano.visible=hak.visible=on;ram.forEach(o=>o.visible=on);if(!on)return;const y=jer.userData.y??(jer.userData.y=zv(JX,JZ));jer.position.set(JX,y,JZ);
    const n=nese||[4.2,17.5,0,1],f=ted_cil(n,t),b=[JX-1.2,y+2.5,JZ],top=[f[0],Math.max(23.5,f[1]+3.5),f[2]],m=(u)=>b.map((v,i)=>v+(top[i]-v)*u);
    ram[0].matrix.copy(prut(m(0),m(.42),.62,.7));ram[1].matrix.copy(prut(m(.36),m(.74),.48,.54));ram[2].matrix.copy(prut(m(.7),m(1),.34,.4));const hy=f[1]+(nese?1.4:3);lano.matrix.copy(prut([top[0],top[1],top[2]],[top[0],hy,top[2]+.001],.045,.045));hak.matrix.copy(box(top[0]-.16,top[0]+.16,hy-.25,hy+.15,top[2]-.16,top[2]+.16));
    for(const o of [...ram,lano,hak])o.matrixWorldNeedsUpdate=true;}
  let jp=null;function ted_cil(n){if(!jp||!S.hraje)jp=[n[0],n[1],n[2]];else for(let i=0;i<3;i++)jp[i]+=(n[i]-jp[i])*.16;return jp;}
  scene.add(grp);

  const S={grp,on:false,t:0,hraje:false,
    etapa(t=S.t){let i=ETAPY.findIndex(e=>t<e.b-1e-6);return i<0?ETAPY.length-1:i;},
    // nastaví celou scénu podle času; vrací true, když se změnilo, co vrhá stín
    kresli(t){const i=S.etapa(t),e=ETAPY[i],kon=t>=cas('fasada',.74);S.i=i;const cil=e.rez||99,pr=ETAPY[i-1]?.rez||99,u=uprav((t-e.a)/1.1,0,1);const cut=cil===pr?cil:cil<90?17-(17-cil)*mek(u):pr<90?(u<1?pr+(17-pr)*mek(u):99):99;
      nese=null;const f=E.fasada,g=(t-f.a)/f.s;
      // hotový dům: do zateplení se kreslí dnešní dům, potom zespodu nahoru přibývá skutečná fasáda
      S.vnitrek=!!e.vnitrek;uPred.value=g<.44?1:t<cas('konec',.16)?.4:0;stara.visible=g<.44;{const p=t<cas('ulice',.04);predek.dnes.visible=p;predek.hrube.visible=!p&&t<cas('konec',.16);}uRezS.value=g<.44||g>=.72?99:8.3+(g-.44)/.28*7.4;if(!S.vnitrek)uRez.value=uRezS.value;
      for(const s of SKUP){const L=s.L,A=s.o.instanceMatrix.array;let n=0;for(let k=0;k<L.length;k++){const o=L[k];if(kon&&o.t2>1e8)continue;const m=matice(o,t,cut);if(m===nul)continue;m.toArray(A,n*16);n++;}s.o.count=n;s.o.visible=n>0;if(s.z){s.z.count=n;s.z.visible=n>0&&(e.k==='ulice'?/U$|vykop/.test(s.m):e.k==='patky'?!/U$/.test(s.m):e.k==='sloupy'&&s.m==='zaklad');}   // zemí prosvítá jen při zakládání
        s.o.instanceMatrix.needsUpdate=true;}
      jerab(e,t);},
    zapni(on){S.on=on;grp.visible=on;if(!on){uPred.value=0;uRez.value=99;uRezS.value=99;S.hraje=S.vnitrek=false;}}};
  return S;}

// Lišta přehrávače: etapa, popis, přestávka, přehrávání, posuvník, rychlost a kamera. akce = {karta(k), konec(), vnitrek(on), kamera(c, za), hned()}
export function vytvorPrehravac({el,S,akce}){
  const I={vzad:'<path d="M17 5.500 8.500 12 17 18.500zM6.500 5.500v13"/>',vpred:'<path d="M7 5.500 15.500 12 7 18.500zM17.500 5.500v13"/>',hraj:'<path d="M8 5.500 18.500 12 8 18.500z" fill="currentColor"/>',pauza:'<path d="M8.500 6v12M15.500 6v12" stroke-width="3.200"/>',kam:'<path d="M3.500 7.500h10.500v9H3.500zM14 11l6-3v8l-6-3"/>',skl:'<path d="M4 8.500 12 4.500l8 4-8 4zM4 12.500l8 4 8-4M4 16l8 4 8-4"/>',x:'<path d="M6 6l12 12M18 6 6 18"/>'},ik=k=>`<svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.900" stroke-linecap="round" stroke-linejoin="round">${I[k]}</svg>`;
  el.innerHTML=`<div class="stH"><div><small></small><h2></h2></div><button type="button" data-s="skl" title="Skladby a podrobnosti">${ik('skl')}<em>Podrobně</em></button><button type="button" data-s="x" aria-label="Zavřít postup stavby" title="Zavřít">${ik('x')}</button></div><p></p><p class="stZ"></p>
    <div class="stO"><button type="button" data-s="vzad" aria-label="Předchozí etapa" title="Předchozí etapa">${ik('vzad')}</button><button type="button" data-s="hraj" class="hl"></button><button type="button" data-s="vpred" aria-label="Další etapa" title="Další etapa">${ik('vpred')}</button>
    <div class="stR"><i>${ETAPY.slice(1).map(e=>`<u style="left:${(e.a/CELKEM*100).toFixed(2)}%"></u>`).join('')}</i><input type="range" min="0" max="${CELKEM}" step="0.05" aria-label="Postup stavby"></div>
    <button type="button" data-s="rych" title="Rychlost přehrávání">1×</button><button type="button" data-s="kam" title="Kamera sleduje stavbu" aria-label="Kamera sleduje stavbu">${ik('kam')}</button></div>`;
  const q=s=>el.querySelector(s),r=q('input'),b=k=>q(`[data-s=${k}]`),RY=[1,2,.5];let ry=0,kam=true,pi=-1,ph=null,z=0;
  const P={hraj(on){if(on&&S.t>=CELKEM-.01)S.t=0;S.hraje=on;},skoc(i){i=uprav(i,0,ETAPY.length-1);S.t=ETAPY[i].a+.001;P.ukaz(true);},
    // překreslí scénu i texty; volá se při každé změně času
    ukaz(hned){S.kresli(S.t);if(S.i!==pi){const e=ETAPY[S.i];pi=S.i;q('small').textContent=`Etapa ${S.i+1} z ${ETAPY.length} · odhadem ${e.d}`;q('h2').textContent=e.t;q('p').textContent=e.p;const Z=q('.stZ');Z.hidden=!e.z;Z.innerHTML=e.z?`<b>Přestávka:</b> ${e.z}`:'';akce.vnitrek(!!e.vnitrek);if(kam)akce.kamera(e.c,hned?1.1:2.4);}
      if(document.activeElement!==r||S.hraje)r.value=S.t;r.setAttribute('aria-valuetext',ETAPY[S.i].t);},
    stav(){const h=S.hraje;if(h!==ph){ph=h;const B=b('hraj');B.innerHTML=ik(h?'pauza':'hraj');B.title=h?'Zastavit':'Přehrát';B.setAttribute('aria-label',B.title);}b('kam').setAttribute('aria-pressed',String(kam));},
    kamera(on){kam=on;P.stav();},tick(dt){if(S.hraje){S.t=Math.min(CELKEM,S.t+dt*RY[ry]);P.ukaz();if(S.t>=CELKEM)S.hraje=false;}P.stav();},zacni(){pi=-1;kam=true;S.t=0;P.ukaz();P.hraj(true);P.stav();}};
  el.addEventListener('click',e=>{const k=e.target.closest('button')?.dataset.s;if(!k)return;
    if(k==='x')akce.konec();else if(k==='skl')akce.karta(ETAPY[S.i].o);else if(k==='hraj')P.hraj(!S.hraje);else if(k==='vzad')P.skoc(S.t-ETAPY[S.i].a>1.5?S.i:S.i-1);else if(k==='vpred')P.skoc(S.i+1);
    else if(k==='rych'){ry=(ry+1)%3;b('rych').textContent=String(RY[ry]).replace('.',',')+'×';}else if(k==='kam'){kam=!kam;if(kam)akce.kamera(ETAPY[S.i].c,1.2);}P.stav();});
  r.addEventListener('input',()=>{z=S.hraje?1:z;S.hraje=false;S.t=+r.value;P.ukaz(true);});r.addEventListener('change',()=>{if(z){z=0;S.hraje=true;}});
  return P;}
