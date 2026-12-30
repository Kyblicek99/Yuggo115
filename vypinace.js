// Osvětlení místností (návrh svítidel je v zdroje/interier/lampy.py, přehled v modely/osvetleni.json). Světla v místnosti tvoří dvě skupiny: hlavní a náladové lampy, každá se dá stmívat. Ve skutečnosti je to nastavení chytrých žárovek, ne zapojení elektřiny.
// Světlo skupin je spočítané předem pro celý dům (modely/svetlo.bin), místnosti ho jen zeslabují maskou v hrubé mřížce: červená a zelená = hlavní a náladové podle večera, modrá a alfa = totéž bez ohledu na denní dobu.
// Zhasnutá místnost dostane trochu světla dveřmi z rozsvícené sousední.
const VYSKY={S:[-.4,2.3],A:[2.3,5.3],B:[5.3,8.7],C:[8.7,11.65],D:[11.65,15]};
// scény: [hlavní, náladové]; v místnosti s jedinou skupinou platí třetí číslo
export const SCENY=[['plne','Plné světlo',[1,1,1]],['vecer','Večerní pohoda',[0,.28,.14]],['noc','Noční orientace',[0,.14,.12]],['tma','Zhasnuto',[0,0,0]]];
const BEZ_OKEN=/^(S[^0]|C6|D5)/;   // tady se svítí i ve dne
// průchody bez dveří v 1. a 2. NP: chodba–pokoj do zahrady, ložnice, obývák, koupelna, WC
const PRUCHODY=[[2.83,4.42,3.71,4.72],[4.23,1.14,4.35,1.82],[4.23,3.62,4.35,4.4],[2.15,3.0,2.33,3.64],[2.85,.96,3.45,1.08]],UNIK=.1;
export function vytvorVypinace(THREE,{I,data,zmena}){
  const S=I.svetlo,M=[],W={M,ted:null};
  for(const [k,m] of Object.entries(data))M.push({k,n:m.n,r:m.r,d:m,y:VYSKY[k[0]],s:null,na:m.sv.some(q=>q[1]===2),hl:m.sv.some(q=>q[1]===1)});   // s: null podle denní doby, jinak [hlavní, náladové]
  // schodiště bez vlastního svítidla osvětlují lampy o patro výš, proto s nimi sdílí i nastavení
  for(const m of M)if(!m.d.sv.length){const o=M.find(q=>q.k===({S:'A',A:'B',B:'C',C:'D'})[m.k[0]]+m.k.slice(1)&&q.d.sv.length);if(o){m.za=o;m.na=o.na;m.hl=o.hl;Object.defineProperty(m,'s',{get:()=>o.s,set:s=>{o.s=s;}});}}
  const v=(m,x,z,o=0)=>m.r.some(q=>x>q[0]-o&&x<q[2]+o&&z>q[1]-o&&z<q[3]+o),kde=(x,y,z,o=0)=>M.find(m=>y>m.y[0]&&y<m.y[1]&&v(m,x,z,o));W.kde=p=>kde(p.x,p.y,p.z,.12);
  const SC=Object.fromEntries(SCENY.map(q=>[q[0],q[2]])),scena=(m,k)=>[m.na?SC[k][0]:SC[k][2],m.na?SC[k][1]:0],vzdy=m=>BEZ_OKEN.test(m.k),samo=m=>vzdy(m)?[m.na?.6:1,1]:scena(m,'vecer');
  // kolik právě svítí skupiny místnosti (0 až 1)
  const mira=W.mira=m=>m.s||samo(m).map(q=>vzdy(m)?q:q*S.uSvV.value.z),sviti=W.sviti=m=>Math.max(...mira(m))>.1;
  W.jakaScena=m=>m.s?SCENY.find(q=>scena(m,q[0]).every((c,i)=>Math.abs(c-m.s[i])<.01))?.[0]||'vlastni':'samo';
  // odhad osvětlenosti z výpočtu: typická a nejvyšší hodnota na pracovní výšce (u chodeb na podlaze)
  W.luxy=m=>{const [h,n]=mira(m);return [m.d.hl*h+m.d.na*n,Math.max(m.d.hlmax*h+m.d.na*n,m.d.hl*h+m.d.namax*n)];};
  // dveře mezi místnostmi: kudy prosvítá světlo
  const dvere=[];for(const d of [...I.data.dvere,...[2.42,5.48].flatMap(y=>PRUCHODY.map(q=>({b:[q[0],y,q[1],q[2],y+2,q[3]]})))]){if(d.typ==='vrata'||d.maly||d.ven)continue;const b=d.b,X=b[3]-b[0]<b[5]-b[2],cx=(b[0]+b[3])/2,cz=(b[2]+b[5])/2,y=b[1]+1,a=X?kde(b[0]-.25,y,cz,.1):kde(cx,y,b[2]-.25,.1),c=X?kde(b[3]+.25,y,cz,.1):kde(cx,y,b[5]+.25,.1);dvere.push({a,c,x:cx,z:cz});}
  // maska místností na mřížce světla; stěny převezmou hodnotu nejbližší místnosti
  const G=I.mriz,[A,B,C]=G.n,NIC=255,cis=new Uint8Array(A*B*C).fill(NIC),tex=new THREE.Data3DTexture(new Uint8Array(A*B*C*4),A,B,C);
  for(let k=0;k<C;k++)for(let j=0;j<B;j++)for(let i=0;i<A;i++){const x=G.a[0]+(i+.5)*G.k,y=G.a[1]+(j+.5)*G.k,z=G.a[2]+(k+.5)*G.k;let best=NIC,bd=.24;M.forEach((m,q)=>{if(y<m.y[0]||y>m.y[1])return;for(const r of m.r){const d=Math.hypot(Math.max(0,r[0]-x,x-r[2]),Math.max(0,r[1]-z,z-r[3]));if(d<bd){bd=d;best=q;}}});cis[i+A*(j+B*k)]=best;}
  tex.format=THREE.RGBAFormat;tex.type=THREE.UnsignedByteType;tex.minFilter=tex.magFilter=THREE.LinearFilter;tex.unpackAlignment=1;S.uVy.value=tex;I.maska=tex.image.data;
  const hod=m=>{const q=m.s||samo(m),a=q.map(c=>Math.round(c*255));return m.s||vzdy(m)?[0,0,...a]:[...a,0,0];};
  function prepocti(){const T=tex.image.data,Z=M.map(hod),P=M.map(m=>!m.s||Math.max(...m.s)>.1?null:dvere.filter(d=>(d.a===m||d.c===m)&&d.a!==d.c).map(d=>({d,o:d.a===m?d.c:d.a})).filter(e=>e.o&&(!e.o.s||Math.max(...e.o.s)>.1)).map(e=>({d:e.d,h:hod(e.o)})));
    for(let k=0,n=0;k<C;k++)for(let j=0;j<B;j++)for(let i=0;i<A;i++,n+=4){const q=cis[n>>2],h=q===NIC?[128,255,0,0]:Z[q];for(let c=0;c<4;c++)T[n+c]=h[c];
      if(q!==NIC&&P[q]&&P[q].length){const x=G.a[0]+(i+.5)*G.k,z=G.a[2]+(k+.5)*G.k;for(const e of P[q]){const s=UNIK*Math.exp(-Math.hypot(x-e.d.x,z-e.d.z)/1.1);for(let c=0;c<4;c++)T[n+c]=Math.max(T[n+c],s*e.h[c]);}}}
    tex.needsUpdate=true;W.ver=(W.ver||0)+1;zmena();}
  W.nastav=(m,s)=>{m.s=s;prepocti();};W.scena=(m,k)=>W.nastav(m,k==='samo'?null:scena(m,k));
  W.prepniMistnost=m=>W.scena(m,sviti(m)?'tma':S.uSvV.value.z>.5?'vecer':'plne');
  W.vse=(k,L=M)=>{for(const m of L)if(!m.za||L===M)m.s=k==='samo'?null:scena(m,k);prepocti();};W.maji=(L,k)=>L.length>0&&L.every(m=>m.za||(k==='samo'?!m.s:!!m.s&&scena(m,k).every((c,i)=>Math.abs(c-m.s[i])<.01)));W.jinak=()=>M.some(m=>m.s);
  prepocti();
  // lampy: trojúhelníky svítidel a stínidel rozdělené na kusy. Kliknutí na lampu rozsvítí nebo zhasne její skupinu v místnosti (#297).
  const L=[];{const K=.09,bun=new Map(),tri=[],q=new THREE.Vector3();I.obj.traverse(o=>{if(!o.isMesh||!/^int_(svetlo|stinidlo)(_h)?$/.test(o.material.name))return;o.updateWorldMatrix(true,false);const P=o.geometry.attributes.position,x=o.geometry.index,n=x?x.count:P.count,h=+/_h$/.test(o.material.name),lv=/^lv0~/.test(o.name);
      for(let i=0;i<n;i+=3){const t=[0,1,2].map(j=>new THREE.Vector3().fromBufferAttribute(P,x?x.getX(i+j):i+j).applyMatrix4(o.matrixWorld)),e=tri.push(t)-1,m=new THREE.Box3().setFromPoints(t);t.h=h;t.lv=lv;
        for(let u=Math.floor(m.min.x/K);u<=Math.floor(m.max.x/K);u++)for(let v=Math.floor(m.min.y/K);v<=Math.floor(m.max.y/K);v++)for(let w=Math.floor(m.min.z/K);w<=Math.floor(m.max.z/K);w++){const k=h+','+u+','+v+','+w;bun.has(k)?bun.get(k).push(e):bun.set(k,[e]);}}});
    const rod=tri.map((_,i)=>i),kor=i=>{while(rod[i]!==i)i=rod[i]=rod[rod[i]];return i;};for(const l of bun.values())for(const e of l)rod[kor(e)]=kor(l[0]);
    const kus=new Map();tri.forEach((t,i)=>{const k=kor(i);if(!kus.has(k))kus.set(k,{b:new THREE.Box3(),h:t.h,lv:t.lv});for(const v of t)kus.get(k).b.expandByPoint(v);});
    for(const {b,h,lv} of kus.values()){const c=b.getCenter(new THREE.Vector3()),m=kde(c.x,c.y,c.z,.12)||kde(c.x,c.y-.3,c.z,.12);if(!m)continue;const v=b.getSize(q);L.push({m,c,h,lv,b:b.clone().expandByScalar(Math.max(.03,.09-Math.max(v.x,v.z)/2))});}}
  W.L=L;const ry=new THREE.Ray(),za=new THREE.Vector3(),w=new THREE.Vector3();
  W.pred=(p,s,vidi)=>{let best=null,bd=4;ry.origin.copy(p);ry.direction.copy(s);for(const e of L){if(Math.abs(e.c.y-p.y)>2.6||w.copy(e.c).sub(p).lengthSq()>25||!ry.intersectBox(e.lv&&I.strom&&I.stromB||e.b,za))continue;const d=za.distanceTo(p);if(d>=bd)continue;
      w.copy(za).addScaledVector(s,-.06);if(!vidi(p,w.x,w.y,w.z))continue;bd=d;best=e;}return W.ted=best;};
  const svitiSk=e=>mira(e.m)[e.h?0:1]>.1;
  W.prepni=e=>{const s=[...mira(e.m)],i=e.h?0:1;s[i]=svitiSk(e)?0:1;W.nastav(e.m,s.map(q=>q<.02?0:q));};
  W.popis=e=>(svitiSk(e)?'Zhasnout ':'Rozsvítit ')+(e.lv&&I.strom?'stromeček a lampy':e.h?'hlavní světlo':'lampy')+' ('+e.m.n.charAt(0).toLowerCase()+e.m.n.slice(1)+')';W.klic=e=>L.indexOf(e)+(svitiSk(e)?'a':'b');
  return W;}
