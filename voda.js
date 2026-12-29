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
    const val=new THREE.CylinderGeometry(1,.82,1,10,6,true);val.translate(0,-.5,0);const kap=new THREE.CylinderGeometry(.0011,.0011,.055,4,1);
    for(const q of x.vytoky){const v={...q,on:false,k:0,f:0,stred:new THREE.Vector3(...q.p)};if(q.druh==='sprcha'){v.n1=150;v.mesh=new THREE.InstancedMesh(kap,mKap,v.n1);v.s=Array.from({length:v.n1},(_,i)=>{const a=i*2.39996,r=Math.sqrt((i+.5)/v.n1)*q.r;return [Math.cos(a)*r,Math.sin(a)*r,(i*.618)%1];});}else{v.mesh=new THREE.Mesh(val,mPr);v.mesh.position.set(...q.p);}
      v.mesh.frustumCulled=false;v.mesh.visible=false;grp.add(v.mesh);
      v.cak=new THREE.InstancedMesh(new THREE.SphereGeometry(.0022,5,4),mKap,q.druh==='sprcha'?60:16);v.cak.frustumCulled=false;v.cak.visible=false;grp.add(v.cak);I.V.push(v);}
    for(const o of grp.children){o.raycast=()=>{};o.castShadow=o.receiveShadow=false;}};
  const M=new THREE.Matrix4();const dno=v=>{const N=v.do>=0?I.N[v.do]:null;return N&&N.t>.004?Math.max(v.dno,N.mesh.position.y):v.dno;};
  I.tick=dt=>{if(!I.V.length)return;I.bezi=false;const T=performance.now()/1000;
    I.N.forEach((N,i)=>{let p=0;for(const v of I.V)if(v.do===i&&v.on)p++;const t=N.t;if(p)N.t=Math.min(1,N.t+p*dt/N.cas);else if(N.vypust){N.t=Math.max(0,N.t-dt/(N.cas*.45));if(!N.t)N.vypust=false;}if(p)N.vypust=false;if(t!==N.t||N.t>0&&!N.mesh.visible){hladina(N);}N.sila=(N.sila||0)+((p?1:N.vypust?.5:.08)-(N.sila||0))*Math.min(1,dt*2);if(N.t>0)I.bezi=true;});
    let s=0;for(const N of I.N)if(N.t>0)s=Math.max(s,N.sila);mHl.normalScale.setScalar(.03+.16*s);vlny.offset.set(T*.021%1,T*.034%1);
    for(const v of I.V){v.k+=((v.on?1:0)-v.k)*Math.min(1,dt*7);const on=v.k>.02;v.mesh.visible=v.cak.visible=on;if(!on){v.k=v.on?.03:0;continue;}I.bezi=true;const y=dno(v),L=v.p[1]-y;
      if(v.druh==='sprcha'){v.s.forEach((q,i)=>{const f=(q[2]+T*1.55)%1,z=1+f*.55;M.makeTranslation(v.p[0]+q[0]*z,v.p[1]-L*(f*.35+f*f*.65),v.p[2]+q[1]*z);const e=1+f*2.2;M.elements[5]*=v.k*e;v.mesh.setMatrixAt(i,M);});v.mesh.instanceMatrix.needsUpdate=true;}
      else{const r=.0062*v.k*(1+.05*Math.sin(T*31));v.mesh.scale.set(r,L,r*(1+.06*Math.sin(T*23)));}
      const R=v.druh==='sprcha'?v.r*1.5:.012,c=v.cak.count;for(let i=0;i<c;i++){const f=(i*.618+T*3.1)%1,a=i*2.4+Math.floor(i*.618+T*3.1)*1.9,r0=v.druh==='sprcha'?R*Math.sqrt((i*.37)%1):R,r=r0+f*.035;M.makeTranslation(v.p[0]+Math.cos(a)*r,y+.004+.05*f*(1-f)*4*(.4+(i*.71)%1*.6),v.p[2]+Math.sin(a)*r);v.cak.setMatrixAt(i,M);}v.cak.instanceMatrix.needsUpdate=true;}};
  // kohoutek, na který se chodec dívá; vrací i to, jak přesně
  const w=new THREE.Vector3();I.pred=(p,s,volno)=>{let best=null,bs=-1;for(const v of I.V){w.copy(v.stred);if(v.druh==='sprcha')w.y-=Math.min(.9,Math.max(0,w.y-p.y));w.sub(p);const l=w.length();if(l>1.9)continue;const k=w.dot(s)/(l||1);if(k>bs&&k>0&&l*Math.sqrt(1-Math.min(1,k*k))<(v.druh==='sprcha'?.35:.2)&&(!volno||volno(p,v.stred.x,v.stred.y,v.stred.z,v))){bs=k;best=v;}}I.mira=bs;return I.ted=best;};
  const nad=v=>v.do>=0?I.N[v.do]:null,plna=v=>{const N=nad(v);return !!N&&!v.on&&N.t>.03&&!N.vypust;};
  I.popis=v=>v.on?'Zavřít vodu':plna(v)?'Vypustit '+({vana:'vanu','umyvadlo':'umyvadlo','dřez':'dřez'})[nad(v).n]:v.druh==='sprcha'?'Pustit sprchu':v.do===0?'Napustit vanu':'Pustit vodu';
  I.prepni=v=>{if(v.on)v.on=false;else if(plna(v))nad(v).vypust=true;else v.on=true;};
  I.klic=v=>I.V.indexOf(v)+(v.on?'a':plna(v)?'b':'c');
  return I;}
