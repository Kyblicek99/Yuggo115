// Fotovoltaika v kotelně: střídač, baterie a rozvaděč. Předběžné rozmístění, ne projekt.
// Využívá pruh podél zdi k č. 117, který pokračuje pod schody (šířka 0,70 m). Kotel, zásobník a rozdělovač zůstávají u střední zdi, v ostatních místnostech sklepa se nic nemění.
export const DILY={
  baterie:['Baterie','Asi 10,6 kWh, typ LiFePO4. Příklad z trhu má půdorys 45 × 30 cm, výšku 112 cm a 117 kg. Stojí pod schody čelem do místnosti na soklu 10 cm kvůli vodě. Nad ní zbývá asi 45 cm, po stranách 12 cm. Místo za ní musí zůstat prázdné.'],
  stridac:['Střídač','Hybridní, asi 5 až 10 kW. Příklad z trhu má 42 × 52 × 18 cm, 24 kg a je slyšet méně než 30 dB. Mění proud z panelů na běžné napětí a nabíjí baterii. Visí na zdi k č. 117 na pružných podložkách, od zásobníku je asi 30 cm.'],
  rozvadec:['Rozvaděč fotovoltaiky','Jištění, přepěťové ochrany a odpojovače panelů, baterie a sítě. Odtud vede kabel do hlavního rozvaděče domu.'],
  lista:['Kabely od panelů','Ze střechy volným průduchem ve střední zdi přímo do kotelny, v ocelové trubce. Dál v kovové liště pod stropem. Jinde ve sklepě se nic neseká ani nevrtá. Prostup se utěsní protipožární ucpávkou.'],
  hlasic:['Hlásič kouře','Propojený s hlásiči na schodišti a v bytech, aby bylo slyšet i nahoře.'],
  voda:['Čidlo úniku vody','Leží na podlaze mezi zásobníkem a baterií. Při úniku pošle zprávu dřív, než voda dosáhne soklu.'],
  stop:['Tlačítko STOP','U vchodu, aby hasiči mohli odpojit panely i baterii bez vstupu do sklepa.']};
