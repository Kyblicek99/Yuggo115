import {postavStarou,dnesni} from './starafasada.js';import {postavPredek} from './predek.js';
// Práce s pohledem: dnešní dům a nástavba vedle sebe, přehrání dne, průlet kolem domu (i do videa) a odkaz na přesné místo.
const uprav=(v,a,b)=>Math.max(a,Math.min(b,v));

// ---- dnes a potom: snímek se kreslí dvakrát, vlevo od čáry bez nástavby, se starou fasádou a se střechou podle městských dat ----
// Které části domu patří nástavbě, rozhoduje shader podle polohy (uPred), aby se nemusela měnit žádná geometrie.
// `predek` je nový předprostor (dlažba, zídky, plot, záhon, popelnice) bez auta; uPred 1 = schovat dům i předprostor, .4 = jen předprostor.
export const PRED=`uniform float uPred,uRez;bool predek(vec3 p){if(p.z<-5.36||p.z>(uPred>.5?-.33:p.x<2.57?-.83:-.54)||p.x<-.12||p.x>8.63||p.y<-.45||p.y>2.6)return false;
if(p.z>-.9&&p.y>(p.x<5.22?1.03:p.x>8.28?1.9:.1))return false;float h=p.x<2.6?9.:p.x<4.8?.917-.0135*p.x:p.x<5.12||p.x>8.33?9.:.06+max(0.,-.75-p.z)*.19;return p.y<h;}
bool pred(vec3 p){if(uPred>.1&&predek(p))return true;if(p.x<-.3||p.x>8.8||p.z<-2.6||p.z>11.2)return false;if(p.y>uRez)return true;if(uPred<.5)return false;if(p.y>8.42||p.y>7.55&&(p.z>8.86||p.z<-.72))return true;
if(p.z<.2&&p.x>(p.z<-.34?-.2:-.02)&&p.x<8.5){if(p.y>3.95||p.x>4.9&&p.y>1.9&&p.z>-1.5||p.x<2.75&&p.y>2.95&&p.z>-1.7)return true;if(p.x<2.75?p.z>-1.05&&p.y>.9:p.z>-.8&&p.y>(p.x>5.2?-.06:.9))return true;}
if(p.z>8.3&&p.x>-.02&&p.x<8.5&&(p.y>1.9&&p.z<10.4||p.z<9.&&p.y>(p.x>6.1&&p.x<7.7?-.06:1.2)))return true;
if(p.y>-.3&&p.z>9.37&&p.z<9.78&&(abs(p.x-.18)<.2||abs(p.x-4.65)<.2||abs(p.x-8.3)<.2))return true;return false;}\n`;
export function vytvorSrovnani(THREE,{renderer,composer,scene,sh,uPred,uFas,skryj,zmena,mobil}){
  let strecha=null;const MAPY=[null,null],CIST=[true,true],S={on:false,x:.5};
  const cara=document.createElement('div');cara.id='predPo';cara.hidden=true;cara.innerHTML='<span class="glass">Dnes</span><i role="slider" tabindex="0" aria-label="Hranice mezi dnešním domem a nástavbou" aria-valuemin="0" aria-valuemax="100"><b class="glass"><svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 7l-5 5 5 5M15 7l5 5-5 5"/></svg></b></i><span class="glass">Nástavba</span>';
  document.body.appendChild(cara);const tah=cara.querySelector('i'),poloz=x=>{S.x=uprav(x,.03,.97);cara.style.setProperty('--x',S.x*100+'%');tah.setAttribute('aria-valuenow',Math.round(S.x*100));};poloz(.5);
  tah.addEventListener('pointerdown',e=>{e.preventDefault();tah.setPointerCapture(e.pointerId);tah.onpointermove=q=>poloz(q.clientX/innerWidth);});for(const u of ['pointerup','pointercancel'])tah.addEventListener(u,()=>tah.onpointermove=null);
  tah.addEventListener('keydown',e=>{const k={ArrowLeft:-.03,ArrowRight:.03}[e.key];if(k){e.preventDefault();e.stopPropagation();poloz(S.x+k);}});
  // sedlová střecha s vikýřem podle modelu města: okap 8,8 m, hřeben 13,05 m v modelu
  function postav(){const g=new THREE.Group();g.name='pred_strecha';const c=document.createElement('canvas');c.width=c.height=128;const q=c.getContext('2d');q.fillStyle='#8d4b39';q.fillRect(0,0,128,128);
    for(let r=0;r<4;r++)for(let i=-1;i<5;i++){const x=i*32+(r%2)*16,y=r*32,o=((r*7+i*13)%5)/5;q.fillStyle=`rgb(${150+o*22|0},${78+o*14|0},${58+o*10|0})`;q.beginPath();q.moveTo(x+1,y);q.lineTo(x+31,y);q.lineTo(x+31,y+22);q.quadraticCurveTo(x+16,y+36,x+1,y+22);q.fill();q.strokeStyle='rgba(50,22,16,.55)';q.lineWidth=1.6;q.stroke();}
    const t=new THREE.CanvasTexture(c);t.wrapS=t.wrapT=THREE.RepeatWrapping;t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;
    const ta=new THREE.MeshStandardMaterial({map:t,roughness:.86,side:THREE.DoubleSide}),om=new THREE.MeshStandardMaterial({color:'#cbbfa9',roughness:.95,side:THREE.DoubleSide}),pl=new THREE.MeshStandardMaterial({color:'#6b6e70',roughness:.5,metalness:.4,side:THREE.DoubleSide}),sk=new THREE.MeshStandardMaterial({color:'#1b2024',roughness:.15,metalness:.2}),ci=new THREE.MeshStandardMaterial({color:'#8a4a38',roughness:.95});
    const plocha=(m,...P)=>{const [a,b,cc,d]=P.map(p=>new THREE.Vector3(...p)),L=a.distanceTo(b),H=a.distanceTo(d||cc),G=new THREE.BufferGeometry(),V=d?[a,b,cc,a,cc,d]:[a,b,cc],w=m===ta?1.0:1;G.setAttribute('position',new THREE.Float32BufferAttribute(V.flatMap(v=>v.toArray()),3));
      G.setAttribute('uv',new THREE.Float32BufferAttribute(d?[0,0,L/w,0,L/w,H/w,0,0,L/w,H/w,0,H/w]:[0,0,L/w,0,L/w/2,H/w],2));G.computeVertexNormals();const o=new THREE.Mesh(G,m);o.castShadow=o.receiveShadow=true;g.add(o);return o;};
    const kv=(m,x0,x1,y0,y1,z0,z1)=>{const o=new THREE.Mesh(new THREE.BoxGeometry(x1-x0,y1-y0,z1-z0),m);o.position.set((x0+x1)/2,(y0+y1)/2,(z0+z1)/2);o.castShadow=o.receiveShadow=true;g.add(o);};
    const A=0,B=8.48,H=13.05,Z=4.35,yo=8.62,zu=-1.02,zz=9.28,naZ=y=>zz-(y-yo)/(H-yo)*(zz-Z);
    plocha(ta,[A,yo,zu],[B,yo,zu],[B,H,Z],[A,H,Z]);plocha(ta,[B,yo,zz],[A,yo,zz],[A,H,Z],[B,H,Z]);for(const x of [A,B])plocha(om,[x,yo-.25,zu+.25],[x,yo-.25,zz-.25],[x,H-.03,Z]);
    for(const [z,s] of [[zu,-1],[zz,1]]){kv(om,A,B,yo-.24,yo-.02,Math.min(z,z-s*.55),Math.max(z,z-s*.55));kv(pl,A,B,yo-.09,yo+.03,Math.min(z,z+s*.13),Math.max(z,z+s*.13));}
    kv(ta,A,B,H-.05,H+.07,Z-.1,Z+.1);
    const x0=.73,x1=2.32,yt=11.0,zf=8.62;kv(om,x0,x1,8.9,yt,naZ(yt)+.02,zf);kv(pl,x0-.12,x1+.12,yt,yt+.08,naZ(yt)-.3,zf+.16);kv(sk,x0+.3,x1-.3,9.55,10.75,zf,zf+.03);
    kv(ci,.35,2.15,11.8,14.15,4.25,4.72);kv(pl,.28,2.22,14.15,14.22,4.18,4.79);kv(ci,4.13,5.55,11.1,13.2,2.45,2.95);for(const x of [4.4,4.84,5.28])kv(pl,x-.09,x+.09,13.2,13.45,2.61,2.79);g.traverse(o=>{if(o.isMesh){o.raycast=()=>{};o.material.userData.st=true;o.material.name='pred_strecha';}});g.add(postavStarou(THREE,{mobil}),postavPredek(THREE,{mobil}).dnes);g.traverse(o=>{if(o.isMesh)dnesni(THREE,o.geometry);});g.visible=false;scene.add(g);return g;}
  return {S,zapni(on,fas=false){if(on&&S.on&&S.fas!==fas)this.zapni(false);if(S.on===on)return;S.on=on;S.fas=fas;{const [a,b]=cara.querySelectorAll('span');a.textContent=fas?'Současná':'Dnes';b.textContent=fas?'Vaše volba':'Nástavba';}
    if(fas||S.byla){S.byla=on;cara.hidden=!on;document.body.classList.toggle('srovnani',on);if(!on)renderer.setScissorTest(false);zmena();return;}cara.hidden=!on;document.body.classList.toggle('srovnani',on);if(on){strecha||=postav();CIST[0]=CIST[1]=true;MAPY[1]=sh.map;}else{if(MAPY[0]&&MAPY[0]!==MAPY[1]){MAPY[0].dispose();MAPY[0]=null;}sh.map=MAPY[1]||sh.map;renderer.setScissorTest(false);}sh.needsUpdate=true;zmena();},
    kresli(){if(sh.needsUpdate)CIST[0]=CIST[1]=true;const v=renderer.getSize(new THREE.Vector2()),x=Math.round(v.x*S.x);renderer.setScissorTest(true);
      if(S.fas){renderer.setScissor(x,0,v.x-x,v.y);composer.render();const b=uFas().value;uFas().value=0;renderer.setScissor(0,0,x,v.y);composer.render();uFas().value=b;renderer.setScissorTest(false);return;}
      const dil=(i,a,b)=>{renderer.setScissor(a,0,b-a,v.y);sh.map=MAPY[i];sh.needsUpdate=CIST[i];composer.render();MAPY[i]=sh.map;CIST[i]=false;};
      dil(1,x,v.x);const zpet=skryj();uPred.value=1;strecha.visible=true;dil(0,0,x);uPred.value=0;strecha.visible=false;zpet();sh.map=MAPY[1];sh.needsUpdate=false;renderer.setScissorTest(false);}};}

