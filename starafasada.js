// Dnešní dům před nástavbou: uliční a zahradní průčelí se starou omítkou, okny, vchodem, vraty a balkony.
// Otvory jsou podle pasportu z listopadu 2026, barvy a omítka nakreslené podle skutečnosti (žádná fotka). Používá to srovnání Dnes a potom i postup stavby.
// Souřadnice jako v nastavba.js: x od č. 117 k č. 113, ulice má záporné z, výška modelu = výška od podlahy 1. NP + 2,40 m.
export const ZED_U=-.31,ZED_S=-.59,ZED_Z=8.73,LOM_S=2.56,S0=8.48;
const u=d=>S0-d;   // vzdálenost od č. 113 na výkresu -> x
// okna: x0,x1,y0,y1, počet křídel; šedý rám kolem otvoru je o R širší
const R=.1,OKNA_U=[[u(3.07),u(.87),3.3,4.70,3],[u(5.68),u(4.28),3.3,4.70,2],[u(3.07),u(.87),6.44,7.84,3],[u(5.68),u(4.28),6.44,7.84,2]];
const OKNA_S=[[u(7.75),u(6.6),4.80,6.10,2],[u(7.75),u(6.6),7.25,7.75,1]],DVERE=[u(7.8),u(6.55),1.04,3.09],VRATA=[u(3.0),u(.62),-.04,1.81];
const OKNA_Z=[[.93,3.12,3.36,4.76,3],[5.15,6.6,3.36,4.76,2],[.93,3.12,6.44,7.84,3],[5.15,6.6,6.44,7.84,2],[1,3.05,.55,1.86,3]],DVERE_Z=[[6.6,7.45,2.4,4.76],[6.6,7.45,5.44,7.84],[6.23,7.53,-.04,1.86]];