const X=.347,Y=2.1,BX=.697,BZ=2.1;                      // líc zdi k č. 117, strop, osa pruhu pod schody a záda baterie
export function vytvorTechniku(THREE,INT){
  const G=new THREE.Group();G.name='fvt';
  const mat=(n,color,roughness=.5,metalness=0,x={})=>{const m=new THREE.MeshStandardMaterial({color,roughness,metalness,...x});m.name='fvt_'+n;INT.osvit(m,0);const f=m.onBeforeCompile;m.onBeforeCompile=(s,r)=>{f.call(m,s,r);s.fragmentShader=s.fragmentShader.replace('if(vPw.y>uRez)discard;','');};m.customProgramCacheKey=()=>'fvt';return m;};   // řez sklepem přístroje neuřízne
  const M={bila:mat('bila',0xe6e7e6,.42),seda:mat('seda',0x8d9297,.5,.3),tmava:mat('tmava',0x2a2d31,.45,.2),kov:mat('kov',0xb4b8bb,.35,.8),beton:mat('beton',0x9b9890,.95),zluta:mat('zluta',0xe2b21c,.5),cervena:mat('cervena',0xb3211b,.4),zelena:mat('zelena',0x3fbf6a,.4,0,{emissive:0x1f8f48,emissiveIntensity:.6})};
  const kv=(d,m,x0,x1,y0,y1,z0,z1)=>{const o=new THREE.Mesh(new THREE.BoxGeometry(x1-x0,y1-y0,z1-z0),M[m]);o.position.set((x0+x1)/2,(y0+y1)/2,(z0+z1)/2);o.name='fvt_'+d;o.receiveShadow=true;G.add(o);return o;};
  // zaoblená skříň na zdi k č. 117 (hloubka do místnosti) nebo čelem do místnosti (na='z')
  const skrin=(d,m,hl,y0,y1,a0,a1,o=0,na='x',r=.018)=>{const s=new THREE.Shape(),a=(a1-a0)/2,b=(y1-y0)/2;s.moveTo(-a+r,-b);s.lineTo(a-r,-b);s.quadraticCurveTo(a,-b,a,-b+r);s.lineTo(a,b-r);s.quadraticCurveTo(a,b,a-r,b);s.lineTo(-a+r,b);s.quadraticCurveTo(-a,b,-a,b-r);s.lineTo(-a,-b+r);s.quadraticCurveTo(-a,-b,-a+r,-b);
    const g=new THREE.ExtrudeGeometry(s,{depth:hl-.016,bevelEnabled:true,bevelSize:.006,bevelThickness:.008,bevelSegments:3,curveSegments:6}).translate(0,0,.008);if(na==='x')g.rotateY(Math.PI/2);const q=new THREE.Mesh(g,M[m]);na==='x'?q.position.set(X+o,(y0+y1)/2,(a0+a1)/2):q.position.set((a0+a1)/2,(y0+y1)/2,BZ+o);q.name='fvt_'+d;q.receiveShadow=true;G.add(q);return q;};
  // rozvaděč na zdi vedle střídače
  skrin('rozvadec','bila',.11,1.27,1.6,2.5,2.79);kv('rozvadec','tmava',X+.108,X+.113,1.33,1.54,2.53,2.76);for(const y of [1.385,1.485]){kv('rozvadec','bila',X+.11,X+.118,y-.036,y+.036,2.54,2.75);for(let i=0;i<6;i++)kv('rozvadec',i===1?'cervena':'seda',X+.116,X+.124,y-.014,y+.014,2.555+i*.032,2.573+i*.032);}
  // střídač se žebry chladiče, displejem a konektory
  kv('stridac','kov',X,X+.03,1.22,1.6,2.93,3.2);skrin('stridac','bila',.15,1.15,1.666,2.857,3.272,.03);for(let i=0;i<13;i++)kv('stridac','seda',X+.03,X+.16,1.666,1.682,2.885+i*.029,2.892+i*.029);kv('stridac','tmava',X+.179,X+.183,1.5,1.57,2.97,3.16);kv('stridac','zelena',X+.1825,X+.185,1.522,1.529,3,3.13);for(let i=0;i<5;i++)kv('stridac','tmava',X+.08,X+.12,1.115,1.15,2.9+i*.075,2.93+i*.075);
  // baterie na soklu: podstavec, tři moduly a řídicí jednotka, kotvení ke zdi
  kv('baterie','beton',BX-.27,BX+.27,0,.1,BZ-.02,BZ+.33);kv('baterie','tmava',BX-.22,BX+.22,.1,.14,BZ+.01,BZ+.29);for(let i=0;i<3;i++)skrin('baterie','bila',.296,.142+i*.296,.142+i*.296+.29,BX-.225,BX+.225,0,'z');skrin('baterie','tmava',.296,1.032,1.218,BX-.225,BX+.225,0,'z');kv('baterie','zelena',BX-.1,BX+.1,1.118,1.125,BZ+.295,BZ+.299);kv('baterie','kov',X,BX-.2,.98,1.02,BZ+.02,BZ+.05);
  // kabely: pod stropem od průduchu ke zdi, dolů k rozvaděči, pod přístroji k baterii
  const s=.022,trasa=P=>{for(let i=1;i<P.length;i++){const a=P[i-1],b=P[i];kv('lista','kov',...[0,1,2].flatMap(k=>[Math.min(a[k],b[k])-s,Math.max(a[k],b[k])+s]));}},L=X+s,T=Y-s-.004;
  trasa([[1.67,T,4.245-s],[1.67,T,3.5],[L,T,3.5],[L,T,3.33],[L,1.76,3.33],[L,1.76,2.645],[L,1.6+s,2.645]]);trasa([[L,1.27-s,2.645],[L,1.03,2.645]]);trasa([[L,1.03,3.07],[L,1.03,2.25],[BX-.225-s,1.03,2.25]]);trasa([[X+.1,1.115-s,2.915],[X+.1,1.03,2.915],[L,1.03,2.915]]);
  kv('lista','cervena',1.615,1.725,2.03,2.098,4.232,4.243);
  {const o=new THREE.Mesh(new THREE.CylinderGeometry(.055,.06,.035,28),M.bila);o.position.set(1.15,Y-.018,3.2);o.name='fvt_hlasic';G.add(o);}
  {const o=new THREE.Mesh(new THREE.CylinderGeometry(.036,.04,.022,28),M.bila);o.position.set(.44,.012,3.38);o.name='fvt_voda';G.add(o);}
  // tlačítko STOP na stěně v zádveří
  kv('stop','zluta',2.11,2.166,2.38,2.5,-.21,-.09);{const o=new THREE.Mesh(new THREE.CylinderGeometry(.03,.024,.03,24).rotateZ(Math.PI/2),M.cervena);o.position.set(2.095,2.44,-.15);o.name='fvt_stop';G.add(o);}
  G.visible=false;
  G.traverse(o=>{if(o.isMesh)o.geometry.setAttribute('aVnitrni',new THREE.BufferAttribute(new Uint8Array(o.geometry.attributes.position.count).fill(2),1));});   // řez sklepem techniku neuřízne ani v podkladu pro stíny v koutech
  return {grp:G,je:o=>/^fvt_/.test(o&&o.name||''),popis:o=>{const [t,p]=DILY[o.name.slice(4)];return `<b>${t}</b><br><span class="mute">${p}</span><br><button type="button" class="pled" data-fvt>Podrobnosti</button>`;}};
}
export const OKNO=['Střídač a baterie v kotelně',[
`<p><b>Do kotelny se vejdou.</b> Kotel, zásobník a rozdělovač zůstávají u střední zdi. Střídač s rozvaděčem visí na zdi k č. 117 a baterie stojí pod schody, čelem do místnosti. Od kotle je dál než metr a půl a nevedou nad ní žádné trubky.</p><p><b>Jinde ve sklepě se nic nemění.</b> Kabely ze střechy přijdou volným průduchem ve střední zdi přímo do kotelny.</p>`,
`<p><b>Velikost.</b> K řadám panelů na jih (5,4 kWp) se hodí baterie asi 10 kWh. Před ní zůstává přes metr místa, před střídačem metr a půl. Na větší baterii je pod schody málo výšky.</p><p><b>Oheň.</b> Nad baterií je společné schodiště, jediná cesta ven. Schody nad ní proto potřebují zespodu obklad protipožárními deskami a kotelna požární dveře se samozavíračem. K tomu hlásič kouře, ucpávka kolem kabelů a tlačítko STOP u vchodu.</p><p><b>Voda.</b> Baterie stojí na soklu a na podlaze je čidlo úniku vody.</p>`,
`<p><b>Co ověřit.</b> Umístění pod schody musí potvrdit požární specialista podle ČSN P 73 0847. Kdyby ho odmítl, baterie musí jinam, střídač může zůstat.</p><p>Odstupy určí návod výrobce. Volný průduch prohlédne kominík, elektřinu navrhne projektant a připojení povolí distributor.</p><p><b>Podmínky v místnosti.</b> Kotel si bere vzduch zvenku. Trubky musí být izolované a místnost větraná, baterii svědčí zhruba 15 až 30 °C. Nic se tu nesmí skladovat.</p><p>Při stavbě se udělá jen příprava: trubka průduchem, místo v rozvaděči a kabel k tlačítku.</p>`]];
