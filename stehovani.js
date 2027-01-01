// Studie stěhování (#372): krabice projede domem po cestě spočítané v zdroje/scripts/stehovani (modely/stehovani.json).
// Cesta je řada poloh středu a natočení, mezi nimi se jede rovně. Dům je odříznutý těsně nad krabicí, řez se zvedá s ní. Vysoká krabice z řezu
// vyčnívá, jinak by ji zakryl strop místnosti.
const LIC={krabice:['#c49a6c','#a87f54'],bila:['#e9e8e4','#c9c8c4'],latka:['#b9ad9a','#9b8f7c'],drevo:['#b58a5a','#94703f'],matrace:['#ece8df','#cfc9bb']};
const cm=m=>String(Math.round(m*100)),cz=(v,n=1)=>v.toFixed(n).replace('.',',');
export const rozmer=p=>[...p.d].sort((a,b)=>b-a).map(cm).join(' × ')+' cm';
export const verdikt=p=>p.ok?p.v>=.05?'Projde pohodlně, všude zbývá aspoň 5 cm.':p.v>=.03?'Projde, v nejužším místě zbývá 3 až 5 cm.':'Projde jen těsně, v nejužším místě zbývá 1 až 3 cm.':'V celku neprojde.';
export function vytvorStehovani(THREE,{data}){
  const S={k:null,t:0,T:1,hraje:false,rych:1,grp:new THREE.Group(),p:new THREE.Vector3(),rez:3,data},V=new THREE.Vector3(),Q=new THREE.Quaternion(),Qb=new THREE.Quaternion(),M=new THREE.Matrix4();let box=null,C=null,L=null;S.grp.name='stehovani';
  function lic(p,a,b,i){const c=document.createElement('canvas'),s=Math.min(200,1024/Math.max(a,b));c.width=Math.max(16,a*s);c.height=Math.max(16,b*s);const g=c.getContext('2d'),[A,B]=LIC[p.m]||LIC.krabice;g.fillStyle=A;g.fillRect(0,0,c.width,c.height);
    g.globalAlpha=.10;let r=i*977+13;for(let q=0;q<500;q++){r=(r*16807)%2147483647;const x=r/2147483647*c.width;r=(r*16807)%2147483647;g.fillStyle=q%2?'#000':'#fff';g.fillRect(x,r/2147483647*c.height,p.m==='drevo'?60:14,1);}g.globalAlpha=1;
    if(p.m==='krabice'){g.fillStyle='rgba(226,205,170,.75)';if(c.width>c.height)g.fillRect(0,c.height/2-5,c.width,10);else g.fillRect(c.width/2-5,0,10,c.height);}
    g.strokeStyle=B;g.lineWidth=8;g.strokeRect(0,0,c.width,c.height);
    if(Math.min(a,b)>.3){g.save();g.translate(c.width/2,c.height/2);let w=c.width,h=c.height;if(h>w){g.rotate(-Math.PI/2);[w,h]=[h,w];}g.fillStyle='#3b2a1d';g.textAlign='center';g.textBaseline='middle';let f=Math.min(44,h*.3);g.font=`600 ${f}px system-ui,sans-serif`;const t=p.s||p.n,x=g.measureText(t).width;if(x>w*.85){f*=w*.85/x;g.font=`600 ${f}px system-ui,sans-serif`;}if(p.m==='krabice'){g.fillStyle=A;g.fillRect(-Math.min(x,w*.85)/2-10,-f*.75,Math.min(x,w*.85)+20,f*1.5);g.fillStyle='#3b2a1d';}g.fillText(t,0,0);g.restore();}
    const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=4;return t;}
  function uklid(){if(!box)return;S.grp.remove(box);box.traverse(o=>{o.geometry?.dispose();for(const m of [].concat(o.material||[])){m.map?.dispose();m.dispose();}});box=null;}
  S.vyber=k=>{uklid();S.k=k;const p=S.p0=k?data[k]:null;if(!p||!p.C)return;const [a,b,c]=p.d,G=new THREE.BoxGeometry(a,b,c),J=[.86,.80,1,.62,.94,.74],st=[[c,b],[c,b],[a,c],[a,c],[a,b],[a,b]];
    box=new THREE.Mesh(G,st.map(([x,y],i)=>new THREE.MeshBasicMaterial({name:'steh',map:lic(p,x,y,i),color:new THREE.Color().setScalar(J[i]),toneMapped:false,fog:false})));box.name='stehovani';box.raycast=()=>{};
    box.add(new THREE.LineSegments(new THREE.EdgesGeometry(G),new THREE.LineBasicMaterial({color:'#2b211a',toneMapped:false,fog:false})));box.children[0].raycast=()=>{};S.grp.add(box);
    C=p.C;const W=.6*Math.max(a,b,c);L=[0];for(let i=1;i<C.length;i++){const u=C[i-1],v=C[i];L.push(L[i-1]+Math.hypot(u[0]-v[0],u[1]-v[1],u[2]-v[2])+W*2*Math.acos(Math.min(1,Math.abs(u[3]*v[3]+u[4]*v[4]+u[5]*v[5]+u[6]*v[6]))));}
    S.T=L[L.length-1]/1.1;S.t=0;S.kresli(0);};
  // kresba v čase t (s); rez = výška, nad kterou se dům odřízne
  S.kresli=t=>{if(!box)return;S.t=t;const x=Math.min(t/S.T,1)*L[L.length-1];let a=0,b=L.length-1;while(b-a>1){const m=a+b>>1;if(L[m]<=x)a=m;else b=m;}const u=(x-L[a])/Math.max(1e-9,L[b]-L[a]),p=C[a],q=C[b];box.position.set(...p.slice(0,3)).lerp(V.set(...q.slice(0,3)),u);Q.set(...p.slice(3));Qb.set(...q.slice(3));box.quaternion.copy(Q.normalize()).slerp(Qb.normalize(),u);S.p.copy(box.position);
    M.makeRotationFromQuaternion(box.quaternion);const e=M.elements,d=S.p0.d;S.pul=(Math.abs(e[1])*d[0]+Math.abs(e[5])*d[1]+Math.abs(e[9])*d[2])/2;S.rez=S.p.y+Math.min(S.pul+.22,1);};
  // kde krabice právě je
  S.misto=()=>{const {x,y,z}=S.p,n=y-S.pul;return z<-.75?'Před vchodem':x<2.3&&z<3?(y<4.2?'Schodiště do 1. NP':y<7.3?'Schodiště do 2. NP':x>1.16&&y>9.6||y>11.2?'Schody v bytě':'Schodiště ke 3. NP'):n>11.3?(z<4.4?'Chodba ve 4. NP':'Pokoj ve 4. NP'):x<2.3&&z<4.4?'Hala bytu':'Byt ve 3. NP';};
  return S;}
