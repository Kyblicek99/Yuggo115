// Prostředí zahrady: sluneční paprsky ve vzduchu, pyl a prach ve světle, padající listí a motýli.
// Paprsky a částice čtou stejnou mapu stínů jako zbytek scény, takže světlo prochází přesně tam, kde ho pustí koruny a dům.
import {FullScreenQuad} from 'three/addons/postprocessing/Pass.js';
export const STIN=`#include <packing>
uniform sampler2D uStin;uniform mat4 uStinM;
float svetlo(vec3 p){vec4 c=uStinM*vec4(p,1.);vec2 e=smoothstep(vec2(0.),vec2(.04),c.xy)*smoothstep(vec2(0.),vec2(.04),1.-c.xy);if(c.z>1.||e.x*e.y<=0.)return 1.;
return mix(1.,step(c.z-.0004,unpackRGBAToDepth(texture2D(uStin,c.xy))),e.x*e.y);}
`;
const CERNA=THREE=>{const t=new THREE.DataTexture(new Uint8Array([0,0,0,255]),1,1);t.needsUpdate=true;return t;};
const BILA=THREE=>{const t=new THREE.DataTexture(new Uint8Array([255,255,255,255]),1,1);t.needsUpdate=true;return t;};

export function vytvorPaprsky(THREE,{composer,renderPass,output,sun,cam,mobil=false}){
  const black=CERNA(THREE),bila=BILA(THREE),opt={type:THREE.HalfFloatType,depthBuffer:false};const A=new THREE.WebGLRenderTarget(4,4,opt),B=new THREE.WebGLRenderTarget(4,4,opt);
  const vs='varying vec2 vUv;void main(){vUv=uv;gl_Position=vec4(position.xy,1.,1.);}';
  const M=new THREE.ShaderMaterial({depthTest:false,depthWrite:false,defines:{N:mobil?14:30},uniforms:{tHloub:{value:null},uStin:{value:null},uStinM:{value:new THREE.Matrix4()},uPI:{value:new THREE.Matrix4()},uW:{value:new THREE.Matrix4()},uS:{value:new THREE.Vector3()},uB:{value:new THREE.Color()},uSila:{value:0},uCas:{value:0}},vertexShader:vs,
    fragmentShader:STIN+`uniform sampler2D tHloub;uniform mat4 uPI,uW;uniform vec3 uS,uB;uniform float uSila,uCas;varying vec2 vUv;
void main(){float d=texture2D(tHloub,vUv).x;vec4 v=uPI*vec4(vec3(vUv,d)*2.-1.,1.);v.xyz/=v.w;float L=length(v.xyz);vec3 o=uW[3].xyz,r=normalize(mat3(uW)*v.xyz);float D=min(L,38.);
float mu=dot(r,uS),g=.62,f=(1.-g*g)/(12.566*pow(1.+g*g-2.*g*mu,1.5));f=f/(1.+f*1.1)+.004;
float j=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715)))),s=0.,c=0.,ds=D/float(N);
for(int i=0;i<N;i++){float t=(float(i)+j)*ds;vec3 p=o+r*t;float e=exp(-t*.035);e*=1.+.45*sin(p.x*.7+p.y*.9+uCas*.21)*sin(p.z*.6-p.y*.5+uCas*.17);c+=e;s+=svetlo(p)*e;}
s*=pow(s/max(c,1e-4),1.1);
gl_FragColor=vec4(uB*vec3(1.,.93,.80)*(s*ds*f*uSila),min(L,200.));}`});
  // vyhlazení zrna, které nepřetéká přes hrany předmětů
  const F=new THREE.ShaderMaterial({depthTest:false,depthWrite:false,uniforms:{t:{value:A.texture},px:{value:new THREE.Vector2()}},vertexShader:vs,fragmentShader:`uniform sampler2D t;uniform vec2 px;varying vec2 vUv;
void main(){vec4 c=texture2D(t,vUv);vec3 s=vec3(0.);float w=0.;for(int y=-2;y<=2;y++)for(int x=-2;x<=2;x++){vec4 a=texture2D(t,vUv+vec2(float(x),float(y))*px);float k=exp(-abs(a.a-c.a)/(.25+.06*c.a));s+=a.rgb*k;w+=k;}gl_FragColor=vec4(s/w,1.);}`});
  // objemová mlha: hustota je 3D šum hnaný větrem, dole nejhustší. V každém kroku se zeslabí obraz za ní a přičte světlo slunce (se stínem domu a stromů) a oblohy. Do domu nejde.
  const MH=new THREE.ShaderMaterial({depthTest:false,depthWrite:false,defines:{N:mobil?16:36},uniforms:{...M.uniforms,tS:{value:null},uH:{value:0},uV:{value:9},uP:{value:new THREE.Vector3()},uA:{value:new THREE.Color()}},vertexShader:vs,
    fragmentShader:'precision highp sampler3D;\n'+STIN+`uniform sampler2D tHloub;uniform sampler3D tS;uniform mat4 uPI,uW;uniform vec3 uS,uB,uP,uA;uniform float uH,uV;varying vec2 vUv;
bool vDome(vec3 p){return p.x>.1&&p.x<8.42&&p.y>-.1&&p.y<14.8&&(p.y<8.7?p.z>(p.x<2.3?-.35:.17)&&p.z<8.6:p.y<11.6?p.z>-.4&&p.z<9.6:p.z>.5&&p.z<9.6);}
float hust(vec3 p){if(vDome(p))return 0.;float h=max(p.y,0.),a=textureLod(tS,vec3(p.x*.016+uP.x,p.y*.03+uP.z,p.z*.016+uP.y),0.).r,b=textureLod(tS,vec3(p.x*.055+uP.x*2.4,p.y*.09-uP.z*2.,p.z*.055+uP.y*2.4),0.).r;
return uH*(exp(-h/uV)+.16*exp(-h/45.))*clamp(1.+5.*(a*.65+b*.35-.47),.12,2.4);}
void main(){float d=texture2D(tHloub,vUv).x;vec4 v=uPI*vec4(vec3(vUv,d)*2.-1.,1.);v.xyz/=v.w;float D=min(length(v.xyz),240.);vec3 o=uW[3].xyz,r=normalize(mat3(uW)*v.xyz);
float mu=dot(r,uS),g=.72,f=.11+.20*min((1.-g*g)/(pow(1.+g*g-2.*g*mu,1.5)),6.);float j=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715)))),T=1.,t0=0.;vec3 s=vec3(0.);
for(int i=0;i<N;i++){float x=float(i+1)/float(N),t1=D*x*x;float ds=t1-t0;vec3 p=o+r*(t0+ds*j);t0=t1;float a=hust(p);if(a<1e-5)continue;float e=exp(-a*ds);s+=T*(1.-e)*(uB*f*svetlo(p)+uA);T*=e;}
if(d>.99999){float e=exp(-max(0.,uH-.006)*75./max(r.y,.3));s+=T*(1.-e)*(uB*f*.55+uA*1.1);T*=e;}   // za hustou mlhou není vidět modrá obloha ani okraje mraků
gl_FragColor=vec4(s,T);}`});
  const FH=new THREE.ShaderMaterial({depthTest:false,depthWrite:false,uniforms:{t:{value:null},tHloub:M.uniforms.tHloub,px:F.uniforms.px,uNF:{value:new THREE.Vector2(.1,3000)}},vertexShader:vs,fragmentShader:`uniform sampler2D t,tHloub;uniform vec2 px,uNF;varying vec2 vUv;float z(vec2 u){float d=texture2D(tHloub,u).x;return uNF.x*uNF.y/(uNF.y-d*(uNF.y-uNF.x));}
void main(){float c=z(vUv);vec4 s=vec4(0.);float w=0.;for(int y=-2;y<=2;y++)for(int x=-2;x<=2;x++){vec2 u=vUv+vec2(float(x),float(y))*px;float k=exp(-abs(z(u)-c)/(.15+.05*c));s+=texture2D(t,u)*k;w+=k;}gl_FragColor=s/w;}`});
  const q=new FullScreenQuad(M);const om=output.material;om.uniforms.tPaprsky={value:black};if(!om.uniforms.tHl)om.uniforms.tHl={value:null};Object.assign(om.uniforms,{tMlha:{value:black},uMlO:{value:0},uMlP:{value:new THREE.Vector4()},uMlN:FH.uniforms.uNF});
  om.fragmentShader=om.fragmentShader.replace('varying vec2 vUv;','uniform highp sampler2D tHl;varying vec2 vUv;').replace('uniform sampler2D tDiffuse;','uniform sampler2D tDiffuse;uniform sampler2D tPaprsky;').replace('gl_FragColor = texture2D( tDiffuse, vUv );','gl_FragColor = texture2D( tDiffuse, vUv );gl_FragColor.rgb+=texture2D(tPaprsky,vUv).rgb;if(uMlO>.5)gl_FragColor.rgb=objem(gl_FragColor.rgb);').replace(/void main\s*\(\s*\)\s*\{/,`uniform sampler2D tMlha;uniform float uMlO;uniform vec4 uMlP;uniform vec2 uMlN;
vec3 objem(vec3 c){vec2 g=vUv*uMlP.zw-.5,b=floor(g),f=g-b;float z0=uMlN.x*uMlN.y/(uMlN.y-texture2D(tHl,vUv).x*(uMlN.y-uMlN.x)),w=0.;vec4 s=vec4(0.);for(int i=0;i<4;i++){vec2 o=vec2(mod(float(i),2.),floor(float(i)*.5)),u=(b+o+.5)*uMlP.xy;float z=uMlN.x*uMlN.y/(uMlN.y-texture2D(tHl,u).x*(uMlN.y-uMlN.x)),k=mix(1.-f.x,f.x,o.x)*mix(1.-f.y,f.y,o.y)*exp(-abs(z-z0)/(.1+.04*z0))+1e-5;s+=texture2D(tMlha,u)*k;w+=k;}s/=w;return c*s.a+s.rgb;}
void main(){`);om.needsUpdate=true;
  let mam=false;const hloubka=()=>{mam=true;for(const r of [composer.renderTarget1,composer.renderTarget2]){r.dispose();r.depthTexture=new THREE.DepthTexture(r.width,r.height,THREE.UnsignedIntType);}};
  const Z={sila:0,mlha:0,uniStin:{uStin:{value:bila},uStinM:{value:new THREE.Matrix4()}},
    stiny(){const s=sun.shadow,t=s.map&&s.map.texture;Z.uniStin.uStin.value=t&&sun.castShadow?t:bila;Z.uniStin.uStinM.value=s.matrix;return !!t;},
    hloubka(){if(!mam)hloubka();return composer.readBuffer.depthTexture;},
    tick(sila){Z.sila=sila>0&&sun.shadow.map?sila:0;if(Z.sila&&!mam)hloubka();if(!Z.sila)om.uniforms.tPaprsky.value=black;},
    // h = hustota u země (1/m), vyska = jak rychle nahoru řídne, sum = 3D šum mraků, amb = světlo oblohy
    objem(dt,{h,vyska=9,sum,amb,smer,vitr}){Z.mlha=sum&&h>1e-5?h:0;om.uniforms.uMlO.value=0;if(!Z.mlha)return;if(!mam)hloubka();const u=MH.uniforms;u.uH.value=h;u.uV.value=vyska;u.tS.value=sum;u.uA.value.copy(amb);const r=.016*(.35+vitr)*dt;u.uP.value.x-=smer.x*r;u.uP.value.y-=smer.y*r;u.uP.value.z+=.004*dt;}};
  const rp=renderPass.render.bind(renderPass);renderPass.render=function(re,wb,rb,...a){rp(re,wb,rb,...a);if(om.uniforms.tHl)om.uniforms.tHl.value=rb.depthTexture||null;if(!Z.sila&&!Z.mlha||!rb.depthTexture)return;const ms=!!sun.shadow.map;
    const w=Math.max(4,Math.round(Math.min(rb.width/2,mobil?420:960))),h=Math.max(4,Math.round(w*rb.height/rb.width));if(A.width!==w||A.height!==h){A.setSize(w,h);B.setSize(w,h);F.uniforms.px.value.set(1/w,1/h);}
    const u=M.uniforms;u.tHloub.value=rb.depthTexture;u.uStin.value=ms&&sun.castShadow?sun.shadow.map.texture:bila;u.uStinM.value=sun.shadow.matrix;u.uPI.value.copy(cam.projectionMatrixInverse);u.uW.value.copy(cam.matrixWorld);u.uS.value.copy(sun.position).sub(sun.target.position).normalize();u.uB.value.copy(sun.color).multiplyScalar(sun.intensity);u.uSila.value=Z.sila;u.uCas.value=performance.now()/1000%3600;
    const ac=re.autoClear;re.autoClear=false;if(Z.sila&&!Z.mlha){q.material=M;re.setRenderTarget(A);q.render(re);q.material=F;re.setRenderTarget(B);q.render(re);om.uniforms.tPaprsky.value=B.texture;}
    // v mlze jsou paprsky její součástí, počítají se spolu
    else{om.uniforms.tPaprsky.value=black;if(!sun.visible)u.uB.value.setRGB(0,0,0);FH.uniforms.uNF.value.set(cam.near,cam.far);q.material=MH;re.setRenderTarget(A);q.render(re);FH.uniforms.t.value=A.texture;q.material=FH;re.setRenderTarget(B);q.render(re);om.uniforms.tMlha.value=B.texture;om.uniforms.uMlO.value=1;om.uniforms.uMlP.value.set(1/w,1/h,w,h);}
    re.autoClear=ac;};
  return Z;}

export function vytvorCastice(THREE,{stin,stromy,kvety,mobil=false}){
  const grp=new THREE.Group();grp.name='castice';let sd=11;const rnd=()=>{sd=(sd*16807)%2147483647;return sd/2147483647;};
  const add=o=>{o.frustumCulled=false;o.raycast=()=>{};o.userData.lo=true;o.castShadow=false;grp.add(o);return o;};
  // ---- pyl a prach: krychle kolem kamery, svítí jen na slunci ----
  const N=mobil?420:1500,P=new Float32Array(N*3),R=new Float32Array(N);for(let i=0;i<N;i++){P[i*3]=rnd();P[i*3+1]=rnd();P[i*3+2]=rnd();R[i]=rnd();}
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(P,3));g.setAttribute('aR',new THREE.BufferAttribute(R,1));
  const pm=new THREE.ShaderMaterial({transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,uniforms:{...stin,uT:{value:0},uV:{value:new THREE.Vector3()},uPx:{value:900},uB:{value:new THREE.Color()},uS:{value:new THREE.Vector3(0,1,0)}},
    vertexShader:STIN+`attribute float aR;uniform float uT,uPx;uniform vec3 uV,uS;varying float vA;
void main(){vec3 K=vec3(9.,5.,9.),w=position*K+uV+vec3(sin(uT*.31+aR*50.)*.35,sin(uT*.23+aR*90.)*.25,cos(uT*.27+aR*70.)*.35);vec3 p=cameraPosition+mod(w-cameraPosition,K)-K*.5;
vec4 m=viewMatrix*vec4(p,1.);gl_Position=projectionMatrix*m;float d=length(m.xyz),z=(.0018+.0026*aR*aR)*uPx/max(-m.z,.05);gl_PointSize=clamp(z,1.5,5.);
float mu=dot(normalize(p-cameraPosition),uS);vA=svetlo(p)*min(1.,z/1.5)*smoothstep(.35,.9,d)*(1.-smoothstep(3.,4.4,d))*(.45+1.1*pow(max(mu,0.),2.))*(.55+.45*sin(uT*(1.+2.*aR)+aR*60.));}`,
    fragmentShader:`uniform vec3 uB;varying float vA;void main(){float r=length(gl_PointCoord-.5)*2.;float a=vA*exp(-r*r*3.2)*(1.-smoothstep(.8,1.,r));if(a<.004)discard;gl_FragColor=vec4(uB*a,1.);}`});
  const pyl=add(new THREE.Points(g,pm));pyl.name='castice_pyl';
  // ---- padající listí ze skutečných korun ----
  const LN=mobil?14:36,lg=new THREE.PlaneGeometry(.05,.075,2,2);lg.rotateX(-Math.PI/2);{const a=lg.attributes.position;for(let i=0;i<a.count;i++){const x=a.getX(i),z=a.getZ(i);if(Math.abs(z)>.03)a.setX(i,x*.12);a.setY(i,Math.abs(x)*.35+z*z*2);}lg.computeVertexNormals();}
  const lm=new THREE.MeshStandardMaterial({color:0xffffff,side:THREE.DoubleSide,roughness:.7});lm.name='castice_list';const listy=add(new THREE.InstancedMesh(lg,lm,LN));listy.name='castice_listi';listy.receiveShadow=true;listy.setColorAt(0,new THREE.Color());
  const LI=Array.from({length:LN},()=>({t:-rnd()*14,z:0}));const m4=new THREE.Matrix4(),Qa=new THREE.Quaternion(),E=new THREE.Euler(),V=new THREE.Vector3(),SC=new THREE.Vector3(),C=new THREE.Color();
  const barva=mes=>{const r=rnd();return mes>=10?(r<.5?C.setHSL(.115+.02*rnd(),.75,.42):r<.8?C.setHSL(.06+.03*rnd(),.7,.36):C.setHSL(.17,.5,.36)):C.setHSL(.20+.05*rnd(),.45,.30+.08*rnd());};
  // ---- motýli: přeletují mezi kvetoucími rostlinami a sedají si na ně ----
  const cv=document.createElement('canvas');cv.width=384;cv.height=128;const x=cv.getContext('2d');
  const kridlo=(i,z,o,f)=>{x.save();x.beginPath();x.rect(i*128,0,128,128);x.clip();x.translate(i*128,0);const T=()=>{x.beginPath();x.moveTo(2,66);x.bezierCurveTo(20,30,78,2,120,6);x.bezierCurveTo(128,28,108,58,72,68);x.bezierCurveTo(104,74,100,112,66,124);x.bezierCurveTo(38,124,14,96,2,72);x.closePath();};
    T();x.fillStyle=z;x.fill();x.save();T();x.clip();f();x.restore();T();x.lineWidth=5;x.strokeStyle=o;x.stroke();x.restore();};
  const zily=c=>{x.strokeStyle=c;x.lineWidth=1.2;for(let k=0;k<9;k++){x.beginPath();x.moveTo(4,68);x.lineTo(124,4+k*14);x.stroke();}},kr=(a,b,r,c)=>{x.fillStyle=c;x.beginPath();x.arc(a,b,r,0,7);x.fill();};
  kridlo(0,'#f3f1e6','#c9c5b0',()=>{x.fillStyle='#3a3a36';x.beginPath();x.moveTo(92,0);x.lineTo(128,0);x.lineTo(128,30);x.closePath();x.fill();kr(78,36,6,'#4a4a44');zily('rgba(120,120,100,.35)');});              // bělásek
  kridlo(1,'#e9d640','#c2ac2a',()=>{kr(74,42,4,'#d9781c');kr(62,92,5,'#e08a22');zily('rgba(150,130,20,.4)');});                                                                                                   // žluťásek
  kridlo(2,'#c8571b','#241711',()=>{x.fillStyle='#1d1310';x.beginPath();x.moveTo(84,0);x.lineTo(128,0);x.lineTo(128,60);x.closePath();x.fill();kr(66,34,8,'#1d1310');kr(48,48,7,'#1d1310');kr(98,22,5,'#f2ead8');kr(106,36,4,'#f2ead8');kr(72,96,12,'#1d1310');kr(72,96,7,'#3d6fc0');zily('rgba(50,20,10,.4)');});   // babočka
  const mt=new THREE.CanvasTexture(cv);mt.colorSpace=THREE.SRGBColorSpace;mt.anisotropy=4;
  const mg=new THREE.BufferGeometry();{const p=[],u=[],s=[],n=[],I=[];for(const k of [-1,1]){const b=p.length/3;p.push(0,0,-.5, k,0,-.5, k,0,.5, 0,0,.5);u.push(0,1,1,1,1,0,0,0);s.push(k,k,k,k);n.push(0,1,0,0,1,0,0,1,0,0,1,0);I.push(b,b+1,b+2,b,b+2,b+3);}
    const b=p.length/3;p.push(-.03,.01,-.42,.03,.01,-.42,.03,.01,.36,-.03,.01,.36);u.push(0,0,0,0,0,0,0,0);s.push(0,0,0,0);n.push(0,1,0,0,1,0,0,1,0,0,1,0);I.push(b,b+1,b+2,b,b+2,b+3);
    mg.setAttribute('position',new THREE.Float32BufferAttribute(p,3));mg.setAttribute('uv',new THREE.Float32BufferAttribute(u,2));mg.setAttribute('normal',new THREE.Float32BufferAttribute(n,3));mg.setAttribute('aK',new THREE.Float32BufferAttribute(s,1));mg.setIndex(I);}
  const MN=mobil?4:8,aM=new THREE.InstancedBufferAttribute(new Float32Array(MN*2),2);aM.setUsage(THREE.DynamicDrawUsage);mg.setAttribute('aM',aM);
  const mm=new THREE.MeshStandardMaterial({map:mt,side:THREE.DoubleSide,roughness:.8,alphaTest:.45,transparent:false});mm.name='castice_motyl';
  mm.onBeforeCompile=s=>{s.vertexShader='attribute float aK;attribute vec2 aM;varying float vTelo;\n'+s.vertexShader.replace('#include <uv_vertex>','#include <uv_vertex>\nvTelo=1.-abs(aK);vMapUv=vec2((vMapUv.x+aM.y)/3.,vMapUv.y);').replace('#include <beginnormal_vertex>','vec3 objectNormal=normalize(vec3(-aK*sin(aM.x),cos(aM.x),0.));').replace('#include <begin_vertex>','vec3 transformed=aK==0.?position:vec3(position.x*cos(aM.x),abs(position.x)*sin(aM.x),position.z);');
    s.fragmentShader='varying float vTelo;\n'+s.fragmentShader.replace('#include <map_fragment>','#include <map_fragment>\nif(vTelo>.5)diffuseColor=vec4(.03,.025,.02,1.);').replace('#include <opaque_fragment>','outgoingLight+=diffuseColor.rgb*.18;\n#include <opaque_fragment>');};
  const motyli=add(new THREE.InstancedMesh(mg,mm,MN));motyli.name='castice_motyli';motyli.receiveShadow=true;
  const B=Array.from({length:MN},(_,i)=>({d:i%3,s:.026+.007*rnd(),f:rnd()*9,p:null,v:new THREE.Vector3(),k:0,sed:0,cil:null,yaw:rnd()*6}));
  const novy=(b,blizko)=>{const K=kvety();if(!K.length)return null;let best=null,bd=1e9;for(let i=0;i<(blizko?14:1);i++){const c=K[Math.floor(rnd()*K.length)%K.length],d=b.p?Math.abs(Math.hypot(c[0]-b.p.x,c[2]-b.p.z)-2.4):0;if(d<bd){bd=d;best=c;}}return new THREE.Vector3(...best);};
  let T=0;
  return {grp,pyl,listy,motyli,tick(dt,{cam,slunce,barvaS,vitr,smer,mes,den,vyska,px}){
    T+=dt;const u=pm.uniforms;pyl.visible=den>.02&&vyska<14;u.uT.value=T;u.uV.value.x+=smer.x*vitr*.32*dt;u.uV.value.z+=smer.y*vitr*.32*dt;u.uV.value.y-=.012*dt;u.uPx.value=px;u.uB.value.copy(barvaS).multiplyScalar(1.1*(mes>=4&&mes<=9?1:.6));u.uS.value.copy(slunce);
    // listí
    const L=stromy(),pod=mes>=10&&mes<=11?LN:mes>=5&&mes<=9?Math.ceil(LN*.35):0;listy.visible=pod>0&&vyska<40&&L.length>0;
    if(listy.visible){for(let i=0;i<LN;i++){const l=LI[i];l.t+=dt;if(!l.s&&l.t>0&&i<pod){let s=null;for(let k=0;k<30&&!s;k++){const c=L[Math.floor(rnd()*L.length)%L.length];if(Math.hypot(c.x-cam.position.x,c.z-cam.position.z)<38)s=c;}
          if(!s){l.t=-2-rnd()*3;}else{const a=rnd()*6.283,r=s.r*Math.sqrt(rnd());l.s=1;l.t=0;l.x=s.x+Math.cos(a)*r;l.z=s.z+Math.sin(a)*r;l.y=s.y+s.cb+(s.h-s.cb)*(.1+.5*rnd());l.g=s.y;l.f=rnd()*9;l.v=.55+.5*rnd();l.k=.7+.6*rnd();listy.setColorAt(i,barva(mes));listy.instanceColor.needsUpdate=true;}}
        if(l.s===1){const w=Math.sin(l.t*2.3+l.f);l.y-=l.v*dt*(.7+.5*Math.abs(w));l.x+=(smer.x*vitr*.55+Math.cos(l.f*3)*w*.5)*dt;l.z+=(smer.y*vitr*.55+Math.sin(l.f*3)*w*.5)*dt;if(l.y<=l.g+.03){l.y=l.g+.03;l.s=2;l.t=0;}E.set(w*.9+l.f,l.t*1.7+l.f,Math.cos(l.t*2.1+l.f)*.8);}
        else if(l.s===2){E.set(0,l.f,0);if(l.t>7){l.s=0;l.t=-rnd()*(mes>=10?3:16);}}
        const z=l.s?l.k*(l.s===2?Math.max(0,1-Math.max(0,l.t-6)):Math.min(1,l.t*3)):0;listy.setMatrixAt(i,m4.compose(V.set(l.x||0,l.y||0,l.z||0),Qa.setFromEuler(E),SC.setScalar(z)));}
      listy.instanceMatrix.needsUpdate=true;}
    // motýli
    motyli.visible=mes>=4&&mes<=10&&den>.15&&vyska<22&&kvety().length>0;
    if(motyli.visible){B.forEach((b,i)=>{if(!b.p){b.p=novy(b);b.cil=novy(b,1);if(!b.p||!b.cil){b.p=null;return;}b.sed=rnd()*4;}
        let uh;if(b.sed>0){b.sed-=dt;uh=.75+.62*Math.sin(T*1.3+b.f);if(b.sed<=0)b.cil=novy(b,1)||b.cil;}
        else{V.subVectors(b.cil,b.p);const d=V.length();if(d<.05){b.p.copy(b.cil);b.sed=2+rnd()*6;b.v.set(0,0,0);uh=.8;}
          else{const o=Math.min(1,d/1.2),vod=Math.hypot(V.x,V.z);V.multiplyScalar(1/d);V.multiplyScalar(.45+.75*o);V.y+=Math.min(.9,vod*.45)*o*.8+Math.sin(T*7.1+b.f)*.55*o;V.x+=Math.sin(T*3.3+b.f*2)*.75*o+smer.x*vitr*.12;V.z+=Math.cos(T*2.7+b.f*3)*.75*o+smer.y*vitr*.12;
            b.v.lerp(V,Math.min(1,dt*5));b.p.addScaledVector(b.v,Math.min(dt,.05));const y=Math.atan2(-b.v.x,-b.v.z);let dy=y-b.yaw;dy=Math.atan2(Math.sin(dy),Math.cos(dy));b.yaw+=dy*Math.min(1,dt*6);uh=.25+1.0*Math.sin(T*(52+b.f*2)*(d<.3?.5:1));}}
        aM.setXY(i,uh,b.d);motyli.setMatrixAt(i,m4.compose(b.p,Qa.setFromEuler(E.set(b.sed>0?.15:.35,b.yaw,0,'YXZ')),SC.setScalar(b.s)));E.order='XYZ';});
      aM.needsUpdate=true;motyli.instanceMatrix.needsUpdate=true;}
  }};}

