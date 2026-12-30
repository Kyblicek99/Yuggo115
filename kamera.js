// Pohled z navržené kamery před domem (Tapo C530WS, #326): skutečný záběr 88° × 46°, obraz 16 : 9, otáčení, noční černobílý obraz a datum s časem přes obraz.
// Místo kamery je v zdroje/scripts/build_house_v6.py, pokrytí předprostoru počítá zdroje/scripts/kamera_zaber.py.
export const TAPO={h:88,v:46,pan:170,dolu:85,nahoru:20};
const STRED=[2.45,3.588,-.882],R=.062,r=Math.PI/180;
// uložené polohy: [název, otočení (0 = kolmo do ulice, kladně ke garáži), sklon dolů]
export const POLOHY=[['Vchod',-30,55],['Předprostor',5,40],['Nájezd',40,35]];
export function vytvorKameru(THREE,{ShaderPass,composer,cam,ctl,start,konec,zmena,cas}){
  const F={on:false,pan:-30,sklon:55,cp:-30,cs:55,prv:0},puv={p:new THREE.Vector3(),t:new THREE.Vector3(),f:50,n:.12};let fov=0,sek=-1,tah=null;const mez=(v,a,b)=>Math.min(b,Math.max(a,v)),b=new THREE.Vector3(),KL=new Set();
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
  o.innerHTML=`<div class="tpO"><time></time><b>Před domem</b></div><div class="tpB">${POLOHY.map(([n],i)=>`<button type="button" data-i="${i}" aria-pressed="false">${n}</button>`).join('')}<button type="button" class="tpX" aria-label="Zavřít pohled z kamery"><svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M6 6l12 12M18 6 6 18"/></svg></button></div>`;
  document.body.appendChild(o);const ram=o.querySelector('.tpO'),hod=o.querySelector('time'),B=[...o.querySelectorAll('[data-i]')];
  const otoc=(p,s)=>{F.cp=mez(p,-TAPO.pan,TAPO.pan);F.cs=mez(s,-TAPO.nahoru,TAPO.dolu);B.forEach((q,i)=>q.setAttribute('aria-pressed',String(POLOHY[i][1]===F.cp&&POLOHY[i][2]===F.cs)));};
  o.querySelector('.tpB').addEventListener('click',e=>{const q=e.target.closest('button');if(!q)return;if(q.classList.contains('tpX'))F.stop();else otoc(...POLOHY[+q.dataset.i].slice(1));});
  o.addEventListener('pointerdown',e=>{if(e.target.closest('button'))return;tah=[e.clientX,e.clientY,F.cp,F.cs];o.setPointerCapture(e.pointerId);});
  o.addEventListener('pointermove',e=>{if(!tah)return;const k=TAPO.h/Math.max(200,ram.clientWidth);otoc(tah[2]-(e.clientX-tah[0])*k,tah[3]-(e.clientY-tah[1])*k);});
  for(const u of ['pointerup','pointercancel'])o.addEventListener(u,()=>tah=null);
  const SM={ArrowLeft:[-1,0],ArrowRight:[1,0],ArrowUp:[0,-1],ArrowDown:[0,1]};
  addEventListener('keydown',e=>{if(!F.on)return;if(e.key==='Escape'){F.stop();e.preventDefault();e.stopPropagation();}else if(SM[e.key]){KL.add(e.key);e.preventDefault();e.stopPropagation();}},true);addEventListener('keyup',e=>KL.delete(e.key),true);
  F.start=()=>{if(F.on)return;start();puv.p.copy(cam.position);puv.t.copy(ctl.target);puv.f=cam.fov;puv.n=cam.near;F.on=true;F.prv=performance.now();KL.clear();ctl.enabled=false;P.enabled=true;fov=0;sek=-1;otoc(...POLOHY[0].slice(1));F.pan=F.cp;F.sklon=F.cs;document.body.classList.add('film','tapoV');o.hidden=false;zmena();};
  F.stop=()=>{if(!F.on)return;F.on=false;P.enabled=false;o.hidden=true;document.body.classList.remove('film','tapoV');cam.position.copy(puv.p);ctl.target.copy(puv.t);cam.near=puv.n;cam.fov=puv.f;cam.updateProjectionMatrix();ctl.enabled=true;ctl.update();konec();zmena();};
  // jeden snímek: motor kamery se otáčí stálou rychlostí, noc = 0 až 1
  F.tick=(n,noc)=>{if(!F.on)return false;const dt=Math.min(.1,(n-F.prv)/1000);F.prv=n;for(const k of KL)otoc(F.cp+SM[k][0]*45*dt,F.cs+SM[k][1]*45*dt);const m=(tah?200:70)*dt;F.pan+=mez(F.cp-F.pan,-m,m);F.sklon+=mez(F.cs-F.sklon,-m,m);
    const a=F.pan*r,s=F.sklon*r;b.set(Math.sin(a)*Math.cos(s),-Math.sin(s),-Math.cos(a)*Math.cos(s));cam.position.set(...STRED).addScaledVector(b,R);cam.up.set(0,1,0);cam.lookAt(b.add(cam.position));
    // výřez 16 : 9 v okně a šířka, kterou musí mít zdrojový obraz, aby v rozích nic nechybělo
    const W=cam.aspect,d=Math.hypot(TAPO.h/2,TAPO.v/2)*r,kx=Math.tan(d)*(TAPO.h/2*r)/d,ky=Math.tan(d)*(TAPO.v/2*r)/d,hy=Math.max(ky,kx/W)*1.02,f=2*Math.atan(hy)/r,u=P.uniforms;u.uW.value.set(hy*W,hy);const A=16/9;u.uS.value.set(Math.max(1,W/A),Math.max(1,A/W));u.uN.value=noc;u.uT.value=n/1000%60;
    if(f!==fov||cam.near!==.05){fov=f;cam.near=.05;cam.fov=f;cam.updateProjectionMatrix();ram.style.width=100/Math.max(1,W/A)+'%';ram.style.height=100/Math.max(1,A/W)+'%';}
    const t=new Date();if(t.getSeconds()!==sek){sek=t.getSeconds();const [den,h]=cas(),hh=Math.floor(h),mm=Math.floor((h-hh)*60+1e-6),z=v=>String(v).padStart(2,'0');hod.textContent=`${den} ${z(hh)}:${z(mm)}:${z(sek)}`;}
    return true;};
  return F;}