export function vytvorListu({el,S,akce}){
  const I={vzad:'<path d="M17 5.500 8.500 12 17 18.500zM6.500 5.500v13"/>',hraj:'<path d="M8 5.500 18.500 12 8 18.500z" fill="currentColor"/>',pauza:'<path d="M8.500 6v12M15.500 6v12" stroke-width="3.200"/>',kam:'<path d="M3.500 7.500h10.500v9H3.500zM14 11l6-3v8l-6-3"/>',info:'<circle cx="12" cy="12" r="8.500"/><path d="M12 11v5.500M12 7.500v.1"/>',x:'<path d="M6 6l12 12M18 6 6 18"/>'},ik=k=>`<svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.900" stroke-linecap="round" stroke-linejoin="round">${I[k]}</svg>`;
  el.innerHTML=`<div class="stH"><div><small></small><h2></h2></div><button type="button" data-s="info" title="Výsledky studie">${ik('info')}<em>Podrobně</em></button><button type="button" data-s="x" aria-label="Zavřít studii stěhování" title="Zavřít">${ik('x')}</button></div><p></p><p class="stZ"></p>
    <div class="stO"><button type="button" data-s="vzad" aria-label="Od začátku" title="Od začátku">${ik('vzad')}</button><button type="button" data-s="hraj" class="hl"></button><div class="stR"><input type="range" min="0" max="1" step="0.001" aria-label="Poloha na cestě"></div>
    <button type="button" data-s="rych" title="Rychlost přehrávání">1×</button><button type="button" data-s="kam" title="Kamera sleduje krabici" aria-label="Kamera sleduje krabici">${ik('kam')}</button></div>`;
  const q=s=>el.querySelector(s),b=k=>q(`[data-s=${k}]`),r=q('input'),RY=[1,2,.5];let ry=0,ph=null,m0='';
  const P={sleduje:true,ukaz(){const p=S.p0,m=S.misto();if(m!==m0){m0=m;q('small').textContent=m;}if(document.activeElement!==r||S.hraje)r.value=S.t/S.T;r.setAttribute('aria-valuetext',m);},
    novy(){const p=S.p0;m0='';ph=null;q('h2').textContent=p.n;q('p').textContent=`${rozmer(p)}. ${verdikt(p)}`;const z=q('.stZ');z.hidden=!p.t;z.textContent=p.t||'';P.ukaz();P.stav();},
    stav(){if(S.hraje!==ph){ph=S.hraje;const B=b('hraj');B.innerHTML=ik(ph?'pauza':'hraj');B.title=ph?'Zastavit':'Přehrát';B.setAttribute('aria-label',B.title);}b('kam').setAttribute('aria-pressed',String(P.sleduje));},
    hraj(on){if(on&&S.t>=S.T-.01)S.kresli(0);S.hraje=on;P.stav();},
    tick(dt){if(S.hraje){S.kresli(Math.min(S.T,S.t+dt*RY[ry]));if(S.t>=S.T)S.hraje=false;P.ukaz();}P.stav();}};
  el.addEventListener('click',e=>{const k=e.target.closest('button')?.dataset.s;if(k==='x')akce.konec();else if(k==='info')akce.karta();else if(k==='hraj')P.hraj(!S.hraje);else if(k==='vzad'){S.kresli(0);P.ukaz();}else if(k==='rych'){ry=(ry+1)%3;b('rych').textContent=String(RY[ry]).replace('.',',')+'×';}else if(k==='kam'){P.sleduje=!P.sleduje;P.stav();}});
  r.addEventListener('input',()=>{S.hraje=false;S.kresli(+r.value*S.T);P.ukaz();P.stav();});
  return P;}
