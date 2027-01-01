// Předprostor domu: jak vypadá dnes a jak vypadá rozestavěný, když jsou hotové nové zídky a chybí dlažba.
// Používá to srovnání Dnes a potom i postup stavby. Nový předprostor je v modelu domu, v těchhle stavech ho schová `predek` v pohled.js.
// Tvary a barvy jsou nakreslené podle skutečnosti (žádná fotka). Souřadnice jako ve starafasada.js.
import {dnesni} from './starafasada.js';
export const Z0=-5.37,NAJ=[[-5.37,.808],[-4.9,.77],[-1.1,.02],[-.75,-.035],[-.3,-.04]];   // hrana chodníku a podélný profil dnešního vjezdu
const plocha=x=>.905-.0135*x;   // spád dlažby před vchodem napříč domem
// nové zídky: x0,x1,z0,z1, spodek základu, horní hrana základu, horní hrana zdi; cihelný obklad přijde až nakonec
export const ZIDKY=[[4.9,5.06,-4.5,-2.7,-.45,-.1,.84],[4.9,5.06,-2.7,-.88,-1.0,-.55,.84],[8.4,8.58,-5.25,-3.2,-.45,-.05,1.5],[8.4,8.58,-3.2,-.9,-1.0,-.55,1.5],[-.02,.14,-5.25,-1.0,.1,.45,1.22],[.14,.76,-4.5,-4.34,.1,.45,1.22],[.14,.76,-5.25,-5.1,.1,.45,1.9],[.62,.76,-5.1,-4.5,.1,.45,1.9]];

// fotografický povrch z modely/textury_pred; telefon ho zmenší na čtvrtinu a reliéf nenačítá
export function fotoTex(THREE,n,mobil,barva=1){const t=new THREE.TextureLoader().load((window.ot||(u=>u))('modely/textury_pred/'+n+'.webp'),t=>{if(!mobil)return;const c=document.createElement('canvas');c.width=c.height=512;c.getContext('2d').drawImage(t.image,0,0,512,512);t.image=c;t.needsUpdate=true;});
  t.wrapS=t.wrapT=THREE.RepeatWrapping;t.anisotropy=8;if(barva)t.colorSpace=THREE.SRGBColorSpace;return t;}

