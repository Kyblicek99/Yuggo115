// Posuvná vrata kůlničky pod pergolou (#352): dvě křídla z prken, otevírají se kliknutím jako dveře v domě (dvere.js).
// Stěny, nářadí a kolejnice jsou v modelu domu, staví je zdroje/scripts/pergola.py (KULNA).
export function vytvorKulnu(THREE,{obj,DVE}){
  let drevo=null,kov=null;obj.traverse(o=>{if(!o.isMesh||o.userData.lo)return;if(/^drevo(_per)?$/.test(o.material.name))drevo=o.material;if(o.material.name==='kov_cerny')kov=o.material;});if(!drevo)return null;
  const Y0=2.515,Y1=4.655;let k=7;
  // prkno: kvádr s jedním prknem textury, léta běží po délce
  function prkno(G,x0,x1,y0,y1,z0,z1,uhel){const L=[x1-x0,y1-y0,z1-z0],g=new THREE.BoxGeometry(...L),p=g.attributes.position,n=g.attributes.normal,u=g.attributes.uv,dl=L[1]>L[0]?1:0,s=1-dl;k++;
    for(let i=0;i<p.count;i++){const a=[p.getX(i),p.getY(i),p.getZ(i)],nn=[Math.abs(n.getX(i)),Math.abs(n.getY(i))];const nap=nn[s]>.5?a[2]/L[2]:a[s]/L[s],po=nn[dl]>.5?a[2]:a[dl];u.setXY(i,((k*5%12)+.5)/12+nap/12*.8,po/1.5+k*.37);}
    if(uhel)g.rotateZ(uhel);g.translate((x0+x1)/2,(y0+y1)/2,(z0+z1)/2);G.push(g);}
  function spoj(G){const P=[],N=[],U=[],I=[];let o=0;for(const g of G){P.push(...g.attributes.position.array);N.push(...g.attributes.normal.array);U.push(...g.attributes.uv.array);for(const i of g.index.array)I.push(i+o);o+=g.attributes.position.count;}const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(P,3));g.setAttribute('normal',new THREE.Float32BufferAttribute(N,3));g.setAttribute('uv',new THREE.Float32BufferAttribute(U,2));g.setIndex(I);return g;}
  const sit=(G,m,n)=>{const q=new THREE.Mesh(spoj(G),m);q.name=n;q.castShadow=q.receiveShadow=true;return q;};
  const kridlo=(x0,x1,z,madlo)=>{const G=[],K=[],n=Math.round((x1-x0)/.14),w=(x1-x0)/n,g=new THREE.Group();for(let i=0;i<n;i++)prkno(G,x0+i*w+.0015,x0+(i+1)*w-.0015,Y0,Y1,z,z+.02);
    for(const y of [Y0+.22,Y1-.32])prkno(G,x0+.03,x1-.03,y,y+.11,z-.017,z);const h=Y1-Y0-.65,b=x1-x0-.1,d=Math.hypot(h,b),c=(x0+x1)/2,cy=(Y0+.33+Y1-.32)/2;prkno(G,c-d/2+.06,c+d/2-.06,cy-.055,cy+.055,z-.016,z-.001,Math.atan2(h,b));
    const B=(a,b,c,d,e,f)=>K.push(new THREE.BoxGeometry(b-a,d-c,f-e).translate((a+b)/2,(c+d)/2,(e+f)/2));B(x0+.01,x1-.01,Y0+.005,Y1-.005,z+.009,z+.011);if(z>46.83){B(madlo-.012,madlo+.012,3.40,3.80,z+.040,z+.054);for(const y of [3.42,3.76])B(madlo-.012,madlo+.012,y,y+.02,z+.02,z+.042);}else B(madlo-.03,madlo+.03,3.48,3.68,z+.02,z+.023);
    for(const x of [x0+.25,x1-.25])B(x-.02,x+.02,Y1-.16,Y1+.03,z+.02,z+.026);g.add(sit(G,drevo,'kulna_vrata'),sit(K,kov||drevo,'kulna_kovani'));obj.add(g);return g;};
  const a=kridlo(4.83,6.56,46.842,6.44),b=kridlo(6.50,8.255,46.800,6.66),i=DVE.D.length;
  DVE.pridej({n:'Vrata kůlničky',typ:'posuv',g:a,b:[4.83,Y0,46.84,6.56,Y1,46.90],posun:[1.68,0,0],cas:1.5,sl:['Otevřít','Zavřít'],nebo:[i+1]});
  DVE.pridej({n:'Vrata kůlničky',typ:'posuv',g:b,b:[6.50,Y0,46.78,8.255,Y1,46.825],posun:[-1.66,0,0],cas:1.5,sl:['Otevřít','Zavřít'],nebo:[i]});
  return {a,b};}
