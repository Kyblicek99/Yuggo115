// Trvalkové záhony v zahradě: rozmístění z modely/zahony.json, modely druhů z rostliny3d.js.
// Každý druh se kreslí najednou (instancovaně) ve třech úrovních: zblízka (hi), do střední vzdálenosti (md) a dál (lo).
import {rostlina,DRUHY} from './rostliny3d.js';
import {ZNACKA} from './vitr.js';
import {prosvit} from './grafika.js';
export {DRUHY};
export const cibule=k=>DRUHY[k].w<=.2;
export const MES=['leden','únor','březen','duben','květen','červen','červenec','srpen','září','říjen','listopad','prosinec'];
export const kveteni=k=>{const v=DRUHY[k].kv;return v?(v[0]===v[1]?MES[v[0]-1]:MES[v[0]-1]+'–'+MES[v[1]-1]):'nekvete, ozdobné listy';};
export function vytvorZahony(THREE,data,{near:N0=5,stred:S0=17,mobil=false,vitr=null,jmeno='zahony',ven=null,uPred=null}={}){
  const grp=new THREE.Group();grp.name=jmeno;const beds=data.zahony,S={};
  let sd=20;const rnd=()=>{sd=(sd*16807)%2147483647;return sd/2147483647;};
  const mat=new THREE.MeshStandardMaterial({vertexColors:true,side:THREE.DoubleSide,roughness:.72,metalness:0,envMapIntensity:.8});mat.name='zahon_rostliny';
  mat.onBeforeCompile=s=>{if(uPred){s.uniforms.uPred=uPred;s.vertexShader='uniform float uPred;\n'+s.vertexShader;}if(vitr){vitr.kvetina(s);s.uniforms.uDen=vitr.uni.uDen;}s.fragmentShader='uniform float uDen;\n'+s.fragmentShader.replace('#include <opaque_fragment>','outgoingLight+=diffuseColor.rgb*0.08*uDen;\n#include <opaque_fragment>');prosvit(s,{sila:.6,barva:[1.10,1.02,.62]});
    if(uPred)s.vertexShader=s.vertexShader.replace(/}\s*$/,'\n#ifdef USE_INSTANCING\nif(uPred>.1&&instanceMatrix[3].z<-1.)gl_Position=vec4(2.,2.,2.,1.);\n#endif\n}');};   // ve stavu před nástavbou nový záhon u vchodu ještě není; světlo prosvítající listy
  const Q=new THREE.Quaternion(),Y=new THREE.Vector3(0,1,0),V=new THREE.Vector3(),SC=new THREE.Vector3();
  beds.forEach((b,bi)=>b.rostliny.forEach(([k,x,y,z],ri)=>{const s=S[k]||(S[k]={k,I:[],hi:null,md:null,lo:null,sig:''});const sc=.88+rnd()*.22,l=.9+rnd()*.16;
    s.I.push({bi,ri,x,y,z,sc,m:new THREE.Matrix4().compose(V.set(x,y-.008,z),Q.setFromAxisAngle(Y,ven==null?rnd()*6.283:ven+(rnd()-.5)*.3),SC.set(sc*(.95+rnd()*.1),sc,sc*(.95+rnd()*.1))),c:new THREE.Color(l*(.96+rnd()*.08),l,l*(.94+rnd()*.1))});s.I[s.I.length-1].m.elements[3]=ZNACKA;}));
  const mk=(s,q)=>{const g=rostlina(THREE,s.k,q);const B=new THREE.Sphere(new THREE.Vector3(4.2,1.5,17),30);const im=new THREE.InstancedMesh(g,mat,s.I.length);im.name='zahon_'+s.k+(q===1?'':q?'_md':'_lo');im.boundingSphere=B;im.castShadow=!mobil||q===1;im.receiveShadow=true;im.setColorAt(0,s.I[0].c);im.count=0;im.userData.lo=q!==1;im.raycast=()=>{};grp.add(im);season(s,g);return im;};
  const dosah=k=>cibule(k)?(mobil?10:35):(mobil?45:130);   // na jakou vzdálenost se druh ještě kreslí (m)
  const Z={grp,beds,data,mesic:0,ready:false};let px=1e9,py=0,pz=0;const fw=new THREE.Vector3(),fp=new THREE.Vector3();
  function season(s,g){const d=DRUHY[s.k],m=Z.mesic,kv=d.kv;let f=true,list=true;
    if(m){const gr=/tis |Calam|Misc|Achnat|Molin|Desch|Sesl|Chasm|Boutel|Briza/.test(d.lat+' ');f=!!kv&&m>=kv[0]&&(m<=kv[1]||(gr&&m<=11));if(cibule(s.k))list=m>=kv[0]-1&&m<=kv[1]+1;if(d.let)f=list=m>=5&&m<=10;}
    s.vid=list;g.setDrawRange(0,f?g.userData.vse:g.userData.list);}
  Z.setMesic=m=>{Z.mesic=m;for(const s of Object.values(S))for(const q of ['hi','md','lo'])if(s[q])season(s,s[q].geometry);px=1e9;};
  // rozdělí rostliny na blízké a vzdálené; podrobné modely se vyrábějí postupně, aby se obraz nesekal
  // kam (telefon): rostliny mimo záběr se nekreslí, zbyde tak výkon na podrobnější květy; přepočet po otočení o 9°
  // z domu (Z.dal) stačí přepočet po dvou metrech a podrobné modely jen poblíž okna
  // pro stín stačí u všech rostlin nejjednodušší tvar; do obrazu se nekreslí
  Z.vZaberu=()=>{for(const s of Object.values(S))for(const o of [s.hi,s.md,s.lo])if(o&&o.visible&&o.count)return true;return false;};
  Z.stin=on=>{if(on)Z.ss=Z.vZaberu();if(!Z.ss)return;for(const s of Object.values(S)){if(!s.lo)continue;if(!s.st){const im=s.st=new THREE.InstancedMesh(s.lo.geometry,mat,s.I.length);im.name='zahon_stin';im.castShadow=true;im.visible=false;im.frustumCulled=false;im.raycast=()=>{};im.userData.lo=true;s.stV=-1;grp.add(im);}
    if(on){if(s.stV!==Z.posun){s.stV=Z.posun;s.I.forEach((i,j)=>s.st.setMatrixAt(j,i.m));s.st.instanceMatrix.needsUpdate=true;}s.vi=[s.hi,s.md,s.lo].filter(o=>o&&o.visible);for(const o of s.vi)o.visible=false;s.st.visible=!!s.vid;}else{for(const o of s.vi||[])o.visible=true;s.vi=null;s.st.visible=false;}}};
  Z.posun=0;let zkv=-1;
  Z.tick=(p,all,kam,zak)=>{const near=Z.dal?N0*.55:N0,stred=Z.dal?S0*.55:S0;let uh=-1;if(kam){kam.getWorldDirection(fw);const t=Math.tan(kam.fov*Math.PI/360);uh=Math.cos(Math.min(3,Math.atan(t*Math.hypot(1,kam.aspect))+.3));}
    const mv=Math.hypot(p.x-px,p.y-py,p.z-pz);if(mv<(Z.dal?2:.5)&&Z.ready&&!all&&(!zak||zkv===zak.on)&&(!kam||fw.dot(fp)>.9877))return;fp.copy(fw);if(zak)zkv=zak.on;let made=0,wait=false;
    for(const s of Object.values(S)){if(!s.lo)s.lo=mk(s,0);const nI=[],mI=[],fI=[];const far2=dosah(s.k)**2;if(s.vid)for(const i of s.I){const dx=i.x-p.x,dy=i.y+.3-p.y,dz=i.z-p.z,d2=dx*dx+dy*dy+dz*dz;if(uh>-1&&d2>6&&dx*fw.x+dy*fw.y+dz*fw.z<uh*Math.sqrt(d2))continue;if(zak&&zak.on&&d2>36&&zak.skryto(i.x,i.z,.5,i.y+DRUHY[s.k].h*1.2+.1,1))continue;if(d2<near*near)nI.push(i);else if(d2<stred*stred)mI.push(i);else if(d2<far2)fI.push(i);}
      if(nI.length&&!s.hi){if(made<2||all){s.hi=mk(s,1);made++;}else{wait=true;mI.push(...nI.splice(0));}}
      if(mI.length&&!s.md){if(made<4||all){s.md=mk(s,.5);made++;}else{wait=true;fI.push(...mI.splice(0));}}
      const kl=L=>L.map(i=>i.bi+'.'+i.ri).join(),sig=kl(nI)+'|'+kl(mI)+'|'+fI.length+'|'+(fI.length?fI.reduce((a,i)=>a+i.bi*131+i.ri,0):0);if(sig===s.sig)continue;s.sig=sig;
      for(const [L,im] of [[nI,s.hi],[mI,s.md],[fI,s.lo]]){if(!im)continue;L.forEach((i,j)=>{im.setMatrixAt(j,i.m);im.setColorAt(j,i.c);});im.count=L.length;im.visible=L.length>0;im.instanceMatrix.needsUpdate=true;im.instanceColor.needsUpdate=true;}}
    if(!wait){px=p.x;py=p.y;pz=p.z;Z.ready=true;}};
  // podrobné modely předem (počítač): po vstupu do modelu se už nic nevyrábí
  Z.predem=async(nap,krok)=>{const L=Object.values(S);for(let i=0;i<L.length;i++){for(const [n,q] of [['hi',1],['md',.5]])if(!L[i][n]){const o=L[i][n]=mk(L[i],q);o.setMatrixAt(0,L[i].I[0].m);o.count=1;L[i].sig='';}if(i%6===5){krok&&krok(i/L.length);await nap(0);}}};
  // rostlina pod paprskem: válec o výšce a šířce druhu
  Z.pick=(ray,max)=>{let best=null,bd=max;const o=ray.origin,d=ray.direction;for(const s of Object.values(S)){if(!s.vid)continue;const D=DRUHY[s.k],small=cibule(s.k);for(const i of s.I){const h=D.h*i.sc,y0=D.let?i.y-.25:i.y,r=Math.max(small?.035:.05,D.w*i.sc*(small?.3:.42)),ox=o.x-i.x,oz=o.z-i.z,a=d.x*d.x+d.z*d.z,b=ox*d.x+oz*d.z,c=ox*ox+oz*oz-r*r;let t;
      if(a<1e-9){if(c>0)continue;t=(i.y+h-o.y)/d.y;}else{const q=b*b-a*c;if(q<0)continue;const w=Math.sqrt(q);t=(-b-w)/a;const t2=(-b+w)/a,y=o.y+d.y*t;if(y>i.y+h&&d.y<0){t=(i.y+h-o.y)/d.y;if(t>t2)continue;}else if(y<y0||y>i.y+h)continue;}
      if(t>0&&t<bd){bd=t;best=i;best.k=s.k;}}}return best&&{...best,t:bd};};
  // přesun jedné rostliny; původní místo zůstává v s.p0
  const najdi=(bi,ri)=>{const r=beds[bi]&&beds[bi].rostliny[ri],s=r&&S[r[0]];return s&&s.I.find(i=>i.bi===bi&&i.ri===ri);};
  Z.druh=(bi,ri)=>{const r=beds[bi]&&beds[bi].rostliny[ri];return r?r[0]:null;};
  Z.puvodni=(bi,ri)=>{const i=najdi(bi,ri);return i?i.p0||[i.x,i.y,i.z]:null;};
  Z.presun=(bi,ri,[x,y,z])=>{const i=najdi(bi,ri);if(!i)return;if(!i.p0)i.p0=[i.x,i.y,i.z];i.x=x;i.y=y;i.z=z;i.m.setPosition(x,y-.008,z);Z.posun++;S[beds[bi].rostliny[ri][0]].sig='';px=1e9;};
  const inside=(L,x,z)=>{let c=false;for(let i=0,j=L.length-1;i<L.length;j=i++){const a=L[i],b=L[j];if((a[2]>z)!==(b[2]>z)&&x<(b[0]-a[0])*(z-a[2])/(b[2]-a[2])+a[0])c=!c;}return c;};
  Z.at=(x,z)=>{let i=beds.findIndex(b=>b.okraj.some(l=>inside(l,x,z)));if(i<0){let bd=.25;beds.forEach((b,k)=>b.okraj.forEach(l=>l.forEach(p=>{const d=Math.hypot(p[0]-x,p[2]-z);if(d<bd){bd=d;i=k;}})));}return i;};
  // zvýrazněný okraj: jasná linka viditelná i přes rostliny a svislý průsvitný pás
  const hl=new THREE.Group();hl.name='zahon_okraj';hl.visible=false;grp.add(hl);const M1=new THREE.MeshBasicMaterial({color:0xffcc00,transparent:true,opacity:.95,depthTest:false,depthWrite:false,side:THREE.DoubleSide,toneMapped:false}),M2=new THREE.MeshBasicMaterial({color:0xffcc00,transparent:true,opacity:.28,depthWrite:false,side:THREE.DoubleSide,toneMapped:false});
  Z.zvyrazni=i=>{hl.children.slice().forEach(o=>{hl.remove(o);o.geometry.dispose();});hl.visible=i!=null&&i>=0;Z.sel=hl.visible?i:null;if(!hl.visible)return;
    for(const l of beds[i].okraj){const P=[];for(let k=0;k<l.length-1;k++){const a=l[k],b=l[k+1],n=Math.max(1,Math.ceil(Math.hypot(b[0]-a[0],b[2]-a[2])/.12));for(let j=0;j<n;j++){const t=j/n;P.push([a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,a[2]+(b[2]-a[2])*t]);}}
      const n=P.length,rib=[],wall=[],I=[];P.forEach((p,k)=>{const a=P[(k+n-1)%n],b=P[(k+1)%n];let dx=b[0]-a[0],dz=b[2]-a[2];const q=Math.hypot(dx,dz)||1;dx/=q;dz/=q;rib.push(p[0]-dz*.022,p[1]+.05,p[2]+dx*.022,p[0]+dz*.022,p[1]+.05,p[2]-dx*.022);wall.push(p[0],p[1]-.05,p[2],p[0],p[1]+.3,p[2]);const e=(k+1)%n;I.push(2*k,2*k+1,2*e,2*k+1,2*e+1,2*e);});
      for(const [v,m,r] of [[rib,M1,998],[wall,M2,997]]){const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(v,3));g.setIndex(I);const o=new THREE.Mesh(g,m);o.renderOrder=r;o.raycast=()=>{};o.name='zahon_okraj';hl.add(o);}}};
  Z.pocty=i=>{const c={};for(const r of beds[i].rostliny)c[r[0]]=(c[r[0]]||0)+1;return c;};
  Z.stred=i=>{const L=beds[i].okraj.reduce((a,b)=>b.length>a.length?b:a),R=beds[i].rostliny,s=[0,0,0];R.forEach(r=>{for(let k=0;k<3;k++)s[k]+=r[k+1]/R.length;});return s;};
  return Z;}
