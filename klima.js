// Studie klimatizace bytů č. 1, 2 a 3: teploty 1,1 m nad podlahou, dráhy proudění, vnitřní a venkovní jednotky.
// Data počítají zdroje/scripts/klima_zatez.py, klima_proud.py a klima_data.py do modely/klima.json. Je to studie, ne projekt.
const cz=(v,d=0)=>v.toFixed(d).replace('.',',').replace(/\B(?=(\d{3})+(?!\d))/g,' '),PATRO={A:'1. NP',B:'2. NP',C:'3. NP',D:'4. NP'};
const STUPNE=[[22,'#174bb5'],[24,'#3f8ce6'],[25.5,'#9fcdf6'],[27,'#f7ecd2'],[29,'#f2935c'],[33,'#b0261c']];
export const VARIANTY={
  '3_kanal_c2':{t:'Kanálová s větví do ložnice',s:'I do ložnice',i:'klVetev',d:'Kanálová jednotka ve sníženém stropu chodby ve 4. NP fouká do pracovny, obou pokojů a jednou větví dolů do ložnice ve 3. NP. Doporučené řešení.'},
  '3_kanal':{t:'Kanálová bez ložnice',s:'Bez ložnice',i:'klVyust',d:'Obývací pokoj chladí nástěnná jednotka. Ve sníženém stropu chodby ve 4. NP je kanálová jednotka s výústí do pracovny a obou pokojů.'},
  '3_kanal_z':{t:'Kanálová, zavřené dveře',s:'Zavřené dveře',i:'dvere',d:'Kanálová jednotka bez větve do ložnice, všechny dveře zavřené.'},
  '3_chodba':{t:'Nástěnná na chodbě',s:'Na chodbě',i:'klStena',d:'Druhá nástěnná jednotka visí na chodbě ve 4. NP a do pokojů chladí jen otevřenými dveřmi.'},
  '3_pracovna':{t:'Nástěnná v pracovně',s:'V pracovně',i:'klStena',d:'Druhá nástěnná jednotka visí v pracovně ve 4. NP.'},
  '3_pokoj':{t:'Nástěnná v pokoji u schodiště',s:'V pokoji',i:'klStena',d:'Druhá nástěnná jednotka visí v pokoji u schodiště ve 4. NP.'},
  '3_bez':{t:'Jen jednotka v obývacím pokoji',s:'Jen obývák',i:'klNic',d:'Ve 4. NP žádná jednotka není.'},
  '2_kanal':{t:'Kanálová nad chodbou',s:'Kanálová',i:'klVyust',d:'Jedna kanálová jednotka ve sníženém stropu chodby fouká do obývacího pokoje i do obou ložnic.'},
  '2_obyvak':{t:'Nástěnná u č. 113',s:'U č. 113',i:'klStena',d:'Jedna nástěnná jednotka v obývacím pokoji na stěně u č. 113, fouká ke dveřím na chodbu.'},
  '2_nad':{t:'Nástěnná u chodby',s:'U chodby',i:'klStena',d:'Jedna nástěnná jednotka v obývacím pokoji na stěně u chodby, fouká od ní.'}};
