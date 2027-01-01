// Fotovoltaika ve sklepě: střídač, baterie a rozvaděč ve výklenku skladu u garáže. Předběžné rozmístění, ne projekt.
// Do kotelny se nevejdou: její volnou zeď zabírá kotel, zásobník a rozdělovač a před každým přístrojem musí zůstat místo.
export const DILY={
  baterie:['Baterie','Asi 10 kWh, typ LiFePO4, zhruba 60 × 30 × 110 cm a 120 kg. Stojí na soklu 10 cm nad podlahou kvůli vodě. Kolem zůstává aspoň 40 cm volno, přesné odstupy určí návod výrobce.'],
  stridac:['Střídač','Hybridní, zhruba 55 × 55 × 22 cm. Mění proud z panelů na běžné napětí a nabíjí baterii. Hřeje, proto má volno po stranách i nad sebou a nevisí nad baterií.'],
  rozvadec:['Rozvaděč fotovoltaiky','Jištění, přepěťové ochrany a odpojovače panelů, baterie a sítě. Odtud vede kabel do hlavního rozvaděče domu.'],
  lista:['Kabely od panelů','Ze střechy volným průduchem ve střední zdi vedle kouřovodu, v ocelové trubce. Ve skladu jdou v kovové liště pod stropem. Každý prostup stropem a zdí se utěsní protipožární ucpávkou.'],
  hlasic:['Hlásič kouře','Propojený s hlásiči na schodišti a v bytech, aby bylo slyšet i nahoře.'],
  stop:['Tlačítko STOP','U vchodu, aby hasiči mohli odpojit panely i baterii bez vstupu do sklepa.']};
