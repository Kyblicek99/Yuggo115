// Osvětlení místností: lampa se rozsvítí kliknutím přímo na ni nebo v nabídce Osvětlení. Světlo lamp je spočítané dohromady (modely/svetlo.bin), proto se místnost zhasíná maskou v hrubé mřížce:
// červená = kolik zbyde z večerního světla podle denní doby, zelená = lampa zapnutá rukou. Zhasnutá místnost má kapku světla z ulice, aby nebyla úplně černá. Ze sousední rozsvícené místnosti prosvítá trochu světla dveřmi.
const VYSKY={S:[-.4,2.3],A:[2.3,5.3],B:[5.3,8.7],C:[8.7,11.65],D:[11.65,15]};
const SKLEP={S03:['Kotelna',[[.33,3.02,2.13,4.25]]],S04:['WC ve sklepě',[[2.4,.2,3.3,1.68]]],S02:['Chodba ve sklepě',[[2.3,1.78,3.3,4.6]]],S05:['Garáž',[[3.46,.2,8.33,4.6],[4.75,4.6,8.33,8.8]]]};
// průchody bez dveří v 1. a 2. NP: chodba–pokoj do zahrady, ložnice, obývák, koupelna, WC
const PRUCHODY=[[2.83,4.42,3.71,4.72],[4.23,1.14,4.35,1.82],[4.23,3.62,4.35,4.4],[2.15,3.0,2.33,3.64],[2.85,.96,3.45,1.08]];
export function vytvorVypinace(THREE,{I,data,osvit,zmena}){
  const S=I.svetlo,M=[],W={M,ted:null};
  const pridej=(k,n,r)=>M.push({k,n,r,y:VYSKY[k[0]],s:0});   // s: 0 podle denní doby, 1 svítí, 2 zhasnuto
  for(const [k,m] of Object.entries(data.mistnosti)){if(k==='S02')continue;if(k==='C5'){pridej('C5','Vstupní hala',[m.r[0]]);pridej('C6','WC',[m.r[1]]);}else pridej(k,m.n,m.r);}
  for(const [k,[n,r]] of Object.entries(SKLEP))pridej(k,n,r);
  const v=(m,x,z,o=0)=>m.r.some(q=>x>q[0]-o&&x<q[2]+o&&z>q[1]-o&&z<q[3]+o);
  const kde=(x,y,z,o=0)=>M.find(m=>y>m.y[0]&&y<m.y[1]&&v(m,x,z,o));W.kde=p=>kde(p.x,p.y,p.z,.12);
  const auto=m=>m.k[0]==='S'||m.stale?S.uSvV.value.y:S.uSvV.value.z,sviti=W.sviti=m=>m.s?m.s===1:auto(m)>.3;
  // dveře mezi místnostmi: kudy prosvítá světlo
  const dvere=[];for(const d of [...I.data.dvere,...[2.42,5.48].flatMap(y=>PRUCHODY.map(q=>({b:[q[0],y,q[1],q[2],y+2,q[3]]})))]){if(d.typ==='vrata'||d.maly||d.ven)continue;const b=d.b,X=b[3]-b[0]<b[5]-b[2],cx=(b[0]+b[3])/2,cz=(b[2]+b[5])/2,y=b[1]+1,a=X?kde(b[0]-.25,y,cz,.1):kde(cx,y,b[2]-.25,.1),c=X?kde(b[3]+.25,y,cz,.1):kde(cx,y,b[5]+.25,.1);dvere.push({a,c,x:cx,z:cz,b,X,p:d.p});}
  // maska místností na mřížce světla; stěny převezmou hodnotu nejbližší místnosti
  const G=I.mriz,[A,B,C]=G.n,NIC=255,cis=new Uint8Array(A*B*C).fill(NIC),tex=new THREE.Data3DTexture(new Uint8Array(A*B*C*2),A,B,C);
  for(let k=0;k<C;k++)for(let j=0;j<B;j++)for(let i=0;i<A;i++){const x=G.a[0]+(i+.5)*G.k,y=G.a[1]+(j+.5)*G.k,z=G.a[2]+(k+.5)*G.k;let best=NIC,bd=.24;M.forEach((m,q)=>{if(y<m.y[0]||y>m.y[1])return;for(const r of m.r){const d=Math.hypot(Math.max(0,r[0]-x,x-r[2]),Math.max(0,r[1]-z,z-r[3]));if(d<bd){bd=d;best=q;}}});cis[i+A*(j+B*k)]=best;}
  tex.format=THREE.RGFormat;tex.type=THREE.UnsignedByteType;tex.minFilter=tex.magFilter=THREE.LinearFilter;tex.unpackAlignment=1;S.uVy.value=tex;W.maska=tex.image.data;I.maska=W.maska;
  function prepocti(){const T=tex.image.data,Z=M.map(m=>m.s===1?[0,255]:m.s===2?[4,0]:[255,0]),P=M.map((m,q)=>m.s!==2?null:dvere.filter(d=>d.a===m||d.c===m).map(d=>({d,o:d.a===m?d.c:d.a})).filter(e=>!e.o||e.o.s!==2));
    for(let k=0,n=0;k<C;k++)for(let j=0;j<B;j++)for(let i=0;i<A;i++,n++){const q=cis[n];let r=255,g=0;if(q!==NIC){[r,g]=Z[q];if(P[q]&&P[q].length){const x=G.a[0]+(i+.5)*G.k,z=G.a[2]+(k+.5)*G.k;for(const {d,o} of P[q]){const s=.16*Math.exp(-Math.hypot(x-d.x,z-d.z)/1.1)*255;if(o&&o.s===1)g=Math.max(g,s);else r=Math.max(r,s);}}}T[n*2]=r;T[n*2+1]=g;}
    tex.needsUpdate=true;W.ver=(W.ver||0)+1;zmena();}
  W.nastav=(m,s)=>{m.s=s;prepocti();};W.prepni=w=>{const m=w.m||w;W.nastav(m,sviti(m)?2:1);};W.vse=s=>{for(const m of M)m.s=s;prepocti();};W.jinak=()=>M.some(m=>m.s);
  prepocti();
  // lampy: trojúhelníky svítidel a stínidel rozdělené na kusy. Kliknutí na lampu rozsvítí nebo zhasne její místnost (#297).
  const L=[];{const K=.09,bun=new Map(),tri=[],q=new THREE.Vector3();I.obj.traverse(o=>{if(!o.isMesh||!/^int_(svetlo|svetlo_s|stinidlo)$/.test(o.material.name))return;o.updateWorldMatrix(true,false);const P=o.geometry.attributes.position,x=o.geometry.index,n=x?x.count:P.count;
      for(let i=0;i<n;i+=3){const t=[0,1,2].map(j=>new THREE.Vector3().fromBufferAttribute(P,x?x.getX(i+j):i+j).applyMatrix4(o.matrixWorld)),e=tri.push(t)-1,m=new THREE.Box3().setFromPoints(t);
        for(let u=Math.floor(m.min.x/K);u<=Math.floor(m.max.x/K);u++)for(let v=Math.floor(m.min.y/K);v<=Math.floor(m.max.y/K);v++)for(let w=Math.floor(m.min.z/K);w<=Math.floor(m.max.z/K);w++){const k=u+','+v+','+w;bun.has(k)?bun.get(k).push(e):bun.set(k,[e]);}}});
    const rod=tri.map((_,i)=>i),kor=i=>{while(rod[i]!==i)i=rod[i]=rod[rod[i]];return i;};for(const l of bun.values())for(const e of l)rod[kor(e)]=kor(l[0]);
    const kus=new Map();tri.forEach((t,i)=>{const k=kor(i);if(!kus.has(k))kus.set(k,new THREE.Box3());for(const v of t)kus.get(k).expandByPoint(v);});
    for(const b of kus.values()){const c=b.getCenter(new THREE.Vector3()),m=kde(c.x,c.y,c.z,.12)||kde(c.x,c.y-.3,c.z,.12);if(!m)continue;const v=b.getSize(q);L.push({m,c,b:b.clone().expandByScalar(Math.max(.03,.09-Math.max(v.x,v.z)/2))});}}
  W.L=L;const ry=new THREE.Ray(),za=new THREE.Vector3(),w=new THREE.Vector3();
  W.pred=(p,s,vidi)=>{let best=null,bd=4;ry.origin.copy(p);ry.direction.copy(s);for(const e of L){if(Math.abs(e.c.y-p.y)>2.6||w.copy(e.c).sub(p).lengthSq()>25||!ry.intersectBox(e.b,za))continue;const d=za.distanceTo(p);if(d>=bd)continue;
      w.copy(za).addScaledVector(s,-.06);if(!vidi(p,w.x,w.y,w.z))continue;bd=d;best=e;}return W.ted=best;};
  W.popis=e=>(sviti(e.m)?'Zhasnout':'Rozsvítit')+' ('+e.m.n.charAt(0).toLowerCase()+e.m.n.slice(1)+')';W.klic=e=>L.indexOf(e)+(sviti(e.m)?'a':'b');
  return W;}
