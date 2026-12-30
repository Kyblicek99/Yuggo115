// Postavy v zahradě: muž pomalu chodí po cestě, kluk a holčička si hrají na jednom trávníku a pak přeběhnou na druhý.
// Podklady: modely/clovek.glb, kluk.glb, holka.glb (zdroje/scripts/clovek.py) a modely/chuze.json (zdroje/scripts/chuze.py).
// Mapa stínů se nepřekresluje každý snímek, proto má každá postava vlastní stín promítnutý na zem (jen tam, kam svítí slunce).
// stín pohyblivé postavy nebo auta promítnutý na zem
export function stinZem(THREE,slunce){
  const M4=new THREE.Matrix4(),PL=new THREE.Vector4(),VP=new THREE.Vector4();

  // stín na zemi: vrcholy se posunou po směru slunce na rovinu země pod postavou; každý bod obrazu ztmavne jen jednou (hloubka je spočtená z roviny)
  function stinMat(u){const m=new THREE.ShadowMaterial({opacity:.6,transparent:true,depthFunc:THREE.LessDepth});
    m.onBeforeCompile=s=>{Object.assign(s.uniforms,u);
      s.vertexShader='uniform vec3 uSl,uN,uR;uniform float uZ;\n'+s.vertexShader.replace('#include <project_vertex>',`vec4 wp=modelMatrix*vec4(transformed,1.);float hh=max(0.,dot(wp.xyz-uR,uN));wp.xyz-=uSl*(hh/max(.05,dot(uSl,uN)));wp.xyz+=uN*(uZ-dot(wp.xyz-uR,uN));
        transformedNormal=(viewMatrix*vec4(uN,0.)).xyz;vec4 mvPosition=viewMatrix*wp;gl_Position=projectionMatrix*mvPosition;`).replace('#include <worldpos_vertex>','vec4 worldPosition=wp;');
      s.fragmentShader='uniform vec3 uD;\n'+s.fragmentShader.replace(/\(\s*1\.0\s*-\s*getShadowMask\(\)\s*\)/,'getShadowMask()').replace(/\}\s*$/,'  gl_FragDepth=uD.x*gl_FragCoord.x+uD.y*gl_FragCoord.y+uD.z;\n}');};
    return m;}

  function rovina(r,c,u,sm){const n=u.uN.value,p=u.uR.value;PL.set(n.x,n.y,n.z,-(n.dot(p)+u.uZ.value));M4.multiplyMatrices(c.projectionMatrix,c.matrixWorldInverse).invert().transpose();PL.applyMatrix4(M4);r.getCurrentViewport(VP); const a=-PL.x/PL.z,b=-PL.y/PL.z,d=-PL.w/PL.z;u.uD.value.set(a/VP.z,b/VP.w,.5*(d-a-b)+.5-(a*VP.x/VP.z+b*VP.y/VP.w));sm.uniformsNeedUpdate=true;}
  // hotový stín pro síť q připojený do o; plocha země se zadává bodem a normálou
  function stin(q,o,geo){const u={uSl:{value:slunce},uN:{value:new THREE.Vector3(0,1,0)},uR:{value:new THREE.Vector3()},uZ:{value:.014},uD:{value:new THREE.Vector3()}},sm=stinMat(u),s=q.isSkinnedMesh?new THREE.SkinnedMesh(q.geometry,sm):new THREE.Mesh(geo||q.geometry,sm);s.name='clovek_stin';if(q.isSkinnedMesh)s.bind(q.skeleton,q.bindMatrix);s.frustumCulled=false;s.receiveShadow=true;s.castShadow=false;s.raycast=()=>{};s.renderOrder=2;s.userData.stin=1;s.onBeforeRender=(r,_,c)=>rovina(r,c,u,sm);o.add(s);
    return {o:s,u,misto(x,y,z,n){if(n)u.uN.value.copy(n);u.uR.value.set(x,y,z);},tick(den,d,sila=.62){s.visible=den>.02&&slunce.y>.06;sm.opacity=sila*den;u.uZ.value=.02+.0012*d;}};}
  return {stinMat,rovina,stin};}