export function vytvorKlima(THREE,D){
  const grp=new THREE.Group();grp.name='klima';const vid={teploty:true,proudeni:true,jednotky:true},col=c=>new THREE.Color(c),RAMPA=STUPNE.map(([t,c])=>[t,col(c)]),pom=new THREE.Color();
  const barva=t=>{for(let i=1;i<RAMPA.length;i++)if(t<=RAMPA[i][0]||i===RAMPA.length-1){const [a,c]=RAMPA[i-1],[b,d]=RAMPA[i];return pom.copy(c).lerp(d,Math.min(1,Math.max(0,(t-a)/(b-a))));}};
  let V={3:'3_kanal_c2',2:'2_kanal'},patro=null;const HOT={};for(const b of [3,2])if(!D.varianty[V[b]])V[b]=Object.keys(D.varianty).find(k=>+k[0]===b);
  const uT={value:0},uMax={value:99},uMin={value:-99};
  // proudění: tenké trubičky, po kterých běží světlejší vlna rychlostí vzduchu
  const CARA=new THREE.ShaderMaterial({name:'klima_proud',transparent:true,depthWrite:false,uniforms:{uT,uMax,uMin},vertexShader:'attribute vec3 barva,bok;attribute vec2 cas;varying vec3 vB;varying vec2 vC;varying float vY;void main(){vB=barva;vC=cas;vec4 w=modelMatrix*vec4(position,1.);vY=w.y;w.xyz+=bok*clamp(distance(w.xyz,cameraPosition)*.0016,.004,.026);gl_Position=projectionMatrix*viewMatrix*w;}',
    fragmentShader:'uniform float uT,uMax,uMin;varying vec3 vB;varying vec2 vC;varying float vY;void main(){if(vY>uMax||vY<uMin)discard;float f=fract((vC.x-uT)/2.6+vC.y);float a=smoothstep(.45,1.,f)*(1.-smoothstep(.97,1.,f));gl_FragColor=vec4(mix(vB*.85,vec3(1.),a*.75),.5+.5*a);\n#include <colorspace_fragment>\n}'});
  function cary(L,posun){const P=[],Q=[],C=[],T=[],I=[],v=new THREE.Vector3(),u=new THREE.Vector3(),w=new THREE.Vector3(),n=new THREE.Vector3(),N=4;
    L.forEach((l,j)=>{const m=l.length/5,o0=P.length/3;for(let i=0;i<m;i++){const g=(k,e)=>l[Math.max(0,Math.min(m-1,k))*5+e]/100;u.set(g(i+1,0)-g(i-1,0),g(i+1,1)-g(i-1,1),g(i+1,2)-g(i-1,2)).normalize();v.set(Math.abs(u.y)>.9?1:0,Math.abs(u.y)>.9?0:1,0);w.crossVectors(u,v).normalize();n.crossVectors(w,u);
        const r=i===0||i===m-1?.2:1,c=barva(l[i*5+3]/10);for(let k=0;k<N;k++){const a=k/N*6.2832,x=Math.cos(a)*r,y=Math.sin(a)*r;P.push(g(i,0),g(i,1)+posun,g(i,2));Q.push(w.x*x+n.x*y,w.y*x+n.y*y,w.z*x+n.z*y);C.push(c.r,c.g,c.b);T.push(l[i*5+4]/10,(j*.377)%1);}
        if(i)for(let k=0;k<N;k++){const a=o0+(i-1)*N+k,b=o0+(i-1)*N+(k+1)%N;I.push(a,b,a+N,b,b+N,a+N);}}});
    const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(P,3));g.setAttribute('bok',new THREE.Float32BufferAttribute(Q,3));g.setAttribute('barva',new THREE.Float32BufferAttribute(C,3));g.setAttribute('cas',new THREE.Float32BufferAttribute(T,2));g.setIndex(I);return new THREE.Mesh(g,CARA);}
  function mapa(k,p,y){const S=D.sit[k[0]],[w,h]=S.n,b=atob(D.varianty[k].p[p]),px=new Uint8Array(w*h*4),q=(x,z)=>x<0||z<0||x>=w||z>=h?255:b.charCodeAt(z*w+x);
    for(let z=0;z<h;z++)for(let x=0;x<w;x++){let t=q(x,z),a=255;if(t===255){a=0;let s=0,n=0;for(let i=-1;i<2;i++)for(let j=-1;j<2;j++){const e=q(x+i,z+j);if(e!==255){s+=e;n++;}}t=n?s/n:80;}const c=barva(D.T0+t*D.dT).clone().convertLinearToSRGB(),o=(z*w+x)*4;px[o]=c.r*255;px[o+1]=c.g*255;px[o+2]=c.b*255;px[o+3]=a;}
    const t=new THREE.DataTexture(px,w,h);t.colorSpace=THREE.SRGBColorSpace;t.magFilter=t.minFilter=THREE.LinearFilter;t.needsUpdate=true;
    const g=new THREE.BufferGeometry(),x0=S.o[0],z0=S.o[1],x1=x0+w*S.h,z1=z0+h*S.h;g.setAttribute('position',new THREE.Float32BufferAttribute([x0,y,z0,x0,y,z1,x1,y,z1,x1,y,z0],3));g.setAttribute('uv',new THREE.Float32BufferAttribute([0,0,0,1,1,1,1,0],2));g.setIndex([0,1,2,0,2,3]);
    const m=new THREE.Mesh(g,new THREE.MeshBasicMaterial({name:'klima_teplota',map:t,transparent:true,opacity:.66,depthWrite:false,toneMapped:false,fog:false,side:THREE.DoubleSide}));m.renderOrder=18;return m;}
  const popis=(t,m,x,y,z)=>{const c=document.createElement('canvas'),g=c.getContext('2d'),F='600 40px -apple-system,system-ui,sans-serif',G='400 32px -apple-system,system-ui,sans-serif';g.font=G;const s=g.measureText(t).width;g.font=F;const w=Math.ceil(Math.max(g.measureText(m).width,s,120))+44;c.width=w;c.height=112;g.fillStyle='rgba(255,255,255,.93)';g.beginPath();g.roundRect(0,0,w,112,26);g.fill();g.textAlign='center';g.fillStyle='#1c1c1e';g.font=F;g.fillText(m,w/2,48);g.fillStyle='#5b5b60';g.font=G;g.fillText(t,w/2,90);
    const T=new THREE.CanvasTexture(c);T.colorSpace=THREE.SRGBColorSpace;const o=new THREE.Sprite(new THREE.SpriteMaterial({map:T,depthTest:false,toneMapped:false,fog:false}));o.scale.set(w*.0056,112*.0056,1);o.position.set(x,y,z);o.renderOrder=31;o.raycast=()=>{};return o;};
  const BILA=new THREE.MeshStandardMaterial({name:'klima_jednotka',color:'#f6f8fa',roughness:.4}),MODRA=new THREE.MeshBasicMaterial({name:'klima_vyust',color:'#2f86e6',toneMapped:false,fog:false}),KANAL=new THREE.MeshStandardMaterial({name:'klima_kanal',color:'#a9c8e8',roughness:.5,transparent:true,opacity:.62,depthWrite:false}),TMAVA=new THREE.MeshStandardMaterial({name:'klima_mrizka',color:'#2b3138',roughness:.6}),MED=new THREE.MeshStandardMaterial({name:'klima_potrubi',color:'#d98a4f',roughness:.45,metalness:.2});
  const kv=(x0,y0,z0,x1,y1,z1,m)=>{const o=new THREE.Mesh(new THREE.BoxGeometry(Math.abs(x1-x0),Math.abs(y1-y0),Math.abs(z1-z0)),m);o.position.set((x0+x1)/2,(y0+y1)/2,(z0+z1)/2);return o;};
  function jednotky(k,dy){const g=new THREE.Group();for(const q of D.jednotky[k]){
      if(q.t==='s'){const [x,y,z]=q.p,[a,s]=q.s,h=q.sir/2;y;const o=kv(x,y+dy,z-h,x+s*.21,y+dy+.3,z+h,BILA);g.add(o,kv(x+s*.06,y+dy-.006,z-h+.05,x+s*.2,y+dy+.012,z+h-.05,MODRA),kv(x+s*.205,y+dy+.03,z-h+.02,x+s*.214,y+dy+.036,z+h-.02,TMAVA));continue;}
      const [x0,z0,x1,z1,y]=q.sani,Y=y+dy,cx=(x0+x1)/2,czz=(z0+z1)/2;g.add(kv(x0,Y+.03,z0,x1,Y+.25,z1,BILA),kv(x0+.12,Y,z0+.1,x1-.12,Y+.03,z1-.1,TMAVA));
      for(const [a,s,rov,st,sir,,yv] of q.kam){const r=.09,yy=Y+.15,X=a?st:rov,Z=a?rov:st;
        if(yv<y-1){const zk=rov-.1;g.add(kv(cx,yy-r,czz-r,X+r,yy+r,czz+r,KANAL),kv(X-r,yy-r,czz,X+r,yy+r,zk,KANAL),kv(X-r,yv+dy+.05,zk-r,X+r,yy,zk+r,KANAL),kv(X-sir/2,yv+dy,zk-.07,X+sir/2,yv+dy+.16,zk+.1,MODRA));continue;}
        if(a)g.add(kv(cx,yy-r,czz-r,X+(X>cx?r:-r),yy+r,czz+r,KANAL),kv(X-r,yy-r,czz,X+r,yy+r,Z,KANAL),kv(X-sir/2,yv+dy+.02,Z-.02*s,X+sir/2,yv+dy+.17,Z+.03*s,MODRA));
        else g.add(kv(cx,yy-r,Z-r,X,yy+r,Z+r,KANAL),kv(cx-r,yy-r,czz,cx+r,yy+r,Z,KANAL),kv(X-.02*s,yv+dy+.02,Z-sir/2,X+.03*s,yv+dy+.17,Z+sir/2,MODRA));}}
    return g;}
  const trubka=L=>{const g=new THREE.Group(),h=new THREE.Vector3(0,1,0);for(let i=1;i<L.length;i++){const a=new THREE.Vector3(...L[i-1]),b=new THREE.Vector3(...L[i]),l=a.distanceTo(b),o=new THREE.Mesh(new THREE.CylinderGeometry(.028,.028,l+.03,8),MED);o.position.copy(a).add(b).multiplyScalar(.5);o.quaternion.setFromUnitVectors(h,b.sub(a).normalize());g.add(o);}return g;};
  const VEN={};for(const v of D.venkovni){const g=new THREE.Group(),[x0,y0,z0,x1,y1,z1]=v.kv,f=new THREE.Mesh(new THREE.CircleGeometry((y1-y0)*.42,36),TMAVA);f.position.set(x0+(x1-x0)*.38,(y0+y1)/2,z1+.004);g.add(kv(x0,y0,z0,x1,y1,z1,BILA),f,kv(x0+.1,y0-.1,z0,x0+.16,y0,z1,TMAVA),kv(x1-.16,y0-.1,z0,x1-.1,y0,z1,TMAVA));for(const r of [.35,.65,.95]){const t=new THREE.Mesh(new THREE.TorusGeometry((y1-y0)*.42*r,.006,6,36),BILA);t.position.copy(f.position);t.position.z+=.006;g.add(t);}for(const l of v.l)g.add(trubka(l));VEN[v.b]=g;grp.add(g);}
  // byt č. 1 má stejný půdorys jako č. 2, kreslí se z téhož výpočtu o patro níž
  function sada(k,byt){const id=byt+k;if(HOT[id])return HOT[id];const dy=byt===1?D.Y.A-D.Y.B:0,o={m:{},n:{}},W=D.varianty[k];o.c=cary(W.l,dy);o.c.renderOrder=22;o.j=jednotky(k,dy);
    for(const p of Object.keys(W.p)){const q=byt===1?'A':p,y=D.Y[p]+dy+1.1;o.m[q]=mapa(k,p,y);const n=o.n[q]=new THREE.Group();for(const [r,v] of Object.entries(W.m)){if(r[0]!==p)continue;const M=D.mistnosti[r],[x0,z0,x1,z1]=M.r[0];if(M.S<4)continue;n.add(popis(M.n.replace(' s kuchyní',''),cz(v[0],v[0]>30?0:1)+' °C',(x0+x1)/2,y+.4,(z0+z1)/2));}}
    for(const x of [o.c,o.j,...Object.values(o.m),...Object.values(o.n)])x.traverse(e=>{e.raycast=()=>{};e.castShadow=e.receiveShadow=false;}),grp.add(x);return HOT[id]=o;}
  const bytPatra=p=>p==='A'?1:p==='B'?2:3;let byt=3;
  function srovnej(){for(const o of Object.values(HOT))for(const x of [o.c,o.j,...Object.values(o.m),...Object.values(o.n)])x.visible=false;const o=sada(V[byt===3?3:2],byt);o.c.visible=vid.proudeni;o.j.visible=vid.jednotky;
    if(patro&&vid.teploty){if(o.m[patro])o.m[patro].visible=true;if(o.n[patro])o.n[patro].visible=true;}for(const [b,g] of Object.entries(VEN))g.visible=vid.jednotky&&(!patro||+b===byt&&byt!==3);
    uMin.value=patro?D.Y[patro]-.05:-99;uMax.value=patro?D.Y[patro]+2.75:99;o.j.traverse(q=>{if(q.isMesh){const h=q.geometry.parameters.height/2;q.visible=q.position.y+h>uMin.value&&q.position.y-h<uMax.value-.1;}});}
  const vyber=()=>V[byt===3?3:2];
  grp.traverse(o=>{o.raycast=()=>{};});srovnej();
  return {grp,on:false,get byt(){return byt;},get varianta(){return vyber();},ma:k=>!!D.varianty[k],
    patro(p){patro=p&&p!=='S'?p:null;if(patro)byt=bytPatra(patro);srovnej();},zvol(k){V[+k[0]]=k;if(+k[0]===3)byt=3;else if(byt===3)byt=2;srovnej();},videt:k=>vid[k],ukaz(k,on){vid[k]=on;srovnej();},
    tick(dt,y){if(y!==null&&!patro){const b=y<5.3?1:y<8.8?2:3;if(b!==byt){byt=b;srovnej();}}if(grp.visible&&vid.proudeni)uT.value=(uT.value+dt*.8)%2600;},
    prehled(){if(!patro)return `<b>Venkovní jednotky</b><br>Byt č. 3 na střeše u šachty, byt č. 2 na balkonu ve 2. NP, byt č. 1 na kačírku v zahradě. <span class="mute">Oranžové trubky jsou naznačené trasy, místa musí potvrdit dodavatel a hlukový posudek.</span><br><button type="button" data-top="klVen">Podrobně</button>`;const k=vyber(),W=D.varianty[k],I=VARIANTY[k],z=W.z&&W.z.length;
      return `<b>${byt===3?'Byt č. 3':'Byt č. '+byt}: ${I.t.toLowerCase()}</b><br>${I.d}<div style="height:9px;border-radius:5px;margin:8px 0 3px;background:linear-gradient(90deg,${STUPNE.map(([t,c])=>`${c} ${Math.round((t-22)/11*100)}%`).join(',')});box-shadow:0 0 0 .5px var(--mute)"></div><div style="position:relative;height:15px;font-size:11.5px" class="mute">${[22,24,27,29,33].map((t,i)=>`<span style="position:absolute;left:${(t-22)/11*100}%;transform:translateX(${i?i===4?-100:-50:0}%);white-space:nowrap">${t}${i===4?' °C a víc':''}</span>`).join('')}</div><span class="mute">${byt===1?'Počítaný je byt č. 2, který má stejný půdorys. ':''}Horký den v 18 hodin, venku 32 °C, nastaveno 24 °C. ${z?'Místnosti za zavřenými dveřmi jsou jen odhad. ':''}Studie, ne projekt.</span><br><button type="button" data-top="klVys">Podrobně</button>`;}};}

