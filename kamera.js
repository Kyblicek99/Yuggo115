// Pohled z navržené kamery před domem (Tapo C530WS, #326): skutečný záběr 88° × 46°, obraz 16 : 9, otáčení, noční černobílý obraz a datum s časem přes obraz.
// Kamera na fasádě se kreslí tady a jde posouvat po výšce (#354). Pokrytí předprostoru počítá zdroje/scripts/kamera_cely.py.
export const TAPO={h:88,v:46,pan:170,dolu:85,nahoru:20};
const STRED=[.28,5.17,-.882],R=.062,r=Math.PI/180,DL=.87,VYCH=4.3;
// uložené polohy; otočení 0 = kolmo do ulice, kladně ke garáži, sklon dolů
export const POLOHY=['Celý prostor','Vchod','Nájezd'];
// výška nad dlažbou, otočení a sklon tří poloh, kolik procent země a lidí (hruď a hlava) je v poloze Celý prostor vidět
const TAB=[[3.1,36,36,28,48,49,32,40,67],[3.4,42,38,26,54,56,34,53,78],[3.7,42,40,21,60,54,34,60,86],[4,30,46,20,62,48,36,60,71],[4.3,36,46,22,66,50,36,66,81],[4.6,36,48,24,68,52,38,71,85],[4.9,36,50,26,68,52,38,74,87],[5.2,36,52,30,70,52,40,75,89]];
const radek=v=>{let i=0;while(i<TAB.length-2&&v>TAB[i+1][0])i++;const a=TAB[i],b=TAB[i+1],u=Math.min(1,Math.max(0,(v-a[0])/(b[0]-a[0])));return a.map((x,k)=>x+(b[k]-x)*u);};
export function vytvorKameru(THREE,{ShaderPass,composer,cam,ctl,start,konec,zmena,cas,scene,dum}){
  const F={on:false,pan:0,sklon:50,cp:0,cs:50,prv:0,v:VYCH,pol:0},puv={p:new THREE.Vector3(),t:new THREE.Vector3(),f:50,n:.12};let fov=0,sek=-1,tah=null;const mez=(v,a,b)=>Math.min(b,Math.max(a,v)),b=new THREE.Vector3(),KL=new Set();
  try{const u=+localStorage.getItem('kamV');if(u>=3.1&&u<=5.2)F.v=u;}catch{}
  // kamera na fasádě: držák, rameno, kulové tělo a objektiv
  const G=new THREE.Group(),bila=new THREE.MeshStandardMaterial({color:0xd6d6d4,roughness:.45}),cerna=new THREE.MeshStandardMaterial({color:0x101113,roughness:.3});G.name='kameraTapo';
  const dil=(g,m,x,y,z,rx=0)=>{const o=new THREE.Mesh(g,m);o.position.set(x,y,z);o.rotation.x=rx;o.castShadow=true;G.add(o);};
  dil(new THREE.BoxGeometry(.09,.09,.022),bila,0,.037,.089);dil(new THREE.CylinderGeometry(.022,.022,.085,16),bila,0,.057,.043,Math.PI/2);dil(new THREE.CylinderGeometry(.046,.046,.047,24),bila,0,.05,0);dil(new THREE.SphereGeometry(.052,24,16),bila,0,0,0);dil(new THREE.CylinderGeometry(.026,.026,.02,20),cerna,0,-.028,-.045,Math.PI/2-.6);
  scene.add(G);const umisti=()=>{STRED[1]=DL+F.v;G.position.set(...STRED);G.updateMatrixWorld(true);};umisti();
  // scéna se kreslí rovným objektivem o něco šířeji a tady se převede na skutečný širokoúhlý obraz (stejný úhel = stejná vzdálenost v obraze)
  const P=new ShaderPass({uniforms:{tDiffuse:{value:null},uW:{value:new THREE.Vector2()},uS:{value:new THREE.Vector2()},uN:{value:0},uT:{value:0}},
    vertexShader:'varying vec2 vUv;void main(){vUv=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
    fragmentShader:`uniform sampler2D tDiffuse;uniform vec2 uW,uS;uniform float uN,uT;varying vec2 vUv;
float sum(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
void main(){vec2 q=(vUv*2.-1.)*uS;if(max(abs(q.x),abs(q.y))>1.){gl_FragColor=vec4(vec3(.012),1.);return;}
vec2 t=q*vec2(${(TAPO.h/2*r).toFixed(5)},${(TAPO.v/2*r).toFixed(5)});float l=length(t);vec2 s=l>1e-4?t*tan(l)/l:t;vec3 c=texture2D(tDiffuse,s/uW*.5+.5).rgb;
float sd=sum(floor((q*.5+.5)*vec2(960.,540.))+floor(uT*15.)*7.13)-.5;
float g=dot(c,vec3(.3,.59,.11)),ir=1.-smoothstep(.15,1.15,length(q*vec2(1.,.8)));float x=g*(.9+.8*ir)+.02*ir;vec3 n=vec3(pow(min(1.,x/(1.+x)*1.35),.85))+sd*.045;
c=mix(c+sd*.012,n,uN)*(1.-.16*dot(q,q)*.5);gl_FragColor=vec4(c,1.);}`});P.enabled=false;composer.addPass(P);
  const o=document.createElement('div');o.id='tapo';o.hidden=true;o.setAttribute('role','dialog');o.setAttribute('aria-label','Pohled z kamery před domem');
  o.innerHTML=`<div class="tpO"><time></time><b>Před domem</b></div><label class="tpV"><span>Výška nad dlažbou <b></b></span><input type="range" min="3.1" max="5.2" step="0.1" aria-label="Výška kamery nad dlažbou"><small></small></label><div class="tpB">${POLOHY.map((n,i)=>`<button type="button" data-i="${i}" aria-pressed="false">${n}</button>`).join('')}<button type="button" class="tpX" aria-label="Zavřít pohled z kamery"><svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M6 6l12 12M18 6 6 18"/></svg></button></div>`;
  document.body.appendChild(o);const ram=o.querySelector('.tpO'),hod=o.querySelector('time'),B=[...o.querySelectorAll('[data-i]')],rV=o.querySelector('.tpV input'),bV=o.querySelector('.tpV b'),sV=o.querySelector('.tpV small');
  const otoc=(p,s)=>{F.cp=mez(p,-TAPO.pan,TAPO.pan);F.cs=mez(s,-TAPO.nahoru,TAPO.dolu);F.pol=-1;znac();};
  const znac=()=>B.forEach((q,i)=>q.setAttribute('aria-pressed',String(i===F.pol)));
  const poloha=i=>{const t=radek(F.v);otoc(t[1+2*i],t[2+2*i]);F.pol=i;znac();};
  const popis=()=>{const t=radek(F.v),c=F.v.toFixed(1).replace('.',',');bV.textContent=c+' m';rV.value=F.v;rV.setAttribute('aria-valuetext',c+' metru');sV.textContent=`Vidí ${Math.round(t[7])} % země a ${Math.round(t[8])} % lidí`;};popis();
  F.vyska=v=>{F.v=mez(Math.round(v*10)/10,3.1,5.2);umisti();popis();try{localStorage.setItem('kamV',F.v);}catch{}if(F.pol>=0){poloha(F.pol);F.pan=F.cp;F.sklon=F.cs;}};
  rV.addEventListener('input',()=>F.vyska(+rV.value));
  o.querySelector('.tpB').addEventListener('click',e=>{const q=e.target.closest('button');if(!q)return;if(q.classList.contains('tpX'))F.stop();else poloha(+q.dataset.i);});
  o.addEventListener('pointerdown',e=>{if(e.target.closest('button,label'))return;tah=[e.clientX,e.clientY,F.cp,F.cs];o.setPointerCapture(e.pointerId);});
  o.addEventListener('pointermove',e=>{if(!tah)return;const k=TAPO.h/Math.max(200,ram.clientWidth);otoc(tah[2]-(e.clientX-tah[0])*k,tah[3]-(e.clientY-tah[1])*k);});
  for(const u of ['pointerup','pointercancel'])o.addEventListener(u,()=>tah=null);
  const SM={ArrowLeft:[-1,0],ArrowRight:[1,0],ArrowUp:[0,-1],ArrowDown:[0,1]};
  addEventListener('keydown',e=>{if(!F.on)return;if(e.key==='Escape'){F.stop();e.preventDefault();e.stopPropagation();}else if(SM[e.key]&&e.target!==rV){KL.add(e.key);e.preventDefault();e.stopPropagation();}},true);addEventListener('keyup',e=>KL.delete(e.key),true);
  F.start=()=>{if(F.on)return;start();puv.p.copy(cam.position);puv.t.copy(ctl.target);puv.f=cam.fov;puv.n=cam.near;F.on=true;F.prv=performance.now();KL.clear();ctl.enabled=false;P.enabled=true;fov=0;sek=-1;poloha(0);F.pan=F.cp;F.sklon=F.cs;document.body.classList.add('film','tapoV');o.hidden=false;zmena();};
  F.stop=()=>{if(!F.on)return;F.on=false;P.enabled=false;o.hidden=true;document.body.classList.remove('film','tapoV');cam.position.copy(puv.p);ctl.target.copy(puv.t);cam.near=puv.n;cam.fov=puv.f;cam.updateProjectionMatrix();ctl.enabled=true;ctl.update();konec();zmena();};
  // jeden snímek: motor kamery se otáčí stálou rychlostí, noc = 0 až 1
  F.tick=(n,noc)=>{G.visible=!F.on&&dum();if(!F.on)return false;const dt=Math.min(.1,(n-F.prv)/1000);F.prv=n;for(const k of KL)otoc(F.cp+SM[k][0]*45*dt,F.cs+SM[k][1]*45*dt);const m=(tah?200:70)*dt;F.pan+=mez(F.cp-F.pan,-m,m);F.sklon+=mez(F.cs-F.sklon,-m,m);
    const a=F.pan*r,s=F.sklon*r;b.set(Math.sin(a)*Math.cos(s),-Math.sin(s),-Math.cos(a)*Math.cos(s));cam.position.set(...STRED).addScaledVector(b,R);cam.up.set(0,1,0);cam.lookAt(b.add(cam.position));
    // výřez 16 : 9 v okně a šířka, kterou musí mít zdrojový obraz, aby v rozích nic nechybělo
    const W=cam.aspect,d=Math.hypot(TAPO.h/2,TAPO.v/2)*r,kx=Math.tan(d)*(TAPO.h/2*r)/d,ky=Math.tan(d)*(TAPO.v/2*r)/d,hy=Math.max(ky,kx/W)*1.02,f=2*Math.atan(hy)/r,u=P.uniforms;u.uW.value.set(hy*W,hy);const A=16/9;u.uS.value.set(Math.max(1,W/A),Math.max(1,A/W));u.uN.value=noc;u.uT.value=n/1000%60;
    if(f!==fov||cam.near!==.05){fov=f;cam.near=.05;cam.fov=f;cam.updateProjectionMatrix();ram.style.width=100/Math.max(1,W/A)+'%';ram.style.height=100/Math.max(1,A/W)+'%';}
    const t=new Date();if(t.getSeconds()!==sek){sek=t.getSeconds();const [den,h]=cas(),hh=Math.floor(h),mm=Math.floor((h-hh)*60+1e-6),z=v=>String(v).padStart(2,'0');hod.textContent=`${den} ${z(hh)}:${z(mm)}:${z(sek)}`;}
    return true;};
  return F;}
