// Sezení a ležení v chůzi (#227): židle, pohovky, postele a lavičky. Místa v domě jsou v modely/interier.glb (zdroje/interier/sezeni.py), venkovní níž.
// Místo: název ve 4. pádě, sed/leh, bod na sedáku, směr pohledu; vleže navíc [oči, kyčle, sklon trupu, výška pat], ať hlava leží na polštáři a ne v něm.
const VENKU=[['lavici u ohniště','sed',[5.35,2.59,38.62],[0,-1]],['lavici u ohniště','sed',[6.0,2.59,38.62],[0,-1]],['kládovou lavičku','sed',[1.77,1.78,18.95],[1,0]],['kládovou lavičku','sed',[1.77,1.78,19.75],[1,0]]];
const DOSAH=2.9,SED=.76,LEH=.30;   // výška očí nad sedákem u člověka 175 cm, vleže s hlavou na polštáři
export function vytvorSezeni(THREE){
  const I={M:[],ted:null,na:null};const w=new THREE.Vector3();
  const misto=(q,vDome)=>({n:q[0],druh:q[1],tv:vDome&&q[0]==='pohovku'&&q[2][1]>8.9&&q[2][1]<10.5,p:new THREE.Vector3(...q[2]),yaw:Math.atan2(-q[3][0],-q[3][1]),dir:new THREE.Vector3(q[3][0],0,q[3][1]).normalize(),vDome,leh:q[4]?{oko:new THREE.Vector3(...q[4][0]),kyc:new THREE.Vector3(...q[4][1]),beta:q[4][2],pata:q[4][3]}:null});
  I.M=VENKU.map(q=>misto(q,false));
  I.nastav=L=>{I.M=I.M.filter(m=>!m.vDome).concat((L||[]).filter(q=>Array.isArray(q)&&(q.length===4||q.length===5)).map(q=>misto(q,true)));};
  // místo, na které člověk opravdu míří: paprsek pohledu protíná sedák s opěradlem nebo lůžko, ve stejném patře a ne za zdí
  const ry=new THREE.Ray(),kv=new THREE.Box3(),za=new THREE.Vector3(),nah=new THREE.Vector3(0,1,0);
  I.pred=(p,s,noha,dum,vidi)=>{let best=null,bs=-1;for(const m of I.M){if(m.vDome&&!dum||m.n==='rozložený gauč'&&!(I.gauc&&I.gauc())||Math.abs(m.p.y-noha-.5)>.7)continue;const L=m.druh==='leh';
    w.copy(p).sub(m.p);if(w.lengthSq()>25)continue;const a=-m.yaw-Math.PI;ry.origin.copy(w).applyAxisAngle(nah,a);ry.direction.copy(s).applyAxisAngle(nah,a);                  // do souřadnic místa: z ve směru sezení
    if(L){kv.min.set(-.45,-.4,-.2);kv.max.set(.45,.25,1.95);}else{kv.min.set(-.32,-.42,-.42);kv.max.set(.32,.45,.36);}
    if(kv.containsPoint(ry.origin)||!ry.intersectBox(kv,za)||za.distanceTo(ry.origin)>DOSAH)continue;
    let k=-1;for(const t of L?[.1,.6,1.1,1.6]:[0]){w.copy(m.p).addScaledVector(m.dir,t).sub(p);k=Math.max(k,w.dot(s)/(w.length()||1));}
    if(k>bs&&vidi(p,m.p.x,m.p.y+.3,m.p.z)){bs=k;best=m;}}return I.ted=best;};
  I.oko=(m,vyska)=>m.leh?w.copy(m.leh.oko):w.set(m.p.x,m.p.y+(m.druh==='leh'?LEH:SED*vyska/175),m.p.z);
  I.sklon=m=>m.druh==='leh'?-.10:-.10;
  I.popis=m=>m.druh==='leh'?`Lehnout si na ${m.n}`:`Sednout si na ${m.n}`;
  // zvýraznění místa, na které se člověk právě dívá: obrys sedáku, u lůžka celá délka těla s hlavou na polštáři
  const mat=new THREE.ShaderMaterial({transparent:true,depthTest:false,depthWrite:false,side:THREE.DoubleSide,toneMapped:false,uniforms:{r:{value:new THREE.Vector2()},l:{value:0},s:{value:0},t:{value:0},b:{value:new THREE.Color(0x34c759)}},
    vertexShader:'varying vec2 v;uniform vec2 r;void main(){v=(uv-.5)*r;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
    fragmentShader:`varying vec2 v;uniform vec2 r;uniform float l,s,t;uniform vec3 b;float ob(vec2 p,vec2 h,float q){vec2 d=abs(p)-h+q;return length(max(d,0.))+min(max(d.x,d.y),0.)-q;}
void main(){float d;if(l>.5){float y=v.y+r.y*.5;float hl=length(v-vec2(0.,r.y*.5-.19))-.125;float te=ob(v-vec2(0.,-.17),vec2(.235,r.y*.5-.22),.13);d=min(hl,te);}else d=ob(v,vec2(.20,.20),.09);
float a=fwidth(d)+.0015,kr=1.-smoothstep(.009,.009+a,abs(d+.009)),vy=1.-smoothstep(-a,0.,d),zr=exp(-max(d,0.)/.022)*(1.-vy);
gl_FragColor=vec4(mix(b,vec3(1.),kr*.35),s*(kr*.95+vy*(.20+.06*sin(t*3.))*(1.-kr)+zr*.28));if(gl_FragColor.a<.004)discard;}`});
  const zn=new THREE.Mesh(new THREE.PlaneGeometry(1,1),mat);zn.name='misto_k_sezeni';zn.visible=false;zn.renderOrder=998;zn.frustumCulled=false;zn.raycast=()=>{};let kde=null;const m4=new THREE.Matrix4(),ax=new THREE.Vector3(),ay=new THREE.Vector3(),az=new THREE.Vector3();
  I.znak=zn;I.znakTick=(dt,m)=>{const u=mat.uniforms;u.s.value+=((m?1:0)-u.s.value)*(1-Math.exp(-dt*(m?12:9)));u.t.value+=dt;zn.visible=u.s.value>.01;if(!m||m===kde)return;kde=m;const L=m.druh==='leh';u.l.value=L?1:0;u.r.value.set(L?.62:.56,L?1.86:.56);
    if(L&&m.leh){const a=m.leh.oko,k=m.leh.kyc,p=m.leh.pata;az.copy(m.dir);ay.copy(az).negate();ay.y=.06;ay.normalize();ax.crossVectors(ay,new THREE.Vector3(0,1,0)).normalize();az.crossVectors(ax,ay);zn.position.copy(k).addScaledVector(m.dir,.10);zn.position.y=Math.max(k.y,p)+.10;}
    else{ay.copy(m.dir);if(L)ay.negate();az.set(0,1,0);ax.crossVectors(ay,az).normalize();zn.position.copy(m.p);if(L)zn.position.addScaledVector(m.dir,.70);zn.position.y+=.03;}
    m4.makeBasis(ax,ay,az);zn.quaternion.setFromRotationMatrix(m4);zn.scale.set(u.r.value.x,u.r.value.y,1);};
  return I;}