// ---- okna nabídky Klimatizace ----
const p=h=>`<p>${h}</p>`,tab=R=>`<div class="stT">${R.map(([a,b])=>`<div><span>${a}</span><b>${b}</b></div>`).join('')}</div>`;
export const KL_K={klVys:'Co vyšlo',kl3:'Byt č. 3, 3. a 4. NP',kl12:'Byty č. 1 a 2',klZat:'Kolik tepla se musí odvést',klVen:'Venkovní jednotky a trubky',klOver:'Co ověřit'};
export const okna=D=>{const C=D.cisla,W=D.varianty,kW=w=>cz(w/1000,1)+' kW',t=(k,r)=>{const v=W[k]&&W[k].m[r];return v?cz(v[0],v[0]>30?0:1):'–';},N={C1:'Obývací pokoj',C2:'Ložnice',D1:'Pracovna',D2:'Pokoj u schodiště',D3:'Pokoj na jih',B05:'Obývací pokoj',B04:'Pokoj do zahrady',B06:'Ložnice do ulice'};
  const srov=(L,R)=>`<div style="overflow-x:auto"><table style="border-collapse:collapse;width:100%;font-size:12.5px;font-variant-numeric:tabular-nums"><tr><th></th>${L.map(([,n])=>`<th style="text-align:right;font-weight:600;padding:3px 0 5px 7px;vertical-align:bottom">${n}</th>`).join('')}</tr>${R.map(r=>`<tr style="border-top:.5px solid var(--line,rgba(128,128,128,.3))"><td style="padding:4px 0">${N[r]}</td>${L.map(([k])=>`<td style="text-align:right;padding:4px 0 4px 7px">${t(k,r)}</td>`).join('')}</tr>`).join('')}</table></div>`;
  return {
  klVys:[KL_K.klVys,[
    p('<b>Byt č. 3:</b> jedna další jednotka ve 4. NP stačí, ale ne na stěně v jednom pokoji. Nejlíp vyšla <b>kanálová jednotka ve sníženém stropu chodby</b> s výústí do pracovny, obou pokojů a jednou větví dolů do ložnice ve 3. NP. Ve všech pokojích je pak nejvýš asi 25 °C a dveře do těchto místností můžou zůstat zavřené.'),
    srov([['3_pracovna','v pracovně'],['3_chodba','na chodbě'],['3_kanal','kanálová'],['3_kanal_c2','kanálová s ložnicí']],['C1','C2','D1','D2','D3']),
    p('Teploty ve °C pro horký den v 18 hodin s otevřenými dveřmi. Sloupce říkají, kde je druhá jednotka. V obývacím pokoji běží vždy ta, která už je v modelu. Bez druhé jednotky by bylo ve 4. NP kolem '+t('3_bez','D2')+' °C.'),
    p('<b>Byty č. 1 a 2:</b> každému stačí jedna jednotka. Rovnoměrně chladí kanálová nad chodbou, nástěnná v obývacím pokoji nechá ložnice o pár stupňů teplejší.'),
    p('<b>Venkovní žaluzie</b> uberou asi třetinu zátěže. Vyplatí se řešit je dřív než silnější klimatizaci.'),
    p('Je to studie. Výkony a umístění musí potvrdit projektant nebo dodavatel klimatizace.')]],
  kl3:[KL_K.kl3,[
    p('<b>Obývací pokoj:</b> zůstává nástěnná jednotka nad průchodem do haly, výkon asi 3,5 kW. Proud vzduchu dojde přes jídelnu až ke kuchyni.'),
    p('<b>4. NP:</b> kanálová jednotka asi 3,5 kW, s větví do ložnice asi 5 kW, vysoká 20 až 25 cm. Strop chodby se sníží z 2,50 na asi 2,20 m, světlo a střešní okno se musí obejít. Vzduch se vrací pode dveřmi nebo mřížkou zpět na chodbu.'),
    '<h3>Otevřené a zavřené dveře</h3>',
    srov([['3_kanal','otevřené'],['3_kanal_z','zavřené'],['3_kanal_c2','otevřené, větev do ložnice']],['C1','C2','D1','D2','D3']),
    p('<b>Slabé místo je ložnice ve 3. NP.</b> Bez vlastní výústky v ní s otevřenými dveřmi zůstane asi '+t('3_kanal','C2')+' °C a se zavřenými se během horkých dnů ohřeje přes 30 °C.'),
    W['3_kanal_c2']?p('<b>Doporučuju proto větev</b> z kanálové jednotky dolů do ložnice: potom je v ní asi '+t('3_kanal_c2','C2')+' °C. Trubka 16 až 20 cm by vedla pod stropem 4. NP kolem příčky mezi pokoji a v jejich rohu skrz strop dolů, musela by se zakrýt.'):'',
    '<h3>Proč ne nástěnná jednotka</h3>',
    p('V pracovně nebo v jednom z pokojů vychladí jen tu jednu místnost, ostatní zůstanou kolem 29 °C. Na chodbě vyjde rovnoměrněji, ale jen s otevřenými dveřmi a o 3 až 4 °C tepleji než kanálová.'),
    p('Bez jednotky ve 4. NP studený vzduch zůstane dole a nahoře je kolem '+t('3_bez','D2')+' °C.')]],
  kl12:[KL_K.kl12,[
    p('Oba byty mají stejný půdorys, spočítaný je č. 2. Stačí jedna jednotka asi 3,5 kW, v noci poběží na nejnižší výkon.'),
    srov([['2_nad','stěna u chodby'],['2_obyvak','stěna u č. 113'],['2_kanal','kanálová']],['B05','B04','B06']),
    p('Teploty ve °C v 18 hodin s otevřenými dveřmi.'),
    p('<b>Kanálová jednotka</b> nad chodbou fouká do obývacího pokoje i do obou ložnic a chladí je i se zavřenými dveřmi. Potřebuje snížený strop v chodbě asi o 30 cm. Ve 2. NP je byt hotový, takže by se strop chodby otevíral.'),
    p('<b>Nástěnná jednotka</b> v obývacím pokoji je levnější a skoro bez bourání. Ložnice ale chladí jen přes otevřené dveře, se zavřenými by v nich bylo přes 30 °C. Do ložnice, kde se spí se zavřenými dveřmi, by musela druhá malá jednotka.')]],
  klZat:[KL_K.klZat,[
    p('Největší teplo, které musí klimatizace v jednu chvíli odvést:'),
    tab([['Byt č. 3',kW(C[3].zav)],['Byt č. 2',kW(C[2].zav)],['Byt č. 1',kW(C[1].zav)]]),
    p('S venkovními žaluziemi:'),tab([['Byt č. 3',kW(C[3].zal)],['Byt č. 2',kW(C[2].zal)],['Byt č. 1',kW(C[1].zal)]]),
    p('K tomu se připočítá asi čtvrtina na vysoušení vzduchu. Nejhorší je podvečer, kdy slunce svítí do oken do zahrady.'),
    '<h3>Bez klimatizace</h3>',p('Na konci vlny veder by bylo ve větších místnostech '+C[3].noc.join(' až ')+' °C, když se v noci hodně větrá. Se zavřenými okny i přes 40 °C.'),
    '<h3>Spotřeba</h3>',p('Za velmi horký den asi '+cz(C[3].den_zav/4)+' kWh elektřiny v bytě č. 3 a asi '+cz(C[2].den_zav/4)+' kWh v bytech č. 1 a 2, pokud jednotka vyrobí z 1 kWh elektřiny 4 kWh chladu.'),
    p('Počítáno: venku 20 až 33 °C, uvnitř 24 °C, zatažené závěsy, zateplené zdi a běžný provoz domácnosti.')]],
  klVen:[KL_K.klVen,[
    p('Každý byt má vlastní venkovní jednotku, aby šla spotřeba rozdělit a porucha se netýkala ostatních.'),
    tab([['Byt č. 3','plochá střecha, u šachty'],['Byt č. 2','balkon ve 2. NP, u č. 113'],['Byt č. 1','kačírek v zahradě']]),
    p('<b>Byt č. 3:</b> jedna venkovní jednotka asi 7 kW pro obě vnitřní. Trubky vedou střechou do šachty v rohu u č. 117. Stojí mimo solární panely, na podložkách proti chvění.'),
    p('<b>Byt č. 2:</b> trubky vystoupají po fasádě pod strop, projdou zdí do obývacího pokoje a vedou v liště podél stěny u č. 113. Pro kanálovou jednotku by pokračovaly na chodbu.'),
    p('<b>Byt č. 1:</b> jednotka stojí vedle místa, kde studie topení počítá s tepelným čerpadlem. Je blízko okna pokoje, proto vybrat tichou.'),
    p('<b>Voda z jednotek</b> musí odtékat trubkou se spádem do odpadu přes zápachový uzávěr. Kanálová jednotka má čerpadlo na vodu, šachta stoupaček je blízko.'),
    p('Trasy v modelu jsou jen naznačené.')]],
  klOver:[KL_K.klOver,[
    p('<b>1. Hluk.</b> V noci smí být u oken sousedů nejvýš 40 dB. Pro tři jednotky v řadové zástavbě je potřeba hlukový posudek.'),
    p('<b>2. Souhlas.</b> Zeptat se stavebního úřadu, jestli jednotky na střeše a balkonu patří do projektu nástavby. Podílové spoluvlastníky se vyplatí mít domluvené písemně.'),
    p('<b>3. Strop chodby.</b> Ověřit, co je nad podhledem ve 4. NP: světlík, nosníky a místo pro jednotku i s přístupem na čištění.'),
    p('<b>4. Příčky a strop.</b> Prostupy do pokojů a případnou větev do ložnice odsouhlasí statik.'),
    p('<b>5. Hluk uvnitř.</b> Kanálová jednotka potřebuje tlumič, hlavně kvůli pokojům na spaní.'),
    p('<b>6. Elektřina.</b> Samostatný jistič pro každý byt.'),
    p('<b>7. Výpočet.</b> Dodavatel přepočítá zátěž podle skutečných oken a stínění.'),
    '<h3>Jak přesná je studie</h3>',
    p('Proudění je spočítané v kostkách 10 cm s nábytkem z modelu, průměr za poslední dvě minuty z pěti a půl. Teplota stěn je z výpočtu celého dne. Lidé, vlhkost ani přesný tvar výústek v něm nejsou. Rozdíl jednoho až dvou stupňů proti skutečnosti je běžný.')]]};};
