// Návrh závlahy zahrady z modely/zavlaha.json: postřikovače s výsečemi na trávnících, kapkové hadice v záhonech a výkop k šachtě s ventily.
export const DAVKA={trava:20,zahon:15};   // mm za týden v létě: trávník běžná dávka, záhony v prvním roce
const BAR=[0x0a84ff,0x32ade6,0x5e5ce6,0x34c759,0xffd60a];
export function zavlahaCisla(Z){const h=n=>Math.max(5,Math.round(n/5)*5);
  return {travniky:Z.travniky.map(t=>({...t,min:h(DAVKA.trava/t.mm_h*60/2)})),zahony:Z.zahony.map(t=>({...t,min:h(DAVKA.zahon/t.mm_h*60/2)})),
    tyden:[Z.travniky.reduce((a,t)=>a+t.plocha,0)*DAVKA.trava/1000,Z.zahony.reduce((a,t)=>a+t.plocha,0)*DAVKA.zahon/1000]};}
export function vTravniku(Z,x,z){for(let i=0;i<Z.travniky.length;i++){const o=Z.travniky[i].okraj;let c=false;for(let a=0,b=o.length-1;a<o.length;b=a++)if((o[a][1]>z)!==(o[b][1]>z)&&x<(o[b][0]-o[a][0])*(z-o[a][1])/(o[b][1]-o[a][1])+o[a][0])c=!c;if(c)return i;}return -1;}
export function vytvorZavlahu(THREE,Z,vyska){
  const grp=new THREE.Group();grp.name='zavlaha';const mat=(c,o=1)=>new THREE.MeshBasicMaterial({color:new THREE.Color(c).multiplyScalar(o<.5?1.15:2.2),transparent:o<1,opacity:o,depthWrite:o>=1,side:THREE.DoubleSide,toneMapped:false});
  const add=(g,m,r)=>{const o=new THREE.Mesh(g,m);o.name='zavlaha';o.raycast=()=>{};o.renderOrder=r;o.layers.mask=1;grp.add(o);return o;};
  const cerna=new THREE.MeshStandardMaterial({color:0x202225,roughness:.6}),tG=new THREE.CylinderGeometry(.035,.035,.1,14),prs=new THREE.CylinderGeometry(.05,.05,.02,18);
  Z.travniky.forEach((t,i)=>{const P=[],I=[],LP=[];for(const h of t.hlavice){const n=Math.max(6,Math.round(h.w/6)),k0=P.length/3;P.push(h.x,h.y+.07,h.z);
      const bod=(a,r)=>{const x=h.x+Math.cos(a)*r,z=h.z+Math.sin(a)*r;return [x,((vyska&&vyska(x,z))??h.y)+.07,z];};const ob=[];
      for(let q=0;q<=n;q++){const p=bod((h.a+h.w*q/n)*Math.PI/180,h.r);P.push(...p);ob.push(p);if(q)I.push(k0,k0+q+1,k0+q);}
      const c=[h.x,h.y+.075,h.z],L=h.w<355?[c,...ob,c]:ob;for(let q=1;q<L.length;q++){const [a,b]=[L[q-1],L[q]],dx=b[0]-a[0],dz=b[2]-a[2],l=Math.hypot(dx,dz)||1,nx=-dz/l*.012,nz=dx/l*.012;LP.push(a[0]+nx,a[1]+.005,a[2]+nz,a[0]-nx,a[1]+.005,a[2]-nz,b[0]+nx,b[1]+.005,b[2]+nz,b[0]+nx,b[1]+.005,b[2]+nz,a[0]-nx,a[1]+.005,a[2]-nz,b[0]-nx,b[1]+.005,b[2]-nz);}
      const m=add(tG,cerna,0);m.position.set(h.x,h.y+.05,h.z);const m2=add(prs,mat(BAR[i]),0);m2.position.set(h.x,h.y+.11,h.z);}
    const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(P,3));g.setIndex(I);add(g,mat(BAR[i],.12),6);
    const l=new THREE.BufferGeometry();l.setAttribute('position',new THREE.Float32BufferAttribute(LP,3));add(l,mat(BAR[i],.9),7);});
  const pas=(L,w,dy)=>{const V=[];for(const l of L)for(let q=1;q<l.length;q++){const a=l[q-1],b=l[q],dx=b[0]-a[0],dz=b[2]-a[2],n=Math.hypot(dx,dz)||1,x=-dz/n*w,z=dx/n*w;V.push(a[0]+x,a[1]+dy,a[2]+z,a[0]-x,a[1]+dy,a[2]-z,b[0]+x,b[1]+dy,b[2]+z,b[0]+x,b[1]+dy,b[2]+z,a[0]-x,a[1]+dy,a[2]-z,b[0]-x,b[1]+dy,b[2]-z);}const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(V,3));return g;};
  Z.zahony.forEach((t,i)=>add(pas(t.hadice,.026,.1),mat(BAR[3+i]),6));
  add(pas([Z.trasa],.04,.11),mat(0xff453a),8);
  {const s=Z.trasa[0],b=add(new THREE.BoxGeometry(.4,.06,.3),mat(0xff453a),8);b.position.set(s[0],s[1]+.08,s[2]);}
  grp.visible=false;return grp;}