// ---- přehrání dne: od svítání do tmy, potom se vrátí nastavený čas ----
export function vytvorDen({hodina,vyska,mobil,zmena}){
  const D={on:false};let t0=0,od=5,az=21,puv='',posl=0,krok='';
  D.stop=()=>{if(!D.on)return;D.on=false;hodina.step=krok;hodina.value=puv;hodina.dispatchEvent(new Event('input',{bubbles:true}));hodina.dispatchEvent(new Event('change',{bubbles:true}));zmena();};
  D.start=()=>{if(D.on)return;let a=4;while(a<11&&vyska(a)<-3)a+=.1;let b=13;while(b<23.5&&vyska(b)>-7)b+=.1;od=a;az=b;puv=hodina.value;krok=hodina.step;hodina.step='any';hodina.min=Math.min(+hodina.min,4);D.on=true;t0=performance.now();posl=0;zmena();};
  D.tick=n=>{if(!D.on)return;const k=(n-t0)/(mobil?20000:26000);if(k>=1.04){D.stop();return;}if(n-posl<(mobil?160:50))return;posl=n;hodina.value=od+(az-od)*Math.min(1,k);hodina.dispatchEvent(new Event('input',{bubbles:true}));};
  hodina.addEventListener('pointerdown',()=>{if(D.on){puv=hodina.value;D.stop();}});return D;}

