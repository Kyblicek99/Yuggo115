// Sezení a ležení v chůzi (#227): židle, pohovky, postele a lavičky. Místa v domě jsou v modely/interier.glb (zdroje/interier/sezeni.py), venkovní níž.
// Místo: název ve 4. pádě, sed/leh, bod na sedáku, směr pohledu; vleže navíc [oči, kyčle, sklon trupu, výška pat], ať hlava leží na polštáři a ne v něm.
const VENKU=[...[4.35,5.25,6.15].flatMap(x=>[['lavici u stolu','sed',[x,2.857,42.78],[0,1]],['lavici u stolu','sed',[x,2.921,44.42],[0,-1]]]),['visící křeslo','sed',[7.335,2.905,42.13],[-.70,-.71]],['lavičku u ohniště','sed',[4.545,2.29,35.57],[0.182,0.983]],['lavičku u ohniště','sed',[5.332,2.276,35.424],[0.182,0.983]],['lavičku u ohniště','sed',[6.426,2.281,35.934],[-0.87,0.492]],['lavičku u ohniště','sed',[6.82,2.301,36.63],[-0.87,0.492]],['lavičku u ohniště','sed',[6.693,2.344,37.831],[-0.749,-0.663]],['lavičku u ohniště','sed',[6.163,2.371,38.43],[-0.749,-0.663]],['lavičku u ohniště','sed',[4.987,2.393,38.701],[0.383,-0.924]],['lavičku u ohniště','sed',[4.248,2.391,38.395],[0.383,-0.924]],['kládovou lavičku','sed',[1.77,1.78,18.95],[1,0]],['kládovou lavičku','sed',[1.77,1.78,19.75],[1,0]]];
const DOSAH=2.2,SED=.76,LEH=.30;   // výška očí nad sedákem u člověka 175 cm, vleže s hlavou na polštáři
export function vytvorSezeni(THREE){
  const I={M:[],ted:null,na:null},ODS=.22,ODSK=.42;const w=new THREE.Vector3();
  const misto=(q,vDome)=>({n:q[0],druh:q[1],tv:vDome&&q[0]==='pohovku'&&q[2][1]>8.9&&q[2][1]<10.5,p:new THREE.Vector3(...q[2]),yaw:Math.atan2(-q[3][0],-q[3][1]),dir:new THREE.Vector3(q[3][0],0,q[3][1]).normalize(),vDome,kr:q.kr,leh:q[4]?{oko:new THREE.Vector3(...q[4][0]),kyc:new THREE.Vector3(...q[4][1]),beta:q[4][2],pata:q[4][3]}:null});
  I.M=VENKU.map(q=>misto(q,false));
  I.nastav=L=>{I.M=I.M.filter(m=>!m.vDome).concat((L||[]).filter(q=>Array.isArray(q)&&(q.length===4||q.length===5)).map(q=>misto(q,true)));
    // barová židle se při sednutí odsune dozadu, sedí se tedy o kus dál od ostrůvku (#337)
    I.M.filter(m=>m.n==='barovou židli').sort((a,b)=>a.p.z-b.p.z).forEach((m,i)=>{m.bz=i;m.ps=m.p.clone().addScaledVector(m.dir,-ODS);});
    // křeslo u stolu se také odsune, ale zůstane tak i po vstání, ať je vidět, jestli nepřekáží dveřím (#411)
    for(const m of I.M)if(m.kr!=null){m.p0=m.p.clone();m.ps=m.p.clone().addScaledVector(m.dir,-ODSK);}};
  I.kresla=ven=>{for(const m of I.M)if(m.p0&&m!==I.ted)m.p.copy(ven(m.kr)?m.ps:m.p0);};
  // židle u rozkládacího stolu: u složeného čtyři, u rozloženého šest, každá má dvě polohy (#378)
  I.stul=(L,on)=>{I.M=I.M.filter(m=>!m.stul);for(const q of L||[]){const p=q[on?1:0];if(p)I.M.push(Object.assign(misto(['židli','sed',p[0],p[1]],true),{stul:true}));}};
  // místo, na které člověk opravdu míří: první plocha, kterou protne paprsek pohledu, musí být sám sedák, opěradlo nebo lůžko. Stůl, zeď ani podlaha před ním nestačí.
  const nah=new THREE.Vector3(0,1,0),z=new THREE.Vector3();
  I.pred=(p,s,noha,dum,prvni)=>{I.ted=null;if(!I.M.some(m=>(!m.vDome||dum)&&w.copy(p).sub(m.p).lengthSq()<9))return null;const h=prvni(p,s,DOSAH);if(!h)return null;let best=null,bd=1e9;
    for(const m of I.M){if(m.vDome&&!dum||m.n==='rozložený gauč'&&!(I.gauc&&I.gauc())||Math.abs(m.p.y-noha-.5)>.7)continue;const L=m.druh==='leh',a=-m.yaw-Math.PI;
      z.copy(p).sub(m.p).applyAxisAngle(nah,a);if(!L&&m.bz==null&&m.n!=='lavici u stolu'&&m.n!=='lavičku u ohniště'&&z.z<-.5)continue;                                             // zezadu přes opěradlo se nesedá, lavice u stolu ho nemá
      w.copy(h).sub(m.p).applyAxisAngle(nah,a);if(Math.abs(w.x)>(L?.45:.36)||w.y<(L?-.32:-.40)||w.y>.5||w.z<(L?-.25:-.45)||w.z>(L?1.95:.42))continue;   // do souřadnic místa: z ve směru sezení
      const d=L?Math.abs(w.x)+.3:Math.hypot(w.x,w.z);if(d<bd){bd=d;best=m;}}
    return I.ted=best;};
  I.oko=(m,vyska)=>m.leh?w.copy(m.leh.oko):w.set((m.ps||m.p).x,m.p.y+(m.druh==='leh'?LEH:SED*vyska/175),(m.ps||m.p).z);
  I.sklon=m=>m.druh==='leh'?-.10:-.10;
  I.popis=m=>m.druh==='leh'?`Lehnout si ${m.n.startsWith('do ')?'':'na '}${m.n}`:`Sednout si na ${m.n}`;
  // zvýraznění místa, na které se člověk právě dívá: obrys sedáku, u lůžka celá délka těla s hlavou na polštáři
  const mat=new THREE.ShaderMaterial({transparent:true,depthTest:false,depthWrite:false,side:THREE.DoubleSide,toneMapped:false,uniforms:{r:{value:new THREE.Vector2()},l:{value:0},s:{value:0},t:{value:0},b:{value:new THREE.Color(0x6b4a30)}},
    vertexShader:'varying vec2 v;uniform vec2 r;void main(){v=(uv-.5)*r;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
    fragmentShader:`varying vec2 v;uniform vec2 r;uniform float l,s,t;uniform vec3 b;float ob(vec2 p,vec2 h,float q){vec2 d=abs(p)-h+q;return length(max(d,0.))+min(max(d.x,d.y),0.)-q;}
void main(){float d;if(l>.5){float y=v.y+r.y*.5;float hl=length(v-vec2(0.,r.y*.5-.19))-.125;float te=ob(v-vec2(0.,-.17),vec2(.235,r.y*.5-.22),.13);d=min(hl,te);}else d=ob(v,vec2(.20,.20),.09);
float a=fwidth(d)+.0015,kr=1.-smoothstep(.009,.009+a,abs(d+.009)),vy=1.-smoothstep(-a,0.,d),zr=exp(-max(d,0.)/.022)*(1.-vy);
gl_FragColor=vec4(mix(b,vec3(1.),kr*.04),s*(kr*.95+vy*(.20+.06*sin(t*3.))*(1.-kr)+zr*.28));if(gl_FragColor.a<.004)discard;}`});
  const zn=new THREE.Mesh(new THREE.PlaneGeometry(1,1),mat);zn.name='misto_k_sezeni';zn.visible=false;zn.renderOrder=998;zn.frustumCulled=false;zn.raycast=()=>{};let kde=null;const m4=new THREE.Matrix4(),ax=new THREE.Vector3(),ay=new THREE.Vector3(),az=new THREE.Vector3();
  I.znak=zn;I.znakTick=(dt,m)=>{const u=mat.uniforms;u.s.value+=((m?1:0)-u.s.value)*(1-Math.exp(-dt*(m?12:9)));u.t.value+=dt;zn.visible=u.s.value>.01;if(!m||m===kde)return;kde=m;const L=m.druh==='leh';u.l.value=L?1:0;u.r.value.set(L?.62:.56,L?1.86:.56);
    if(L&&m.leh){const k=m.leh.kyc;az.copy(m.dir);ay.copy(az).negate();ay.y=0;ay.normalize();ax.crossVectors(ay,new THREE.Vector3(0,1,0)).normalize();az.crossVectors(ax,ay);zn.position.copy(k).addScaledVector(m.dir,.10);zn.position.y=k.y-.09;}
    else{ay.copy(m.dir);if(L)ay.negate();az.set(0,1,0);ax.crossVectors(ay,az).normalize();zn.position.copy(m.p);if(L)zn.position.addScaledVector(m.dir,.70);zn.position.y+=.03;}
    m4.makeBasis(ax,ay,az);zn.quaternion.setFromRotationMatrix(m4);zn.scale.set(u.r.value.x,u.r.value.y,1);};
  return I;}