export function vytvorPostavy(THREE,{muz,kluk,holka,mapa,slunce,jenDen,klid=false,lod=null,osvit=null}){
  const grp=new THREE.Group(),dum=new THREE.Group();grp.name='postavy';dum.name='postavy_doma';dum.visible=false;
  const TRAVNIKY=[{x:3.7,z:16.2,a:1.45,b:3.1},{x:5.2,z:27.4,a:1.45,b:3.6}],MUSTEK=[4.45,21.75];
  const vyska=(x,z)=>{const M=mapa,u=Math.min(M.nx-1.001,Math.max(0,(x-M.x0)/M.krok)),v=Math.min(M.nz-1.001,Math.max(0,(z-M.z0)/M.krok)),i=u|0,j=v|0,f=u-i,g=v-j,q=(a,b)=>M.y[b*M.nx+a];
    return (q(i,j)*(1-f)+q(i+1,j)*f)*(1-g)+(q(i,j+1)*(1-f)+q(i+1,j+1)*f)*g;};
  const uhel=a=>Math.atan2(Math.sin(a),Math.cos(a)),mez=(v,a,b)=>Math.min(b,Math.max(a,v)),nah=(a,b)=>a+Math.random()*(b-a);
  const {stinMat,rovina}=stinZem(THREE,slunce);
  function postava(gltf,jm,x,z,ry){const o=gltf.scene,mix=new THREE.AnimationMixer(o),R=gltf.scene.userData.rychlosti||{},A={};
    const u={uSl:{value:slunce},uN:{value:new THREE.Vector3(0,1,0)},uR:{value:new THREE.Vector3()},uZ:{value:.014},uD:{value:new THREE.Vector3()}},sm=stinMat(u),telo=[];
    o.traverse(q=>{if(q.isMesh)telo.push(q);});
    for(const q of telo){q.name='clovek_'+jm;(o.userData.telo||(o.userData.telo=[])).push(q);q.frustumCulled=false;q.castShadow=false;q.receiveShadow=true;q.raycast=()=>{};const m=q.material;(o.userData.lat||(o.userData.lat=[])).push([q,m,m.clone()]);m.emissive.set(0xffffff);m.emissiveMap=m.map;m.emissiveIntensity=.05;jenDen(m);
      const s=new THREE.SkinnedMesh(q.geometry,sm);s.name='clovek_stin';s.bind(q.skeleton,q.bindMatrix);s.position.copy(q.position);s.quaternion.copy(q.quaternion);s.scale.copy(q.scale);s.frustumCulled=false;s.receiveShadow=true;s.castShadow=false;s.raycast=()=>{};s.renderOrder=2;s.userData.stin=1;
      s.onBeforeRender=(r,_,c)=>rovina(r,c,u,sm);
      q.parent.add(s);(o.userData.stiny||(o.userData.stiny=[])).push(s);}
    for(const a of gltf.animations){const c=A[a.name]=mix.clipAction(a);c.play();c.setEffectiveWeight(a.name==='postoj'?1:0);c.time=Math.random()*a.duration;}
    grp.add(o);
    const p={o,mix,A,R,u,sm,x,z,h:ry,v:0,w:{},akce:null,jm};for(const k in A)p.w[k]=k==='postoj'?1:0;umisti(p);mix.update(0);return p;}

  function umisti(p){if(p.doma){p.o.position.set(p.x,p.D.y,p.z);p.o.rotation.set(0,p.h,0);return;}const y=vyska(p.x,p.z);p.o.position.set(p.x,y,p.z);p.o.rotation.set(0,p.h,0);const e=.35;p.u.uN.value.set(vyska(p.x-e,p.z)-vyska(p.x+e,p.z),2*e,vyska(p.x,p.z-e)-vyska(p.x,p.z+e)).normalize();p.u.uR.value.set(p.x,y,p.z);}

  // jeden krok pohybu: otáčení k cíli, rozběh a dobrzdění, prolínání pohybů podle rychlosti
  function krok(p,dt,cil,vm,ot,pozor){let vx=0,vz=0,vc=0;
    if(cil){vx=cil[0]-p.x;vz=cil[1]-p.z;const l=Math.hypot(vx,vz)||1;vx/=l;vz/=l;vc=vm*mez(l/.5,0,1);
      for(const [qx,qz,r] of pozor){const dx=p.x-qx,dz=p.z-qz,d=Math.hypot(dx,dz)||.01;if(d<r){const k=(r-d)/r*1.8;vx+=dx/d*k-dz/d*k*.6;vz+=dz/d*k+dx/d*k*.6;}}      // vyhnout se po straně
      const dh=uhel(Math.atan2(vx,vz)-p.h);p.h+=mez(dh,-ot*dt,ot*dt);vc*=Math.max(.15,Math.cos(mez(dh,-1.5,1.5)));}
    else if(p.kam!=null){const dh=uhel(p.kam-p.h);p.h+=mez(dh,-ot*.7*dt,ot*.7*dt);}
    p.v+=mez(vc-p.v,-3.2*dt,1.9*dt);p.x+=Math.sin(p.h)*p.v*dt;p.z+=Math.cos(p.h)*p.v*dt;
    const W=p.w,ch=p.R.chuze||1,be=p.R.beh,t={};let k=mez(p.v/(ch*.45),0,1);
    const b=be?THREE.MathUtils.smoothstep(p.v,ch*1.15,be*.8):0;t.chuze=k*(1-b);t.beh=k*b;const zb=1-k;if(p.akce&&p.A[p.akce]){t[p.akce]=zb;t.postoj=0;}else t.postoj=zb;
    let sum=0;for(const n in p.A){W[n]+=((t[n]||0)-W[n])*Math.min(1,dt*7);sum+=W[n];}
    for(const n in p.A)p.A[n].setEffectiveWeight(W[n]/(sum||1));
    p.A.chuze.setEffectiveTimeScale(mez(p.v/ch,.55,1.7));if(be)p.A.beh.setEffectiveTimeScale(mez(p.v/be,.75,1.5));
    p.mix.update(dt);umisti(p);}

  // ---- muž: tam a zpět po ose cesty, občas se zastaví a rozhlédne ----
  const OSA=mapa.osa,D=[0];for(let i=1;i<OSA.length;i++)D.push(D[i-1]+Math.hypot(OSA[i][0]-OSA[i-1][0],OSA[i][1]-OSA[i-1][1]));const LK=D[D.length-1];
  const naOse=s=>{s=mez(s,0,LK);let i=1;while(i<D.length-1&&D[i]<s)i++;const f=(s-D[i-1])/(D[i]-D[i-1]);return [OSA[i-1][0]+(OSA[i][0]-OSA[i-1][0])*f,OSA[i-1][1]+(OSA[i][1]-OSA[i-1][1])*f];};
  const L=[],muzP=muz&&postava(muz,'muz',4.66,21.48,Math.PI*.93);
  const MU={s:0,smer:-1,stoj:14,zast:[0,.3*LK,.62*LK,LK]};
  if(muzP){let b=1e9;for(let i=0;i<OSA.length;i++){const d=Math.hypot(OSA[i][0]-muzP.x,OSA[i][1]-muzP.z);if(d<b){b=d;MU.s=D[i];}}L.push(muzP);}
  function muzTick(dt,pozor){const p=muzP;let deti=false;for(const q of L)if(q!==p&&!q.doma){const dx=q.x-p.x,dz=q.z-p.z,d=Math.hypot(dx,dz);if(d<1.3&&(dx*Math.sin(p.h)+dz*Math.cos(p.h))/d>.2)deti=true;}
    if(MU.stoj>0){MU.stoj-=dt;krok(p,dt,null,0,1.4,pozor);return;}
    const c=naOse(MU.s+MU.smer*.7);if(!deti){const dd=Math.hypot(c[0]-p.x,c[1]-p.z);if(dd<.95){const s0=MU.s;MU.s=mez(MU.s+MU.smer*dt*.9,0,LK);
        for(const z of MU.zast)if((s0-z)*(MU.s-z)<=0&&s0!==MU.s&&(z===0||z===LK||Math.random()<.6)){MU.stoj=nah(8,16);p.kam=p.h+(z>0&&z<LK?nah(-1.1,1.1):0);if(z===0)MU.smer=1;if(z===LK)MU.smer=-1;}}}
    krok(p,dt,deti?null:c,.82,1.5,pozor);}

  // ---- děti: honička, poskakování, přeběhnutí na druhý trávník ----
  const K=kluk&&postava(kluk,'kluk',3.4,15.4,.4),H=holka&&postava(holka,'holka',4.3,17,-2.4);
  const HR={i:0,co:'honi',t:12,kolo:0,vede:0,f:0,sm:1,cil:null,wp:[]};if(K)L.push(K);if(H)L.push(H);
  const bod=(T,f,r=1)=>[T.x+Math.cos(f)*T.a*r,T.z+Math.sin(f)*T.b*r];
  function dalsi(){const T=TRAVNIKY[HR.i];
    if(HR.co==='honi'){HR.co='skok';HR.t=nah(5,8);HR.akce=Math.random()<.5?['skok','radost']:Math.random()<.5?['radost','skok']:['skok','skok'];}
    else if(HR.co==='skok'&&++HR.kolo>=3){HR.co='prebeh';HR.kolo=0;const N=TRAVNIKY[HR.i=1-HR.i],k=HR.i?1:-1;HR.wp=[[MUSTEK[0]-.35*k,MUSTEK[1]-1.1*k],[MUSTEK[0]+.35*k,MUSTEK[1]+1.1*k],[N.x,N.z-N.b*.45*k]];K.i=H.i=0;HR.t=30;HR.ceka=.7;HR.vede=1-HR.vede;}
    else{HR.co='honi';HR.t=nah(9,15);HR.vede=1-HR.vede;HR.sm=Math.random()<.5?1:-1;const p=HR.vede?H:K;HR.f=Math.atan2((p.z-T.z)/T.b,(p.x-T.x)/T.a);}}
  function detiTick(dt,pozor){const T=TRAVNIKY[HR.i],V=HR.vede?H:K,N=HR.vede?K:H,vb=q=>q.R.beh*1.12;HR.t-=dt;if(HR.t<=0)dalsi();
    const proti=(a,b)=>Math.atan2(b.x-a.x,b.z-a.z),dal=Math.hypot(V.x-N.x,V.z-N.z);
    if(HR.co==='honi'){V.akce=N.akce=null;const w=1+.28*Math.sin(HR.f*2.3+HR.kolo*1.7);let c=bod(T,HR.f,.86*w>1?1:.86*w);if(Math.hypot(c[0]-V.x,c[1]-V.z)<1.05){HR.f+=HR.sm*dt*2.2;}
      krok(V,dt,c,vb(V)*(dal<1?1.05:.92),3.6,pozor);krok(N,dt,dal>.85?[V.x-Math.sin(V.h)*.5,V.z-Math.cos(V.h)*.5]:null,vb(N)*(HR.vede?.88:1.08),4,pozor);N.kam=proti(N,V);}
    else if(HR.co==='skok'){for(const [p,q,j] of [[K,H,0],[H,K,1]]){p.kam=proti(p,q);const bl=dal<.95;p.akce=p.v<.15?HR.akce[j]:null;krok(p,dt,bl&&!j&&HR.t>2?[p.x-(q.x-p.x),p.z-(q.z-p.z)]:null,.5,4,pozor);}}
    else{HR.ceka-=dt;let hot=0;for(const p of [V,N]){p.akce=null;const c=HR.wp[p.i];if(!c){hot++;krok(p,dt,null,0,3,pozor);continue;}if(p===N&&HR.ceka>0){krok(p,dt,null,0,3,pozor);continue;}
        const o=p===N&&p.i===2?.8:0;if(Math.hypot(c[0]+o-p.x,c[1]-p.z)<.5)p.i++;krok(p,dt,[c[0]+o,c[1]],vb(p)*(p===K?.92:1.05),3.4,pozor);}
      if(hot===2){HR.co='skok';HR.akce=['radost','skok'];HR.t=nah(4,6);HR.kolo=0;}}}

  // ---- děti doma (#338): každé ve svém pokoji ve 4. NP. Přechází mezi volnými místy, občas si poskočí a v noci spí v posteli na boku pod dekou. ----
  const DOMA={kluk:{y:11.84,cesta:[[2.8,5.25],[2.75,6.1],[1.95,6.15]],hlava:[1.0,12.485,7.72],osa:[1,0],deka:0x6f7f86},holka:{y:11.84,cesta:[[5.85,5.25],[5.7,6.05],[6.45,6.1]],hlava:[7.47,12.485,7.62],osa:[-1,0],deka:0xb58f86}};
  // deka: plát přehozený přes ležící tělo, od ramen k nohám; počátek je na lůžku pod rameny, x = podél těla
  function deka(d,L){const nx=26,nz=30,g=new THREE.PlaneGeometry(1,1,nx,nz),P=g.attributes.position,D=L+.10,S=.94;for(let j=0;j<=nz;j++)for(let i=0;i<=nx;i++){const k=j*(nx+1)+i,u=i/nx,w=(j/nz-.5)*S,t=1-.30*u,o=u>.86?1-(u-.86)/.14:1,vl=.004*Math.sin(u*19+w*7)*Math.cos(w*23-u*5);
      P.setXYZ(k,u*D,.045+.335*t*Math.sqrt(Math.max(0,o))*Math.exp(-Math.pow(Math.abs(w)/.245,3.))+vl,w);}
    g.computeVertexNormals();const m=new THREE.MeshStandardMaterial({color:d,roughness:.95,side:THREE.DoubleSide});m.name='deka';osvit(m);const q=new THREE.Mesh(g,m);q.name='deka';q.raycast=()=>{};q.receiveShadow=true;return q;}
  function domu(p){if(!p||p.doma)return;p.doma=true;p.D=DOMA[p.jm];dum.add(p.o);for(const [q,,b] of p.o.userData.lat){if(!b.userData.dum){b.userData.dum=1;b.name='postava_dum';osvit(b);}q.material=b;}for(const q of p.o.userData.stiny)q.visible=false;[p.x,p.z]=p.D.cesta[1];p.i=1;p.v=0;p.akce=p.kam=null;p.t=nah(2,6);p.lezi=false;umisti(p);}
  function ven(p){if(!p||!p.doma)return;vstan(p);p.doma=false;grp.add(p.o);for(const [q,a] of p.o.userData.lat)q.material=a;const T=TRAVNIKY[HR.i];p.x=T.x+(p===K?-.7:.7);p.z=T.z;p.v=0;p.akce=p.kam=null;p.o.scale.setScalar(1);umisti(p);}
  const X_=new THREE.Vector3(),Y_=new THREE.Vector3(),Z_=new THREE.Vector3(),M_=new THREE.Matrix4();
  function ulehni(p){if(p.lezi)return;p.lezi=true;const d=p.D,[ax,az]=d.osa;for(const n in p.A){p.w[n]=n==='postoj'?1:0;p.A[n].setEffectiveWeight(p.w[n]);}p.mix.update(0);if(!p.H){p.H=0;p.o.position.set(0,0,0);p.o.rotation.set(0,0,0);p.o.updateMatrixWorld(true);p.o.traverse(b=>{if(b.isBone&&/^k_head$/.test(b.name))p.H=X_.setFromMatrixPosition(b.matrixWorld).y;});p.H=(p.H||1)+.07;}
    // na boku čelem ke zdi, hlava o kousek výš než nohy, protože leží na polštáři
    Y_.set(-ax,.02,-az).normalize();Z_.set(0,0,1);X_.crossVectors(Y_,Z_).normalize();Z_.crossVectors(X_,Y_);M_.makeBasis(X_,Y_,Z_);p.o.quaternion.setFromRotationMatrix(M_);p.o.position.set(...d.hlava).addScaledVector(Y_,-p.H);
    // trup je proti hlavě o kus vzadu, dítě se proto posune na osu deky
    {let k=null;p.o.updateMatrixWorld(true);p.o.traverse(b=>{if(b.isBone&&/^k_spine03$/.test(b.name))k=b;});if(k)p.o.position.z+=d.hlava[2]-X_.setFromMatrixPosition(k.matrixWorld).z;}
    if(!p.deka){p.deka=deka(d.deka,p.H*.82);dum.add(p.deka);p.deka.rotation.y=ax>0?0:Math.PI;p.deka.position.set(d.hlava[0]+ax*p.H*.21,d.hlava[1]-.175,d.hlava[2]);
      const g=new THREE.SphereGeometry(1,28,18),q=g.attributes.position,s=(v,e)=>Math.sign(v)*Math.pow(Math.abs(v),e);for(let i=0;i<q.count;i++)q.setXYZ(i,.21*s(q.getX(i),.5),.055*s(q.getY(i),.9),.30*s(q.getZ(i),.5));g.computeVertexNormals();
      const m=new THREE.MeshStandardMaterial({color:0xeae5da,roughness:.95});m.name='polstar';osvit(m);const l=new THREE.Mesh(g,m);l.name='polstar';l.raycast=()=>{};l.receiveShadow=true;l.position.set(d.hlava[0]-ax*.06,d.hlava[1]-.125,d.hlava[2]);l.rotation.y=.05;dum.add(l);p.polstar=l;}p.polstar.visible=true;p.deka.visible=true;}
  function vstan(p){if(!p.lezi)return;p.lezi=false;p.deka.visible=p.polstar.visible=false;[p.x,p.z]=p.D.cesta[1];p.i=1;umisti(p);}
  function domaTick(p,dt,kam,D){const d=p.D;if(D.spi){ulehni(p);return;}vstan(p);p.t-=dt;const c=d.cesta[p.i],l=Math.hypot(c[0]-p.x,c[1]-p.z);
    if(p.t<=0&&l<.25){if(!p.akce&&Math.random()<.3){p.akce=Math.random()<.5?'skok':'radost';p.t=nah(2,4);}else{p.akce=null;p.i=p.i===1?(Math.random()<.5?0:2):1;p.t=nah(5,14);p.kam=nah(-3,3);}}
    const bl=Math.abs(kam.y-1.6-d.y)<1&&Math.hypot(kam.x-p.x,kam.z-p.z)<1.3;if(bl)p.kam=Math.atan2(kam.x-p.x,kam.z-p.z);      // když k nim někdo přijde, otočí se k němu
    krok(p,dt,l>.2&&!(bl&&Math.hypot(kam.x-c[0],kam.z-c[1])<.7)?c:null,.55,3.2,[]);}
  const P=[],ST=new THREE.Vector3(4.5,1.6,24);
  // stejný stín na zemi pro další pohyblivé tvory (kočky)
  function stin(q,o){const u={uSl:{value:slunce},uN:{value:new THREE.Vector3(0,1,0)},uR:{value:new THREE.Vector3()},uZ:{value:.014},uD:{value:new THREE.Vector3()}},sm=stinMat(u),s=new THREE.SkinnedMesh(q.geometry,sm);s.name='clovek_stin';s.bind(q.skeleton,q.bindMatrix);s.frustumCulled=false;s.receiveShadow=true;s.castShadow=false;s.raycast=()=>{};s.renderOrder=2;s.userData.stin=1;s.onBeforeRender=(r,_,c)=>rovina(r,c,u,sm);o.add(s);
    return {o:s,misto(x,y,z){const e=.35;u.uN.value.set(vyska(x-e,z)-vyska(x+e,z),2*e,vyska(x,z-e)-vyska(x,z+e)).normalize();u.uR.value.set(x,y,z);},tick(den,d){s.visible=den>.02&&slunce.y>.06;sm.opacity=.62*den;u.uZ.value=.02+.0012*d;}};}
  return {grp,dum,lidi:L,stred:ST,HR,MU,vyska,stin,
    // den = síla slunce 0–1, kam = poloha kamery (postavy se jí vyhnou), hyb = smí se hýbat, D = kdo je doma (lideDoma v index.html)
    tick(dt,den,kam,hyb,D={}){const u=D.deti&&!!osvit;for(const p of [K,H])if(p)u?domu(p):ven(p);dum.visible=!!D.videt;      // v létě oblečení lidé nejsou v zimě na sněhu ani v dešti venku
      for(const p of L)p.o.visible=p.doma?dum.visible&&p.D.y+.6<D.rez&&kam.distanceToSquared(p.o.position)<(D.rez<90?3600:196):!D.zima&&!D.prsi&&(p===muzP||!D.deti);for(const p of [K,H])if(p&&p.deka)p.deka.visible=p.polstar.visible=p.lezi&&p.o.visible;
      for(const p of L){if(p.doma&&!p.o.visible)continue;const s=!p.doma&&den>.02&&slunce.y>.06;const d=kam.distanceTo(p.o.position),n=lod?lod.podleDalky(d):0;if(lod&&p.lod!==n){p.lod=n;for(const q of p.o.userData.telo)lod.nastav(q,n);for(const q of p.o.userData.stiny)lod.nastav(q,Math.max(1,n));}
        for(const q of p.o.userData.stiny)q.visible=s;p.sm.opacity=.62*den;p.u.uZ.value=.024+.0012*d;}
      if(u)for(const p of [K,H])if(p&&p.o.visible)domaTick(p,klid?0:Math.min(dt,.05),kam,D);if(!hyb||klid)return;dt=Math.min(dt,.05);P.length=0;const k=Math.abs(kam.y-1.6-vyska(kam.x,kam.z))<1.2;
      const poz=p=>{P.length=0;for(const q of L)if(q!==p&&!q.doma&&(p===muzP||q===muzP))P.push([q.x,q.z,p===muzP?.6:.95]);if(k)P.push([kam.x,kam.z,.9]);return P;};
      if(muzP&&!D.zima&&!D.prsi)muzTick(dt,poz(muzP));if(K&&H&&!u)detiTick(dt,poz(K));}};
}
