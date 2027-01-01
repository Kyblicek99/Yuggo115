// Řez po patrech: dům je nad zvolenou výškou odříznutý (shader, uRez) a řezané zdivo vyplní deska z modely/rez.png (zdroje/interier/rez.py).
export const PATRA=[['S','Sklep',1.25],['A','1. NP',3.65],['B','2. NP',6.75],['C','3. NP',10.2],['D','4. NP',13.05]];
const X0=-.35,Z0=-1.6,X1=8.85,Z1=10.5;
export function vytvorRez(THREE,{scene,uRez,zmena}){
  const R={on:null,p:new THREE.Vector3()},grp=new THREE.Group();grp.name='rez';grp.visible=false;let data=null,desky=null;
  const popis=(t,m,x,y,z)=>{const c=document.createElement('canvas'),g=c.getContext('2d'),F='600 40px -apple-system,system-ui,sans-serif',G='400 34px -apple-system,system-ui,sans-serif';g.font=F;const w=Math.ceil(Math.max(g.measureText(t).width,120))+48;c.width=w;c.height=116;g.fillStyle='rgba(255,255,255,.9)';g.beginPath();g.roundRect(0,0,w,116,26);g.fill();g.textAlign='center';g.fillStyle='#1c1c1e';g.font=F;g.fillText(t,w/2,50);g.fillStyle='#5b5b60';g.font=G;g.fillText(m,w/2,94);
    const T=new THREE.CanvasTexture(c);T.colorSpace=THREE.SRGBColorSpace;const s=new THREE.Sprite(new THREE.SpriteMaterial({map:T,depthTest:false,toneMapped:false}));s.scale.set(w*.0058,116*.0058,1);s.position.set(x,y,z);s.renderOrder=30;s.raycast=()=>{};s.name='rez_popis';return s;};
  async function nacti(topeni){const i=new Image();i.src='modely/rez.png';await i.decode();const W=i.width,H=i.height/5;desky={};data=topeni;
    PATRA.forEach(([k,,y],n)=>{const c=document.createElement('canvas');c.width=W;c.height=H;const g=c.getContext('2d');g.drawImage(i,0,n*H,W,H,0,0,W,H);const d=g.getImageData(0,0,W,H),a=d.data;for(let q=0;q<a.length;q+=4){a[q+3]=a[q];a[q]=a[q+1]=a[q+2]=255;}g.putImageData(d,0,0);
      const t=new THREE.CanvasTexture(c);t.anisotropy=8;const o=new THREE.Group(),m=new THREE.Mesh(new THREE.PlaneGeometry(X1-X0,Z1-Z0).rotateX(-Math.PI/2).translate((X0+X1)/2,y+.004,(Z0+Z1)/2),new THREE.MeshBasicMaterial({name:'rez',color:'#34383f',alphaMap:t,map:null,alphaTest:.5,toneMapped:false,side:THREE.DoubleSide,fog:false}));
      // alphaMap čte zelenou složku, proto je v ní maska zdiva
      {const e=g.getImageData(0,0,W,H),b=e.data;for(let q=0;q<b.length;q+=4){b[q]=b[q+1]=b[q+2]=b[q+3];b[q+3]=255;}g.putImageData(e,0,0);t.needsUpdate=true;}
      m.name='rez';m.raycast=()=>{};m.castShadow=false;o.add(m);
      for(const [j,q] of Object.entries(data.mistnosti)){if(j[0]!==k)continue;const r=q.r.reduce((a,b)=>(b[2]-b[0])*(b[3]-b[1])>(a[2]-a[0])*(a[3]-a[1])?b:a);if((r[2]-r[0])*(r[3]-r[1])<1.6)continue;o.add(popis(q.n.replace(' s kuchyní','').replace(' a WC ve sklepě','').replace(' ve sklepě','').replace('Vstupní hala a WC','Hala'),q.S.toFixed(1).replace('.',',')+' m²',(r[0]+r[2])/2,y+.35,(r[1]+r[3])/2));}
      if(k==='S'){o.add(popis('Garáž','',6.5,y+.35,4.6),R.kotelna=popis('Kotelna','',1.23,y+.35,3.6));}
      o.visible=false;desky[k]=o;grp.add(o);});scene.add(grp);}
  R.popisky=true;R.grp=grp;R.h=null;R.y=()=>R.h??PATRA.find(p=>p[0]===R.on)[2];
  // plynulý řez v libovolné výšce, bez výplně zdiva a popisků místností (studie stěhování)
  R.plynule=h=>{if(!R.on)return;R.h=h;uRez.value=h;grp.visible=false;R.p.y=h-1.2;};
  R.ukaz=async(k,topeni)=>{if(k&&!desky)await nacti(await topeni());R.on=k;R.h=null;grp.visible=!!k;if(desky)for(const [j,o] of Object.entries(desky))o.visible=j===k;uRez.value=k?R.y():99;if(k)R.p.set(k==='S'?2.5:5,R.y()+.2,k==='C'?3:6);zmena();};
  return R;}
