// Pravítko (#161): vzdálenost dvou bodů, vodorovná vzdálenost a převýšení. Kreslí se do SVG nad scénou, takže je čára vždy ostrá a vidět.
const NS='http://www.w3.org/2000/svg',cm=v=>v<9.995?v.toFixed(2).replace('.',',')+' m':v.toFixed(1).replace('.',',')+' m';
export function vytvorPravitko(THREE,{cam,platno,trefa,panel,Y0,zmena}){
  const svg=document.createElementNS(NS,'svg');svg.id='pravitko';svg.setAttribute('aria-hidden','true');document.body.appendChild(svg);
  const M=[];let on=false,ted=null,mys=null,klid='';const a=new THREE.Vector3(),b=new THREE.Vector3(),v=new THREE.Vector3();
  const R=(A,B)=>{const h=B.y-A.y,x=Math.hypot(B.x-A.x,B.z-A.z);return {d:A.distanceTo(B),x,h};},zn=h=>(Math.abs(h)<.005?'':h>0?'+':'−')+cm(Math.abs(h));
  // úsek v prostoru -> úsečka na obrazovce, část za kamerou se ořízne
  function na(P,o){o.copy(P).applyMatrix4(cam.matrixWorldInverse);return o;}
  function px(o){v.copy(o).applyMatrix4(cam.projectionMatrix);return [(v.x*.5+.5)*svg.clientWidth,(-v.y*.5+.5)*svg.clientHeight];}
  function usek(A,B){na(A,a);na(B,b);const n=-cam.near*1.05;if(a.z>n&&b.z>n)return null;if(a.z>n)a.lerp(b,(n-a.z)/(b.z-a.z));else if(b.z>n)b.lerp(a,(n-b.z)/(a.z-b.z));return [px(a),px(b)];}
  const cara=(A,B,c)=>{const u=usek(A,B);return u?`<line class="${c}s" x1="${u[0][0]}" y1="${u[0][1]}" x2="${u[1][0]}" y2="${u[1][1]}"/><line class="${c}" x1="${u[0][0]}" y1="${u[0][1]}" x2="${u[1][0]}" y2="${u[1][1]}"/>`:'';};
  const bod=P=>{na(P,a);if(a.z>-cam.near)return '';const q=px(a);return `<circle cx="${q[0]}" cy="${q[1]}" r="6"/>`;};
  const stitek=(A,B,t,c='',pos=0)=>{const u=usek(A,B);if(!u)return '';const x=(u[0][0]+u[1][0])/2,y=(u[0][1]+u[1][1])/2+pos,w=t.length*7.6+16;if(x<-50||y<-50||x>svg.clientWidth+50||y>svg.clientHeight+50)return '';return `<g class="${c}" transform="translate(${x},${y})"><rect x="${-w/2}" y="-12" width="${w}" height="24" rx="12"/><text dy="4.5">${t}</text></g>`;};
  function kresli(){let s='';for(const m of [...M,...(ted?[{A:ted,B:mys}]:[])]){const {A,B}=m;if(B){const r=R(A,B);if(Math.abs(r.h)>.03&&r.x>.03){const N=A.y<B.y?A:B,H=N===A?B:A,K=new THREE.Vector3(H.x,N.y,H.z);s+=cara(N,K,'v')+cara(K,H,'v')+stitek(N,K,cm(r.x),'m',16)+stitek(K,H,cm(Math.abs(r.h)),'m');}
      s+=cara(A,B,'h')+stitek(A,B,cm(r.d));}s+=bod(A)+(B?bod(B):'');}
    if(s!==klid){klid=s;svg.innerHTML=s;}}
  function text(){const m=ted?{A:ted,B:null}:M[M.length-1];if(!on){return;}const nm=P=>(P.y+Y0).toFixed(2).replace('.',',')+' m n. m.';let h='<b>Pravítko</b>';
    if(!m)h+='<p>Klikni na první bod.</p>';else if(!m.B)h+=`<p>První bod je v ${nm(m.A)}. Klikni na druhý.</p>`;
    else{const r=R(m.A,m.B);h+=`<dl><div><dt>Vzdálenost</dt><dd>${cm(r.d)}</dd></div><div><dt>Vodorovně</dt><dd>${cm(r.x)}</dd></div><div><dt>Převýšení</dt><dd>${zn(r.h)}</dd></div>${r.x>.05&&Math.abs(r.h)>.005?`<div><dt>Sklon</dt><dd>${(Math.abs(r.h)/r.x*100).toFixed(1).replace('.',',')} % (${(Math.atan2(Math.abs(r.h),r.x)*57.2958).toFixed(1).replace('.',',')}°)</dd></div>`:''}</dl><p class="mute">Z ${nm(m.A)} do ${nm(m.B)} Dalším kliknutím začneš nové měření.</p>`;}
    panel(h+`<div class="row"><button type="button" class="pri" data-pr="konec">Hotovo</button>${M.length||ted?'<button type="button" data-pr="smazat">Smazat</button>':''}</div>`);}
  // přichycení k rohu trojúhelníku, když je na obrazovce do 11 px od kliknutí
  function chyt(h,x,y){const P=h.point.clone(),g=h.object.geometry,f=h.face,q=g&&g.attributes.position;if(!f||!q||h.object.isInstancedMesh||h.object.isBatchedMesh)return P;let best=11,o=P;const w=new THREE.Vector3();
    for(const i of [f.a,f.b,f.c]){w.fromBufferAttribute(q,i).applyMatrix4(h.object.matrixWorld);if(w.distanceTo(P)>1.5)continue;const s=px(na(w,a)),d=Math.hypot(s[0]-x,s[1]-y);if(d<best){best=d;o=w.clone();}}return o;}
  const z=(x,y)=>{const h=trefa(x,y);return h?chyt(h,x,y):null;};
  let raf=0,pos=null;platno.addEventListener('pointermove',e=>{if(!on||!ted||e.pointerType!=='mouse'||e.buttons)return;pos=[e.clientX,e.clientY];if(!raf)raf=requestAnimationFrame(()=>{raf=0;if(ted){mys=z(...pos);}});});
  const api={get on(){return on;},get M(){return M;},zapni(x){on=x;ted=mys=null;if(!x){M.length=0;panel(null);}svg.style.display=x?'':'none';document.body.classList.toggle('meri',x);text();zmena();},
    klik(x,y){const P=z(x,y);if(!P)return;if(!ted){ted=P;mys=null;}else{M.push({A:ted,B:P});ted=mys=null;if(M.length>12)M.shift();}text();},
    smaz(){M.length=0;ted=mys=null;text();},zpet(){if(ted){ted=mys=null;text();}else api.zapni(false);},tik(){if(on)kresli();}};
  svg.style.display='none';return api;}
