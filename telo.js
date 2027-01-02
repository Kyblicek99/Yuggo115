// Vlastní tělo chodce (vidí ho, když se podívá dolů) při chůzi, sezení a ležení. Podklad: modely/clovek.glb (zdroje/scripts/clovek.py).
// Kamera se tělem nikdy nehýbe, tělo se řídí podle ní. Hlava se z vlastního pohledu nekreslí, v zrcadle a ve stínu ale je:
// vrstva 1 = tělo bez hlavy pro kameru chodce, vrstva 2 = celá postava pro zrcadla.
export function vytvorTelo(THREE,{gltf,osvit,jenDen,klid=false}){
  const o=gltf.scene,grp=new THREE.Group(),mix=new THREE.AnimationMixer(o),K={},A={},W={postoj:1,chuze:0,beh:0};grp.name='vlastni_telo';grp.visible=false;grp.add(o);
  const mw={},X=new THREE.Vector3(1,0,0),clamp=(v,a,b)=>Math.min(b,Math.max(a,v)),uhel=a=>Math.atan2(Math.sin(a),Math.cos(a));
  const S=[],V=[],D=[];let vnitrni=null,stin=null;
  o.traverse(q=>{if(q.isBone)K[q.name.replace(/^k_/,'')]=q;if(q.isSkinnedMesh)S.push(q);});
  // tělo bez hlavy: trojúhelníky, které drží hlavní měrou kost hlavy, se vynechají
  // a otvor v límci se uzavře barvou trička, ať se dovnitř nedá nahlédnout
  const bezHlavy=(g,sk)=>{const hl=[sk.bones.indexOf(K.head),sk.bones.indexOf(K.neck01)],J=g.attributes.skinIndex,w=g.attributes.skinWeight,P=g.attributes.position,I=g.index,n=[],pryc=i=>{let s=0;for(let k=0;k<4;k++)if(hl.includes(J.getComponent(i,k)))s+=w.getComponent(i,k);return s>.5;};
    const id=new Map(),kl=i=>{const k=[P.getX(i),P.getY(i),P.getZ(i)].map(v=>Math.round(v*2e4)).join();if(!id.has(k))id.set(k,i);return id.get(k);},hr=new Map(),ven=new Set();
    for(let i=0;i<I.count;i+=3){const a=I.getX(i),b=I.getX(i+1),c=I.getX(i+2),x=[kl(a),kl(b),kl(c)];if(pryc(a)&&pryc(b)&&pryc(c)){for(let k=0;k<3;k++)ven.add(x[(k+1)%3]+'_'+x[k]);continue;}n.push(a,b,c);for(let k=0;k<3;k++)hr.set(x[k]+'_'+x[(k+1)%3],[x[k],x[(k+1)%3]]);}
    const dal=new Map();for(const e of ven)if(hr.has(e)){const [a,b]=hr.get(e);dal.set(b,a);}
    const smy=[];while(dal.size){const z=dal.keys().next().value,L=[z];let q=z;while(dal.has(q)){const d=dal.get(q);dal.delete(q);q=d;if(q===z)break;L.push(q);}if(L.length>7)smy.push(L);}
    const r=new THREE.BufferGeometry(),pr=smy.reduce((s,L)=>s+L.length+1,0),N=P.count,U=g.attributes.uv;let tri=0,tb=1e9;   // vzorek trička: vrchol uprostřed hrudi
    const bb=new THREE.Box3().setFromBufferAttribute(P),st=bb.getCenter(new THREE.Vector3()),vy=bb.max.y-bb.min.y;for(let i=0;i<N;i++){const d=Math.abs(P.getX(i)-st.x)+Math.abs(P.getY(i)-(bb.min.y+vy*.70))+(bb.max.z-P.getZ(i))*.3;if(d<tb){tb=d;tri=i;}}
    for(const k in g.attributes){const A=g.attributes[k],s=A.itemSize,o=new (k==='skinIndex'?Uint16Array:Float32Array)((N+pr)*s);for(let i=0;i<N;i++)for(let j=0;j<s;j++)o[i*s+j]=A.getComponent(i,j);let e=N;
      for(const L of smy){const m=new Array(s).fill(0);for(const i of L){for(let j=0;j<s;j++){const v=k==='uv'?U.getComponent(tri,j):k==='normal'?[0,1,0][j]:A.getComponent(i,j);o[e*s+j]=v;m[j]+=v/L.length;}e++;}
        for(let j=0;j<s;j++)o[e*s+j]=k==='skinIndex'||k==='skinWeight'?A.getComponent(L[0],j):m[j];e++;}
      r.setAttribute(k,new THREE.BufferAttribute(o,s));}
    let e=N;for(const L of smy){for(let i=0;i<L.length;i++)n.push(e+i,e+(i+1)%L.length,e+L.length);e+=L.length+1;}
    r.setIndex(n);r.boundingSphere=new THREE.Sphere(new THREE.Vector3(),1e4);r.userData.smycky=smy.map(L=>L.length);return r;};
  // těsně u očí (límec, klíční kosti) se tělo nekreslí, jinak by zakrývalo výhled
  const uBl={value:.02};
  const blizko=m=>{const f=m.onBeforeCompile,k=m.customProgramCacheKey();m.onBeforeCompile=(s,r)=>{if(f)f.call(m,s,r);s.fragmentShader=s.fragmentShader.replace('#include <clipping_planes_fragment>','#include <clipping_planes_fragment>\nif(dot(vViewPosition,vViewPosition)<uBl)discard;');s.uniforms.uBl=uBl;s.fragmentShader='uniform float uBl;\n'+s.fragmentShader;};m.customProgramCacheKey=()=>k+'blizko';};
  for(const q of S){const vl=/vlasy/.test(q.name+(q.material.name||'')),ven=q.material;ven.side=THREE.FrontSide;const dum=ven.clone();ven.emissive.set(0xffffff);ven.emissiveMap=ven.map;ven.emissiveIntensity=.05;if(jenDen)jenDen(ven);dum.name='vlastni_telo_dum';osvit(dum);blizko(ven);blizko(dum);q.name='clovek_telo';
    const dej=(m,v)=>{m.frustumCulled=false;m.castShadow=false;m.receiveShadow=true;m.raycast=()=>{};m.layers.set(v);V.push([m,ven,dum]);};
    if(!vl){const b=new THREE.SkinnedMesh(bezHlavy(q.geometry,q.skeleton),ven);b.name='clovek_telo';b.bind(q.skeleton,q.bindMatrix);b.position.copy(q.position);b.quaternion.copy(q.quaternion);b.scale.copy(q.scale);q.parent.add(b);dej(b,1);}
    dej(q,2);}
  for(const a of gltf.animations){const c=A[a.name]=mix.clipAction(a);c.play();c.setEffectiveWeight(a.name==='postoj'?1:0);}
  const RY=o.userData.rychlosti||{},R=RY.chuze||.986,RB=RY.beh||3.66,kost=Object.values(K),ulo=kost.map(b=>b.quaternion.clone()),kor=K.root.position.clone(),korA=kor.clone(),poza=new Map(),smer0={};
  for(const [b,c] of [['upperleg01','lowerleg01'],['lowerleg01','foot'],['upperarm01','lowerarm01'],['lowerarm01','lowerarm02'],['lowerarm02','wrist']])for(const s of 'LR')smer0[b+'_'+s]=K[c+'_'+s].position.clone().normalize();
  const PORADI=[];K.root.traverse(b=>{if(b.isBone)PORADI.push(b);});
  // póza: natočení kostí v osách těla (x vlevo, y nahoru, z dopředu); co chybí, drží s nadřazenou kostí
  const nakl=u=>new THREE.Quaternion().setFromAxisAngle(X,u);
  function sloz(P){const G=new Map(),inv=new THREE.Quaternion();poza.clear();for(const b of PORADI){const n=b.name.replace(/^k_/,''),r=b===K.root?null:G.get(b.parent),g=P[n]||(r?r.clone():new THREE.Quaternion());G.set(b,g);poza.set(b,r?inv.copy(r).invert().multiply(g).clone():g.clone());}}
  const miri=(P,n,x,y,z,trup)=>{const v=new THREE.Vector3(x,y,z).normalize();P[n]=new THREE.Quaternion().setFromUnitVectors(smer0[n],v);if(trup)P[n].premultiply(trup);};
  const STEH=.415,LYTKO=.445;
  // noha: kyčel → kotník dopředu dz a dolů dy, koleno nahoře (dvě kosti v jedné svislé rovině)
  function noha(P,s,dy,dz,x,chod){const l=clamp(Math.hypot(dy,dz),.25,STEH+LYTKO-.004),sm=Math.atan2(dz,dy),a=Math.acos(clamp((STEH*STEH+l*l-LYTKO*LYTKO)/(2*STEH*l),-1,1)),u=sm+a,ky=STEH*Math.cos(u),kz=STEH*Math.sin(u),zn=s==='L'?1:-1;
    miri(P,'upperleg01_'+s,x*zn,-Math.cos(u),Math.sin(u));miri(P,'lowerleg01_'+s,x*.2*zn,-(l*Math.cos(sm)-ky),l*Math.sin(sm)-kz);P['foot_'+s]=new THREE.Quaternion().setFromEuler(new THREE.Euler(chod,zn*.12,0,'YXZ'));}
  // na barové židli: chodidla na příčce, předloktí opřená o desku ostrůvku (#337)
  function pozaBar(me){const P={},t=nakl(.05);P.root=nakl(-.03);P.spine05=nakl(0);P.spine03=t;P.spine01=t.clone();P.neck01=nakl(.02);P.head=nakl(0);noha(P,'L',.455/me,.25/me,.12,0);noha(P,'R',.455/me,.23/me,.12,0);
    for(const [s,z] of [['L',1],['R',-1]]){miri(P,'upperarm01_'+s,.16*z,-.72,.68);miri(P,'lowerarm01_'+s,-.34*z,-.02,.94);miri(P,'lowerarm02_'+s,-.42*z,-.05,.90);}sloz(P);}
  function pozaSed(vk){const P={},t=nakl(-.09);P.root=nakl(-.06);P.spine05=nakl(-.10);P.spine03=t;P.spine01=t.clone();P.neck01=nakl(.02);P.head=nakl(0);const dy=clamp(vk-.09,.2,.62);
    noha(P,'L',dy,clamp(.62-dy*.45,.30,.50),.10,0);noha(P,'R',dy,clamp(.58-dy*.45,.26,.46),.12,0);
    for(const [s,z] of [['L',1],['R',-1]]){miri(P,'upperarm01_'+s,.12*z,-.95,.22);miri(P,'lowerarm01_'+s,-.16*z,-.30,.93);miri(P,'lowerarm02_'+s,-.20*z,-.22,.95);}sloz(P);}
  // vleže: beta = sklon trupu od vodorovné, dy = o kolik je pata níž než kyčel
  function pozaLeh(beta,dy){const P={},t=nakl(beta-Math.PI/2),k=nakl(beta+.10-Math.PI/2),h=nakl(beta+.42-Math.PI/2);P.root=t;P.spine03=t.clone();P.spine01=k;P.neck01=h;P.head=nakl(beta+.6-Math.PI/2);
    const dz=beta>.6?.70:.845;noha(P,'L',dy,dz,.10,-1.05);noha(P,'R',dy,dz-.01,.12,-.98);   // ve vaně pokrčená kolena, vana je kratší než lůžko
    for(const [s,z] of [['L',1],['R',-1]]){miri(P,'upperarm01_'+s,.42*z,-.88,-.10,k);miri(P,'lowerarm01_'+s,-.62*z,-.50,.58,k);miri(P,'lowerarm02_'+s,-.80*z,-.42,.40,k);}sloz(P);}
  // přikrčení přes právě hranou animaci: pánev dolů a dozadu, trup se nakloní, kolena se dopočítají tak, aby chodidla zůstala na svém místě
  const qS=new THREE.Quaternion(),qR=new THREE.Quaternion(),qW=new THREE.Quaternion(),a0=new THREE.Vector3(),a1=new THREE.Vector3(),a2=new THREE.Vector3(),a3=new THREE.Vector3(),a4=new THREE.Vector3(),vp=new THREE.Vector3(),osa=new THREE.Vector3();
  const otoc=(b,q)=>{b.getWorldQuaternion(qW).premultiply(q);b.parent.getWorldQuaternion(qR).invert();b.quaternion.copy(qR.multiply(qW));b.updateMatrixWorld(true);};
  function prikrc(k,me,sm){const N={};vp.set(Math.sin(sm),0,Math.cos(sm));osa.set(Math.cos(sm),0,-Math.sin(sm));
    for(const s of 'LR'){const f=K['foot_'+s];N[s]={p:new THREE.Vector3().setFromMatrixPosition(f.matrixWorld),q:f.getWorldQuaternion(new THREE.Quaternion())};}
    const r=K.root,pr=r.parent;a0.setFromMatrixPosition(r.matrixWorld);a0.y-=.40*me*k;a0.addScaledVector(vp,-.10*me*k);r.position.copy(pr.worldToLocal(a0));r.updateMatrixWorld(true);
    for(const [b,u] of [['spine05',.16],['spine03',.20],['spine01',.16],['neck01',-.22],['head',-.25]])if(K[b])otoc(K[b],qS.setFromAxisAngle(osa,u*k));
    for(const s of 'LR'){const st=K['upperleg01_'+s],ly=K['lowerleg01_'+s],fo=K['foot_'+s],C=N[s].p;a1.setFromMatrixPosition(st.matrixWorld);a2.setFromMatrixPosition(ly.matrixWorld);a3.setFromMatrixPosition(fo.matrixWorld);
      const A_=a1.distanceTo(a2),B_=a2.distanceTo(a3);a4.copy(C).sub(a1);const d=clamp(a4.length(),.12,A_+B_-.003);a4.normalize();const x=(A_*A_+d*d-B_*B_)/(2*A_*d),sx=Math.sqrt(Math.max(0,1-x*x));
      const ko=vp.clone().addScaledVector(osa,(s==='L'?1:-1)*.22);ko.addScaledVector(a4,-ko.dot(a4)).normalize();ko.multiplyScalar(A_*sx).addScaledVector(a4,A_*x).add(a1);
      otoc(st,qS.setFromUnitVectors(a2.sub(a1).normalize(),a4.copy(ko).sub(a1).normalize()));a3.setFromMatrixPosition(fo.matrixWorld);a2.setFromMatrixPosition(ly.matrixWorld);
      otoc(ly,qS.setFromUnitVectors(a3.sub(a2).normalize(),a4.copy(C).sub(a2).normalize()));fo.getWorldQuaternion(qW).invert();otoc(fo,qS.copy(N[s].q).multiply(qW));}}
  let h=null,kdo=null,w=0;const p0=new THREE.Vector3(),p1=new THREE.Vector3(),n0=new THREE.Vector3(),q0=new THREE.Quaternion();
  const T={grp,K,get poloha(){return w;},
    // stín na zahradě umí kreslit postavy.js
    pridejStin(f){stin=f(S.find(q=>!/vlasy/.test(q.material.name)),o);},
    /* u: cam, yaw (pohled), oko (výška očí nad nohama), v (rychlost, Vector3), uvnitr, vyska (cm), zem (výška podlahy), den,
          sed: null | {m (místo ze sezeni.js), k (0–1 přechod)} */
    tick(dt,u){grp.visible=true;const me=u.vyska/175,cil=uhel(u.yaw+Math.PI),rych=Math.hypot(u.v.x,u.v.z);if(h===null)h=cil;
      if(u.uvnitr!==vnitrni){vnitrni=u.uvnitr;for(const [m,a,b] of V)m.material=vnitrni?b:a;}
      // na místě se trup natočí až za větším pootočením hlavy, v chůzi jde vždy za pohledem
      const d=uhel(cil-h);if(rych>.15)T.toci=true;else if(Math.abs(d)>.75)T.toci=true;else if(Math.abs(d)<.03)T.toci=false;if(T.toci)h+=d*(1-Math.exp(-dt*(rych>.15?9:4.5)));if(Math.abs(uhel(cil-h))>1.1)h=cil-Math.sign(d)*1.1;
      const jde=clamp(rych/(R*me*.55),0,1),bezi=A.beh?clamp((rych/me-2.05)/.7,0,1)*(1-(u.drep||0)):0;for(const n in W){const c=n==='beh'?jde*bezi:n==='chuze'?jde*(1-bezi):1-jde;W[n]+=(c-W[n])*Math.min(1,dt*8);if(A[n])A[n].setEffectiveWeight(W[n]);}
      const vpred=(u.v.x*Math.sin(h)+u.v.z*Math.cos(h))<-.05?-1:1;if(A.chuze)A.chuze.setEffectiveTimeScale(vpred*clamp(rych/(R*me),.5,2.3));if(A.beh)A.beh.setEffectiveTimeScale(vpred*clamp(rych/(RB*me),.6,1.5));if(A.postoj)A.postoj.setEffectiveTimeScale(.6);
      kost.forEach((b,i)=>b.quaternion.copy(ulo[i]));K.root.position.copy(korA);mix.update(klid?0:dt);kost.forEach((b,i)=>ulo[i].copy(b.quaternion));korA.copy(K.root.position);
      const s=u.sed;w=s?s.k:0;const van=s&&s.m.leh&&s.m.leh.beta>.6;uBl.value=van?.02+.0016*w:s&&s.m.druh!=='leh'?.02+.0116*w:s?.02+.0476*w:.02;if(s&&kdo!==s.m){kdo=s.m;const m=s.m;if(m.druh==='leh'&&m.leh)pozaLeh(m.leh.beta,m.leh.kyc.y-m.leh.pata);else if(m.bz!=null)pozaBar(me);else pozaSed(clamp((m.p.y+.07-u.zem)/me,.3,.95));}if(!s)kdo=null;
      if(w>0){for(const b of PORADI)b.quaternion.slerp(poza.get(b),w);K.root.position.lerp(kor,w);}
      o.scale.setScalar(me);grp.rotation.y=h;
      // ve stoje: krk pod očima a kousek za nimi, nohy na podlaze
      p0.set(u.cam.x,u.cam.y-u.oko,u.cam.z);let hy=h;
      if(w>0){const m=s.m,hs=Math.atan2(m.dir.x,m.dir.z);hy=h+uhel(hs-h)*w;grp.rotation.y=hy;}
      grp.position.set(0,0,0);grp.updateMatrixWorld(true);if(u.drep>.01&&!w)prikrc(u.drep,me,hy);n0.setFromMatrixPosition(K.neck01.matrixWorld);p0.x-=n0.x+Math.sin(hy)*.11*me;p0.z-=n0.z+Math.cos(hy)*.11*me;
      if(w>0){const m=s.m;n0.setFromMatrixPosition(K.root.matrixWorld);if(m.druh==='leh'&&m.leh)p1.set(m.leh.kyc.x+m.dir.x*.12*me,m.leh.kyc.y-.10*me,m.leh.kyc.z+m.dir.z*.12*me);else{const q=m.ps||m.p;p1.set(q.x-m.dir.x*.13*me,m.p.y+.055*me,q.z-m.dir.z*.13*me);}p1.sub(n0);p0.lerp(p1,w);}
      grp.position.copy(p0);if(w>=1)h=hy;
      if(stin){const y=u.cam.y-u.oko;stin.misto(p0.x,y,p0.z);stin.tick(u.uvnitr||w>0||!u.stin?0:u.den,1.6);}},
    schovej(){grp.visible=false;h=null;kdo=null;w=0;}};
  return T;}
