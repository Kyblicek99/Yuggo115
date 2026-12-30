// Voda v koupelnách a kuchyni: kohoutky a sprchy se pouštějí kliknutím v chůzi, umyvadla, dřez a vana se napouštějí.
// Místa a obrysy nádob v několika výškách jsou v extras modelu interiéru (zdroje/interier/vybaveni.py).
export function vytvorVodu(THREE,{osvit}){
  const grp=new THREE.Group(),I={grp,V:[],N:[],ted:null,bezi:false};grp.name='voda';
  // drobné vlnky jako normálová mapa
  const n=128,h=new Float32Array(n*n);for(let k=0;k<26;k++){const a=k*2.4,f=1+k%6,u=Math.round(Math.cos(a)*f),v=Math.round(Math.sin(a)*f),p=k*1.7;for(let y=0;y<n;y++)for(let x=0;x<n;x++)h[y*n+x]+=Math.sin((x*u+y*v)/n*Math.PI*2+p)/(f+1);}
  const d=new Uint8Array(n*n*4);for(let y=0;y<n;y++)for(let x=0;x<n;x++){const g=(i,j)=>h[((j+n)%n)*n+(i+n)%n],i=(y*n+x)*4;d[i]=128+(g(x-1,y)-g(x+1,y))*150;d[i+1]=128+(g(x,y-1)-g(x,y+1))*150;d[i+2]=255;d[i+3]=255;}
  const vlny=new THREE.DataTexture(d,n,n);vlny.wrapS=vlny.wrapT=THREE.RepeatWrapping;vlny.magFilter=THREE.LinearFilter;vlny.minFilter=THREE.LinearMipmapLinearFilter;vlny.generateMipmaps=true;vlny.needsUpdate=true;
  const mat=(c,o,x)=>{const m=new THREE.MeshStandardMaterial({color:c,transparent:true,opacity:o,roughness:.06,metalness:0,depthWrite:false,side:THREE.DoubleSide,...x});m.name='voda';osvit(m);return m;};
  const mHl=mat(0xa9c9cc,.42,{normalMap:vlny}),mPr=mat(0xe6f2f4,.40),mKap=mat(0xf2f8fa,.45);mHl.normalScale.set(.10,.10);
  // hladina ve výšce y: obrys mezi dvěma nejbližšími vrstvami
  function obrys(N,y){const Y=N.y;let i=0;while(i<Y.length-2&&y>Y[i+1])i++;const t=Math.min(1,Math.max(0,(y-Y[i])/(Y[i+1]-Y[i])));return N.r[i].map((a,k)=>a+(N.r[i+1][k]-a)*t);}
  function hladina(N){const o=N.mesh;o.visible=N.t>.004;if(!o.visible)return;const y=N.y[0]+(N.y[N.y.length-1]-N.y[0])*N.t,R=obrys(N,y),P=o.geometry.attributes.position;P.setXYZ(0,0,0,0);R.forEach((r,k)=>{const a=k/R.length*Math.PI*2;P.setXYZ(k+1,Math.cos(a)*r,0,Math.sin(a)*r);});P.needsUpdate=true;const U=o.geometry.attributes.uv;for(let k=0;k<P.count;k++)U.setXY(k,P.getX(k)*2.2,P.getZ(k)*2.2);U.needsUpdate=true;o.position.set(N.o[0],y,N.o[2]);}
  I.nacti=x=>{if(!x)return;
    for(const q of x.nadoby){const N={...q,t:0},c=q.r[0].length,g=new THREE.BufferGeometry(),ix=[];for(let k=0;k<c;k++)ix.push(0,(k+1)%c+1,k+1);g.setAttribute('position',new THREE.BufferAttribute(new Float32Array((c+1)*3),3));g.setAttribute('normal',new THREE.BufferAttribute(new Float32Array((c+1)*3).map((_,i)=>i%3===1?1:0),3));g.setAttribute('uv',new THREE.BufferAttribute(new Float32Array((c+1)*2),2));g.setIndex(ix);N.mesh=new THREE.Mesh(g,mHl);N.mesh.frustumCulled=false;N.mesh.visible=false;grp.add(N.mesh);I.N.push(N);}
    const val=new THREE.CylinderGeometry(1,.82,1,10,6,true);val.translate(0,-.5,0);const kap=new THREE.CylinderGeometry(.0009,.0013,1,5,1);kap.translate(0,-.5,0);
    for(const q of x.vytoky){const v={...q,on:false,k:0,f:0,stred:new THREE.Vector3(...q.p)};if(q.druh==='sprcha'){v.n0=54;v.n1=v.n0+420;v.mesh=new THREE.InstancedMesh(kap,mKap,v.n1);
        // trysky v soustředných kruzích po celé hlavici: z každé teče tenký pramínek, který se níž rozpadne na kapky (#332)
        v.s=[];for(const [n,k] of [[6,.2],[12,.47],[16,.72],[20,.96]])for(let j=0;j<n;j++){const a=j/n*Math.PI*2+k*3;v.s.push([Math.cos(a)*k*q.r,Math.sin(a)*k*q.r]);}
        if(!(q.do>=0)){const g=new THREE.RingGeometry(.001,.40,40,4);g.rotateX(-Math.PI/2);{const p=g.attributes.position,c=new Float32Array(p.count*4);for(let j=0;j<p.count;j++){const u=Math.hypot(p.getX(j),p.getZ(j))/.40;c.set([1,1,1,Math.max(0,1-u*u*u)],j*4);}g.setAttribute('color',new THREE.BufferAttribute(c,4));}const U=g.attributes.uv,G=g.attributes.position;for(let j=0;j<U.count;j++)U.setXY(j,G.getX(j)*3.4,G.getZ(j)*3.4);const m=mHl.clone();m.opacity=0;m.vertexColors=true;m.name='voda';osvit(m);m.normalScale=new THREE.Vector2(.5,.5);v.film=new THREE.Mesh(g,m);v.film.frustumCulled=false;v.film.visible=false;v.film.position.set(q.p[0],v.dno+.004,q.p[2]);grp.add(v.film);}}else{v.mesh=new THREE.Mesh(val,mPr);v.mesh.position.set(...q.p);}
      v.mesh.frustumCulled=false;v.mesh.visible=false;grp.add(v.mesh);
      v.cak=new THREE.InstancedMesh(new THREE.SphereGeometry(.0022,5,4),mKap,q.druh==='sprcha'?130:16);v.cak.frustumCulled=false;v.cak.visible=false;grp.add(v.cak);I.V.push(v);}
    for(const o of grp.children){o.raycast=()=>{};o.castShadow=o.receiveShadow=false;}};
  const hs=(i,k)=>{const s=Math.sin(i*127.1+k*311.7)*43758.5453;return s-Math.floor(s);};   // náhodné, ale stálé číslo 0 až 1
  const M=new THREE.Matrix4();const dno=v=>{const N=v.do>=0?I.N[v.do]:null;return N&&N.t>.004?Math.max(v.dno,N.mesh.position.y):v.dno;};
  I.tick=dt=>{if(!I.V.length)return;I.bezi=false;const T=performance.now()/1000;
    I.N.forEach((N,i)=>{let p=0;for(const v of I.V)if(v.do===i&&v.on)p++;const t=N.t;if(p)N.t=Math.min(1,N.t+p*dt/N.cas);else if(N.vypust){N.t=Math.max(0,N.t-dt/(N.cas*.45));if(!N.t)N.vypust=false;}if(p)N.vypust=false;if(t!==N.t||N.t>0&&!N.mesh.visible){hladina(N);}N.sila=(N.sila||0)+((p?1:N.vypust?.5:.08)-(N.sila||0))*Math.min(1,dt*2);if(N.t>0)I.bezi=true;});
    let s=0;for(const N of I.N)if(N.t>0)s=Math.max(s,N.sila);mHl.normalScale.setScalar(.03+.16*s);vlny.offset.set(T*.021%1,T*.034%1);
    for(const v of I.V){v.k+=((v.on?1:0)-v.k)*Math.min(1,dt*7);const on=v.k>.02;v.mesh.visible=v.cak.visible=on;if(v.film){v.mokro=Math.max(0,Math.min(1,(v.mokro||0)+(v.on?dt*.7:-dt*.12)));v.film.visible=v.mokro>.01;v.film.material.opacity=.34*v.mokro;v.film.material.normalScale.setScalar(on?.5:.08);if(v.mokro>0)I.bezi=true;}if(!on){v.k=v.on?.03:0;continue;}I.bezi=true;const y=dno(v),L=v.p[1]-y;
      if(v.druh==='sprcha'){// volný pád s počáteční rychlostí 2,2 m/s; kapka je v obraze protažená podle rychlosti a každá letí jinudy a jindy
        const v0=2.2,tp=(Math.sqrt(v0*v0+19.62*L)-v0)/9.81,E=M.elements;
        for(let i=0;i<v.n1;i++){const tr=i<v.n0;let q,x,z,yy,d,s;if(tr){q=v.s[i];d=(.16+.13*hs(i,Math.floor(T*13+hs(i,1)*9)))*Math.min(1,L);x=q[0];z=q[1];yy=0;s=.95+.25*Math.sin(T*40+i*7);}
          else{const c=T/tp*(.94+.12*hs(i,3))+hs(i,1),n=Math.floor(c),t=(c-n)*tp,j=Math.floor(hs(i,n+5)*v.n0);q=v.s[j];const r=1+.16*t/tp;x=q[0]*r+(hs(i,n+17)-.5)*.022*t/tp;z=q[1]*r+(hs(i,n+29)-.5)*.022*t/tp;yy=v0*t+4.905*t*t;d=Math.min((v0+9.81*t)*.013*(.6+.8*hs(i,n+7)),L-yy);s=.8+.8*hs(i,n+11);if(yy<.12)d=0;}
          M.identity();E[0]=E[10]=s*v.k;E[5]=Math.max(d,1e-4)*v.k;E[12]=v.p[0]+x;E[13]=v.p[1]-yy;E[14]=v.p[2]+z;v.mesh.setMatrixAt(i,M);}v.mesh.instanceMatrix.needsUpdate=true;}
      else{const r=.0062*v.k*(1+.05*Math.sin(T*31));v.mesh.scale.set(r,L,r*(1+.06*Math.sin(T*23)));}
      const R=v.druh==='sprcha'?v.r*1.5:.012,c=v.cak.count;if(v.druh==='sprcha'){const E=M.elements;for(let i=0;i<c;i++){const q=T*(2.6+1.6*hs(i,2))+hs(i,1),n=Math.floor(q),f=q-n,a=hs(i,n+3)*6.283,r0=v.r*1.15*Math.sqrt(hs(i,n+9)),b=hs(i,n+13)*6.283,vr=.02+.09*hs(i,n+21),s=(.45+.7*hs(i,n+31))*(1-f*.5);M.identity();E[0]=E[5]=E[10]=s*v.k;E[12]=v.p[0]+Math.cos(a)*r0+Math.cos(b)*vr*f;E[13]=y+.004+(.02+.07*hs(i,n+27))*4*f*(1-f);E[14]=v.p[2]+Math.sin(a)*r0+Math.sin(b)*vr*f;v.cak.setMatrixAt(i,M);}v.cak.instanceMatrix.needsUpdate=true;continue;}for(let i=0;i<c;i++){const f=(i*.618+T*3.1)%1,a=i*2.4+Math.floor(i*.618+T*3.1)*1.9,r0=v.druh==='sprcha'?R*Math.sqrt((i*.37)%1):R,r=r0+f*.035;M.makeTranslation(v.p[0]+Math.cos(a)*r,y+.004+.05*f*(1-f)*4*(.4+(i*.71)%1*.6),v.p[2]+Math.sin(a)*r);v.cak.setMatrixAt(i,M);}v.cak.instanceMatrix.needsUpdate=true;}};
  // kohoutek, na který se chodec dívá; vrací i to, jak přesně
  const w=new THREE.Vector3();I.pred=(p,s,volno)=>{let best=null,bs=-1;for(const v of I.V){w.copy(v.stred);if(v.druh==='sprcha')w.y-=Math.min(.9,Math.max(0,w.y-p.y));w.sub(p);const l=w.length();if(l>1.9)continue;const k=w.dot(s)/(l||1);if(k>bs&&k>0&&l*Math.sqrt(1-Math.min(1,k*k))<(v.druh==='sprcha'?.35:.2)&&(!volno||volno(p,v.stred.x,v.stred.y,v.stred.z,v))){bs=k;best=v;}}I.mira=bs;return I.ted=best;};
  const nad=v=>v.do>=0?I.N[v.do]:null,plna=v=>{const N=nad(v);return !!N&&!v.on&&N.t>.03&&!N.vypust;};
  I.popis=v=>v.on?'Zavřít vodu':plna(v)?'Vypustit '+({vana:'vanu','umyvadlo':'umyvadlo','dřez':'dřez'})[nad(v).n]:v.druh==='sprcha'?'Pustit sprchu':v.do===0?'Napustit vanu':'Pustit vodu';
  I.prepni=v=>{if(v.on)v.on=false;else if(plna(v))nad(v).vypust=true;else v.on=true;};
  I.klic=v=>I.V.indexOf(v)+(v.on?'a':plna(v)?'b':'c');
  return I;}
