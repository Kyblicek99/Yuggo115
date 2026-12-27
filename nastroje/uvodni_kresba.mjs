// Úvodní kresba domu: pero, šrafura a akvarel. Všechno se kreslí tady v kódu podle pohledu z ulice,
// žádná fotka ani filtr. Použití: node nastroje/uvodni_kresba.mjs vystup.png   (potřebuje playwright)
// Souřadnice domu: obdélník 1500 × 2190, y dolů. Vložení do stránky popisuje dokumentace/DOKUMENTACE.md.
import {createRequire} from 'module';import fs from 'fs';
let pw;for(const p of [process.cwd()+'/x.js','/opt/node22/lib/node_modules/x.js'])try{pw=createRequire(p)('playwright');break}catch(e){}
const b=await pw.chromium.launch();const pg=await b.newPage();
const url=await pg.evaluate(()=>{
const W=2400,H=2480,OX=450,OY=170;
let s=7;const R=()=>{s=(s*1664525+1013904223)>>>0;return s/4294967296};const rr=(a,b)=>a+(b-a)*R();
// hladký šum 1D a 2D
const T=new Float32Array(65536);for(let i=0;i<65536;i++)T[i]=R();const h2=(x,y)=>T[((y&255)<<8)|(x&255)];const f=t=>t*t*(3-2*t);
const n2=(x,y)=>{const i=Math.floor(x),j=Math.floor(y),u=f(x-i),v=f(y-j);return(h2(i,j)*(1-u)+h2(i+1,j)*u)*(1-v)+(h2(i,j+1)*(1-u)+h2(i+1,j+1)*u)*v};
const fb=(x,y)=>(n2(x,y)*.55+n2(x*2.1,y*2.1)*.28+n2(x*4.3,y*4.3)*.17);
const mk=()=>{const c=document.createElement('canvas');c.width=W;c.height=H;const g=c.getContext('2d',{willReadFrequently:true});g.translate(OX,OY);return[c,g]};
const P=new Float32Array(W*H*3).fill(1);           // papír, barvy se na něj násobí jako průhledné vrstvy
const [mc,mg]=mk(),[ic,ig]=mk(),[bc,bg]=mk();
const lin=h=>[1,3,5].map(i=>Math.max(.02,parseInt(h.slice(i,i+2),16)/255));
// okraj štětce: obrys se rozdělí a rozvlní
function okraj(p,a,krok=26){const o=[],q=rr(0,200);for(let i=0;i<p.length;i++){const A=p[i],B=p[(i+1)%p.length],L=Math.hypot(B[0]-A[0],B[1]-A[1]),n=Math.max(1,Math.round(L/krok));for(let k=0;k<n;k++){const t=k/n,x=A[0]+(B[0]-A[0])*t,y=A[1]+(B[1]-A[1])*t;o.push([x+(n2(x*.03+q,y*.03)-.5)*a*2,y+(n2(x*.03,y*.03+q+50)-.5)*a*2])}}return o}
const cesta=(g,p)=>{g.beginPath();p.forEach((q,i)=>i?g.lineTo(...q):g.moveTo(...q));g.closePath()};
// akvarelová vrstva: nerovná sytost, tmavší zaschlý okraj, zrno papíru
function wash(p,barva,{d=1,a=5,okr=.55,skv=.55,mek=1.5,sv=0,zrno=.12,vyrez=null,rozp=0}={}){
  const q=okraj(p,a);mg.save();mg.setTransform(1,0,0,1,0,0);mg.clearRect(0,0,W,H);mg.restore();mg.filter=`blur(${mek}px)`;mg.fillStyle='#fff';cesta(mg,q);mg.fill();mg.filter='none';
  if(vyrez){mg.globalCompositeOperation='destination-out';vyrez(mg);mg.globalCompositeOperation='source-over'}
  let x0=1e9,y0=1e9,x1=-1e9,y1=-1e9;for(const[x,y]of q){x0=Math.min(x0,x);y0=Math.min(y0,y);x1=Math.max(x1,x);y1=Math.max(y1,y)}
  const m=40+rozp;x0=Math.max(0,Math.floor(x0+OX-m));y0=Math.max(0,Math.floor(y0+OY-m));x1=Math.min(W,Math.ceil(x1+OX+m));y1=Math.min(H,Math.ceil(y1+OY+m));const w=x1-x0,h=y1-y0;
  bg.save();bg.setTransform(1,0,0,1,0,0);bg.clearRect(0,0,W,H);bg.filter='blur(11px)';bg.drawImage(mc,0,0);bg.restore();
  const M=mg.getImageData(x0,y0,w,h).data,B=bg.getImageData(x0,y0,w,h).data,c=lin(barva).map(Math.log),sx=rr(0,99),sy=rr(0,99);
  for(let j=0;j<h;j++)for(let i=0;i<w;i++){const k=(j*w+i)*4+3,ma=M[k]/255;if(ma<.004)continue;const X=x0+i,Y=y0+j;
    const n=fb(X*.006+sx,Y*.006+sy),z=n2(X*.45,Y*.45)-.5,e=Math.max(0,1-B[k]/255)*1.6;
    let D=ma*d*(1-skv/2+skv*n*1.15+sv*(j/h-.5)+e*okr+z*zrno*2);if(rozp){D=ma*d*Math.max(0,(n-.42)*3.2)*(1+z*zrno*2)}
    if(D<=0)continue;const o=(Y*W+X)*3;P[o]*=Math.exp(c[0]*D);P[o+1]*=Math.exp(c[1]*D);P[o+2]*=Math.exp(c[2]*D)}}
const box=(x0,y0,x1,y1)=>[[x0,y0],[x1,y0],[x1,y1],[x0,y1]];
// tah perem: proměnná tloušťka, chvění, přetažené konce
ig.lineCap='round';
function pero(p,w=3,{am=1.6,al=.86,b='#2c2521',nab=1}={}){const o=[];let L=0;for(let i=1;i<p.length;i++){const A=p[i-1],B=p[i],l=Math.hypot(B[0]-A[0],B[1]-A[1]),n=Math.max(1,Math.ceil(l/7));for(let k=i>1?1:0;k<=n;k++)o.push([A[0]+(B[0]-A[0])*k/n,A[1]+(B[1]-A[1])*k/n,L+l*k/n]);L+=l}
  const q=rr(0,250),u=rr(0,250);ig.strokeStyle=b;for(let i=1;i<o.length;i++){const g=t=>[t[0]+(n2(t[2]*.012+q,3)-.5)*am*4+(n2(t[2]*.07+q,9)-.5)*am,t[1]+(n2(t[2]*.012+u,5)-.5)*am*4+(n2(t[2]*.07+u,7)-.5)*am];const t=o[i][2]/L,kon=nab?Math.min(1,.45+Math.min(t,1-t)*L/45):1;ig.globalAlpha=al*(.72+.4*n2(o[i][2]*.03+q,21));ig.lineWidth=Math.max(.5,w*kon*(.62+.75*n2(o[i][2]*.02+u,33)));ig.beginPath();ig.moveTo(...g(o[i-1]));ig.lineTo(...g(o[i]));ig.stroke()}ig.globalAlpha=1}
function cara(x0,y0,x1,y1,w=3,{pres=9,dvoj=.25,...o}={}){const L=Math.hypot(x1-x0,y1-y0)||1,u=(x1-x0)/L,v=(y1-y0)/L,a=rr(0,pres),b=rr(0,pres);pero([[x0-u*a,y0-v*a],[x1+u*b,y1+v*b]],w,o);if(R()<dvoj){const k=rr(-3,3),A=rr(0,L*.5);pero([[x0+u*A-v*k,y0+v*A+u*k],[x1-v*k,y1+u*k]],w*.55,{...o,al:.5})}}
const obd=(x0,y0,x1,y1,w,o)=>{cara(x0,y0,x1,y0,w,o);cara(x1,y0,x1,y1,w,o);cara(x1,y1,x0,y1,w,o);cara(x0,y1,x0,y0,w,o)};
function srafa(p,{uhel=-52,k=11,w=1.5,al=.5,vyn=.06,b='#2c2521'}={}){ig.save();cesta(ig,p);ig.clip();const xs=p.map(q=>q[0]),ys=p.map(q=>q[1]),cx=(Math.min(...xs)+Math.max(...xs))/2,cy=(Math.min(...ys)+Math.max(...ys))/2,L=Math.hypot(Math.max(...xs)-Math.min(...xs),Math.max(...ys)-Math.min(...ys))/2+10,a=uhel*Math.PI/180,u=Math.cos(a),v=Math.sin(a);
  for(let t=-L;t<L;t+=k*rr(.75,1.3)){if(R()<vyn)continue;const j=rr(-.04,.04),x=cx-v*t,y=cy+u*t;pero([[x-(u-j*v)*L,y-(v+j*u)*L],[x+(u-j*v)*L,y+(v+j*u)*L]],w,{am:1,al,nab:0,b})}ig.restore()}
const INK='#2c2521';
// ---------- obloha a sousedé ----------
wash([[-310,330],[-120,60],[200,0],[620,-10],[1050,-15],[1500,20],[1780,150],[1880,420],[1700,640],[1300,500],[700,560],[100,600],[-250,620]],'#8fb0c4',{d:.62,a:60,mek:46,rozp:60,zrno:.05});
wash([[-380,700],[-100,420],[60,300],[60,1500],[-200,1750],[-400,1500]],'#c9b8a0',{d:.34,a:50,mek:40,rozp:60});
wash([[1445,300],[1700,420],[1880,900],[1800,1700],[1445,1900]],'#c9b8a0',{d:.34,a:50,mek:40,rozp:60});
const S={am:2.4,al:.34};
cara(-330,262,60,260,2.4,S);cara(-300,508,60,508,1.8,S);cara(-335,508,-335,964,1.8,{...S,al:.25});cara(-380,970,60,966,2.4,S);cara(-335,508,-395,790,1.6,{...S,al:.22});cara(-360,1000,60,997,1.4,{...S,al:.22});
cara(1445,259,1800,262,2.4,S);cara(1445,934,1820,938,2.4,S);cara(1445,962,1790,965,1.4,{...S,al:.22});
for(const[x,y,w,h]of[[-245,1090,150,215],[-245,1530,150,215],[1555,1080,150,215],[1555,1520,150,215]]){obd(x,y,x+w,y+h,1.7,{...S,al:.3});cara(x+w/2,y,x+w/2,y+h,1.3,{...S,al:.25});srafa(box(x,y,x+w,y+h),{k:17,al:.17,w:1.2});cara(x-14,y+h+13,x+w+14,y+h+13,1.6,{...S,al:.28})}
srafa([[-60,966],[60,966],[60,1120],[-20,1120]],{al:.2,k:13});
// ---------- akvarel domu ----------
const PL='#7c8791',KR='#ecdcba',CI='#c2613c',SE='#b3b3b0',OK='#33404f';
// místa, kam se barva stěny nedostane: okna, stříšky, auto
const DIRY=[[220,180,618,536],[788,180,942,536],[228,612,625,899],[787,612,937,899],[218,1062,583,1303],[758,1062,984,1303],[218,1535,583,1776],[758,1535,984,1776],[1110,436,1335,699],[1107,825,1333,1139],[1107,1288,1333,1599],[182,1986,575,2150]].map(q=>box(...q)).concat([[[1107,1782],[1333,1782],[1333,1966],[1286,1966],[1286,2116],[1107,2116]],[[125,1920],[635,1920],[600,1990],[90,1986]],[[1075,1742],[1367,1742],[1345,1766],[1100,1766]]]);
const diry=g=>{g.fillStyle='#fff';for(const p of DIRY){cesta(g,okraj(p,1.5));g.fill()}},autoD=g=>{diry(g);cesta(g,cely);g.fill()};
const zrc=p=>p.map(([x,y])=>[1696-x,y]);const pul=[[848,1923],[792,1925],[762,1932],[742,1970],[724,2006],[706,2020],[697,2046],[700,2092],[712,2108]];
const obr=[...pul,[716,2142],[752,2142],[762,2110],[848,2114]];const cely=[...obr,...zrc(obr).reverse()];
const strecha=[[60,48],[620,50],[620,38],[1000,38],[1000,50],[1445,47],[1445,392],[1003,390],[1003,222],[60,222]];
wash(strecha,PL,{vyrez:diry,d:1.02,a:4,skv:.8,sv:.25});wash([[1003,60],[1440,60],[1440,385],[1003,385]],PL,{d:.18,a:7,skv:1.4});wash([[622,30],[998,30],[998,44],[622,44]],'#7d9153',{d:.9,a:3});
wash([[60,224],[1000,224],[1000,540],[60,540]],KR,{vyrez:diry,d:.62,a:4,skv:.9});wash([[60,600],[1000,600],[1000,974],[60,974]],KR,{vyrez:diry,d:.56,a:4,skv:.9});wash([[92,1040],[986,1040],[986,1462],[92,1462]],KR,{vyrez:diry,d:.6,a:4,skv:1});wash([[92,1514],[986,1514],[986,2008],[92,2008]],KR,{vyrez:autoD,d:.62,a:4,skv:1});
wash([[985,1040],[1003,1040],[1003,2140],[985,2140]],'#6d5e50',{d:.8,a:2});
wash([[1003,420],[1443,420],[1443,2140],[1285,2140],[1285,2008],[1003,2008]],CI,{vyrez:diry,d:.72,a:5,skv:1.15});
for(let i=0;i<9;i++){const x=rr(1010,1330),y=rr(460,1850),w=rr(70,190),h=rr(60,190);wash([[x,y],[Math.min(1440,x+w),y+rr(-20,20)],[Math.min(1440,x+w*.9),y+h],[x+10,y+h*.9]],R()<.5?'#a8482b':'#d98a52',{d:.3,a:22,mek:9,okr:.2,vyrez:diry})}
for(const[x0,y0,x1,y1,d]of[[60,550,1003,599,.75],[60,975,1003,1022,.8],[57,1462,990,1512,.75],[1003,392,1445,418,1.2],[100,2012,182,2140,.5],[575,2012,1000,2140,.45],[1003,2012,1108,2140,.5]])wash(box(x0,y0,x1,y1),SE,{d,a:3,skv:.8,vyrez:autoD});
wash([[125,1920],[635,1920],[600,1990],[90,1986]],SE,{d:1.05,a:3});wash([[1075,1742],[1367,1742],[1345,1766],[1100,1766]],SE,{d:1.05,a:2});
// stíny: studená vrstva přes barvu, světlo jde zprava shora
const ST='#7f7f9c',stin=(p,d=.62)=>wash(p,ST,{d,a:4,okr:.35,skv:.5});
stin([[60,1022],[1003,1022],[1003,1050],[985,1076],[92,1076],[92,1050],[60,1040]],.95);stin([[60,599],[1003,599],[1003,616],[60,616]],.6);stin([[92,1512],[986,1512],[986,1530],[92,1530]],.7);
stin([[940,224],[1003,224],[1003,540],[965,540]],.6);stin([[90,1990],[600,1990],[575,2008],[140,2050],[95,2060]],.7);stin([[1040,1766],[1110,1766],[1110,1860],[1040,1808]],.75);
stin([[630,2145],[700,2060],[740,2050],[1000,2050],[1000,2145]],.7);
// ---------- okna ----------
function okno(x0,y0,x1,y1,gx0,gy0,gx1,gy1,n,parapet){
  wash(box(x0,y0,x1,y1),SE,{d:.5,a:2,okr:.8,vyrez:g=>{g.fillStyle='#fff';g.fillRect(gx0,gy0,gx1-gx0,gy1-gy0)}});
  stin([[x0-26,y0+30],[x0,y0+10],[x0,y1],[x0-26,y1+4]],.42);if(parapet)stin([[x0-34,y1+16],[x1+4,y1+16],[x1-16,y1+40],[x0-50,y1+40]],.5);
  const w=(gx1-gx0)/n,H1=gy1-gy0,lesk=rr(.15,.4),zed=x0==1107&&y0==1782;
  const sikmo=rr(.1,.3);for(let i=0;i<=n;i++){const x=gx0+w*i;wash(box(Math.max(gx0,x-(i?8:0)),gy0,Math.min(gx1,x+(i<n?8:0)),zed&&i==n?1964:gy1),'#34343a',{d:1,a:1,mek:.8})}wash(box(gx0,gy0,gx1,gy0+8),'#34343a',{d:1,a:1,mek:.8});if(!zed)wash(box(gx0,gy1-9,gx1,gy1),'#34343a',{d:1,a:1,mek:.8});
  for(let i=0;i<n;i++){const siroko=R()<.3?0:rr(.14,.42),a=gx0+w*i+(i?7:3),e=gx0+w*(i+1)-(i<n-1?7:3);wash(box(a,gy0+4,e,gy1-4),OK,{d:.8,a:3,skv:1.1,sv:-.55,okr:.5,vyrez:g=>{if(zed){g.fillStyle='#fff';g.fillRect(1284,1966,200,200)}g.globalAlpha=.8;g.fillStyle='#fff';const X=a+(e-a)*(lesk+i*.12),k0=H1*sikmo,q=w*siroko;g.beginPath();g.moveTo(X+k0,gy0);g.lineTo(X+k0+q,gy0);g.lineTo(X+q-k0,gy1);g.lineTo(X-k0,gy1);g.fill();g.globalAlpha=1}});
    srafa(box(a,gy0,e,gy0+H1*rr(.4,.6)),{k:9,al:.5,w:1.6});if(R()<.6)srafa(box(a,gy0,a+(e-a)*.45,gy1),{k:11,al:.34,w:1.3,uhel:-60})
    if(i)for(const k of[-6,6])cara(gx0+w*i+k,gy0,gx0+w*i+k,gy1,2.4,{pres:3,dvoj:0})}
  if(zed){for(const q of[[gx0,gy0,gx1,gy0,4],[gx1,gy0,gx1,1964,4],[gx0,gy0,gx0,gy1,4],[gx0,gy1,1284,gy1,4],[x0,y0,x1,y0,2.6],[x1,y0,x1,1964,2.6],[x0,y0,x0,2142,2.6]])cara(...q.slice(0,4),q[4],{pres:3});return}
  obd(gx0,gy0,gx1,gy1,4,{pres:4,dvoj:.4});obd(x0,y0,x1,y1,2.6,{pres:9});cara(x0,y0,gx0,gy0,1.4,{pres:0,dvoj:0});cara(x1,y0,gx1,gy0,1.4,{pres:0,dvoj:0});
  if(zed)return;if(parapet){const v=typeof parapet=='number'?parapet:14;obd(x0-11,y1,x1+6,y1+v,2.6,{pres:5});cara(x0-8,y1+v+3,x1+3,y1+v+3,3.6,{pres:2})}}
okno(220,180,618,536,238,196,602,532,3);okno(788,180,942,536,806,197,926,532,1);
okno(228,612,625,885,245,626,610,881,3,1);okno(787,612,937,885,803,626,923,881,1,1);
okno(218,1062,583,1290,233,1076,570,1285,3,1);okno(758,1062,984,1290,775,1076,971,1285,2,1);
okno(218,1535,583,1762,233,1549,570,1757,3,1);okno(758,1535,984,1762,775,1549,971,1757,2,1);
okno(1110,436,1335,688,1125,449,1321,684,2,11);okno(1107,825,1333,1128,1123,839,1319,1124,2,11);okno(1107,1288,1333,1588,1123,1301,1319,1584,2,11);
// vstup a garáž
okno(1107,1782,1333,2116,1122,1796,1319,2112,2);wash([[1287,1970],[1443,1970],[1443,2140],[1287,2140]],'#b9573a',{d:.3,a:3});srafa([[1287,1972],[1330,1972],[1330,2140],[1287,2140]],{k:10,al:.3});
wash(box(182,1986,575,2148),SE,{d:.45,a:2,vyrez:g=>{g.fillStyle='#fff';g.fillRect(198,2002,364,148)}});wash(box(199,2003,561,2148),OK,{d:1.25,a:3,sv:-.5,skv:.7});
srafa(box(199,2003,561,2060),{k:8,al:.55,w:1.7});for(const y of[2038,2074,2110])cara(200,y,560,y,1.6,{pres:0,al:.5});obd(182,1986,575,2150,2.8);cara(198,2002,562,2002,4);cara(198,2002,198,2150,3.4);cara(562,2002,562,2150,3.4);
cara(125,1920,635,1920,3.6);cara(635,1920,600,1990,3);cara(600,1990,90,1986,3.6);cara(90,1986,125,1920,3);cara(122,1934,626,1934,1.8);cara(96,1976,606,1979,1.6);srafa([[122,1938],[626,1938],[602,1986],[96,1984]],{uhel:-70,k:13,al:.34});pero([[362,1940],[366,1953],[378,1958],[391,1953],[394,1940]],2.2,{am:.6});
cara(1075,1742,1367,1742,3.4);cara(1367,1742,1345,1766,2.6);cara(1345,1766,1100,1766,3.4);cara(1100,1766,1075,1742,2.6);cara(1082,1751,1360,1751,1.5);pero([[1204,1768],[1208,1779],[1219,1783],[1231,1779],[1234,1768]],2.2,{am:.6});
// ---------- střecha ----------
cara(60,47,620,50,4);cara(620,50,620,37,2.4);cara(620,37,1000,37,3);cara(1000,37,1000,50,2.4);cara(1000,50,1445,46,4);cara(60,47,60,2140>540?540:0,4);cara(1445,46,1445,392,4);cara(1003,50,1003,392,3.2);cara(60,222,220,222,3);cara(618,222,788,222,3);cara(942,222,1003,222,3);
for(const x of[150,242,337,432,527,620,716,811,906])if(1){const y=x>205&&x<632||x>770&&x<952?168:220;cara(x,50,x,y,3.2,{pres:3});cara(x+7,52,x+7,y,1.2,{pres:2,al:.55});srafa(box(x-26,56,x,y),{uhel:-78,k:9,al:.36,w:1.4})}
for(const x of[1082,1178,1274,1368]){cara(x,50,x,388,3.4,{pres:3});cara(x+7,52,x+7,388,1.3,{pres:2,al:.55});srafa(box(x-30,60,x,388),{uhel:-80,k:9,al:.27,w:1.2})}
srafa(box(1006,60,1040,388),{uhel:-80,k:8,al:.4,w:1.4});
for(const[a,e]of[[208,630],[772,952]]){wash([[a-14,152],[e+4,152],[e,180],[a,180]],'#5f6973',{d:.6,a:2});cara(a-4,172,e,172,5);cara(a,181,e-4,181,2);stin([[a-60,220],[a-8,160],[a,182],[a+8,220]],.55);cara(a,172,a-8,150,2,{pres:2});cara(a-8,150,e-14,150,1.6,{al:.5})}
cara(1003,390,1445,390,4.5);cara(1003,404,1445,404,1.8);cara(1003,418,1445,418,3);srafa(box(1003,392,1445,404),{uhel:-60,k:8,al:.45});
// ---------- římsy a hrany ----------
wash(box(60,536,1003,549),'#2f3035',{d:1,a:2});cara(60,536,1003,536,4);cara(60,549,1003,549,4.5);cara(60,599,1003,599,2.8);
cara(60,975,1003,975,2.8);cara(60,1020,1003,1020,4.2);cara(60,1008,1003,1008,1.5,{al:.6});cara(57,1462,990,1462,3);cara(57,1512,990,1512,3.8);cara(57,1462,57,1512,3);cara(990,1462,990,1512,2.4);
srafa([[60,1022],[1003,1022],[1003,1046],[985,1066],[92,1066]],{k:9,al:.5,w:1.6});srafa(box(92,1514,986,1530),{k:9,al:.4});srafa(box(985,1040,1003,2010),{k:9,al:.6,uhel:-40,w:1.6});srafa([[950,226],[1003,226],[1003,534],[968,534]],{k:10,al:.45});
cara(60,599,60,1022,4);cara(92,1046,92,1462,3.6);cara(92,1512,92,2145,3.6);cara(985,1046,985,2010,2.6);cara(1003,418,1003,2145,4);cara(1445,392,1445,2145,5.4);cara(1441,900,1442,2100,2,{al:.5});
cara(100,2010,182,2010,2.4);cara(575,2010,985,2010,2.4);cara(1003,2010,1107,2010,2.6);
// suchá omítka: pár teček a krátkých tahů
for(let i=0;i<150;i++){const x=rr(105,970),y=rr(1090,1980);pero([[x,y],[x+rr(2,9),y+rr(-1,1)]],1.3,{am:.4,al:.28})}
// ---------- cihly ----------
const vol=(x,y)=>!((x>1085&&x<1350&&((y>425&&y<706)||(y>815&&y<1146)||(y>1278&&y<1606)))||(y>1732&&x>1066&&x<1376&&y<1790)||(y>1770&&x>1095&&x<1342&&!(x>1284&&y>1966)));
for(let r=0,y=430;y<2140;y+=16,r++){for(let x=1004-(r%2)*19;x<1443;x+=38){const xa=Math.max(1007,x),xb=Math.min(1441,x+35);if(xb-xa<9||!vol(xa,y+8)||!vol(xb,y+8)||(y>2000&&x<1284))continue;const g=fb(x*.007+7,y*.005+3);
  if(R()<(g-.24)*2.3){pero([[xa,y+13],[xb,y+13]],1.6,{am:.7,al:.62,b:'#5c2716'});if(R()<.55)pero([[xb,y+2],[xb,y+13]],1.4,{am:.4,al:.5,b:'#5c2716'})}
  if(R()<.2+Math.max(0,g-.45)*.9){ig.globalAlpha=rr(.14,.4);ig.fillStyle=R()<.72?'#8a3218':'#6a3a34';cesta(ig,okraj(box(xa+1,y+2,xb-1,y+12),1.6,12));ig.fill();ig.globalAlpha=1}}}
cara(1286,1968,1445,1968,3.4);cara(1286,1968,1286,2142,3.4);cara(1280,1960,1448,1960,2);srafa([[1040,1768],[1108,1768],[1108,1850],[1040,1806]],{k:9,al:.5});
// ---------- zábradlí ----------
const Z=(a,b,c,d,w)=>cara(a,b,c,d,w,{pres:3,dvoj:0,al:.92});
Z(113,358,1001,358,5);Z(113,380,1001,380,2.4);Z(113,520,1001,520,3);Z(113,358,62,440,4);Z(113,380,62,458,2);Z(113,520,62,536,2.4);for(const x of[113,408,703,997]){Z(x,354,x,538,7);Z(x+4,356,x+4,538,3)}
for(let x=131,i=0;x<995;x+=18.4,i++){if([408,703].some(q=>Math.abs(q-x)<8))continue;Z(x,381,x,519,2.1);ig.strokeStyle=INK;ig.globalAlpha=.8;ig.lineWidth=1.7;ig.beginPath();ig.ellipse(x+rr(-1,1),369,7.4,8.4,0,.3,6.5);ig.stroke();if(i%2)pero([[x-7,506],[x-3,497],[x,504],[x+3,497],[x+7,506]],1.5,{am:.3,nab:0});ig.globalAlpha=1}
for(let i=1;i<5;i++){const t=i/5;Z(113-51*t,382+78*t,113-51*t,521+14*t,2)}
// ---------- auto ----------
wash(cely,'#7d6350',{d:.95,a:2,skv:1,sv:.3,vyrez:g=>{g.fillStyle='#fff';g.fillRect(806,2030,84,24)}});
const sklo=[[766,1942],[930,1942],[944,1976],[752,1976]];wash(sklo,OK,{d:1.05,a:1.5,sv:-.6});srafa(sklo,{k:8,al:.5});
for(const z of[p=>p,zrc]){pero(z(pul),3.8,{am:.7});pero(z([[712,2108],[714,2143],[752,2143],[760,2112]]),3.4,{am:.6});wash(z([[716,2098],[756,2106],[752,2142],[716,2142]]),'#26221f',{d:1.1,a:1});srafa(z([[712,2100],[758,2106],[753,2143],[714,2143]]),{k:6,al:.7});
  wash(z([[724,2007],[784,2008],[766,2022],[728,2026]]),'#c0281e',{d:1.1,a:1,okr:.3});pero(z([[724,2007],[784,2008],[766,2022],[728,2026],[724,2007]]),2,{am:.4});wash(z([[726,2072],[764,2074],[762,2082],[728,2082]]),'#c0281e',{d:.9,a:1});pero(z([[708,2000],[694,2004],[690,2014],[706,2020]]),2.4,{am:.4})}
pero([...sklo,sklo[0]],2.6,{am:.6});pero([[748,1988],[800,1984],[848,1983],[896,1984],[948,1988]],1.8,{am:.5});pero([[784,2010],[912,2010],[930,2024],[912,2046],[784,2046],[766,2024],[784,2010]],2,{am:.5});obd(808,2030,888,2050,1.6,{pres:2,dvoj:0});pero([[712,2090],[780,2098],[848,2100],[916,2098],[984,2090]],2.2,{am:.6});pero([[762,2114],[848,2120],[934,2114]],3.2,{am:.6});srafa([[706,2050],[740,2052],[740,2090],[704,2088]],{k:8,al:.4});srafa([[762,2114],[934,2114],[934,2145],[752,2145]],{k:7,al:.75,w:2});
srafa([[632,2146],[690,2076],[706,2076],[712,2146]],{k:8,al:.5});
// ---------- zem, plůtek, tráva ----------
for(let k=0;k<4;k++)wash([[-330+k*60,2168],[60,2152],[700,2152],[1300,2148],[1800-k*70,2112+k*5],[1690-k*90,2160+k*14],[1200,2182+k*18],[600,2190+k*20],[60,2188+k*18],[-230+k*80,2184+k*8]],'#7d6b5c',{d:.36,a:14,mek:2+k*3,skv:1.7,okr:.35});
cara(-340,2164,92,2151,4,{am:2.4});cara(92,2151,1290,2146,4.6,{am:1.8});cara(1290,2146,1800,2110,4,{am:2.4});srafa([[90,2152],[1450,2146],[1420,2184],[120,2192]],{uhel:-18,k:10,al:.34,w:1.7});
for(let i=0;i<5;i++){const x=36+i*14;cara(x,2096-i*18,x-2,2152,1.9,{pres:3})}cara(30,2100,102,2010,3);cara(30,2132,102,2060,2);wash(box(92,2110,121,2150),CI,{d:.9,a:2});obd(92,2110,121,2150,2);
for(let i=0;i<26;i++){const x=R()<.5?rr(-300,10):rr(1470,1740),y=x<100?2160-(x+400)*.02:2140-(x-1445)*.085;wash([[x,y],[x+22,y-rr(16,34)],[x+48,y]],'#7f9a55',{d:.5,a:9,mek:3});for(let k=0;k<4;k++)pero([[x+k*11,y+3],[x+k*11+rr(-7,7),y-rr(12,30)]],1.5,{am:.5,al:.5})}
// pár kapek barvy
for(const[x,y,r,c]of[[-210,130,9,PL],[-180,165,5,PL],[1636,2276,7,CI],[1662,2262,4,CI],[1710,110,6,'#8fb0c4'],[-290,2270,6,'#7f9a55']])wash(Array.from({length:12},(_,i)=>[x+r*Math.cos(i*.524),y+r*Math.sin(i*.524)]),c,{d:.6,a:1.5});
// ---------- složení: papír × barva × tuš ----------
const [oc,og]=mk();const I=ig.getImageData(0,0,W,H).data,O=og.createImageData(W,H);
for(let i=0;i<W*H;i++){const a=I[i*4+3]/255;for(let k=0;k<3;k++)O.data[i*4+k]=255*Math.min(1,P[i*3+k])*(1-a)+I[i*4+k]*a*Math.min(1,P[i*3+k]*.25+.75);O.data[i*4+3]=255}
og.putImageData(O,0,0);return oc.toDataURL('image/png')});
await b.close();fs.writeFileSync(process.argv[2]||'kresba.png',Buffer.from(url.split(',')[1],'base64'));
