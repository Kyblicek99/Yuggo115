// Přeparkování vlastního auta (#286): stání před domem → vycouvání do ulice → popojetí za vjezd → zacouvání k vratům nebo do garáže (majitel chce do garáže couvat). Auto jede po jedné předem spočítané trase,
// zpátky stejnou cestou opačně. Trasa je dráha středu zadní nápravy, takže přední kola se natáčejí tak, jak to opravdu vychází.
const R=4.2,NAB=1.4,ULICE=-12.5,ULICE2=-11.5,GAR=6.78,STENA=7.06,ZAC=.3,POS=3.9,GZ=2.92,ZATOC=(Math.PI/2)*R-NAB;   // poloměr středu zadní nápravy (Superb se otočí na 11,1 m), náběh volantu, střed jízdy v ulici po vycouvání a před zacouváním (předek se při couvání vytáčí k autům naproti), osa vjezdu, konečná osa v garáži (zrcátko 5 cm od stěny u souseda, řidič vystupuje do volného prostoru), začátek a délka posunu ke stěně, střed auta v garáži (předek 25 cm od vrat)
export function vytvorParkovani(THREE,{HERO,zem,vrata,auta,lide,clovek,pohyb,uvolni,zmena,klid,garaz}){
  const V3=THREE.Vector3,mez=(v,a,b)=>Math.max(a,Math.min(b,v)),hl=x=>{x=mez(x,0,1);return x*x*(3-2*x);};
  const I={kde:'stani',cil:'stani',jede:false,s:0,v:0,volant:0,x:3.713,z:-3.076,dx:0,dz:1,otoceni:0,ceka:0,stoji:''};
  let T=null,kola=null,vrOtevrel=false;
  // rozměry z modelu: středy kol a poloměr
  function rozmery(g){g.updateMatrixWorld(true);const inv=g.matrixWorld.clone().invert(),M=new THREE.Matrix4(),v=new V3(),e=[[1e9,-1e9],[1e9,-1e9]];let y0=1e9,y1=-1e9,z0=1e9,z1=-1e9;
    g.traverse(o=>{if(!o.isMesh||!/wheel_Silver/i.test(o.material.name))return;M.multiplyMatrices(inv,o.matrixWorld);const P=o.geometry.attributes.position;for(let i=0;i<P.count;i++){v.fromBufferAttribute(P,i).applyMatrix4(M);if(v.y>.8||Math.abs(v.z)<.6)continue;const k=v.x>0?0:1;e[k][0]=Math.min(e[k][0],v.x);e[k][1]=Math.max(e[k][1],v.x);y0=Math.min(y0,v.y);y1=Math.max(y1,v.y);z0=Math.min(z0,Math.abs(v.z));z1=Math.max(z1,Math.abs(v.z));}});
    return e[0][1]<e[0][0]?null:{p:(e[0][0]+e[0][1])/2,z:(e[1][0]+e[1][1])/2,y:(y0+y1)/2,r:(z0+z1)/2};}
  function trasa(){const K=kola,P=[],h=.05;let x=3.713,z=-3.076+K.z,f=Math.PI/2,s=0;const uloz=(k,d)=>P.push({s,x,z,f,k,d});   // f: směr předku, x = cos, z = sin
    const krok=(k,d)=>{uloz(k,d);const fm=f+k*d*h/2;x+=Math.cos(fm)*d*h;z+=Math.sin(fm)*d*h;f+=k*d*h;s+=h;};
    const rovne=(l,d)=>{for(let i=0,n=Math.round(l/h);i<n;i++)krok(0,d);};
    const oblouk=(zn,d)=>{for(let i=0,n=Math.round((ZATOC+2*NAB)/h);i<n;i++){const u=(i+.5)*h;krok(zn/R*mez(Math.min(u,ZATOC+2*NAB-u)/NAB,0,1),d);}f=Math.round(f/(Math.PI/2))*Math.PI/2;};
    // posun auta zatáčkou 90° je v obou osách stejný
    let a=0;{const x0=x,z0=z,f0=f;oblouk(1,-1);a=z0-z;P.length=0;s=0;x=x0;z=z0;f=f0;}
    const zlom=[];rovne(z-(ULICE+a),-1);oblouk(1,-1);zlom.push(s);const x1=x,L=9,K1=(ULICE2-ULICE)*2*Math.PI/(L*L);rovne(1.2,1);   // popojetí s mírným najetím k domu
    for(let i=0,n=Math.round(L/h);i<n;i++)krok(K1*Math.sin(2*Math.PI*(i+.5)/n),1);f=0;rovne(GAR+a-x,1);zlom.push(s);oblouk(1,-1);const kon=GAR-x;for(const p of P)if(p.s>zlom[0])p.x+=kon*hl((p.s-zlom[0])/2.5);x=GAR;
    const kam=c=>s+(c-K.z-z),sp=kam(-3.05),vr=kam(-2.95);rovne(ZAC-z,-1);   // rovně vjezdem, uvnitř plynulý posun ke stěně, zrcátka přitom projdou mezi sloupky
    const K2=(STENA-GAR)*2*Math.PI/(POS*POS);for(let i=0,n=Math.round(POS/h);i<n;i++)krok(K2*Math.sin(2*Math.PI*(i+.5)/n),-1);f=-Math.PI/2;rovne(GZ-K.z-z,-1);uloz(0,-1);T={P,h,zlom,pred:Math.round(sp/h)*h,vrata:vr,garaz:s};
    // výšky pod nápravami po trase; kde terén chybí (škvíra mezi rampou a podlahou garáže), doplní se z okolí, a vyhlazení přes poloměr kola, ať auto přes hrany nepřeskakuje
    const y=(x,z)=>x>4.9&&z>-.95?.012:zem(x,z)??NaN;for(const p of P){const c=Math.cos(p.f),q=Math.sin(p.f),L=K.p-K.z,ex=-q*.74,ez=c*.74;const pr=(a,b)=>a===a&&b===b?(a+b)/2:a===a?a:b;p.yz=pr(y(p.x+ex,p.z+ez),y(p.x-ex,p.z-ez));p.yp=pr(y(p.x+c*L+ex,p.z+q*L+ez),y(p.x+c*L-ex,p.z+q*L-ez));}
    for(const k of ['yz','yp']){let A=P.map(p=>p[k]);const zn=A.map((v,i)=>v===v?i:-1).filter(i=>i>=0);if(!zn.length)A.fill(.8);else for(let i=0,j=0;i<A.length;i++){while(j<zn.length-1&&zn[j]<i)j++;if(A[i]===A[i])continue;const b=zn[j],a=j&&b>i?zn[j-1]:b;A[i]=a===b?A[b]:A[a]+(A[b]-A[a])*(i-a)/(b-a);}
      for(let o=0;o<2;o++)A=A.map((_,i)=>{const w=Math.min(6,i,A.length-1-i);let q=0;for(let j=i-w;j<=i+w;j++)q+=A[j];return q/(2*w+1);});P.forEach((p,i)=>{p[k]=A[i];});}
    const y0=.847,d=P[0];for(const p of P){const w=1-hl(p.s/1.5);if(w<=0)break;p.w=w;}
    const oz=y0-d.yz,op=y0-d.yp;for(const p of P)if(p.w){p.yz+=oz*p.w;p.yp+=op*p.w;}}   // na stání přesně tam, kde auto stálo
  // kola jako samostatné části: stejné vrcholy, jen vlastní seznam trojúhelníků
  function rozdel(g){if(g.userData.kola)return;const K=kola,inv=(g.updateMatrixWorld(true),g.matrixWorld.clone().invert()),M=new THREE.Matrix4(),v=new V3(),W=[];g.userData.kola=W;
    for(const [i,x] of [K.p,K.z].entries())for(const z of [1,-1]){const n=new THREE.Group(),t=new THREE.Group();n.position.set(x,K.y,z*K.r);n.add(t);t.userData.st=z;g.add(n);W.push({n,t,predni:!i,z});}
    const L=[];g.traverse(o=>{if(o.isMesh)L.push(o);});for(const o of L){if(/lak|glass|leather|fabric|carpet|light|lens|plate/i.test(o.material.name))continue;M.multiplyMatrices(inv,o.matrixWorld);const G=o.geometry,P=G.attributes.position,X=G.index,n=X?X.count:P.count,tr=new Uint8Array(P.count);let neco=false;
      for(let i=0;i<P.count;i++){v.fromBufferAttribute(P,i).applyMatrix4(M);if(Math.abs(v.z)<.58||v.y>K.y*2.06)continue;const k=v.x>0?0:1;if(Math.hypot(v.x-(k?K.z:K.p),v.y-K.y)<K.y*1.02){tr[i]=1+k*2+(v.z>0?0:1);neco=true;}}
      if(!neco)continue;const D=[[],[],[],[],[]];for(let i=0;i<n;i+=3){const a=X?X.getX(i):i,b=X?X.getX(i+1):i+1,c=X?X.getX(i+2):i+2,q=tr[a]&&tr[a]===tr[b]&&tr[a]===tr[c]?tr[a]:0;D[q].push(a,b,c);}
      const cast=ix=>{const q=new THREE.BufferGeometry();for(const k in G.attributes)q.setAttribute(k,G.attributes[k]);q.setIndex(new THREE.BufferAttribute(P.count>65535?new Uint32Array(ix):new Uint16Array(ix),1));q.boundingBox=G.boundingBox;q.boundingSphere=G.boundingSphere||(G.computeBoundingSphere(),G.boundingSphere);return q;};
      const brzda=/brake/i.test(o.material.name);for(let k=1;k<5;k++)if(D[k].length){const m=new THREE.Mesh(cast(D[k]),o.material);m.name=o.name+'_kolo';m.castShadow=o.castShadow;m.receiveShadow=o.receiveShadow;m.visible=o.visible;m.layers.mask=o.layers.mask;m.renderOrder=o.renderOrder;m.userData={...o.userData,bt:null};const w=W[k-1];
        m.matrixAutoUpdate=false;m.matrix.makeTranslation(-(w.predni?K.p:K.z),-K.y,-w.z*K.r).multiply(M);(brzda?w.n:w.t).add(m);}
      if(D[0].length)o.geometry=cast(D[0]);else o.parent.remove(o);}}
  function mater(){const M=new Set();for(const g of urovne())g.traverse(o=>{if(o.isMesh&&o.material.isMeshStandardMaterial)M.add(o.material);});I.volne=[...M];}
  const urovne=()=>[HERO.hi,HERO.lo].filter(Boolean);
  const stav=s=>{const i=mez(s/T.h,0,T.P.length-1),a=Math.floor(i),b=Math.min(a+1,T.P.length-1),u=i-a,p=T.P[a],q=T.P[b],l=k=>p[k]+(q[k]-p[k])*u;return {x:l('x'),z:l('z'),f:l('f'),yz:l('yz'),yp:l('yp'),k:p.k,d:p.d};};
  function poloha(){const K=kola,L=K.p-K.z,p=stav(I.s),c=Math.cos(p.f),q=Math.sin(p.f),sk=Math.atan2(p.yp-p.yz,L);I.dx=c;I.dz=q;const st=-K.z*Math.cos(sk);I.x=p.x+c*st;I.z=p.z+q*st;I.y=p.yz-K.z*Math.sin(sk);
    for(const g of urovne()){g.position.set(I.x,I.y,I.z);g.rotation.set(0,Math.atan2(-q,c),sk,'YZX');for(const w of g.userData.kola||[]){w.n.rotation.y=w.predni?-Math.atan(Math.tan(I.volant)*L/(L-Math.tan(I.volant)*.77*w.z)):0;w.t.rotation.z=-I.otoceni;}g.updateMatrixWorld(true);}}
  // odrazy: od stání už neplatí sonda zachycená na místě, auto odráží oblohu a v garáži světlé stěny se stropními světly
  I.odrazy=(env,sila)=>{if(!I.volne)return;const t=hl((I.z+.4)/2.2),uvn=t>.55;let k=sila*(1-.6*t);if(uvn){env=garaz.env();k=garaz.jas(I.x,I.z);}for(const m of I.volne){if(m.envMap!==env){if(!m.envMap||!env)m.needsUpdate=true;m.envMap=env;}m.envMapIntensity=k;}};
  I.priprav=()=>{if(T)return true;const g=HERO.hi||HERO.lo;if(!g||!(kola=rozmery(g)))return false;trasa();pas();return true;};
  I.uroven=()=>{if(!T||I.kde==='stani'&&!I.jede)return;const g=urovne();if(g.every(q=>q.userData.kola))return;for(const q of g)if(!q.userData.kola){uvolni(q);rozdel(q);}mater();poloha();};   // podrobný model se dočetl až po přejezdu
  I.jed=kam=>{if(!I.priprav()||kam===I.cil)return false;for(const g of urovne()){uvolni(g);rozdel(g);}mater();I.cil=kam;I.jede=true;I.ceka=klid?0:.4;I.v=0;zmena();return true;};
  const cilS=()=>I.cil==='stani'?0:T[I.cil==='pred'?'pred':'garaz'];
  // obrys auta: kruhy po délce, kolem nich se zastavují ostatní auta i chodci
  I.kruhy=()=>[-1.75,-.6,.6,1.75].map(k=>[I.x+I.dx*k,I.z+I.dz*k]);
  const vzd=(x,z,p)=>{const L=-kola.z,c=Math.cos(p.f),q=Math.sin(p.f),mx=p.x+c*L,mz=p.z+q*L,u=(x-mx)*c+(z-mz)*q,w=-(x-mx)*q+(z-mz)*c;return Math.hypot(Math.max(0,Math.abs(u)-2.46),Math.max(0,Math.abs(w)-.98));};
  function prekazka(sm){const n=stav(I.s+sm*1.1),m=stav(I.s+sm*.35),c=clovek();if(c&&Math.min(vzd(c[0],c[1],n),vzd(c[0],c[1],m))<.45)return 'clovek';for(const l of lide())if(l.vid&&Math.min(vzd(l.x,l.z,n),vzd(l.x,l.z,m))<.45)return 'chodec';
    if(I.ceka2<14){const [u0,u1]=T.ulice,dal=sm>0?u0-I.s:I.s-u1;   // do ulice až po autech, která už nestihla zastavit; pak má volno
      for(const a of auta())if(a.jede&&(dal>0&&dal<1.6&&a.vZone||a.v>.3&&vzd(a.x,a.z,n)<2.2))return 'auto';}return '';}
  // pás ulice, který auto při manévru potřebuje: dokud ho má před sebou nebo v něm je, ostatní auta zastaví před ním (#314)
  function pas(){const L=kola.p-kola.z;let a=1e9,b=-1,x0=1e9,x1=-1e9;for(const p of T.P){const c=Math.cos(p.f),q=Math.sin(p.f);let v=false;for(const [u,w] of [[L+1.0,.98],[L+1.0,-.98],[-1.0,.98],[-1.0,-.98]]){const x=p.x+c*u-q*w,z=p.z+q*u+c*w;if(z<-7.4){v=true;x0=Math.min(x0,x);x1=Math.max(x1,x);}}if(v){a=Math.min(a,p.s);b=Math.max(b,p.s);}}T.ulice=[a,b];T.zona=[x0-1,x1+1,-20,-7];}
  I.zona=()=>{if(!I.jede||!T)return null;const [a,b]=T.ulice,sm=cilS()>I.s;return (sm?I.s<b:I.s>a)?T.zona:null;};
  I.ceka2=0;
  I.tick=dt=>{if(!I.jede)return false;dt=Math.min(dt,.08);const c=cilS(),sm=Math.sign(c-I.s)||1,D=vrata();
    // vrata: otevřou se včas, auto na ně počká a zavřou se, až je mimo jejich dráhu
    const zp=I.z+I.dz*2.5,zz=I.z-I.dz*2.5,skrz=I.cil==='garaz'?I.kde!=='garaz'||I.z<GZ-.05:I.z>-2.2;if(D){const blizko=T.garaz-I.s<13;if(skrz&&blizko&&!D.cil){D.cil=1;vrOtevrel=true;}}
    let vm=stav(I.s).d*sm>0?3.2:2.2;if(I.z>-1&&I.x>5)vm=1.45;let zb=Math.abs(c-I.s),Z=null;for(const q of T.zlom){const zl=(q-I.s)*sm;if(zl>1e-3&&zl<zb){zb=zl;Z=q;}}
    if(D&&D.t<.985){const kr=T.vrata;if(I.z>-2.8&&I.z<GZ-.1)D.cil=1;if(sm>0&&I.cil==='garaz'&&I.s<=kr)zb=Math.min(zb,kr-I.s);else if(sm<0&&I.z>GZ-.05||sm>0&&I.cil==='garaz'&&I.z<GZ-.1)zb=0;}
    I.stoji=prekazka(sm);if(I.stoji){vm=0;I.ceka2+=dt;}else I.ceka2=Math.max(0,I.ceka2-dt*.2);
    const k=stav(mez(I.s+sm*.02,0,T.garaz)).k,vol=Math.atan(k*(kola.p-kola.z));if(I.ceka>0){I.ceka-=dt;const p=stav(mez(I.s+sm*.4,0,T.garaz));I.volant+=mez(Math.atan(p.k*(kola.p-kola.z))-I.volant,-dt*1.6,dt*1.6);poloha();pohyb();return true;}
    const vc=Math.min(vm,Math.sqrt(2*1.1*Math.max(0,zb))+.03);I.v+=mez(vc-I.v,-3*dt,1.2*dt);let ds=Math.min(I.v*dt,zb);I.s+=ds*sm;const d=stav(I.s-sm*.01).d*sm;I.otoceni=(I.otoceni+ds*d/kola.y)%(Math.PI*2);I.volant+=mez(vol-I.volant,-dt*1.7,dt*1.7);
    if(Z!==null&&Math.abs(Z-I.s)<2e-3){I.s=Z+sm*.004;I.v=0;I.ceka=.45;}
    if(Math.abs(c-I.s)<2e-3){I.s=c;I.v=0;I.volant=I.cil==='stani'?0:I.volant;I.kde=I.cil;I.jede=false;I.stoji='';if(D&&vrOtevrel){D.cil=0;vrOtevrel=false;}zmena();}
    if(D&&vrOtevrel&&D.cil&&I.cil==='stani'&&I.z<-3.3){D.cil=0;vrOtevrel=false;}
    poloha();pohyb();return true;};
  // auto je i překážka při chůzi: nejbližší průsečík paprsku s obrysem
  I.naraz=(x,y,z,dx,dz,len)=>{if(!HERO.hi&&!HERO.lo||y>I.y0()+1.5||y<I.y0()-.6)return null;const ox=x-I.x,oz=z-I.z,p=[ox*I.dx+oz*I.dz,-ox*I.dz+oz*I.dx],r=[dx*I.dx+dz*I.dz,-dx*I.dz+dz*I.dx],h=[2.42,.93];if(Math.abs(p[0])<h[0]&&Math.abs(p[1])<h[1])return null;let a=-1e9,b=1e9,n=0;
    for(const i of [0,1]){if(Math.abs(r[i])<1e-6){if(Math.abs(p[i])>h[i])return null;continue;}let u=(-h[i]-p[i])/r[i],w=(h[i]-p[i])/r[i];if(u>w)[u,w]=[w,u];if(u>a){a=u;n=i;}b=Math.min(b,w);}if(a>b||a<0||a>len)return null;const s=-Math.sign(r[n]);return {distance:a,face:{normal:n?new V3(-I.dz*s,0,I.dx*s):new V3(I.dx*s,0,I.dz*s)}};};
  I.y0=()=>I.y??.847;
  const ry=new THREE.Ray(),bx=new THREE.Box3(new V3(-2.42,.12,-.93),new V3(2.42,1.46,.93)),za=new V3(),mi=new THREE.Matrix4();
  I.pred=(p,s,vidi)=>{const g=HERO.hi||HERO.lo;if(!g||I.jede||Math.hypot(p.x-I.x,p.z-I.z)>6.5)return null;ry.origin.copy(p);ry.direction.copy(s);ry.applyMatrix4(mi.copy(g.matrixWorld).invert());if(!ry.intersectBox(bx,za))return null;za.applyMatrix4(g.matrixWorld);return za.distanceTo(p)<3.6&&vidi(p,za.x-s.x*.1,za.y-s.y*.1,za.z-s.z*.1)?I:null;};
  I.dalsi=()=>I.kde==='stani'?'garaz':I.kde==='garaz'?'pred':'stani';I.popis=()=>({garaz:'Zacouvat s autem do garáže',pred:'Vyjet s autem před garáž',stani:'Zaparkovat auto na stání'})[I.dalsi()];I.klic=()=>I.kde;I.prepni=()=>I.jed(I.dalsi());
  I.trasa=()=>T;return I;}