// ---- vzdušný opar: počítá se z hloubky obrazu podél paprsku, dole je hustší než nahoře a s dálkou přibývá.
// Barvu bere z oblohy ve stejném směru, takže konec mapy splyne s obzorem a u slunce opar zesvětlá. Dům, zahrada a ulice zůstávají čisté.
export function vytvorMlhu(THREE,{output,cam}){
  const om=output.material,U={uMl:{value:0},tObz:{value:null},uMPI:{value:new THREE.Matrix4()},uMW:{value:new THREE.Matrix4()},uMT:{value:new THREE.Vector2()}};Object.assign(om.uniforms,U);if(!om.uniforms.tHl)om.uniforms.tHl={value:null};
  const tHl=/sampler2D tHl;/.test(om.fragmentShader)?'':'uniform highp sampler2D tHl;';
  om.fragmentShader=om.fragmentShader.replace(/void main\s*\(\s*\)\s*\{/,`${tHl}uniform float uMl;uniform sampler2D tObz;uniform mat4 uMPI,uMW;uniform vec2 uMT;
vec3 obzor(vec3 r,float y){return texture2D(tObz,vec2(atan(r.z,r.x)*.15915494+.5,asin(clamp(y,-1.,1.))*.31830989+.5)).rgb;}
float chomac(vec3 p){p.xz-=uMT;return sin(p.x*.031+1.7*sin(p.z*.019))*sin(p.z*.027+1.3*sin(p.x*.023+p.y*.05))*.6+sin(p.x*.083+p.z*.061+p.y*.11)*.25;}
vec3 mlha(vec3 c){float d=texture2D(tHl,vUv).x;vec4 v=uMPI*vec4(vec3(vUv,min(d,.9999999))*2.-1.,1.);v.xyz/=v.w;float L=length(v.xyz);vec3 o=uMW[3].xyz,r=normalize(mat3(uMW)*v.xyz);
float f;if(d>=.999999)f=r.y<0.?1.:1.-smoothstep(0.,.10,r.y);
else{vec3 p=o+r*L;float s=max(L-60.,0.),a=max(o.y,0.),b=max(p.y,0.),h=abs(a-b)<.5?exp(-a/28.):28.*abs(exp(-a/28.)-exp(-b/28.))/abs(a-b);
f=1.-exp(-s*s*3.6e-5*(1.-.65*smoothstep(45.,150.,o.y))*h*(1.+.45*(chomac(p)*.5+chomac(o+r*L*.72)*.5)));
float R=length(p.xz-vec2(4.,4.));f=max(f,smoothstep(175.,285.,R+10.*chomac(p)));}
vec3 b=obzor(r,r.y>0.?max(r.y,.012):.012+.30*smoothstep(0.,.55,-r.y));b*=mix(vec3(1.),vec3(.90,1.,1.13),smoothstep(.25,.6,b.b));   // modrý nádech ve dne, šedá by působila jako smog
return mix(c,b,min(1.,f*uMl));}
void main(){`).replace('gl_FragColor.rgb+=texture2D(tPaprsky,vUv).rgb;','if(uMl>.001)gl_FragColor.rgb=mlha(gl_FragColor.rgb);gl_FragColor.rgb+=texture2D(tPaprsky,vUv).rgb;');om.needsUpdate=true;
  return {uni:U,tick(dt,{sila,obloha,hlb,smer,vitr}){U.uMl.value=obloha&&hlb?sila:0;if(!U.uMl.value)return;om.uniforms.tHl.value=hlb;U.tObz.value=obloha;U.uMPI.value.copy(cam.projectionMatrixInverse);U.uMW.value.copy(cam.matrixWorld);U.uMT.value.x+=smer.x*(.4+vitr)*dt;U.uMT.value.y+=smer.y*(.4+vitr)*dt;}};}
