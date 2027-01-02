// Návrh fotovoltaiky na střeše (#159): panely tří variant z modely/fotovoltaika.json. Výpočet je v zdroje/scripts/fotovoltaika.py.
const MES=['I','II','III','IV','V','VI','VII','VIII','IX','X','XI','XII'],CELE=['leden','únor','březen','duben','květen','červen','červenec','srpen','září','říjen','listopad','prosinec'];
const cis=v=>Math.round(v).toLocaleString('cs-CZ').replace(/\s/g,' '),des=v=>v.toFixed(1).replace('.',',');

function clanky(THREE,W){const cv=document.createElement('canvas');cv.width=W;cv.height=Math.round(W*.65);const g=cv.getContext('2d'),H=cv.height;g.fillStyle='#0b0d12';g.fillRect(0,0,W,H);
  const n=18,m=6,o=W*.012,pul=W*.008,w=(W-2*o-pul)/n,h=(H-2*o)/m;                 // 108 půlených článků, uprostřed mezera
  for(let i=0;i<n;i++)for(let j=0;j<m;j++){const x=o+i*w+(i>=n/2?pul:0),y=o+j*h,t=((i*7+j*13)%5)*.6;g.fillStyle=`rgb(${17+t},${21+t},${33+t*1.4})`;g.fillRect(x+W*.0013,y+W*.0013,w-W*.0026,h-W*.0026);
    g.fillStyle='rgba(120,128,142,.22)';for(let k=1;k<6;k++)g.fillRect(x,y+h*k/6,w,Math.max(.6,W*.0006));}
  const t=new THREE.CanvasTexture(cv);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;return t;}

