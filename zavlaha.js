// Návrh závlahy zahrady z modely/zavlaha.json: postřikovače a skutečná srážka na trávnících, kapkové hadice v jednom kuse, potrubí a ventily.
export const DAVKA={trava:20,zahon:15};   // mm za týden v létě: trávník běžná dávka, záhony v prvním roce
export const BARVY={T1:0x0a84ff,T2:0x00b3b8,T3:0x5e5ce6,K1:0xff9500,K2:0x34c759,K3:0xff2d95};
export function zavlahaCisla(Z){const h=n=>Math.max(5,Math.round(n/5)*5),T=Z.travniky.map(t=>({...t,min:h(DAVKA.trava/t.mm_h*60/2)})),B=Z.zahony.map(t=>({...t,min:h(DAVKA.zahon/t.mm_h*60/2)}));
  return {travniky:T,zahony:B,okruhy:Z.okruhy.map(o=>({...o,min:o.druh==='travnik'?T[o.i].min:B.find(b=>b.okruhy.includes(o.j)).min})),
    tyden:[T.reduce((a,t)=>a+t.plocha,0)*DAVKA.trava/1000,B.reduce((a,t)=>a+t.plocha,0)*DAVKA.zahon/1000]};}
export function vTravniku(Z,x,z){for(let i=0;i<Z.travniky.length;i++){const o=Z.travniky[i].okraj;let c=false;for(let a=0,b=o.length-1;a<o.length;b=a++)if((o[a][1]>z)!==(o[b][1]>z)&&x<(o[b][0]-o[a][0])*(z-o[a][1])/(o[b][1]-o[a][1])+o[a][0])c=!c;if(c)return i;}return -1;}
const vPol=(o,x,z)=>{let c=false;for(let a=0,b=o.length-1;a<o.length;b=a++)if((o[a][1]>z)!==(o[b][1]>z)&&x<(o[b][0]-o[a][0])*(z-o[a][1])/(o[b][1]-o[a][1])+o[a][0])c=!c;return c;};
export function vytvorZavlahu(THREE,Z,vyska){
  const grp=new THREE.Group();grp.name='zavlaha';const C=c=>new THREE.Color(c),mat=(c,o=1)=>new THREE.MeshBasicMaterial({color:C(c).multiplyScalar(o<.5?1.15:2.2),transparent:o<1,opacity:o,depthWrite:o>=1,side:THREE.DoubleSide,toneMapped:false});
  const add=(g,m,r)=>{const o=new THREE.Mesh(g,m);o.name='zavlaha';o.raycast=()=>{};o.renderOrder=r;o.layers.mask=1;grp.add(o);return o;},geo=(V,I,K)=>{const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(V,3));if(I)g.setIndex(I);if(K)g.setAttribute('color',new THREE.Float32BufferAttribute(K,4));return g;};
  const cerna=new THREE.MeshStandardMaterial({color:0x202225,roughness:.6}),tG=new THREE.CylinderGeometry(.035,.035,.1,14),prs=new THREE.CylinderGeometry(.05,.05,.02,18);
  // plochý proužek a kulatá hadice podél čáry
  const pas=(L,w,dy)=>{const V=[];for(const l of L)for(let q=1;q<l.length;q++){const a=l[q-1],b=l[q],dx=b[0]-a[0],dz=b[2]-a[2],n=Math.hypot(dx,dz)||1,x=-dz/n*w,z=dx/n*w;V.push(a[0]+x,a[1]+dy,a[2]+z,a[0]-x,a[1]+dy,a[2]-z,b[0]+x,b[1]+dy,b[2]+z,b[0]+x,b[1]+dy,b[2]+z,a[0]-x,a[1]+dy,a[2]-z,b[0]-x,b[1]+dy,b[2]-z);}return geo(V);};
  const trubka=(l,r,dy,n=7)=>{const V=[],I=[];l.forEach((p,k)=>{const a=l[Math.max(0,k-1)],b=l[Math.min(l.length-1,k+1)],dx=b[0]-a[0],dz=b[2]-a[2],d=Math.hypot(dx,dz)||1;for(let q=0;q<n;q++){const u=q/n*Math.PI*2,s=Math.cos(u)*r;V.push(p[0]-dz/d*s,p[1]+dy+Math.sin(u)*r,p[2]+dx/d*s);if(k){const A=(k-1)*n,B=k*n,e=(q+1)%n;I.push(A+q,B+q,A+e,A+e,B+q,B+e);}}});const g=geo(V,I);g.computeVertexNormals();return g;};
  const popis=(t,c,x,y,z,k=1)=>{const v=document.createElement('canvas');v.width=v.height=96;const g=v.getContext('2d');g.fillStyle='#fff';g.beginPath();g.arc(48,48,46,0,7);g.fill();g.fillStyle='#'+C(c).getHexString();g.beginPath();g.arc(48,48,41,0,7);g.fill();g.fillStyle='#fff';g.font=`700 ${t.length>1?46:58}px -apple-system,system-ui,sans-serif`;g.textAlign='center';g.textBaseline='middle';g.fillText(t,48,51);
    const tx=new THREE.CanvasTexture(v);tx.colorSpace=THREE.SRGBColorSpace;const s=new THREE.Sprite(new THREE.SpriteMaterial({map:tx,depthTest:false,toneMapped:false,sizeAttenuation:false}));s.scale.setScalar(.03*k);s.position.set(x,y,z);s.renderOrder=20;s.raycast=()=>{};s.layers.mask=1;s.name='zavlaha';grp.add(s);};
  const Y=(x,z,y)=>(vyska&&vyska(x,z))??y;
  // trávník: barva podle toho, kolik vody místo dostane proti průměru (oranžová = málo)
  Z.travniky.forEach((t,i)=>{const c=BARVY['T'+(i+1)],m=t.mapa,nx=m.h.length/m.n,V=[],I=[],K=[],b=C(c),o=C(0xff8a00),y0=t.hlavice[0].y;
    for(let a=0;a<nx;a++)for(let q=0;q<m.n;q++){const x=m.x+a*m.k,z=m.z+q*m.k,h=m.h[a*m.n+q];V.push(x,Y(x,z,y0)+.075,z);const s=h<55?o:b;K.push(s.r,s.g,s.b,h<55?.5:Math.min(.52,.1+.3*(h-55)/100));
      if(a&&q&&vPol(t.okraj,x-m.k/2,z-m.k/2)){const A=(a-1)*m.n+q-1,B=a*m.n+q-1;I.push(A,A+1,B,B,A+1,B+1);}}
    add(geo(V,I,K),new THREE.MeshBasicMaterial({vertexColors:true,transparent:true,depthWrite:false,side:THREE.DoubleSide,toneMapped:false}),6);
    const L=[];for(const h of t.hlavice){const n=Math.max(6,Math.round(h.w/6)),ob=[],s=[h.x,h.y+.06,h.z];for(let q=0;q<=n;q++){const a=(h.a+h.w*q/n)*Math.PI/180,x=h.x+Math.cos(a)*h.r,z=h.z+Math.sin(a)*h.r;ob.push([x,Y(x,z,h.y)+.06,z]);}
      L.push([s,...ob,s]);add(tG,cerna,0).position.set(h.x,h.y+.05,h.z);add(prs,mat(c),0).position.set(h.x,h.y+.11,h.z);popis(h.id,c,h.x,h.y+.32,h.z,.8);}
    add(pas(L,.011,.02),mat(c,.75),7);});
  // hadice: od tečky s číslem po černou koncovku, šipky ukazují, kudy ji táhnout
  const kuz=new THREE.ConeGeometry(.075,.2,10).rotateX(Math.PI/2);
  for(const o of Z.okruhy){const c=BARVY[o.j];add(pas(o.trubky,.018,.05),mat(c,.65),6);
    for(const h of o.hadice||[]){const l=h.l,mm=new THREE.MeshStandardMaterial({color:c,emissive:c,emissiveIntensity:.55,roughness:.6});add(trubka(l,.024,.07),mm,0);let d=0,dal=1.5;
      for(let q=1;q<l.length;q++){const a=l[q-1],b=l[q],s=Math.hypot(b[0]-a[0],b[2]-a[2]);if(dal<d)dal=d+.01;while(s>.15&&d+s>dal){const t=(dal-d)/s,k=add(kuz,mm,0);k.position.set(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t+.08,a[2]+(b[2]-a[2])*t);k.lookAt(k.position.x+b[0]-a[0],k.position.y,k.position.z+b[2]-a[2]);dal+=3;}d+=s;}
      popis(h.j,c,l[0][0],l[0][1]+.4,l[0][2]);const e=l[l.length-1];add(new THREE.CylinderGeometry(.05,.05,.12,12),cerna,0).position.set(e[0],e[1]+.08,e[2]);}}
  add(pas([Z.prechod],.05,.045),mat(0x8e8e93),5);
  add(new THREE.BoxGeometry(.4,.06,.3),mat(0xff453a),8).position.set(Z.sachta[0],Z.sachta[1]+.08,Z.sachta[2]);add(new THREE.SphereGeometry(.09,14,10),mat(0xff453a),8).position.set(Z.zdroj[0],Z.zdroj[1]+.35,Z.zdroj[2]);
  grp.visible=false;return grp;}
