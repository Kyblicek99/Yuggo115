// Vypínače v místnostech. Světlo lamp je spočítané dohromady (modely/svetlo.bin), proto se místnost zhasíná maskou v hrubé mřížce:
// červená = kolik zbyde z večerního světla podle denní doby, zelená = lampa zapnutá rukou. Zhasnutá místnost má kapku světla z ulice, aby nebyla úplně černá. Ze sousední rozsvícené místnosti prosvítá trochu světla dveřmi.
const VYSKY={S:[-.4,2.3],A:[2.3,5.3],B:[5.3,8.7],C:[8.7,11.65],D:[11.65,15]};
const SKLEP={S03:['Kotelna',[[.33,3.02,2.13,4.25]]],S04:['WC ve sklepě',[[2.4,.2,3.3,1.68]]],S02:['Chodba ve sklepě',[[2.3,1.78,3.3,4.6]]],S05:['Garáž',[[3.46,.2,8.33,4.6],[4.75,4.6,8.33,8.8]]]};
// průchody bez dveří v 1. a 2. NP: chodba–pokoj do zahrady, ložnice, obývák, koupelna, WC
const PRUCHODY=[[2.83,4.42,3.71,4.72],[4.23,1.14,4.35,1.82],[4.23,3.62,4.35,4.4],[2.15,3.0,2.33,3.64],[2.85,.96,3.45,1.08]];
export function vytvorVypinace(THREE,{I,data,osvit,zmena}){
  const S=I.svetlo,M=[],V=[],W={M,V,ted:null,grp:new THREE.Group()};W.grp.name='vypinace';
  const pridej=(k,n,r)=>M.push({k,n,r,y:VYSKY[k[0]],s:0});   // s: 0 podle denní doby, 1 svítí, 2 zhasnuto
  for(const [k,m] of Object.entries(data.mistnosti)){if(k==='S02')continue;if(k==='C5'){pridej('C5','Vstupní hala',[m.r[0]]);pridej('C6','WC',[m.r[1]]);}else pridej(k,m.n,m.r);}
  for(const [k,[n,r]] of Object.entries(SKLEP))pridej(k,n,r);
  const v=(m,x,z,o=0)=>m.r.some(q=>x>q[0]-o&&x<q[2]+o&&z>q[1]-o&&z<q[3]+o);
  const kde=(x,y,z,o=0)=>M.find(m=>y>m.y[0]&&y<m.y[1]&&v(m,x,z,o));W.kde=p=>kde(p.x,p.y,p.z,.12);
  const auto=m=>m.k[0]==='S'||m.stale?S.uSvV.value.y:S.uSvV.value.z,sviti=W.sviti=m=>m.s?m.s===1:auto(m)>.3;
  // dveře mezi místnostmi: kudy prosvítá světlo a kam patří vypínač
  const dvere=[];for(const d of [...I.data.dvere,...[2.42,5.48].flatMap(y=>PRUCHODY.map(q=>({b:[q[0],y,q[1],q[2],y+2,q[3]]})))]){if(d.typ==='vrata'||d.maly||d.ven)continue;const b=d.b,X=b[3]-b[0]<b[5]-b[2],cx=(b[0]+b[3])/2,cz=(b[2]+b[5])/2,y=b[1]+1,a=X?kde(b[0]-.25,y,cz,.1):kde(cx,y,b[2]-.25,.1),c=X?kde(b[3]+.25,y,cz,.1):kde(cx,y,b[5]+.25,.1);dvere.push({a,c,x:cx,z:cz,b,X,p:d.p});}
  // maska místností na mřížce světla; stěny převezmou hodnotu nejbližší místnosti
  const G=I.mriz,[A,B,C]=G.n,NIC=255,cis=new Uint8Array(A*B*C).fill(NIC),tex=new THREE.Data3DTexture(new Uint8Array(A*B*C*2),A,B,C);
  for(let k=0;k<C;k++)for(let j=0;j<B;j++)for(let i=0;i<A;i++){const x=G.a[0]+(i+.5)*G.k,y=G.a[1]+(j+.5)*G.k,z=G.a[2]+(k+.5)*G.k;let best=NIC,bd=.24;M.forEach((m,q)=>{if(y<m.y[0]||y>m.y[1])return;for(const r of m.r){const d=Math.hypot(Math.max(0,r[0]-x,x-r[2]),Math.max(0,r[1]-z,z-r[3]));if(d<bd){bd=d;best=q;}}});cis[i+A*(j+B*k)]=best;}
  tex.format=THREE.RGFormat;tex.type=THREE.UnsignedByteType;tex.minFilter=tex.magFilter=THREE.LinearFilter;tex.unpackAlignment=1;S.uVy.value=tex;W.maska=tex.image.data;I.maska=W.maska;
  function prepocti(){const T=tex.image.data,Z=M.map(m=>m.s===1?[0,255]:m.s===2?[4,0]:[255,0]),P=M.map((m,q)=>m.s!==2?null:dvere.filter(d=>d.a===m||d.c===m).map(d=>({d,o:d.a===m?d.c:d.a})).filter(e=>!e.o||e.o.s!==2));
    for(let k=0,n=0;k<C;k++)for(let j=0;j<B;j++)for(let i=0;i<A;i++,n++){const q=cis[n];let r=255,g=0;if(q!==NIC){[r,g]=Z[q];if(P[q]&&P[q].length){const x=G.a[0]+(i+.5)*G.k,z=G.a[2]+(k+.5)*G.k;for(const {d,o} of P[q]){const s=.16*Math.exp(-Math.hypot(x-d.x,z-d.z)/1.1)*255;if(o&&o.s===1)g=Math.max(g,s);else r=Math.max(r,s);}}}T[n*2]=r;T[n*2+1]=g;}
    tex.needsUpdate=true;for(const w of V)w.kol.rotation.x=(sviti(w.m)?-1:1)*.09;W.ver=(W.ver||0)+1;zmena();}
  W.nastav=(m,s)=>{m.s=s;prepocti();};W.prepni=w=>{const m=w.m||w;W.nastav(m,sviti(m)?2:1);};W.vse=s=>{for(const m of M)m.s=s;prepocti();};W.jinak=()=>M.some(m=>m.s);
  // vypínač na zdi u kliky každých dveří: rámeček a kolébka
  const bila=new THREE.MeshStandardMaterial({name:'int_vypinac',color:0xf1efea,roughness:.35}),spara=new THREE.MeshStandardMaterial({name:'int_vypinac_s',color:0xb9b6af,roughness:.6});osvit(bila);osvit(spara);
  const ram=new THREE.BoxGeometry(.081,.081,.009).translate(0,0,.0045),sp=new THREE.BoxGeometry(.058,.058,.002).translate(0,0,.0095),kol=new THREE.BoxGeometry(.055,.055,.006).translate(0,0,.012),paprsek=new THREE.Raycaster(),mesh=[];I.obj.traverse(o=>{if(o.isMesh)mesh.push(o);});
  const volno=(p,n)=>{paprsek.set(p.clone().addScaledVector(n,.55),n.clone().negate());paprsek.far=.7;let d=9;for(const o of mesh){const h=[];THREE.Mesh.prototype.raycast.call(o,paprsek,h);for(const q of h)d=Math.min(d,q.distance);}return d;};
  const osad=(d,m,s,strana,mez)=>{const b=d.b,i=d.X?2:0,y=b[1]+1.12,cele=d.p?Math.abs(d.p[1-(d.X?0:1)]-b[i])<.12:false;
    // klika je na opačném konci než závěs
    for(const t of cele?[b[i+3]+mez,b[i]-mez]:[b[i]-mez,b[i+3]+mez]){const n=new THREE.Vector3(d.X?s:0,0,d.X?0:s),p=new THREE.Vector3(d.X?(s<0?b[0]:b[3]):t,y,d.X?t:(s<0?b[2]:b[5]));if(!v(strana||m,p.x+n.x*.3,p.z+n.z*.3,strana?-.03:.12))continue;const l=volno(p,n);if(l<.44||l>.64||V.some(w=>w.p.distanceTo(p)<(w.m===m?1.3:.1)&&Math.abs(w.p.y-p.y)<1))continue;
      p.addScaledVector(n,.55-l);const g=new THREE.Group();g.position.copy(p);g.rotation.y=Math.atan2(n.x,n.z);const k=new THREE.Mesh(kol,bila);g.add(new THREE.Mesh(ram,bila),new THREE.Mesh(sp,spara),k);W.grp.add(g);V.push({m,p,n,kol:k});return true;}return false;};
  for(const d of dvere)for(const [m,s] of [[d.a,-1],[d.c,1]])if(m)osad(d,m,s,null,.17)||osad(d,m,s,null,.10);
  // malé místnosti bez místa u dveří mají vypínač zvenku
  for(const m of M)if(!V.some(w=>w.m===m))for(const d of dvere)if(d.a===m&&d.c&&osad(d,m,1,d.c,.27)||d.c===m&&d.a&&osad(d,m,-1,d.a,.27)||(d.a===m||d.c===m)&&(osad(d,m,d.a===m?1:-1,d.a===m?d.c:d.a,.17)))break;
  W.grp.traverse(o=>{if(o.isMesh){o.raycast=()=>{};o.receiveShadow=true;}});I.obj.add(W.grp);prepocti();
  const w=new THREE.Vector3();W.pred=(p,s,vidi)=>{let best=null,bs=0;for(const e of V){w.copy(e.p).sub(p);const l=w.length();if(l>2||w.dot(e.n)>0)continue;const k=w.dot(s)/(l||1);if(k>bs&&l*Math.sqrt(1-Math.min(1,k*k))<.12&&vidi(p,e.p.x+e.n.x*.03,e.p.y,e.p.z+e.n.z*.03)){bs=k;best=e;}}return W.ted=best;};
  W.popis=e=>(sviti(e.m)?'Zhasnout':'Rozsvítit')+' ('+e.m.n.charAt(0).toLowerCase()+e.m.n.slice(1)+')';W.klic=e=>V.indexOf(e)+(sviti(e.m)?'a':'b');
  return W;}