export function vytvorFV(THREE,data,{mobil=false}={}){
  const grp=new THREE.Group();grp.name='fotovoltaika';const [A,B]=data.panel,ST=14.93,V={};let akt=null;
  const sklo=new THREE.MeshStandardMaterial({map:clanky(THREE,mobil?512:1024),roughness:.2,metalness:.15,envMapIntensity:.8});sklo.name='fv_sklo';
  const ram=new THREE.MeshStandardMaterial({color:0x15171b,roughness:.45,metalness:.6});ram.name='fv_ram';
  const zatez=new THREE.MeshStandardMaterial({color:0x9a9a96,roughness:.95});zatez.name='fv_zatez';
  const zemnic=new THREE.MeshStandardMaterial({color:0x8fae2b,roughness:.5});zemnic.name='fv_zem';
  const slozka=()=>({p:[],n:[],u:[],i:[]}),geo=s=>{const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(s.p,3));g.setAttribute('normal',new THREE.Float32BufferAttribute(s.n,3));g.setAttribute('uv',new THREE.Float32BufferAttribute(s.u,2));g.setIndex(s.i);return g;};
  // kvádr se středem c a poloosami a, b, n (vektory)
  const kvadr=(s,c,a,b,n,jen)=>{const F=[[n,a,b],[n.clone().negate(),b,a],[a,b,n],[a.clone().negate(),n,b],[b,n,a],[b.clone().negate(),a,n]];for(const [f,x,y] of jen?F.slice(0,1):F){let X=x,Y=y;if(X.clone().cross(Y).dot(f)<0)[X,Y]=[Y,X];const v=s.p.length/3,N=f.clone().normalize();
    for(const [q,w] of [[-1,-1],[1,-1],[1,1],[-1,1]]){const P=c.clone().add(f).addScaledVector(X,q).addScaledVector(Y,w);s.p.push(P.x,P.y,P.z);s.n.push(N.x,N.y,N.z);s.u.push(jen?(X===x?q:w)/2+.5:0,jen?(X===x?w:q)/2+.5:0);}s.i.push(v,v+1,v+2,v,v+2,v+3);}};
  for(const w of data.varianty){const S=slozka(),R=slozka(),Z=slozka(),v3=(a,i)=>new THREE.Vector3(a[i],a[i+1],a[i+2]);
    for(const q of w.P){const c=v3(q,0),b=v3(q,3),a=v3(q,6),n=a.clone().cross(b).normalize();if(n.y<0)n.negate();
      const e=.012;kvadr(R,c.clone().addScaledVector(n,-.016),a.clone().multiplyScalar(A/2),b.clone().multiplyScalar(B/2),n.clone().multiplyScalar(.015));
      kvadr(S,c.clone().addScaledVector(n,-.001),a.clone().multiplyScalar(A/2-e),b.clone().multiplyScalar(B/2-e),n.clone().multiplyScalar(.0015),true);
      for(const k of [-.36,.36]){const up=new THREE.Vector3(0,1,0),h=new THREE.Vector3(b.x,0,b.z).normalize(),L=B/2*Math.hypot(b.x,b.z),s=c.clone().addScaledVector(a,k*A);      // lišta na střeše, zadní nožka a zátěž
        kvadr(R,new THREE.Vector3(s.x,ST+.02,s.z),h.clone().multiplyScalar(L),a.clone().multiplyScalar(.02),up.clone().multiplyScalar(.015));
        for(const z of [-.94,.94]){const P=s.clone().addScaledVector(b,z*B/2),d=P.y-.03-ST;if(d>.03)kvadr(R,new THREE.Vector3(P.x,ST+d/2,P.z),h.clone().multiplyScalar(.012),a.clone().multiplyScalar(.012),up.clone().multiplyScalar(d/2));}
        kvadr(Z,new THREE.Vector3(s.x,ST+.06,s.z).addScaledVector(h,-L*.55),h.clone().multiplyScalar(.1),a.clone().multiplyScalar(.2),up.clone().multiplyScalar(.03));}}
    const g=new THREE.Group();g.name='fv_'+w.id;for(const [s,m] of [[S,sklo],[R,ram],[Z,zatez]]){const o=new THREE.Mesh(geo(s),m);o.name=m.name;o.castShadow=o.receiveShadow=true;g.add(o);}{const K=slozka(),E=slozka(),U=new THREE.Vector3(0,1,0),X1=new THREE.Vector3(1,0,0),Z1=new THREE.Vector3(0,0,1),q=w.P.reduce((a,b)=>Math.hypot(b[0]-2.2,b[2]-4.78)<Math.hypot(a[0]-2.2,a[2]-4.78)?b:a),kus=(s,x0,x1,z0,z1,h)=>kvadr(s,new THREE.Vector3((x0+x1)/2,ST+.025,(z0+z1)/2),X1.clone().multiplyScalar(Math.abs(x1-x0)/2),Z1.clone().multiplyScalar(Math.abs(z1-z0)/2),U.clone().multiplyScalar(h));
      // kabely od panelů k průduchu v komíně a vedle nich uzemňovací vodič konstrukce
      kus(K,2.2,q[0]+.03,4.75,4.81,.022);kus(K,q[0]-.03,q[0]+.03,4.78,q[2],.022);kus(E,2.2,q[0]+.06,4.835,4.847,.006);kus(E,q[0]+.05,q[0]+.062,4.84,q[2],.006);for(const [s,m] of [[K,ram],[E,zemnic]]){const o=new THREE.Mesh(geo(s),m);o.name=m.name;o.castShadow=o.receiveShadow=true;g.add(o);}}
    g.visible=false;grp.add(g);V[w.id]={w,g};}
  const vyber=id=>{if(!V[id])id='jih';akt=id;for(const k in V)V[k].g.visible=k===id;return V[id].w;};
  // obsah karty: výběr varianty, hlavní čísla a měsíční výroba
  function karta(el){const w=V[akt].w,mx=Math.max(...data.varianty.map(q=>Math.max(...q.mes))),de=k=>w.den[k].reduce((a,b)=>a+b,0);
    el.innerHTML=`<div class="fvv" role="radiogroup" aria-label="Varianta">${data.varianty.map(q=>`<button type="button" role="radio" aria-checked="${q.id===akt}" aria-pressed="${q.id===akt}" data-fv="${q.id}">${q.nazev}</button>`).join('')}</div>
<div class="fvc"><div><b>${des(w.kwp)}</b><span>kWp</span></div><div><b>${cis(w.rok)}</b><span>kWh za rok</span></div><div><b>${w.n}</b><span>panelů ${data.panel[2]} Wp</span></div></div>
<div class="fvg" role="img" aria-label="Výroba po měsících v kWh: ${w.mes.map((v,i)=>CELE[i]+' '+v).join(', ')}">${w.mes.map((v,i)=>`<div data-i="${i}"><i style="height:${(v/mx*100).toFixed(1)}%"></i><span>${MES[i]}</span></div>`).join('')}</div>
<div class="mute fvt" aria-live="polite"></div>`;
    const t=el.querySelector('.fvt'),zakl=`Průměrný den: v červnu ${des(de(0))} kWh, v prosinci ${des(de(1))} kWh. Stín ubere ${des(Math.max(0,w.stin))} % za rok.`;t.textContent=zakl;
    const G=el.querySelector('.fvg'),uk=e=>{const d=e.target.closest('[data-i]');G.querySelectorAll('.on').forEach(x=>x.classList.remove('on'));if(!d){t.textContent=zakl;return;}d.classList.add('on');const i=+d.dataset.i;t.textContent=`${CELE[i][0].toUpperCase()+CELE[i].slice(1)}: ${cis(w.mes[i])} kWh, průměrně ${des(w.mes[i]/[31,28.25,31,30,31,30,31,31,30,31,30,31][i])} kWh denně.`;};
    G.addEventListener('pointerover',uk);G.addEventListener('click',uk);G.addEventListener('pointerleave',()=>uk({target:G}));}
  return {grp,vyber,karta,get id(){return akt;},get w(){return V[akt].w;},je:o=>/^fv_/.test(o&&o.name||''),
    popis:()=>{const w=V[akt].w;return `<b>Fotovoltaika, návrh</b><br><span class="mute">${w.nazev}: ${w.n} panelů, ${des(w.kwp)} kWp, asi ${cis(w.rok)} kWh za rok</span><br><button type="button" class="pled" data-fvk>Podrobnosti a varianty</button>`;}};
}