const X=4.617,Y=2.1;                                   // líc zdi ke garáži a strop skladu
export function vytvorTechniku(THREE,INT){
  const G=new THREE.Group();G.name='fvt';
  const mat=(n,color,roughness=.5,metalness=0,x={})=>{const m=new THREE.MeshStandardMaterial({color,roughness,metalness,...x});m.name='fvt_'+n;INT.osvit(m,0);const f=m.onBeforeCompile;m.onBeforeCompile=(s,r)=>{f.call(m,s,r);s.fragmentShader=s.fragmentShader.replace('if(vPw.y>uRez)discard;','');};m.customProgramCacheKey=()=>'fvt';return m;};   // řez sklepem přístroje neuřízne
  const M={bila:mat('bila',0xe6e7e6,.42),seda:mat('seda',0x8d9297,.5,.3),tmava:mat('tmava',0x2a2d31,.45,.2),kov:mat('kov',0xb4b8bb,.35,.8),beton:mat('beton',0x9b9890,.95),zluta:mat('zluta',0xe2b21c,.5),cervena:mat('cervena',0xb3211b,.4),zelena:mat('zelena',0x3fbf6a,.4,0,{emissive:0x1f8f48,emissiveIntensity:.6})};
  const kv=(d,m,x0,x1,y0,y1,z0,z1)=>{const o=new THREE.Mesh(new THREE.BoxGeometry(x1-x0,y1-y0,z1-z0),M[m]);o.position.set((x0+x1)/2,(y0+y1)/2,(z0+z1)/2);o.name='fvt_'+d;o.receiveShadow=true;G.add(o);return o;};
  // zaoblená skříň: obrys v rovině zdi vytažený do místnosti
  const skrin=(d,m,hl,y0,y1,z0,z1,x=X,r=.022)=>{const s=new THREE.Shape(),a=(z1-z0)/2,b=(y1-y0)/2;s.moveTo(-a+r,-b);s.lineTo(a-r,-b);s.quadraticCurveTo(a,-b,a,-b+r);s.lineTo(a,b-r);s.quadraticCurveTo(a,b,a-r,b);s.lineTo(-a+r,b);s.quadraticCurveTo(-a,b,-a,b-r);s.lineTo(-a,-b+r);s.quadraticCurveTo(-a,-b,-a+r,-b);
    const g=new THREE.ExtrudeGeometry(s,{depth:hl-.016,bevelEnabled:true,bevelSize:.008,bevelThickness:.008,bevelSegments:3,curveSegments:6}).translate(0,0,.008).rotateY(-Math.PI/2),o=new THREE.Mesh(g,M[m]);o.position.set(x,(y0+y1)/2,(z0+z1)/2);o.name='fvt_'+d;o.receiveShadow=true;G.add(o);return o;};
  // rozvaděč
  skrin('rozvadec','bila',.16,1.1,1.78,5.05,5.55);kv('rozvadec','tmava',X-.163,X-.158,1.2,1.68,5.12,5.48);for(const y of [1.3,1.46,1.62]){kv('rozvadec','bila',X-.168,X-.16,y-.045,y+.045,5.14,5.46);for(let i=0;i<8;i++)kv('rozvadec',i===1?'cervena':'seda',X-.174,X-.166,y-.018,y+.018,5.165+i*.036,5.185+i*.036);}
  // střídač se žebry chladiče, displejem a konektory
  kv('stridac','kov',X-.03,X,1.06,1.5,6.05,6.4);skrin('stridac','bila',.19,1,1.55,5.95,6.5,X-.03);for(let i=0;i<17;i++)kv('stridac','seda',X-.2,X-.03,1.55,1.572,5.99+i*.03,5.998+i*.03);kv('stridac','tmava',X-.2235,X-.219,1.36,1.44,6.12,6.33);kv('stridac','zelena',X-.225,X-.2225,1.385,1.392,6.15,6.3);for(let i=0;i<5;i++)kv('stridac','tmava',X-.15,X-.11,.965,1,6.03+i*.09,6.06+i*.09);
  // baterie na soklu: tři moduly a řídicí hlava
  kv('baterie','beton',X-.36,X,0,.1,6.9,7.6);for(let i=0;i<3;i++)skrin('baterie','bila',.28,.108+i*.31,.108+i*.31+.302,6.95,7.55,X-.015);skrin('baterie','tmava',.28,1.04,1.2,6.95,7.55,X-.015);kv('baterie','zelena',X-.298,X-.2945,1.115,1.122,7.12,7.38);kv('baterie','kov',X-.015,X,1.0,1.06,7.0,7.5);
  // kabely: lišta od průduchu kolem pilíře, mezi přístroji pod nimi
  const L=[[1.67,4.74],[3.11,4.74],[3.11,5.065],[3.49,5.065],[3.49,4.74],[4.585,4.74],[4.585,5.3]],y=1.84;for(let i=1;i<L.length;i++){const [a,b]=L[i-1],[c,d]=L[i],s=.026;kv('lista','kov',Math.min(a,c)-s,Math.max(a,c)+s,y-.025,y+.025,Math.min(b,d)-s,Math.max(b,d)+s);}
  kv('lista','kov',4.559,4.611,1.78,y,5.274,5.326);kv('lista','cervena',1.6,1.74,1.77,1.91,4.716,4.722);
  kv('lista','kov',X-.05,X,.86,.9,5.27,7.02);kv('lista','kov',X-.05,X,.86,1.1,5.27,5.31);kv('lista','kov',X-.05,X,.88,.97,6.2,6.24);
  {const o=new THREE.Mesh(new THREE.CylinderGeometry(.055,.06,.035,28),M.bila);o.position.set(3.95,Y-.018,6.3);o.name='fvt_hlasic';G.add(o);}
  // tlačítko STOP na stěně v zádveří
  kv('stop','zluta',2.11,2.166,2.38,2.5,-.21,-.09);{const o=new THREE.Mesh(new THREE.CylinderGeometry(.03,.024,.03,24).rotateZ(Math.PI/2),M.cervena);o.position.set(2.095,2.44,-.15);o.name='fvt_stop';G.add(o);}
  G.visible=false;
  G.traverse(o=>{if(o.isMesh)o.geometry.setAttribute('aVnitrni',new THREE.BufferAttribute(new Uint8Array(o.geometry.attributes.position.count).fill(2),1));});   // řez sklepem techniku neuřízne ani v podkladu pro stíny v koutech
  return {grp:G,je:o=>/^fvt_/.test(o&&o.name||''),popis:o=>{const [t,p]=DILY[o.name.slice(4)];return `<b>${t}</b><br><span class="mute">${p}</span><br><button type="button" class="pled" data-fvt>Podrobnosti</button>`;}};
}
export const OKNO=['Střídač a baterie ve sklepě',[
`<p><b>Do kotelny se nevejdou.</b> Má 4,9 m² a část je pod schody. Jedinou volnou zeď zabírá zásobník, kotel a rozdělovač. Baterie by stála přímo u vody a u plynového kotle a nikdo by se k ní při opravě nedostal.</p><p><b>Vejdou se do výklenku skladu u garáže.</b> Zeď je tam dlouhá 3,5 m. Od kotle ji dělí střední zeď, nevedou nad ní trubky a zůstává před ní přes metr místa.</p>`,
`<p><b>Velikost.</b> K řadám panelů na jih (5,4 kWp) se hodí baterie asi 10 kWh. Přidat modul jde i později. Do 20 kWh baterie a 10 kWp panelů jsou požadavky mírnější.</p><p><b>Oheň.</b> Chodba sklepa vede ke společnému schodišti, proto má mít sklad požární dveře se samozavíračem. K tomu hlásič kouře, ucpávky kolem kabelů a tlačítko STOP u vchodu.</p><p><b>Voda.</b> Baterie stojí na soklu. V kotelně i ve skladu se hodí čidlo úniku vody.</p>`,
`<p><b>Co ověřit.</b> Místo musí potvrdit požární specialista a projektant elektro podle ČSN P 73 0847 a návodu výrobce, volný průduch kominík a připojení distributor.</p><p>Sklad nesmí sloužit ke spaní a před přístroji se nesmí nic skladovat. Kdyby z něj měl být pokoj, patří technika ke stěně garáže, chráněná proti nárazu auta.</p><p>Při stavbě se udělá jen příprava: trubka průduchem do skladu, místo v rozvaděči a kabel k tlačítku.</p>`]];