// značka pro podklad stínů v koutech: tohle je dnešní dům, `PRED` ho nesmí vyřadit
export const dnesni=(THREE,g)=>g.setAttribute('aVnitrni',new THREE.BufferAttribute(new Float32Array(g.attributes.position.count).fill(2),1));
// otvory pro desky zateplení
export const OTVORY={ulice:[...OKNA_U.map(o=>o.slice(0,4)),VRATA],schody:[...OKNA_S.map(o=>o.slice(0,4)),DVERE],zahrada:[...OKNA_Z.map(o=>o.slice(0,4)),...DVERE_Z]};
export function postavStarou(THREE,{mobil=false}={}){
  const grp=new THREE.Group();grp.name='pred_fasada';const D={};
  const kv=(m,x0,x1,y0,y1,z0,z1)=>{(D[m]||(D[m]=[])).push([Math.min(x0,x1),Math.max(x0,x1),y0,y1,Math.min(z0,z1),Math.max(z0,z1)]);};
  // deska s otvory rovnoběžná s ulicí, rozřezaná na kvádry
  const stena=(m,x0,x1,y0,y1,z0,z1,O)=>{const P=(a,b,c,d)=>kv(m,Math.max(x0,a-.002),Math.min(x1,b+.002),c,d,z0,z1),X=[...new Set([x0,x1,...O.flatMap(o=>[o[0],o[1]])])].filter(v=>v>=x0&&v<=x1).sort((a,b)=>a-b);
    for(let i=0;i<X.length-1;i++){const a=X[i],b=X[i+1],c=(a+b)/2,H=O.filter(o=>c>o[0]&&c<o[1]).sort((p,q)=>p[2]-q[2]);let y=y0;for(const o of H){if(o[2]>y+.001)P(a,b,y,o[2]);y=Math.max(y,o[3]);}if(y<y1-.001)P(a,b,y,y1);}};
  // okno: s = směr ven (-1 ulice, 1 zahrada), l = líc zdi
  const okno=([x0,x1,y0,y1,n],l,s)=>{const z=l-s*.17,zz=l-s*.24,f=.055;
    kv('sklo',x0+.03,x1-.03,y0+.03,y1-.03,z-s*.035,z-s*.03);
    kv('bila',x0,x1,y0,y0+f,z,zz);kv('bila',x0,x1,y1-f,y1,z,zz);kv('bila',x0,x0+f,y0,y1,z,zz);kv('bila',x1-f,x1,y0,y1,z,zz);const w=(x1-x0)/n;
    for(let i=0;i<n;i++){const a=x0+w*i,b=a+w,g=.065,p=z+s*.018;kv('bila',a+.03,b-.03,y0+.03,y0+.03+g,p,z-s*.03);kv('bila',a+.03,b-.03,y1-.03-g,y1-.03,p,z-s*.03);kv('bila',a+.012,a+.03+g,y0+.03,y1-.03,p,z-s*.03);kv('bila',b-.03-g,b-.012,y0+.03,y1-.03,p,z-s*.03);
      if(i===n-1)kv('kov',a+.055,a+.078,(y0+y1)/2-.06,(y0+y1)/2+.06,p+s*.0,p+s*.012);}
    kv('bila',x0-.09,x1+.09,y0-.035,y0-.005,l-s*.16,l+s*.045);};
  const spaleta=([x0,x1,y0,y1],l,s)=>{   // šedé hladké spaleta: špalety a tenký rám na líci
    kv('seda',x0-.012,x0,y0,y1,l-s*.24,l+s*.004);kv('seda',x1,x1+.012,y0,y1,l-s*.24,l+s*.004);kv('seda',x0-.012,x1+.012,y1,y1+.012,l-s*.24,l+s*.004);kv('seda',x0-.012,x1+.012,y0-.012,y0,l-s*.24,l+s*.004);};

  // ---- ulice: hlavní část ----
  {const l=ZED_U,O=[...OKNA_U,VRATA];stena('omitka',LOM_S-.02,S0,-.3,8.46,l,l+.3,O);
   for(const o of OKNA_U){okno(o,l,-1);spaleta(o,l,-1);const q=[[o[0]-R,o[1]+R,o[2]-.01,o[3]+R]];stena('seda',q[0][0],q[0][1],q[0][2],q[0][3],l-.006,l,[o]);}
   for(const [y0,y1] of [[3.3,4.8],[6.44,7.94]]){const a=u(4.18),b=u(3.17);kv('seda',a,b,y0,y1,l-.005,l);for(const y of [y0,y1])kv('spara',a-1.6,b+2.4,y-.008,y+.008,l-.007,l-.004);for(const x of [a,b,u(5.78),u(.77)])kv('spara',x-.007,x+.007,y0,y1,l-.008,l-.004);}
   // vrata, stříška nad nimi, záplata s průduchy, schránky, sokl
   const [a,b,c,e]=VRATA;kv('vrata',a,b,c,e,l+.16,l+.2);for(let i=1;i<4;i++)kv('spara',a+(b-a)*i/4-.006,a+(b-a)*i/4+.006,c,e,l+.154,l+.16);kv('kov',a+(b-a)*.56,a+(b-a)*.56+.14,1.0,1.03,l+.12,l+.16);
   kv('striska',u(3.3),u(.32),2.11,2.19,-.95,l);kv('lepenka',u(3.33),u(.29),2.19,2.27,-1.0,l);
   kv('seda',3.05,4.35,1.3,1.95,l-.012,l);kv('omitka',LOM_S,S0,-.3,1.11,l-.014,l);D.omitka.pop();stena('omitka',LOM_S,S0,-.3,1.11,l-.014,l,[VRATA]);}
  // ---- ulice: předsazené schodiště ----
  {const l=ZED_S;stena('omitka',0,LOM_S,.2,8.46,l,l+.3,[...OKNA_S,DVERE]);kv('omitka',LOM_S-.01,LOM_S,.2,8.46,l,ZED_U);
   const q=[u(7.9),u(6.45),4.745,7.9];stena('seda',q[0],q[1],q[2],q[3],l-.006,l,OKNA_S);for(const o of OKNA_S){okno(o,l,-1);spaleta(o,l,-1);}
   for(const y of [q[2],6.245,7.2,q[3]])kv('spara',q[0],q[1],y-.008,y+.008,l-.008,l-.004);for(const x of [q[0],q[1]])kv('spara',x-.007,x+.007,q[2],q[3],l-.008,l-.004);
   const [a,b,c,e]=DVERE,z=l+.16;spaleta(DVERE,l,-1);kv('bila',a,b,c,e,z+.03,z+.06);kv('bila',a,a+.06,c,e,z,z+.05);kv('bila',b-.06,b,c,e,z,z+.05);kv('bila',a,b,e-.06,e,z,z+.05);
   const m=b-.40;kv('bila',m-.03,m+.03,c,e,z,z+.05);kv('sklo',m+.05,b-.08,c+.14,e-.1,z+.018,z+.024);kv('sklo',a+.36,a+.52,c+.2,e-.22,z+.018,z+.024);kv('bila',a+.07,m-.04,c+.03,e-.07,z+.022,z+.04);kv('kov',m-.11,m-.085,c+.7,c+1.35,z-.03,z-.005);kv('kov',m-.11,m-.085,c+.74,c+.77,z-.01,z+.03);kv('kov',m-.11,m-.085,c+1.28,c+1.31,z-.01,z+.03);
   kv('striska',u(8.1),u(6.25),3.19,3.28,-1.3,l);kv('lepenka',u(8.13),u(6.22),3.28,3.38,-1.35,l);kv('beton',a-.1,b+.1,.86,1.04,-.95,l+.2);
   kv('schranka',u(6.42),u(6.12),1.95,2.22,l-.12,l);kv('schranka',u(6.42),u(6.12),2.25,2.52,l-.12,l);kv('seda',a-.28,a-.1,2.55,2.75,l-.015,l);}
  // ---- zahrada ----
  {const l=ZED_Z;stena('omitka',0,S0,-.3,8.5,l-.3,l,[...OKNA_Z,...DVERE_Z]);for(const o of OKNA_Z){okno(o,l,1);spaleta(o,l,1);}
   for(const [x0,x1,y0,y1] of DVERE_Z){okno([x0,x1,y0,y1,1],l,1);kv('bila',x0+.05,x1-.05,y0+.1,y0+.55,l-.19,l-.15);spaleta([x0,x1,y0,y1],l,1);}
   // dnešní balkony: dole svislé tyče, nahoře plné výplně
   const z1=9.93;kv('beton',4.13,S0-.13,2.25,2.39,l,z1);kv('beton',4.2,S0,5.30,5.43,l,z1);
   const zab=(a,b,z,y0,y1)=>{kv('zelezo',a,b,y1-.03,y1,z-.02,z+.02);kv('zelezo',a,b,y0,y0+.03,z-.012,z+.012);for(let x=a+.05;x<b;x+=.11)kv('zelezo',x-.007,x+.007,y0,y1,z-.007,z+.007);};
   zab(4.15,S0-.15,z1-.05,2.5,3.4);for(const x of [4.17,S0-.17]){kv('zelezo',x-.02,x+.02,3.37,3.4,l,z1-.05);for(let z=l+.08;z<z1-.06;z+=.11)kv('zelezo',x-.007,x+.007,2.5,3.4,z-.007,z+.007);}
   for(const [a,b] of [[4.36,6.36],[6.39,8.39]])kv('vypln',a,b,5.54,6.42,z1-.06,z1-.04);for(const x of [4.28,S0-.06])kv('vypln',x-.01,x+.01,5.54,6.42,l+.05,z1-.06);kv('zelezo',4.27,S0-.05,6.42,6.46,z1-.07,z1-.03);for(const x of [4.3,6.375,8.4])kv('zelezo',x-.02,x+.02,5.43,6.44,z1-.07,z1-.03);}
  // okapový chodník v místě, kam přijde zateplení
  kv('beton',LOM_S,4.93,.5,.875,-.67,ZED_U);kv('beton',4.93,S0,-.3,-.035,-.67,ZED_U);kv('beton',0,LOM_S,.5,.875,-1.01,ZED_S);kv('beton',0,6.1,.5,1.24,ZED_Z,9.02);kv('beton',7.7,S0,.5,1.24,ZED_Z,9.02);kv('beton',6.1,7.7,-.3,-.035,ZED_Z,9.02);
  // svod na rozhraní k č. 113 a pod střechou
  {const g=new THREE.CylinderGeometry(.05,.05,7.5,12);g.translate(S0-.09,4.65,ZED_U-.08);(D.$svod=[]).push(g);const h=g.clone();h.translate(-S0+.18,0,ZED_Z-ZED_U+.16);D.$svod.push(h);}

  // ---- materiály: všechno kreslené ----
  let seed=7;const rnd=()=>(seed=(seed*16807)%2147483647)/2147483647;
  const V=mobil?512:1024,pl=(w,h)=>{const c=document.createElement('canvas');c.width=w;c.height=h;return [c,c.getContext('2d')];};
  // stará okrová škrábaná omítka na celé průčelí: zrno, světlejší a tmavší mapy, zatekliny pod parapety a římsou
  const omitkaT=(()=>{const [c,q]=pl(V,V);q.fillStyle='#bb9f78';q.fillRect(0,0,V,V);
    for(let i=0;i<70;i++){const x=rnd()*V,y=rnd()*V,r=V*(.05+rnd()*.16),g=q.createRadialGradient(x,y,0,x,y,r),t=rnd()<.5;g.addColorStop(0,t?'rgba(74,56,40,.13)':'rgba(200,168,122,.12)');g.addColorStop(1,'rgba(0,0,0,0)');q.fillStyle=g;q.fillRect(0,0,V,V);}
    for(let i=0;i<60;i++){const x=rnd()*V,y=rnd()*V*.75,w=V*(.01+rnd()*.03),h=V*(.12+rnd()*.3),t=rnd()<.6;for(let k=0;k<12;k++){const o=.035*Math.sin(Math.PI*(k+.5)/12),g=q.createLinearGradient(0,y,0,y+h);g.addColorStop(0,'rgba(0,0,0,0)');g.addColorStop(.15,t?`rgba(66,52,42,${o*4})`:`rgba(214,188,146,${o*3.4})`);g.addColorStop(1,'rgba(0,0,0,0)');q.fillStyle=g;q.fillRect(x+w*k/12,y,w/12+.5,h);}}
    let g=q.createLinearGradient(0,0,0,V*.12);g.addColorStop(0,'rgba(50,40,34,.42)');g.addColorStop(1,'rgba(50,40,34,0)');q.fillStyle=g;q.fillRect(0,0,V,V*.12);g=q.createLinearGradient(0,V*.84,0,V);g.addColorStop(0,'rgba(190,148,92,0)');g.addColorStop(1,'rgba(196,150,90,.4)');q.fillStyle=g;q.fillRect(0,V*.84,V,V*.16);
    for(let i=0;i<V*V/22;i++){q.fillStyle=rnd()<.5?'rgba(52,40,28,.2)':'rgba(232,208,168,.17)';q.fillRect(rnd()*V,rnd()*V,1+rnd()*1.3,1+rnd()*1.3);}
    const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;return t;})();
  const zrno=(()=>{const [c,q]=pl(256,256);q.fillStyle='#808080';q.fillRect(0,0,256,256);for(let i=0;i<9000;i++){const v=70+rnd()*150|0;q.fillStyle=`rgba(${v},${v},${v},.5)`;q.fillRect(rnd()*256,rnd()*256,1+rnd()*2.4,1+rnd()*2.4);}const t=new THREE.CanvasTexture(c);t.wrapS=t.wrapT=THREE.RepeatWrapping;t.repeat.set(9,9);t.anisotropy=4;return t;})();
  const M=(o)=>new THREE.MeshStandardMaterial(o),MAT={omitka:M({map:omitkaT,bumpMap:zrno,bumpScale:1.6,roughness:.97}),seda:M({color:'#aca28f',roughness:.93,bumpMap:zrno,bumpScale:.5}),spara:M({color:'#4c443a',roughness:1}),bila:M({color:'#eceeec',roughness:.38}),sklo:M({color:'#1f282d',roughness:.07,metalness:.35,envMapIntensity:1.25}),
    vrata:M({color:'#4b4039',roughness:.62}),striska:M({color:'#b59c76',roughness:.95}),lepenka:M({color:'#2e2f33',roughness:.85}),kov:M({color:'#9a9c9e',roughness:.35,metalness:.8}),schranka:M({color:'#25272a',roughness:.5,metalness:.3}),beton:M({color:'#8f8b83',roughness:.95}),zelezo:M({color:'#3a3d3c',roughness:.6,metalness:.4}),vypln:M({color:'#bdb7a8',roughness:.6}),svod:M({color:'#6a4334',roughness:.55,metalness:.3})};
  for(const k in D){if(k[0]==='$')continue;const L=D[k],P=[],N=[],U=[],I=[];
    for(const [x0,x1,y0,y1,z0,z1] of L)for(const [n,q] of [[[0,0,-1],[[x1,y0,z0],[x0,y0,z0],[x0,y1,z0],[x1,y1,z0]]],[[0,0,1],[[x0,y0,z1],[x1,y0,z1],[x1,y1,z1],[x0,y1,z1]]],[[-1,0,0],[[x0,y0,z0],[x0,y0,z1],[x0,y1,z1],[x0,y1,z0]]],[[1,0,0],[[x1,y0,z1],[x1,y0,z0],[x1,y1,z0],[x1,y1,z1]]],[[0,1,0],[[x0,y1,z1],[x1,y1,z1],[x1,y1,z0],[x0,y1,z0]]],[[0,-1,0],[[x0,y0,z0],[x1,y0,z0],[x1,y0,z1],[x0,y0,z1]]]]){
      const b=P.length/3;for(const p of q){P.push(...p);N.push(...n);U.push(n[0]?(p[2]+1.5)/8.8:p[0]/8.8,(p[1]+.3)/8.8);}I.push(b,b+1,b+2,b,b+2,b+3);}
    const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(P,3));g.setAttribute('normal',new THREE.Float32BufferAttribute(N,3));g.setAttribute('uv',new THREE.Float32BufferAttribute(U,2));g.setIndex(I);grp.add(new THREE.Mesh(g,MAT[k]));}
  for(const g of D.$svod)grp.add(new THREE.Mesh(g,MAT.svod));
  grp.traverse(o=>{if(o.isMesh){dnesni(THREE,o.geometry);o.castShadow=o.receiveShadow=true;o.raycast=()=>{};o.material.userData.st=true;o.material.name='pred_fasada';}});
  return grp;}
