// Večer a noc: rozsvícená okna, světla v zahradě a na ulici, oheň, hvězdy, měsíc a světlušky.
// Lampy nejsou světla three.js. Nasvítí obraz až v posledním průchodu: z hloubky se spočítá místo a sklon povrchu,
// z jeho barvy v nočním šeru jeho odstín. Ve dne tedy nestojí nic a materiály se kvůli nim nepřekládají.
import {STIN} from './efekty.js';
// poloha měsíce (zjednodušený výpočet, přesnost asi 1°), vrací rektascenzi, deklinaci a délku
export const mesicPos=n=>{const r=Math.PI/180,L0=218.316+13.176396*n,M=(134.963+13.064993*n)*r,F=(93.272+13.229350*n)*r,l=(L0+6.289*Math.sin(M))*r,b=5.128*Math.sin(F)*r,e=23.439*r;return {ra:Math.atan2(Math.sin(l)*Math.cos(e)-Math.tan(b)*Math.sin(e),Math.cos(l)),dec:Math.asin(Math.sin(b)*Math.cos(e)+Math.cos(b)*Math.sin(e)*Math.sin(l))};};
export function vytvorNoc(THREE,{output,stin,mobil=false}){
  const N=mobil?12:26,uni={uN:{value:0},uPodil:{value:.6},uCasN:{value:0},uVni:{value:0}};
  // ---- okna: místnost za sklem se dopočítá z pohledu, skutečný interiér v modelu není ----
  const POKOJ=`uniform float uN,uPodil,uCasN,uVni;
float nH(vec2 p){p=fract(p*vec2(.1031,.1030));p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.x);}
vec3 nBarva(float h){float k=fract(h*17.3);return k<.10?vec3(.42,.58,1.)*(.55+.18*sin(uCasN*3.1+h*90.)+.12*sin(uCasN*7.7+h*50.)):mix(vec3(1.,.50,.19),vec3(1.,.70,.42),fract(h*7.7))*.95;}
vec3 nPokoj(vec2 p,vec3 d,float h){float t=3.4/max(d.z,.05);vec2 s=vec2(d.x>0.?2.3:-2.3,d.y>0.?1.30:-1.55);vec2 b=(s-p)/(d.xy+vec2(1.1e-4));float a=min(t,min(b.x,b.y));vec3 q=vec3(p,0.)+d*a;
  vec3 st=mix(vec3(.80,.76,.68),vec3(.62,.70,.66),step(.6,fract(h*3.1)));vec3 c=st;
  if(a==b.y)c=d.y>0.?vec3(.92):vec3(.36,.24,.15);
  else if(a==t){float x=q.x+(fract(h*11.)-.5)*1.6;c*=1.-.62*step(q.y,-.35-.5*fract(h*5.))*step(abs(x),1.05);c=mix(c,vec3(.22,.27,.33),step(abs(x-.2),.34)*step(abs(q.y-.38),.24));}
  else c*=1.-.45*step(abs(q.z-1.9),.5)*step(q.y,.55);
  vec3 L=vec3((fract(h*23.)-.5)*1.4,.75,1.7);float r=distance(q,L);c*=.30+1.35/(1.+r*r*.75);
  vec3 g=vec3(p,0.)-L;float bb=dot(g,d),cc=length(g-d*bb);c+=vec3(1.4)*smoothstep(.17,.13,cc)*step(0.,-bb);return c;}
vec3 nSmer(vec3 w,out vec3 T){vec3 n=normalize(cross(dFdx(w),dFdy(w))),r=normalize(w-cameraPosition);if(dot(n,r)>0.)n=-n;T=normalize(cross(vec3(0.,1.,0.),n)+vec3(1e-5,0.,0.));if(abs(T.x)>.2?T.x<0.:T.z<0.)T=-T;return vec3(dot(r,T),r.y,max(-dot(r,n),.02));}
`;
  const pos=(s,at,a)=>{Object.assign(s.uniforms,uni);s.vertexShader=at+'varying vec3 vNW;\n'+s.vertexShader.replace('#include <project_vertex>',`#include <project_vertex>
{vec4 q=vec4(transformed,1.);
#ifdef USE_BATCHING
q=batchingMatrix*q;
#endif
vNW=(modelMatrix*q).xyz;}${a}`);};
  // rám okna okolního domu nakreslený ve skle, ať je vidět i z dálky, kde 3D rám není
  const RAM=`#include <color_fragment>
float oR;{vec2 q=abs(vO.xy)/vec2(1.4,1.5),e=fwidth(vO.xy)/vec2(1.4,1.5)+1e-4,s=min(vec2(1.),.06/e);oR=max(smoothstep(.445-e.x,.445+e.x,q.x),smoothstep(.45-e.y,.45+e.y,q.y));
oR=max(oR*max(s.x,.35),max((1.-smoothstep(.02,.02+e.x,q.x))*s.x,(1.-smoothstep(.017,.017+e.y,abs(vO.y/1.5+.18)))*s.y));diffuseColor.rgb=mix(diffuseColor.rgb,vO.z>1.?vec3(.42,.29,.19):vec3(.86,.85,.82),oR);}`;
  // 3D okna: i = pozadí za sklem, c = záclona nebo žaluzie, g = sklo domu, s = sklo souseda, t = okno okolních domů (rám, sklo i místnost v jednom obdélníku), v = jeho záclona (v noci uhne)
  function okno(m,druh){m.userData.noc=1;m.userData.okn=/[icgt]/.test(druh);const prev=m.onBeforeCompile;m.onBeforeCompile=(s,r)=>{prev.call(m,s,r);const a=/[icgt]/.test(druh);pos(s,a?'attribute vec3 aO;varying vec3 vO;\n':'',a?'vO=aO;':'');
      s.fragmentShader='varying vec3 vNW;\n'+(a?'varying vec3 vO;\n':'')+POKOJ+s.fragmentShader.replace('#include <opaque_fragment>',(druh==='g'?'if(uVni>.9)diffuseColor.a*=.07;else if(uVni>.5){diffuseColor.a*=.42;outgoingLight*=1.9;}':druh==='c'?'if(uVni>.5)discard;':'')+(druh==='v'?'if(uN>.5)discard;':druh==='t'?`if(uN>.01&&fract(vO.z)<uPodil){vec3 T;vec3 d=nSmer(vNW,T);float h=fract(vO.z),z=fract(h*41.);vec3 k=z<.45?vec3(.62+.12*sin(vO.x*46.))*(1.-.25*step(.2,z)):nPokoj(vO.xy,d,h);float w=(1.-oR)*uN;outgoingLight=mix(outgoingLight,vec3(0.),w)+k*nBarva(h)*w*.85;}`:druh==='s'?'diffuseColor.a*=1.-.75*uN;':druh==='c'?'if(uN>.01&&vO.z<uPodil)outgoingLight=outgoingLight*(1.-uN)+nBarva(vO.z)*(.30+.34*smoothstep(-1.4,1.2,vO.y))*(.75+.25*abs(normal.x))*uN;'
        :`if(uN>.01&&vO.z<uPodil&&uVni<.5){vec3 T;vec3 d=nSmer(vNW,T);vec3 k=nPokoj(vO.xy,d,vO.z)*nBarva(vO.z)*uN;outgoingLight=outgoingLight*(1.-uN*.8)+k*${druh==='g'?'.62;diffuseColor.a=mix(diffuseColor.a,.62,uN);':'1.15;'}}`)+'\n#include <opaque_fragment>');if(druh==='t')s.fragmentShader=s.fragmentShader.replace('#include <color_fragment>',RAM).replace('#include <metalnessmap_fragment>','#include <metalnessmap_fragment>\nroughnessFactor=mix(roughnessFactor,.6,oR);metalnessFactor*=1.-oR;');};
    const k=m.customProgramCacheKey;m.customProgramCacheKey=()=>'nocokno'+druh+(m.userData.st?1:0);}
  const druhOkna=n=>/okna_sklo/.test(n)?'t':/okna_zaclona/.test(n)?'v':/okno_interier/.test(n)?'i':/okno_(zaclona|zaluzie)/.test(n)?'c':/okno_sklo/.test(n)?'s':n==='sklo'?'g':n==='zaclona'||n==='zaluzie'?'c':null;
  // ke každému oknu patří střed a náhodné číslo, podle kterého se svítí; záclony si najdou nejbližší okno
  const OKNA=new Map(),W=new THREE.Vector3();
  function kusy(o,mez){const P=o.geometry.attributes.position,I=o.geometry.index,n=P.count,p=new Float32Array(n*3),par=new Int32Array(n);o.updateWorldMatrix(true,false);const id=new Map(),f=i=>{while(par[i]!==i)i=par[i]=par[par[i]];return i;};
    for(let i=0;i<n;i++){W.fromBufferAttribute(P,i).applyMatrix4(o.matrixWorld).toArray(p,i*3);par[i]=i;const k=Math.round(W.x*200)+'_'+Math.round(W.y*200)+'_'+Math.round(W.z*200);if(id.has(k))par[i]=f(id.get(k));else id.set(k,i);}
    const m=I?I.count:n;for(let i=0;i<m;i+=3){const a=f(I?I.getX(i):i);for(let q=1;q<3;q++)par[f(I?I.getX(i+q):i+q)]=a;}
    const g=new Map();for(let i=0;i<n;i++){const r=f(i);let b=g.get(r);if(!b)g.set(r,b={b:new THREE.Box3(),v:[]});b.b.expandByPoint(W.fromArray(p,i*3));b.v.push(i);}
    let L=[...g.values()];if(mez)for(let z=true;z;){z=false;out:for(let i=0;i<L.length;i++)for(let j=i+1;j<L.length;j++){const A=L[i].b,B=L[j].b;if(Math.abs((A.min.y+A.max.y-B.min.y-B.max.y)/2)<.5&&A.min.x-mez<B.max.x&&B.min.x-mez<A.max.x&&A.min.z-.15<B.max.z&&B.min.z-.15<A.max.z){A.union(B);L[i].v.push(...L[j].v);L.splice(j,1);z=true;break out;}}}
    return {p,L};}
  const smer=(x,z)=>{const l=Math.hypot(x,z)||1;x/=l;z/=l;return (Math.abs(x)>.2?x<0:z<0)?[-x,-z]:[x,z];};
  const rnd=c=>{const s=Math.sin(Math.round(c.x*2)*12.9898+Math.round(c.y*2)*78.233+Math.round(c.z*2)*37.719)*43758.5453;return s-Math.floor(s);};
  function priprav(ms){const Q=[];for(const o of ms){const n=(o.material.name||o.name||'').toLowerCase(),d=druhOkna(n);if(!d)continue;o.userData.okno=d;if(d==='t'){const g=o.geometry,C=g.attributes.color;if(C){const A=new Float32Array(C.count*3);for(let i=0;i<C.count;i++){A[i*3]=(C.getX(i)-.5)*1.4;A[i*3+1]=(C.getY(i)-.5)*1.5;A[i*3+2]=C.getZ(i)*.99+(C.getW(i)<.6?1:0);}g.setAttribute('aO',new THREE.BufferAttribute(A,3));g.deleteAttribute('color');}continue;}
      if(!/[icg]/.test(d)||!o.geometry.attributes.position)continue;Q.push([d==='c'?1:0,o,d]);}
    Q.sort((a,b)=>a[0]-b[0]);for(const [,o,d] of Q){const g=o.geometry,A=new Float32Array(g.attributes.position.count*3);
      if(d!=='c'){const {p,L}=kusy(o,d==='g'?.75:0);for(const q of L){const c=q.b.getCenter(new THREE.Vector3());let far=0,t=[1,0];const a=q.v[0];for(const i of q.v){const x=p[i*3]-p[a*3],z=p[i*3+2]-p[a*3+2],l=x*x+z*z;if(l>far){far=l;t=[x,z];}}t=smer(...t);const h=rnd(c)*(d==='g'?.62:1);
          OKNA.set(Math.round(c.x*2)+'_'+Math.round(c.y*2)+'_'+Math.round(c.z*2),{c,t,h});for(const i of q.v){A[i*3]=(p[i*3]-c.x)*t[0]+(p[i*3+2]-c.z)*t[1];A[i*3+1]=p[i*3+1]-c.y;A[i*3+2]=h;}}}
      else{const {p,L}=kusy(o,0);for(const q of L){const c=q.b.getCenter(new THREE.Vector3());let best=null,bd=3;for(const w of OKNA.values()){if(Math.abs(w.c.y-c.y)>1.5)continue;const x=c.x-w.c.x,z=c.z-w.c.z,s=Math.abs(x*w.t[0]+z*w.t[1]),e=Math.abs(-x*w.t[1]+z*w.t[0]),dd=s+e*4;if(dd<bd){bd=dd;best=w;}}for(const i of q.v){A[i*3+1]=best?p[i*3+1]-best.c.y:0;A[i*3+2]=best?best.h:9;}}}
      g.setAttribute('aO',new THREE.BufferAttribute(A,3));}}

  // ---- lampy v posledním průchodu ----
  const V4=()=>Array.from({length:N},()=>new THREE.Vector4()),om=output.material,U=om.uniforms;Object.assign(U,{tHl:{value:null},uNoc:{value:0},uPoc:{value:0},uLP:{value:V4()},uLC:{value:V4()},uAmb:{value:new THREE.Color(.03,.04,.06)},uIPV:{value:new THREE.Matrix4()},uKam:{value:new THREE.Vector3()},uPxN:{value:new THREE.Vector2()},uMS:{value:new THREE.Vector3(0,1,0)},uMB:{value:new THREE.Color(0,0,0)},...stin});
  om.fragmentShader=om.fragmentShader.replace('varying vec2 vUv;',`varying vec2 vUv;uniform highp sampler2D tHl;uniform float uNoc;uniform int uPoc;uniform vec4 uLP[${N}],uLC[${N}];uniform vec3 uAmb,uKam;uniform mat4 uIPV;uniform vec2 uPxN;uniform vec3 uMS,uMB;
float unpackRGBAToDepth(vec4 v){return dot(v,vec4(vec3(255./256.)/vec3(1.,256.,65536.),1./16777216.));}
${STIN.replace('#include <packing>','')}vec3 nP(vec2 u,float d){vec4 v=uIPV*vec4(vec3(u,d)*2.-1.,1.);return v.xyz/v.w;}
vec3 lampy(vec3 c){float d=texture2D(tHl,vUv).x;vec3 P=nP(vUv,d),D=P-uKam;float L=length(D);D/=L;bool nebe=d>=.99999;vec3 n=vec3(0.,1.,0.),al=vec3(0.);float li=0.;
if(!nebe){vec2 x=vec2(uPxN.x,0.),y=vec2(0.,uPxN.y);float a=texture2D(tHl,vUv+x).x,b=texture2D(tHl,vUv-x).x,e=texture2D(tHl,vUv+y).x,f=texture2D(tHl,vUv-y).x;
vec3 Xa=nP(vUv+x,a),Xb=nP(vUv-x,b),Ya=nP(vUv+y,e),Yb=nP(vUv-y,f);float qx=length(Xa+Xb-2.*P)/(length(Xa-Xb)+1e-5),qy=length(Ya+Yb-2.*P)/(length(Ya-Yb)+1e-5);float mx=min(length(Xa-P),length(P-Xb))/(L*uPxN.x*2.),my=min(length(Ya-P),length(P-Yb))/(L*uPxN.y*2.);li=max(smoothstep(.15,.6,qx)*smoothstep(1.2,2.5,mx),smoothstep(.15,.6,qy)*smoothstep(1.2,2.5,my));
vec3 X=abs(a-d)<abs(b-d)?Xa-P:P-Xb,Y=abs(e-d)<abs(f-d)?Ya-P:P-Yb;n=normalize(cross(X,Y));if(dot(n,D)>0.)n=-n;vec3 am=uAmb;if(uMB.b>0.)am+=uMB*max(dot(n,uMS),0.)*svetlo(P+n*.03);vec3 po=c/am;al=min(po,vec3(.95))*(1.-smoothstep(1.3,2.6,max(po.r,max(po.g,po.b))));al=mix(vec3(dot(al,vec3(.3,.6,.1))),al,.9);}
vec3 s=vec3(0.),g=vec3(0.);for(int i=0;i<${N};i++){if(i>=uPoc)break;vec3 l=uLP[i].xyz-P;float R=uLP[i].w,q=dot(l,l),t=uLC[i].w;
if(!nebe&&q<R*R){float r=sqrt(q);l/=r;float w=1.-q*q/(R*R*R*R);float k=w*w/(q+(t>1.5?.40:.12))*mix(max(dot(n,l)*.72+.28,0.),.55,li);if(t>1.5){if(P.y<uLP[i].y-.36)k*=1.-.75*smoothstep(.58,.82,l.y);}else if(t>.5)k*=smoothstep(-.12,.45,l.y);s+=uLC[i].rgb*k;}
vec3 o=uKam-uLP[i].xyz;float b=dot(o,D),h=sqrt(max(dot(o,o)-b*b,1e-4))+.03;if(h<R*.6)g+=uLC[i].rgb*(atan((b+L)/h)-atan(b/h))/h*(1.-h/(R*.6));}
return c+(al*s+g*.0022)*uNoc;}`).replace('gl_FragColor.rgb+=texture2D(tPaprsky,vUv).rgb;','if(uNoc>.004)gl_FragColor.rgb=lampy(gl_FragColor.rgb);gl_FragColor.rgb+=texture2D(tPaprsky,vUv).rgb;');om.needsUpdate=true;

  // ---- svítidla ----
  const grp=new THREE.Group();grp.name='svetla';const L=[];const lampa=(x,y,z,R,[r,g,b],I,dolu=0,x2)=>{const l={p:new THREE.Vector3(x,y,z),R,c:[r*I,g*I,b*I],dolu,k:1,...x2};L.push(l);return l;};
  const T=[1,.62,.30],TB=[1,.72,.44],quiet=o=>{o.raycast=()=>{};o.userData.lo=true;return o;};
  const svit=(c,I)=>{const m=new THREE.ShaderMaterial({uniforms:{...uni,b:{value:new THREE.Color(...c).multiplyScalar(I)}},vertexShader:`void main(){vec4 p=vec4(position,1.);
#ifdef USE_INSTANCING
p=instanceMatrix*p;
#endif
gl_Position=projectionMatrix*modelViewMatrix*p;}`,fragmentShader:'uniform vec3 b;uniform float uN;void main(){gl_FragColor=vec4(mix(vec3(.30,.28,.24),b,uN),1.);}',side:THREE.DoubleSide});m.name='svitidlo';return m;};
  const teren=(x,z,y)=>y;
  function postav({zem}){const M4=new THREE.Matrix4(),corten=new THREE.MeshStandardMaterial({color:0x6b3a22,roughness:.85,metalness:.25}),cerna=new THREE.MeshStandardMaterial({color:0x17171a,roughness:.5,metalness:.5}),bila=new THREE.MeshStandardMaterial({color:0xd8d8d4,roughness:.4,metalness:.3});
    // sloupky podél cesty, vždy na straně záhonu
    const S=[[7.86,16.2],[7.32,19],[5.86,21.6],[2.3,23.6],[1.24,27],[1.12,30.4],[1.76,33.8],[1.46,38.2]],post=new THREE.InstancedMesh(new THREE.BoxGeometry(.09,.46,.09),corten,S.length),hlava=new THREE.InstancedMesh(new THREE.BoxGeometry(.11,.03,.11),corten,S.length),sklo=new THREE.InstancedMesh(new THREE.BoxGeometry(.07,.07,.07),svit(T,3.4),S.length);
    S.forEach(([x,z],i)=>{const y=zem(x,z)??(1.45+(z-15)*.034);post.setMatrixAt(i,M4.makeTranslation(x,y+.21,z));sklo.setMatrixAt(i,M4.makeTranslation(x,y+.475,z));hlava.setMatrixAt(i,M4.makeTranslation(x,y+.525,z));lampa(x,y+.47,z,4.2,T,.62,0);});
    [post,hlava].forEach(o=>{o.castShadow=o.receiveShadow=true;});[post,hlava,sklo].forEach(o=>{o.frustumCulled=false;o.name='svetla_sloupky';grp.add(quiet(o));});
    // šňůry žárovek pod pergolou
    const ZV=[],dr=[];for(const [z,y] of [[42.5,4.80],[43.75,4.92],[44.95,4.98]]){const pts=[];for(let i=0;i<=60;i++){const x=.45+7.6*i/60,u=(i/60*3)%1;pts.push(new THREE.Vector3(x,y-.16*4*u*(1-u),z));if(i%4===2)ZV.push([x,y-.16*4*u*(1-u)-.045,z]);}dr.push(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts),90,.004,4));lampa(2.3,y-.2,z,5.2,TB,.62);lampa(6.2,y-.2,z,5.2,TB,.62);}
    for(const g of dr){const o=new THREE.Mesh(g,cerna);o.name='svetla_snura';grp.add(quiet(o));}const zar=new THREE.InstancedMesh(new THREE.SphereGeometry(.027,8,6),svit(TB,4),ZV.length);ZV.forEach((p,i)=>zar.setMatrixAt(i,M4.makeTranslation(...p)));zar.frustumCulled=false;zar.name='svetla_zarovky';grp.add(quiet(zar));
    // polokulová světla: pod stříškou nad garáží a nad vchodem, pod balkonem do zahrady (#135, #163–#165)
    for(const [x,y,z] of [[6.91,2.2,9.40],[6.694,2.185,-.722],[1.193,3.36,-1.02]]){const o=new THREE.Mesh(new THREE.CylinderGeometry(.118,.118,.022,28),bila),q=new THREE.Mesh(new THREE.SphereGeometry(.105,28,10,0,Math.PI*2,Math.PI/2,Math.PI/2),svit(TB,2.6));o.position.set(x,y-.011,z);q.position.set(x,y-.02,z);o.name=q.name='svetla_strop';grp.add(quiet(o),quiet(q));lampa(x,y-.2,z,6,TB,1.5,1);}
    // zapuštěná světla v cihlové zdi u cesty ze sklepa (#134)
    for(const [y,z] of [[.598,10.57],[1.181,13.23]]){const o=new THREE.Mesh(new THREE.BoxGeometry(.02,.09,.24),cerna),q=new THREE.Mesh(new THREE.BoxGeometry(.012,.045,.2),svit(T,3));o.position.set(6.194,y,z);q.position.set(6.2,y-.006,z);o.name=q.name='svetla_zed';grp.add(quiet(o),quiet(q));lampa(6.34,y-.03,z,3.2,T,.75,1);}
    // světlo z oken domu na balkon, do zahrady a do předzahrádky
    lampa(7.05,3.9,9.15,4.5,TB,.55);lampa(2,3.9,9.2,5,TB,.4);lampa(1.2,2.5,-1.1,4.5,TB,.5);
    // pouliční lampy
    for(const [x,y] of [[.42,8.84],[-31.8,9.98],[28.2,8.27],[58.2,8.24]]){const q=new THREE.Mesh(new THREE.BoxGeometry(.24,.012,.5),svit([1,.86,.66],7));q.position.set(x,y,-9.05);q.name='svetla_ulice';grp.add(quiet(q));lampa(x,y-.1,-9.05,19,[1,.80,.56],17,1);}
    ohen();svetlusky(zem);nebe();}

  // ---- oheň v ohništi ----
  let OHEN=null,JISKRY=null,plam=null;const O=new THREE.Vector3(5.364,2.31,37.004);
  function ohen(){OHEN=new THREE.Group();OHEN.position.copy(O);OHEN.name='ohen';const lm=new THREE.MeshStandardMaterial({color:0x2a1c12,roughness:1});lm.onBeforeCompile=s=>{Object.assign(s.uniforms,uni);s.vertexShader='varying vec3 vL;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nvL=position;');s.fragmentShader='varying vec3 vL;uniform float uN,uCasN;\n'+s.fragmentShader.replace('#include <opaque_fragment>','{float k=sin(vL.y*31.+sin(vL.x*90.)*2.)*sin(vL.y*13.+vL.z*70.);outgoingLight+=vec3(1.,.20,.03)*smoothstep(.1,.9,k)*(1.1+.5*sin(uCasN*2.3+vL.y*20.))*uN*.55;}\n#include <opaque_fragment>');};
    for(let i=0;i<6;i++){const o=new THREE.Mesh(new THREE.CylinderGeometry(.032+.008*(i%3),.04,.46,9),lm),a=i*1.05+.3;o.position.set(Math.cos(a)*.10,.07+.03*(i%2),Math.sin(a)*.10);o.rotation.set(Math.sin(a)*.9,0,-Math.cos(a)*.9);o.castShadow=true;OHEN.add(quiet(o));}
    const m=new THREE.ShaderMaterial({transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,side:THREE.DoubleSide,uniforms:{...uni,uF:{value:0}},vertexShader:'varying vec2 v;attribute float aF;varying float vF;void main(){v=uv;vF=aF;vec3 c=(modelMatrix*vec4(0.,0.,0.,1.)).xyz;vec3 d=normalize(vec3(cameraPosition.x-c.x,0.,cameraPosition.z-c.z)),r=vec3(d.z,0.,-d.x);vec3 p=c+r*position.x+vec3(0.,position.y,0.)+d*position.z;gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}',
      fragmentShader:`uniform float uCasN,uN;varying vec2 v;varying float vF;float h(vec2 p){p=fract(p*vec2(.1031,.1030));p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.x);}
float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1.,0.)),f.x),mix(h(i+vec2(0.,1.)),h(i+vec2(1.,1.)),f.x),f.y);}
void main(){vec2 p=vec2((v.x-.5)*2.,v.y);float t=uCasN*1.9+vF*13.;float a=n(vec2(p.x*2.2+vF*7.,p.y*2.6-t))*.6+n(vec2(p.x*4.6,p.y*5.-t*1.7)+vF*3.)*.4;p.x+=(a-.5)*.75*p.y;float w=.62*(1.-p.y)*(.45+.55*smoothstep(0.,.18,p.y));
float f=smoothstep(0.,.42,w-abs(p.x)+(a-.55)*.75*(.25+p.y));f*=1.-smoothstep(.62+.3*a,1.,p.y);vec3 c=mix(vec3(1.,.09,.004),vec3(1.,.36,.045),smoothstep(.15,.7,f));c=mix(c,vec3(1.,.66,.22),smoothstep(.65,1.,f)*(1.-p.y));gl_FragColor=vec4(c*f*.95*uN,1.);}`});
    const G=[];for(const [w,hh,x,z,f] of [[.62,.86,0,0,.1],[.42,.66,.10,.08,.45],[.44,.60,-.11,-.05,.8]]){G.push([x-w/2,0,z,x+w/2,0,z,x+w/2,hh,z,x-w/2,hh,z,f]);}const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(G.flatMap(a=>a.slice(0,12)),3));g.setAttribute('uv',new THREE.Float32BufferAttribute(G.flatMap(()=>[0,0,1,0,1,1,0,1]),2));g.setAttribute('aF',new THREE.Float32BufferAttribute(G.flatMap(a=>[a[12],a[12],a[12],a[12]]),1));g.setIndex(G.flatMap((_,i)=>[0,1,2,0,2,3].map(k=>k+i*4)));
    plam=new THREE.Mesh(g,m);plam.position.y=.06;plam.frustumCulled=false;plam.renderOrder=3;OHEN.add(quiet(plam));
    const n=mobil?22:46,R=new Float32Array(n*3);for(let i=0;i<n*3;i++)R[i]=(Math.sin(i*91.7)*43758.5%1+1)%1;const jg=new THREE.BufferGeometry();jg.setAttribute('position',new THREE.BufferAttribute(R,3));
    JISKRY=new THREE.Points(jg,new THREE.ShaderMaterial({transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,uniforms:{...uni,uPx:{value:900}},vertexShader:'uniform float uCasN,uPx;varying float a;void main(){float T=1.6+position.y*1.8,t=fract(uCasN/T+position.x),y=t*(1.1+1.3*position.z);float w=position.x*40.;vec3 p=vec3(sin(w)*.12+sin(uCasN*2.+w)*.16*y,y+.25,cos(w)*.12+cos(uCasN*1.7+w)*.16*y);p.x+=y*y*.10;vec4 m=modelViewMatrix*vec4(p,1.);gl_Position=projectionMatrix*m;gl_PointSize=clamp(.012*uPx/-m.z,1.5,7.);a=(1.-t)*smoothstep(0.,.08,t);}',fragmentShader:'uniform float uN;varying float a;void main(){float r=length(gl_PointCoord-.5)*2.;if(r>1.)discard;gl_FragColor=vec4(vec3(1.,.42,.08)*a*(1.-r*r)*5.*uN,1.);}'}));JISKRY.frustumCulled=false;OHEN.add(quiet(JISKRY));grp.add(OHEN);
    lampa(O.x,O.y+.42,O.z,9.5,[1,.40,.11],2.1,2,{ohen:1});}

  // ---- světlušky nad záhony, červen a červenec ----
  let SV=null;function svetlusky(){const n=mobil?22:46,P=new Float32Array(n*3),R=new Float32Array(n);let s=7;const r=()=>{s=(s*16807)%2147483647;return s/2147483647;};for(let i=0;i<n;i++){const z=12+r()*28;P[i*3]=.6+r()*7.2;P[i*3+1]=1.45+(z-15)*.034+.3+r()*1.3;P[i*3+2]=z;R[i]=r();}
    const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(P,3));g.setAttribute('aR',new THREE.BufferAttribute(R,1));
    SV=new THREE.Points(g,new THREE.ShaderMaterial({transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,uniforms:{...uni,uPx:{value:900},uS:{value:0}},vertexShader:'attribute float aR;uniform float uCasN,uPx;varying float a;void main(){float t=uCasN*.35+aR*60.;vec3 p=position+vec3(sin(t)*.7+sin(t*2.3)*.2,sin(t*1.4+aR*9.)*.28,cos(t*.8)*.7+cos(t*1.9)*.2);vec4 m=viewMatrix*vec4(p,1.);gl_Position=projectionMatrix*m;gl_PointSize=clamp(.05*uPx/-m.z,3.,22.);float b=fract(uCasN*(.16+.09*aR)+aR*7.);a=smoothstep(0.,.12,b)*(1.-smoothstep(.28,.5,b));}',fragmentShader:'uniform float uS;varying float a;void main(){float r=length(gl_PointCoord-.5)*2.;float k=exp(-r*r*22.)*3.+exp(-r*r*4.)*.28*(1.-smoothstep(.75,1.,r));gl_FragColor=vec4(vec3(.62,1.,.18)*k*a*uS,1.);}'}));SV.frustumCulled=false;SV.name='svetlusky';grp.add(quiet(SV));}

  // ---- hvězdy a měsíc ----
  let HV=null,MES=null;const nebo=new THREE.Group();function nebe(){const n=1300,P=new Float32Array(n*3),R=new Float32Array(n);let s=5;const r=()=>{s=(s*16807)%2147483647;return s/2147483647;};for(let i=0;i<n;i++){const y=.03+.97*r(),a=r()*6.2832,q=Math.sqrt(1-y*y);P[i*3]=q*Math.cos(a)*2300;P[i*3+1]=y*2300;P[i*3+2]=q*Math.sin(a)*2300;R[i]=Math.pow(r(),5);}
    const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(P,3));g.setAttribute('aR',new THREE.BufferAttribute(R,1));HV=new THREE.Points(g,new THREE.ShaderMaterial({transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,uniforms:{...uni,uH:{value:0},uD:{value:1}},vertexShader:'attribute float aR;uniform float uCasN,uD;varying float a;void main(){gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);gl_PointSize=(1.3+1.5*aR)*uD;a=(.10+.9*aR)*(.85+.15*sin(uCasN*3.+position.x))*smoothstep(60.,700.,position.y);}',fragmentShader:'uniform float uH;varying float a;void main(){float r=length(gl_PointCoord-.5)*2.;gl_FragColor=vec4(vec3(.85,.92,1.)*a*uH*(1.-r*r*.7),1.);}'}));
    MES=new THREE.Mesh(new THREE.PlaneGeometry(1,1),new THREE.ShaderMaterial({transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,uniforms:{uH:{value:0},s:{value:new THREE.Vector3(0,0,1)}},vertexShader:'varying vec2 v;void main(){v=uv*2.-1.;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
      fragmentShader:'uniform float uH;uniform vec3 s;varying vec2 v;void main(){vec2 q=v*6.;float r=length(q);vec3 c=vec3(0.);float o=smoothstep(1.,.94,r);if(r<1.){vec3 n=vec3(q,sqrt(1.-r*r));float l=smoothstep(-.03,.18,dot(n,s));float m=.80+.20*sin(q.x*3.1+1.)*sin(q.y*4.3+q.x*2.)-.12*smoothstep(.35,.1,length(q-vec2(-.25,.3)));c=vec3(1.,.96,.86)*l*m*1.5;}c=c*o+vec3(.55,.68,1.)*.10*exp(-dot(v,v)*7.)*(1.-smoothstep(.7,1.,length(v)))*(.5+.5*s.z);gl_FragColor=vec4(c*uH,1.);}'}));
    MES.scale.setScalar(2300*.0052*6*2*1.7);for(const o of [HV,MES]){o.frustumCulled=false;o.renderOrder=-1;nebo.add(quiet(o));}nebo.name='nocni_nebe';}

  const F=new THREE.Frustum(),PM=new THREE.Matrix4(),sp=new THREE.Sphere(),qi=new THREE.Quaternion();
  return {uni,grp,nebo,lampy:L,okno,druhOkna,priprav,postav,
    tick(dt,{n,cam,hlb,px,hod,mes,stup,mv,mk,sv,amb,mb,zap}){       // n = kolik se svítí, stup = výška slunce ve stupních, mv = směr k měsíci, sv = směr ke slunci
      uni.uCasN.value=(uni.uCasN.value+dt)%3600;uni.uN.value=n;uni.uPodil.value=hod>=17&&hod<21.5?.62:hod>=21.5&&hod<22.5?.5:hod>=22.5?.32:hod<5?.07:.38;const t=uni.uCasN.value;
      if(HV){const noc=THREE.MathUtils.smoothstep(-stup,5,13);HV.visible=noc>.01;HV.material.uniforms.uH.value=noc*.9;HV.material.uniforms.uD.value=Math.max(1,px/750);nebo.position.copy(cam.position);const so=THREE.MathUtils.smoothstep(-stup,-1,7);MES.visible=so>.01&&mv.y>-.02;if(MES.visible){MES.position.copy(mv).multiplyScalar(2300);MES.quaternion.copy(cam.quaternion);MES.material.uniforms.uH.value=so;MES.material.uniforms.s.value.copy(sv).applyQuaternion(qi.copy(cam.quaternion).invert()).normalize();}}
      if(OHEN){plam.visible=JISKRY.visible=n>.05&&cam.position.distanceToSquared(O)<6400;JISKRY.material.uniforms.uPx.value=px;SV.material.uniforms.uPx.value=px;const s=(mes===6||mes===7)&&zap?THREE.MathUtils.smoothstep(-stup,3,7):0;SV.visible=s>.01&&cam.position.y<40;SV.material.uniforms.uS.value=s;}
      U.uNoc.value=hlb&&n>.004?n:0;if(!U.uNoc.value)return;
      U.tHl.value=hlb;U.uAmb.value.copy(amb);U.uMS.value.copy(mv);U.uMB.value.copy(mb);U.uKam.value.copy(cam.position);PM.multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse);U.uIPV.value.copy(PM).invert();U.uPxN.value.set(1/hlb.image.width,1/hlb.image.height);F.setFromProjectionMatrix(PM);
      const V=[];for(const l of L){const d=l.p.distanceTo(cam.position);sp.center.copy(l.p);sp.radius=l.R;if(d>160+l.R||!F.intersectsSphere(sp))continue;V.push([d/l.R,l,d]);}V.sort((a,b)=>a[0]-b[0]);const k=Math.min(N,V.length);U.uPoc.value=k;
      for(let i=0;i<k;i++){const [,l,d]=V[i],f=(l.ohen?.86+.09*Math.sin(t*11.3)+.07*Math.sin(t*17.9+1.3)+.08*Math.sin(t*5.1):1)*(1-THREE.MathUtils.smoothstep(d,110,160));U.uLP.value[i].set(l.p.x+(l.ohen?.05*Math.sin(t*7.3):0),l.p.y+(l.ohen?.04*Math.sin(t*9.1):0),l.p.z,l.R);U.uLC.value[i].set(l.c[0]*f,l.c[1]*f,l.c[2]*f,l.dolu);}}};}