export function postavPredek(THREE,{mobil=false}={}){
  let sd=11;const rnd=()=>(sd=(sd*16807)%2147483647)/2147483647;
  // povrchy jsou z fotografií (zdroje/scripts/foto_predek.py), číslo = strana čtverce textury v metrech
  const M=o=>new THREE.MeshStandardMaterial(o),F=(n,m,o)=>{const a=fotoTex(THREE,n,mobil),b=mobil?null:fotoTex(THREE,n+'_n',mobil,0);a.repeat.set(1/m,1/m);if(b)b.repeat.set(1/m,1/m);return M({map:a,normalMap:b,...o});};
  const MAT={dlazba:()=>F('dlazba',2,{roughness:.94}),sesti:()=>F('sesti',1.6,{roughness:.92}),vjezd:()=>F('vjezd',2,{roughness:.97}),beton:()=>F('beton',2.2,{roughness:.96}),stary:()=>F('stary',1.3,{roughness:.98}),hlina:()=>F('hlina',1.3,{roughness:1}),
    sterk:()=>F('sterk',1.1,{roughness:1}),zelezo:()=>M({color:'#232425',roughness:.55,metalness:.45}),plast:()=>M({color:'#26282a',roughness:.58}),popis:()=>M({color:'#c9cac6',roughness:.7}),brectan:()=>M({color:'#ffffff',vertexColors:true,roughness:.62,side:THREE.DoubleSide}),stin:()=>M({color:'#1c2a18',roughness:1})};

  const skupina=(jmeno,plan)=>{const g=new THREE.Group(),D={},X={};g.name=jmeno;
    // kvádr s vodorovným spodkem; horní hrana může klesat podél z (y1 u ulice, y2 u domu) i napříč (o dx na metr)
    const kv=(m,x0,x1,y0,y1,z0,z1,y2=y1,dx=0)=>(D[m]||(D[m]=[])).push([x0,x1,y0,y1,z0,z1,y2,dx]);
    plan(kv,(m,geo)=>(X[m]||(X[m]=[])).push(geo));
    for(const k in D){const P=[],N=[],U=[],I=[];for(const [x0,x1,y0,y1,z0,z1,y2,dx] of D[k]){const w=(x1-x0)*dx,a=[x0,y1,z0],b=[x1,y1+w,z0],c=[x1,y2+w,z1],d=[x0,y2,z1],A=[x0,y0,z0],B=[x1,y0,z0],C=[x1,y0,z1],E=[x0,y0,z1],s=(y2-y1)/(z1-z0),l=Math.hypot(s,1,dx);
        for(const [n,q] of [[[-dx/l,1/l,-s/l],[d,c,b,a]],[[0,0,-1],[B,A,a,b]],[[0,0,1],[E,C,c,d]],[[-1,0,0],[A,E,d,a]],[[1,0,0],[C,B,b,c]]]){const i=P.length/3;for(const p of q){P.push(...p);N.push(...n);U.push(...(Math.abs(n[0])>.7?[p[2],p[1]]:n[1]>.5?[p[0],p[2]]:[p[0],p[1]]));}I.push(i,i+1,i+2,i,i+2,i+3);}}
      const q=new THREE.BufferGeometry();q.setAttribute('position',new THREE.Float32BufferAttribute(P,3));q.setAttribute('normal',new THREE.Float32BufferAttribute(N,3));q.setAttribute('uv',new THREE.Float32BufferAttribute(U,2));q.setIndex(I);(X[k]||(X[k]=[])).push(q);}
    for(const k in X){const m=MAT[k]();for(const q of X[k])g.add(new THREE.Mesh(q,m));}
    g.traverse(o=>{if(o.isMesh){dnesni(THREE,o.geometry);o.castShadow=o.receiveShadow=true;o.raycast=()=>{};o.material.userData.st=true;o.material.name='pred_predek';}});return g;};
  const vjezd=(kv,m,x0,x1,dy=0)=>{for(let i=0;i<NAJ.length-1;i++)kv(m,x0,x1,-.5,NAJ[i][1]+dy,NAJ[i][0],NAJ[i+1][0],NAJ[i+1][1]+dy);};
  const plot=(kv,a,b,y0,y1,osa,c)=>{const t=(u,v,p,q,w)=>osa==='x'?kv('zelezo',u,v,p,q,c-w,c+w):kv('zelezo',c-w,c+w,p,q,u,v);t(a,b,y1-.025,y1,.018);t(a,b,y0+.06,y0+.08,.012);const n=Math.max(1,Math.round((b-a)/.125));for(let i=0;i<=n;i++){const u=a+(b-a)*i/n,w=i%8?.007:.016;t(u-w,u+w,i%8?y0+.07:y0,y1-.01,w);}};

  const dnes=skupina('pred_predek',(kv,geo)=>{
    // stání z tmavé drobné dlažby a světlejší šestihranná cesta ke vchodu
    kv('dlazba',2.55,4.78,.4,plocha(2.55),Z0,-.66,plocha(2.55),-.0135);kv('sesti',.84,2.55,.4,plocha(.84),Z0,-1.0,plocha(.84),-.0135);
    // vjezd: starý hrubý beton až k vratům
    vjezd(kv,'vjezd',4.93,8.42);
    // betonová zídka mezi vjezdem a stáním, u chodníku se ztrácí v dlažbě
    kv('stary',4.77,4.93,-.5,.93,-4.35,-.33);kv('stary',4.77,4.93,-.1,.845,-5.0,-4.35,.93);kv('stary',4.77,4.93,-.1,.835,Z0,-5.0);kv('beton',4.755,4.945,.93,.955,-4.3,-.33);
    // zídka k č. 113: omítnutý starý beton s deskou nahoře, u chodníku sloupek z tvárnic a kousek plotu
    kv('stary',8.42,8.6,-.5,1.38,-4.75,-.33);kv('beton',8.395,8.62,1.38,1.43,-4.75,-.33);kv('beton',8.3,8.62,-.1,1.17,Z0,-4.75);plot(kv,-5.26,-4.79,1.17,1.97,'z',8.46);
    // záhon k č. 117: nízká omítnutá zídka, plůtek, břečťan a popelnice
    kv('stary',-.05,.84,.4,1.24,-4.76,-4.6);kv('beton',-.07,.86,1.24,1.275,-4.78,-4.58);kv('beton',.76,.84,.4,.955,-4.6,-1.3);kv('hlina',-.05,.76,.4,.96,-4.6,-1.0);kv('hlina',-.05,.84,.4,.9,Z0,-4.76);kv('beton',.0,.84,.4,.9,-1.3,-.98);
    plot(kv,0,.82,1.275,1.95,'x',-4.68);plot(kv,-4.68,-1.1,1.0,1.95,'z',-.02);
    kv('plast',.3,.76,.97,1.83,-4.5,-4.02,1.86);kv('plast',.275,.785,1.83,1.875,-4.54,-3.98,1.93);kv('popis',.46,.6,1.45,1.6,-4.507,-4.5);
    // břečťan: tmavé jádro a listy kolem něj
    kv('stin',.04,.62,.95,1.5,-3.86,-1.35);const n=mobil?900:3000,P=[],N=[],C=[],I=[],v=new THREE.Vector3(),e=new THREE.Vector3(),f=new THREE.Vector3(),c=new THREE.Color();
    for(let i=0;i<n;i++){const z=-3.9+rnd()*2.6,u=rnd(),h=1.52+.13*Math.sin(z*2.3)+.07*Math.sin(z*7.1);let x,y;if(u<.5){x=.02+rnd()*.64;y=h+(rnd()-.35)*.12;v.set(0,1,0);}else{const s=u<.85;x=s?.66+(rnd()-.4)*.1:-.0;y=.96+rnd()*(h-.96);v.set(s?1:-1,.35,0);}
      v.x+=(rnd()-.5)*1.1;v.y+=(rnd()-.5)*.7;v.z+=(rnd()-.5)*1.1;v.normalize();e.set(rnd()-.5,rnd()-.5,rnd()-.5).cross(v).normalize();f.crossVectors(v,e);const r=.035+rnd()*.03,b=P.length/3;c.setHSL(.25+rnd()*.06,.24+rnd()*.12,.10+rnd()*.12);
      for(const [p,q] of [[0,-1],[.85,-.15],[.45,.55],[0,1.1],[-.45,.55],[-.85,-.15]]){P.push(x+(e.x*p+f.x*q)*r,y+(e.y*p+f.y*q)*r,z+(e.z*p+f.z*q)*r);N.push(v.x,v.y,v.z);C.push(c.r,c.g,c.b);}I.push(b,b+1,b+2,b,b+2,b+3,b,b+3,b+4,b,b+4,b+5);}
    const q=new THREE.BufferGeometry();q.setAttribute('position',new THREE.Float32BufferAttribute(P,3));q.setAttribute('normal',new THREE.Float32BufferAttribute(N,3));q.setAttribute('color',new THREE.Float32BufferAttribute(C,3));q.setAttribute('uv',new THREE.Float32BufferAttribute(new Float32Array(P.length/3*2),2));q.setIndex(I);geo('brectan',q);});

  // rozestavěný stav: štěrk místo dlažby, hlína u záhonu; zídky kreslí postup stavby samostatně
  const hrube=skupina('stavba_predek',kv=>{kv('sterk',.76,4.9,.3,plocha(.76)-.09,Z0,-.33,plocha(.76)-.09,-.0135);vjezd(kv,'sterk',5.06,8.4,-.09);kv('hlina',.14,.76,.3,.86,-4.34,-1);kv('sterk',.14,.76,.3,.82,Z0,-4.34);kv('hlina',-.13,.14,.3,.8,Z0,-.58);kv('hlina',-.05,.84,.3,.8,-1.02,-.58);kv('hlina',4.9,5.06,-.5,.66,Z0,-4.5);kv('hlina',8.36,8.6,-.5,1.4,-.9,-.33);kv('hlina',8.58,8.64,-.5,1.33,Z0,-.9);});
  return {dnes,hrube};}
