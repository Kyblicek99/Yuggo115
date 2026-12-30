// Dveře a vrata: otevřou se kliknutím, když je chodec blízko a dívá se na ně. Popis dveří je v extras modelu interiéru (zdroje/interier/dvere.py).
// Dveře ven kreslí i model domu. Dokud jsou zavřené a kamera je venku, platí ten; jinak se v jeho otvoru nic nekreslí a ukáže se křídlo odsud.
export function vytvorDvere(THREE,{uni,priZmene}){
  const DIL=.465,D=[],grp=new THREE.Group(),I={D,grp,uvnitr:false,vnitrni:true,ted:null};grp.name='dvere';const v=new THREE.Vector3();
  I.nacti=(popis,dily)=>{popis.forEach((d,i)=>{const g=new THREE.Group(),f=new THREE.Group();const o={...d,g,f,t:0,cil:0,ven:d.ven||null,vr:[],obsah:[]};const px=d.p?d.p[0]:0,pz=d.p?d.p[1]:0;g.position.set(px,0,pz);
      for(const m of dily){const pevny=m.name.startsWith('dp'+i+'~'),ob=m.name.startsWith('do'+i+'~');if(!pevny&&!ob&&!m.name.startsWith('dv'+i+'~'))continue;if(ob||d.jen&&pevny)o.obsah.push(m);m.updateMatrixWorld(true);const G=m.geometry.clone();
        for(const k of ['position','normal']){const a=G.attributes[k];if(!a)continue;const f32=new Float32Array(a.count*3);for(let j=0;j<a.count;j++){v.fromBufferAttribute(a,j);if(k==='position')v.applyMatrix4(m.matrixWorld);else v.transformDirection(m.matrixWorld);f32.set([v.x-(k==='position'&&!pevny?px:0),v.y,v.z-(k==='position'&&!pevny?pz:0)],j*3);}G.setAttribute(k,new THREE.BufferAttribute(f32,3));}
        G.boundingBox=G.boundingSphere=null;G.computeBoundingBox();G.computeBoundingSphere();G.boundsTree=null;m.geometry=G;m.matrixAutoUpdate=true;m.matrix.identity();m.position.set(0,0,0);m.quaternion.identity();m.scale.set(1,1,1);m.castShadow=m.material.name!=='int_sklo';if(d.ven&&I.sklo&&m.material.name==='int_sklo')m.material=I.sklo;m.receiveShadow=true;(pevny?f:g).add(m);if(o.obsah.includes(m)){m.visible=false;m.castShadow=false;}
        if(d.typ==='vrata'&&!pevny){m.frustumCulled=false;G.userData={bvhQ:1};const P=G.attributes.position.array.slice(),n=P.length/3,K=new Uint8Array(n),x=G.index;for(let i=0,l=x?x.count:n;i<l;i+=3){const t=[0,1,2].map(j=>x?x.getX(i+j):i+j),k=Math.max(0,Math.min(3,Math.floor((P[t[0]*3+1]+P[t[1]*3+1]+P[t[2]*3+1])/3/DIL)));for(const j of t)K[j]=k;}o.vr.push([G,P,K]);}}
      grp.add(g,f);const b=d.b;o.stred=new THREE.Vector3((b[0]+b[3])/2,(b[1]+b[4])/2,(b[2]+b[5])/2);o.osa=b[3]-b[0]<b[5]-b[2]?0:2;D.push(o);poloha(o);});otvory();};
  // sekční vrata (#273): čtyři tuhé díly spojené panty. Panty jedou po svislé dráze nahoru, obloukem 50 cm pod strop a dál dovnitř, horní kladka má vlastní dráhu od překladu.
  function draha(s,H,R){const L=R*Math.PI/2;if(s<H)return [s,0];if(s<H+L){const a=(s-H)/R;return [H+R*Math.sin(a),R-R*Math.cos(a)];}return [H+R,R+s-H-L];}
  function panty(s){const J=[draha(s,1.47,.50)];for(let k=1;k<5;k++){const f=q=>k<4?draha(q,1.47,.50):draha(q,1.86,.11),p=J[k-1];let a=s,b=s+DIL*1.8;for(let i=0;i<26;i++){const m=(a+b)/2,q=f(m);if(Math.hypot(q[0]-p[0],q[1]-p[1])<DIL)a=m;else b=m;}J.push(f(b));s=b;}return J;}
  // na = zásuvka, se kterou se díl vozí; rameno = [z, y, úhel, od, do]: díl visí na rovnoběžných ramenech a zvedá se po oblouku (kráječ v šuplíku)
  function poloha(o){poloz(o);const r=D[o.na],p=o.g.position;if(o.rameno){const [z,y,w,a,b]=o.rameno,u=Math.max(0,Math.min(1,(o.t-a)/(b-a))),q=w*u*u*(3-2*u),c=Math.cos(q),s=Math.sin(q);p.y+=y*c-z*s-y;p.z+=y*s+z*c-z;}
      if(r){const e=r.t*r.t*(3-2*r.t);p.x+=r.posun[0]*e;p.y+=r.posun[1]*e;p.z+=r.posun[2]*e;for(const m of o.obsah)m.visible=r.t>0;}else if(o.maly)for(const q of D)if(q.na!==undefined&&D[q.na]===o)poloha(q);}
  function poloz(o){for(const m of o.obsah)m.visible=o.t>0;const t=o.t,e=t*t*(3-2*t);if(o.typ==='kridlo')o.g.rotation.y=(e-o.t0)*o.a;else if(o.typ==='posuv'){const f=(a,b)=>{const u=Math.max(0,Math.min(1,(t-a)/(b-a)));return u*u*(3-2*u);},k=o.faze?f(...o.faze):e,q=o.preklop;let x=0,y=0;
      if(q&&q[5]==='x'){const w=q[2]*f(q[3],q[4]),c=Math.cos(w),s=Math.sin(w);o.g.rotation.x=w;y=q[1]-c*q[1]+s*q[0];o.g.position.set(o.posun[0]*k,o.posun[1]*k+y,o.posun[2]*k+q[0]-s*q[1]-c*q[0]);return;}   // křídlo sušáku: osa podél x, q[0] = z
      if(q){const w=q[2]*f(q[3],q[4]),c=Math.cos(w),s=Math.sin(w);o.g.rotation.z=w;x=q[0]-c*q[0]+s*q[1];y=q[1]-s*q[0]-c*q[1];}   // překlopení kolem vodorovné osy: čelo přihrádky a přední půlka žehlicího prkna
      o.g.position.set(o.posun[0]*k+x,o.posun[1]*k+y,o.posun[2]*k);}
    else{const J=panty(e*2.03),z0=o.b[2]+.015;for(const [G,P,K] of o.vr){const A=G.attributes.position,a=A.array;for(let i=0;i<a.length;i+=3){const k=K[i/3],p=J[k],q=J[k+1],u=(q[0]-p[0])/DIL,w=(q[1]-p[1])/DIL,s=P[i+1]-k*DIL,d=P[i+2]-z0;a[i+1]=p[0]+u*s-w*d;a[i+2]=z0+p[1]+w*s+u*d;}A.needsUpdate=true;G.computeVertexNormals();}}}
  // dveře mimo dům (kůlnička), jejich díly drží kulna.js
  I.pridej=o=>{const b=o.b;Object.assign(o,{venku:true,ven:null,vr:[],obsah:[],f:new THREE.Group(),t:0,cil:0});o.stred=new THREE.Vector3((b[0]+b[3])/2,(b[1]+b[4])/2,(b[2]+b[5])/2);o.osa=b[3]-b[0]<b[5]-b[2]?0:2;D.push(o);poloha(o);return D.length-1;};
  const aktivni=o=>o.t>0||I.uvnitr;
  // Při pohledu zvenku otevřenými dveřmi se v místnosti za nimi nekreslí vnitřní stěny z modelu domu, nahradí je stěny interiéru (dup_*).
  // výřezy končí pod šikmou střechou, jinak by zmizel plech a byla by vidět omítka (#211)
  const PROSTOR=[[/Vchod/,[.10,-.02,-.30,2.30,13.30,4.7]],[/Garáž/,[3.3,-.02,.153,8.42,2.15,8.84]],[/zahradu/,[3.3,-.02,.153,8.42,2.15,8.84]]];
  const mistnost=o=>{const P=PROSTOR.find(p=>p[0].test(o.n));return P?P[1]:[2.3,o.b[1]-.05,o.b[1]>11?.6:.25,8.42,Math.min(o.b[1]+2.85,14.25),8.42];};
  function box(n,b){uni.uOtA.value[n].fromArray(b);uni.uOtB.value[n].fromArray(b,3);}
  let S=null;I.interier=s=>{S=s;};
  function otvory(){let n=0;const M=new Set();for(const o of D){if(o.venku)continue;const on=o.ven?aktivni(o):I.vnitrni;o.g.visible=o.f.visible=on;if(o.ven&&on){box(n++,o.ven);if(!I.uvnitr)M.add(mistnost(o));}}for(const b of M)if(n<uni.uOtA.value.length)box(n++,b);uni.uOtN.value=grp.visible?n:0;if(S){S.uMiN.value=I.uvnitr?-1:n;for(let i=0;i<n;i++){S.uMiA.value[i].copy(uni.uOtA.value[i]);S.uMiB.value[i].copy(uni.uOtB.value[i]);}}}
  I.otvory=otvory;I.jeUvnitr=on=>{if(on!==I.uvnitr){I.uvnitr=on;otvory();}};
  I.vOtvoru=(x,y,z)=>D.some(o=>o.ven&&x>o.ven[0]&&x<o.ven[3]&&y>o.ven[1]+.02&&y<o.ven[4]&&z>o.ven[2]&&z<o.ven[5]);
  I.venOtevreno=()=>D.some(o=>o.ven&&(o.t>0||o.cil>0));
  I.otevreno=()=>D.some(o=>o.cil>0&&!o.maly&&!o.venku);
  // co je schované za dvířky (šuplíky mrazáku, koše myčky), se zasune dřív, než se dvířka zavřou
  const vnitr=o=>D.filter(q=>q.za!==undefined&&D[q.za]===o);
  I.prepni=o=>{o.cil=o.cil?0:1;for(const i of [].concat(o.par??[]))if(D[i])D[i].cil=o.cil;if(o.cil)for(const i of o.nebo??[])for(const j of [i,...[].concat(D[i]?.par??[])])if(D[j])D[j].cil=0;if(!o.cil&&o.maly)for(const q of vnitr(o))q.cil=0;};I.zavriMale=()=>{for(const o of D)if(o.maly)o.cil=0;};I.maleOtevrene=()=>D.some(o=>o.maly&&o.cil>0);I.vse=on=>D.forEach(o=>{if(!o.maly&&!o.venku)o.cil=on?1:0;});I.hned=on=>{I.vse(on);D.forEach(o=>{o.t=o.cil;poloha(o);});otvory();};
  I.tick=dt=>{let z=false,ven=false;for(const o of D){if(o.t===o.cil||o.cil<o.t&&o.maly&&vnitr(o).some(q=>q.t>.02))continue;const s=dt/(o.cas||(o.typ==='vrata'?3.2:.95));o.t=o.cil>o.t?Math.min(o.cil,o.t+s):Math.max(o.cil,o.t-s);poloha(o);z=true;if(o.t===o.cil&&(o.ven||o.venku))ven=true;}if(z){otvory();if(ven)priZmene();}return z;};
  // zavřené křídlo a pevný světlík vedle něj zastaví chůzi
  I.naraz=(x,y,z,dx,dz,len)=>{const luzko=o=>{const X=o.b[3]+o.posun[0],zkus=(t,n)=>{if(t>=0&&t<=len&&(!best||t<best.distance))best={distance:t,face:{normal:new THREE.Vector3(n[0],0,n[1])}};};   // rozložený gauč: dovnitř lůžka se nedá vejít, ven ano
      if(dx<-1e-6){const t=(X-x)/dx,c=z+dz*t;if(c>o.b[2]&&c<o.b[5])zkus(t,[1,0]);}for(const [w,s] of [[o.b[2],1],[o.b[5],-1]])if(dz*s>1e-6){const t=(w-z)/dz,c=x+dx*t;if(c>o.b[0]&&c<X)zkus(t,[0,-s]);}};let best=null;for(const o of D){if(o.gauc){if(o.sl&&o.t>.5&&y>o.b[1]-.3&&y<o.b[1]+.8)luzko(o);continue;}if(y>o.b[4]||y<o.b[1]-.3)continue;const p=o.osa===0?x:z,q=o.osa===0?z:x,dp=o.osa===0?dx:dz,dq=o.osa===0?dz:dx,w=(o.osa===0?o.b[0]+o.b[3]:o.b[2]+o.b[5])/2;if(Math.abs(dp)<1e-6)continue;const t=(w-p)/dp;if(t<0||t>len)continue;const c=q+dq*t,i=o.osa===0?2:0,vk=c>o.b[i]-.05&&c<o.b[i+3]+.05,vp=o.ven&&o.f.children.length&&c>o.ven[i]&&c<o.ven[i+3];
      if(vk&&o.t<.7||vp&&!vk)if(!best||t<best.distance)best={distance:t,face:{normal:new THREE.Vector3(o.osa===0?-Math.sign(dp):0,0,o.osa===0?0:-Math.sign(dp))}};}return best;};
  // první zavřené dveře mezi dvěma body: přes ně se nedá sedat, pouštět voda ani rozsvěcet (#251)
  const _m0=new THREE.Vector3(),_mr=new THREE.Ray(),_mb=new THREE.Box3(),_mh=new THREE.Vector3();
  I.mezi=(p,x,y,z,krom)=>{const l=_m0.set(x,y,z).sub(p).length();if(l<1e-3)return null;_mr.origin.copy(p);_mr.direction.copy(_m0).divideScalar(l);let best=null,bd=l-.02;for(const o of D){if(o===krom||o.gauc||o.maly||o.t>=.7||!o.g.visible)continue;const b=o.b;_mb.min.set(b[0]-.02,b[1],b[2]-.02);_mb.max.set(b[3]+.02,b[4],b[5]+.02);if(_mb.containsPoint(p)||!_mr.intersectBox(_mb,_mh))continue;const d=_mh.distanceTo(p);if(d<bd){bd=d;best=o;}}return best;};
  // jemná bílá záře po obvodu dveří, které kliknutí otevře; je součástí křídla, takže se otáčí a posouvá s ním
  const zm=new THREE.ShaderMaterial({name:'dvere_zare',transparent:true,depthWrite:false,side:THREE.DoubleSide,toneMapped:false,uniforms:{s:{value:0},t:{value:0},r:{value:new THREE.Vector2(1,2)}},
    vertexShader:'varying vec2 q;uniform vec2 r;void main(){q=(uv-.5)*r;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
    fragmentShader:'varying vec2 q;uniform vec2 r;uniform float s,t;void main(){vec2 d=abs(q)-r*.5+.05;float e=length(max(d,0.))+min(max(d.x,d.y),0.);float a=e>0.?exp(-e*55.)*smoothstep(.05,.03,e):exp(e*16.);gl_FragColor=vec4(vec3(1.),s*.2*(.045+a*(.36+.05*sin(t*2.6)))*(e>.049?0.:1.));}'});
  const zg=new THREE.PlaneGeometry(1,1),Z=[0,1].map(()=>{const m=new THREE.Mesh(zg,zm);m.name='dvere_zare';m.renderOrder=6;m.raycast=()=>{};m.castShadow=m.receiveShadow=false;m.visible=false;return m;});let zk=null;
  I.zare=Z;I.zareTick=(dt,o)=>{const u=zm.uniforms,cil=o&&!o.gauc&&(!zk||zk===o)?1:0;u.t.value+=dt;u.s.value+=(cil-u.s.value)*(1-Math.exp(-dt*(cil?11:14)));const vid=u.s.value>.015;if(!vid&&zk&&zk!==o)zk=null;for(const m of Z)m.visible=vid;if(!o||o.gauc||zk)return;zk=o;
    _mb.makeEmpty();if(o.typ==='vrata'){_mb.min.fromArray(o.b);_mb.max.fromArray(o.b,3);}else for(const m of o.g.children){const q=m.geometry&&m.geometry.boundingBox;if(q&&!Z.includes(m)&&!o.obsah.includes(m)&&q.max.y-q.min.y>(o.b[4]-o.b[1])*.6)_mb.union(q);}if(_mb.isEmpty())return;   // jen křídlo bez kliky
    const c=_mb.getCenter(_m0),r=_mb.getSize(_mh),X=r.x<r.z,w=(X?r.z:r.x)+.1,h=r.y+.1,th=(X?r.x:r.z)/2+.006;u.r.value.set(w,h);
    Z.forEach((m,i)=>{(o.typ==='vrata'?grp:o.g).add(m);m.position.copy(c);m.position[X?'x':'z']+=i?-th:th;m.rotation.set(0,X?Math.PI/2:0,0);m.scale.set(w,h,1);});};
  // dveře, na které paprsek opravdu míří (střed obrazu nebo kurzor): zavřené podle otvoru, otevřené podle křídla (#217)
  const _mr0=new THREE.Ray(),_b=new THREE.Box3(),_h=new THREE.Vector3(),_rc=new THREE.Raycaster();
  I.podKurzorem=(ray,vidi)=>{let best=null,bd=9;for(const o of D){if(o.skryt||!o.g.visible&&!o.ven||o.za!==undefined&&D[o.za].t<.7)continue;let d=null;const b=o.b,far=o.typ==='vrata'?3.8:2.6;
      if(o.t<.5&&o.na===undefined){_b.min.set(b[0]-.04,b[1],b[2]-.04);_b.max.set(b[3]+.04,b[4],b[5]+.04);if(ray.intersectBox(_b,_h))d=_h.distanceTo(ray.origin);}
      else if(o.typ==='vrata'){_b.min.set(b[0],b[4]-.05,b[2]-.6);_b.max.set(b[3],b[4]+.32,b[2]+2.3);if(ray.intersectBox(_b,_h))d=_h.distanceTo(ray.origin);}       // vyjetá vrata: pás nad otvorem a křídlo pod stropem
      else if(o.typ==='posuv'&&!o.maly){const e=[0,2].map(k=>o.posun[k]?.03:.12);_b.min.set(b[0]+o.posun[0]-e[0],b[1],b[2]+o.posun[2]-e[1]);_b.max.set(b[3]+o.posun[0]+e[0],b[4],b[5]+o.posun[2]+e[1]);if(ray.intersectBox(_b,_h))d=_h.distanceTo(ray.origin);}   // zasunuté dveře
      else{_rc.ray.copy(ray);_rc.far=far;for(const m of o.g.children){if(Z.includes(m))continue;const h=[];THREE.Mesh.prototype.raycast.call(m,_rc,h);for(const q of h)if(d==null||q.distance<d){d=q.distance;_h.copy(q.point);}}}
      if(d!=null&&d<far&&d<bd&&vidi(ray.origin,_h.x,_h.y,_h.z)&&!I.mezi(ray.origin,_h.x,_h.y,_h.z,o)){bd=d;best=o;}}return best;};
  I.pred=(p,s,vidi)=>{_mr0.origin.copy(p);_mr0.direction.copy(s);return I.ted=I.podKurzorem(_mr0,vidi);};
  // čelo gauče pod sedákem, u rozloženého konec lůžka: tam se kliknutím rozkládá a skládá (#246)
  I.gauc=(p,s,noha,vidi)=>{const o=D.find(o=>o.gauc&&o.sl);if(!o||Math.abs(o.b[1]-noha)>.9)return null;const b=o.b,k=o.cil?o.posun[0]:0,h=o.cil?.20:0;_rc.ray.origin.copy(p);_rc.ray.direction.copy(s);_b.min.set(b[3]+k-(o.cil?.45:.06),b[1]-.05,b[2]);_b.max.set(b[3]+k+.06,b[4]+h,b[5]);
    if(!_rc.ray.intersectBox(_b,_h)||_h.distanceTo(p)>2.2||!vidi(p,_h.x+.08,_h.y+.03,_h.z))return null;return I.ted=o;};I.gaucOn=()=>D.some(o=>o.gauc&&o.cil>0);I.gaucPrepni=()=>{const o=D.find(o=>o.gauc&&o.sl);if(o)I.prepni(o);};
  I.popis=o=>((o.sl||['Otevřít','Zavřít'])[o.cil?1:0]+' ')+(o.n==='Dveře'?'dveře':(o.n.charAt(0).toLowerCase()+o.n.slice(1)).replace(/^mikrovlnná/,'mikrovlnnou').replace(/^přihrádka/,'přihrádku').replace(/^zásuvka/,'zásuvku').replace(/^úklid$/,'skříňku s úklidem').replace(/^kosmetika$/,'skříňku s kosmetikou').replace(/^ručníky$/,'skříňku s ručníky').replace(/^vysavač$/,'skříňku s vysavačem').replace(/^skříňka nad sušičkou$/,'skříňku nad sušičkou').replace(/^robotický vysavač$/,'skříňku s robotickým vysavačem').replace(/(skříň|prač|myč|sušič)ka\b/,'$1ku').replace(/(skříň|prač|myč|sušič)ka(?= )/,'$1ku').replace('trouba','troubu').replace('lednice','lednici'));
  return I;}