// ---- průlet: ulicí k domu, nad střechu a zahradou zpátky ke dveřím ----
const TRASA=[[-34,3.2,-10.5, 4,5,2],[-18,2.6,-12, 5,6,2],[-3,3,-15.5, 4.3,6.5,0],[12,5,-15, 4,7,0],[21,12,-8, 4,8,3],[20,18,8, 4,8,4],[15,15,24, 4.3,6,6],[7,8,34, 4.3,4,8],[2.6,4,30, 4.3,3.8,9],[2.2,3.9,23, 4.6,4.2,8],[3.4,3.7,17.5, 5,4.4,8]];
export function vytvorPrulet(THREE,{cam,ctl,platno,zem,zmena,start,konec,zprava}){
  const F={on:false,video:false},P=new THREE.CatmullRomCurve3(TRASA.map(t=>new THREE.Vector3(t[0],t[1],t[2])),false,'centripetal'),G=new THREE.CatmullRomCurve3(TRASA.map(t=>new THREE.Vector3(t[3],t[4],t[5])),false,'catmullrom',.5),N=TRASA.length-1,MS=42000;let t0=0,rec=null,puv=null;const a=new THREE.Vector3(),g=new THREE.Vector3();
  const stopky=['pointerdown','keydown','wheel'],stop=e=>{if(e&&e.type==='keydown'&&/^(Shift|Control|Alt|Meta)/.test(e.key))return;F.stop();};
  F.stop=()=>{if(!F.on)return;F.on=false;stopky.forEach(k=>removeEventListener(k,stop,true));if(rec&&rec.state!=='inactive')rec.stop();rec=null;cam.fov=50;cam.updateProjectionMatrix();ctl.target.copy(g);ctl.enabled=true;ctl.update();document.body.classList.remove('film');konec();zmena();};
  F.start=video=>{if(F.on)return;start();F.on=true;F.video=!!video;t0=performance.now();ctl.enabled=false;document.body.classList.add('film');
    if(video){const T=['video/mp4;codecs=avc1.42E01E','video/webm;codecs=vp9','video/webm'].find(t=>window.MediaRecorder&&MediaRecorder.isTypeSupported(t));if(!T||!platno.captureStream){zprava('Tenhle prohlížeč neumí uložit video. Průlet se jen přehraje.');}
      else{const L=[];rec=new MediaRecorder(platno.captureStream(30),{mimeType:T,videoBitsPerSecond:14e6});rec.ondataavailable=e=>{if(e.data.size)L.push(e.data);};rec.onstop=()=>{if(!L.length)return;const u=URL.createObjectURL(new Blob(L,{type:T})),o=document.createElement('a');o.href=u;o.download='jugoslavska-115.'+(T.includes('mp4')?'mp4':'webm');o.click();setTimeout(()=>URL.revokeObjectURL(u),60000);zprava('Video se uložilo do stažených souborů.');};rec.start(1000);}}
    setTimeout(()=>{if(F.on)stopky.forEach(k=>addEventListener(k,stop,true));},400);zmena();};
  F.poloha=k=>{const s=k*k*(3-2*k)*.35+k*.65;P.getPoint(s,a);G.getPoint(s,g);const z=zem(a.x,a.z);if(z!=null&&a.y<z+1.5)a.y=z+1.5;cam.position.copy(a);cam.lookAt(g);cam.near=.12;cam.fov=48;cam.updateProjectionMatrix();ctl.target.copy(g);};
  F.tick=n=>{if(!F.on)return false;const k=(n-t0)/MS;if(k>=1){F.stop();return false;}F.poloha(k);return true;};return F;}

// ---- odkaz na přesný pohled: poloha, směr, datum, čas a objektiv v adrese ----
export const zapisPohled=o=>'#pohled='+[...o.p.map(v=>v.toFixed(2)),...o.g.map(v=>v.toFixed(2)),o.w?1:0,o.fov.toFixed(0),o.d,(+o.h).toFixed(2)].join(',');
export function ctiPohled(hash){const m=/^#pohled=(.+)$/.exec(hash||'');if(!m)return null;const a=decodeURIComponent(m[1]).split(','),n=a.slice(0,8).map(Number);if(a.length!==10||n.some(v=>!isFinite(v))||n.slice(0,6).some(v=>Math.abs(v)>900)||!/^\d{4}-\d\d-\d\d$/.test(a[8])||!isFinite(+a[9]))return null;
  return {p:n.slice(0,3),g:n.slice(3,6),w:!!n[6],fov:uprav(n[7],15,100),d:a[8],h:uprav(+a[9],4,23.75)};}
