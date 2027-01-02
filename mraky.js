// Objemové mraky: hustota je 3D šum, světlo se krokuje od oka i ke slunci. Mraky plují po větru a pomalu mění tvar.
// Kreslí se do mapy celé nebeské polokoule po dílcích (jeden za snímek), ne do obrazu. Zátěž je proto stálá a pohled se může otáčet, jak chce.
// Hotové jsou vždy dvě mapy. Obraz mezi nimi plynule přechází a obě posouvá o dráhu, kterou mraky mezitím urazily.
// 3D šum: R = oblý základ tvaru, G = bublinky (kvádr bodů), z nich je květákový okraj
export function sumMraku(THREE){const N=64,d=new Uint8Array(N*N*N*2),o=[];let sd=77;const rnd=()=>{sd=(sd*16807)%2147483647;return sd/2147483647;};
  for(const f of [4,8,16])o.push([f,new Float32Array(f*f*f).map(rnd)]);
  const osa=f=>Array.from({length:N},(_,x)=>{const u=x/N*f,i=u|0,t=u-i;return [i,(i+1)%f,t*t*(3-2*t)];}),A=o.map(([f])=>osa(f));
  const B=[6,12,24].map(f=>{const p=new Float32Array(f*f*f*3).map(rnd);return [f,p];});
  const bub=(f,P,x,y,z)=>{const u=x/N*f,v=y/N*f,w=z/N*f,i=u|0,j=v|0,k=w|0;let m=9;for(let c=-1;c<2;c++)for(let b=-1;b<2;b++)for(let a=-1;a<2;a++){const q=3*((((k+c+f)%f)*f+(j+b+f)%f)*f+(i+a+f)%f),X=i+a+P[q]-u,Y=j+b+P[q+1]-v,Z=k+c+P[q+2]-w,r=X*X+Y*Y+Z*Z;if(r<m)m=r;}return 1-Math.min(1,Math.sqrt(m));};
  for(let z=0,q=0;z<N;z++)for(let y=0;y<N;y++)for(let x=0;x<N;x++){let s=0;for(let n=0;n<3;n++){const [f,G]=o[n],[i,i2,a]=A[n][x],[j,j2,b]=A[n][y],[k,k2,c]=A[n][z],g=(p,q,r)=>G[(r*f+q)*f+p],l=(p,q,t)=>p+(q-p)*t;
      s+=[.55,.29,.16][n]*l(l(l(g(i,j,k),g(i2,j,k),a),l(g(i,j2,k),g(i2,j2,k),a),b),l(l(g(i,j,k2),g(i2,j,k2),a),l(g(i,j2,k2),g(i2,j2,k2),a),b),c);}
    d[q++]=255*s;d[q++]=255*(.58*bub(...B[0],x,y,z)+.28*bub(...B[1],x,y,z)+.14*bub(...B[2],x,y,z));}
  const t=new THREE.Data3DTexture(d,N,N,N);t.format=THREE.RGFormat;t.wrapS=t.wrapT=t.wrapR=THREE.RepeatWrapping;t.magFilter=t.minFilter=THREE.LinearFilter;t.unpackAlignment=1;t.needsUpdate=true;return t;}

// Společný výpočet pro viditelné mraky i pro světlo z oblohy. Vrstva kup leží ve výšce A0 až A0+TL, jednotka je asi kilometr.
// mraky(směr) vrátí barvu (už násobenou krytím) a kolik oblohy projde skrz.
export const MRAKY=`uniform sampler3D tS;uniform vec3 uS,uC,uA,uH,uPos;uniform float uM,uPok;
const float A0=1.,TL=.62;
float hu(vec3 q,bool j){float h=(q.y-A0)/TL;if(h<0.||h>1.)return 0.;q.xz+=uPos.xy;
float v=textureLod(tS,vec3(q.x*.052+.31,.17+uPos.z*.25,q.z*.052),0.).r,b=textureLod(tS,q*vec3(.23,.33,.23)+vec3(0.,uPos.z,0.),0.).r;
float t=mix(.66,.42,smoothstep(.40,.62,v))-.34*uPok;t+=.30*h*h+.16*smoothstep(.12,0.,h);float d=b-t;if(d<=-.02)return 0.;
if(j){float g=textureLod(tS,q*vec3(.92,1.1,.92)+vec3(0.,uPos.z*2.,0.),0.).g,g2=textureLod(tS,q*2.7,0.).g;d-=(.30*(.62-g)+.13*(.60-g2))*(1.-.5*smoothstep(0.,.35,d))*mix(.45,1.,smoothstep(0.,.35,h));}return clamp(d*7.,0.,1.);}
float hg(float m,float g){return (1.-g*g)/pow(1.+g*g-2.*g*m,1.5);}
vec4 mraky(vec3 d,float j){if(uM<.01||d.y<.035)return vec4(0.,0.,0.,1.);float mu=dot(d,uS),vol=mix(smoothstep(.988,.91,mu),1.,uPok);
// řasy vysoko
vec2 q=d.xz/(d.y+.12)+uPos.xy*.35;float r1=textureLod(tS,vec3(q.x*.09+q.y*.05,.5,q.y*.16-q.x*.03),0.).r,r2=textureLod(tS,vec3(q.x*.9+q.y*.42,.2,q.y*.21-q.x*.1),0.).r,ci=smoothstep(.50,.72,r1)*smoothstep(.34,.72,r2)*.42*smoothstep(.06,.3,d.y)*uM*mix(.5,1.,vol);
// kupy: světlo se v každém kroku zeslabí cestou ke slunci, na odvrácené straně svítí obloha
float t0=A0/d.y,t1=min((A0+TL)/d.y,t0+3.2),dt=(t1-t0)/float(K),T=1.;vec3 s=vec3(0.);float f=mix(hg(mu,.55),hg(mu,-.15),.6)*.55+.35;
for(int i=0;i<K;i++){vec3 x=d*(t0+dt*(float(i)+j));float a=hu(x,true);if(a>.004){float o=0.;for(int k=1;k<=4;k++)o+=hu(x+uS*float(k*k)*.028,k<3)*float(k)*.6;float h=(x.y-A0)/TL;
vec3 l=uC*(exp(-o*1.05)+.28*exp(-o*.28))*f*(1.-.45*exp(-a*7.))+uA*(.34+.50*h);float e=exp(-a*dt*15.);s+=T*(1.-e)*l;T*=e;if(T<.02)break;}}
float w=smoothstep(.035,.20,d.y)*uM*vol,p=1.-w*(1.-T);vec3 dal=mix(uH*(1.-T),s,smoothstep(.05,.32,d.y));return vec4((uA*.55+uC*.62)*ci*p+dal*w,(1.-ci)*p);}`;
export const uniMraku=THREE=>({tS:{value:null},uS:{value:new THREE.Vector3(0,1,0)},uC:{value:new THREE.Color()},uA:{value:new THREE.Color()},uH:{value:new THREE.Color()},uM:{value:1},uPok:{value:0},uPos:{value:new THREE.Vector3()}});

// U = uniformy mraků (sdílí je i výpočet světla z oblohy), snih = kdy se mapa nemá hýbat
export function vytvorMraky(THREE,renderer,{U,mobil=false,bezKarty=false}){
  const V=window.__mraky||(bezKarty?384:mobil?768:1536),D=mobil?4:6,P=V/D;
  const cil=()=>{const t=new THREE.WebGLRenderTarget(V,V,{type:THREE.HalfFloatType,generateMipmaps:false,minFilter:THREE.LinearFilter,magFilter:THREE.LinearFilter,depthBuffer:false});t.pos=new THREE.Vector3();return t;};let A=null,B=null,C=null;
  const krok=new THREE.ShaderMaterial({depthTest:false,depthWrite:false,uniforms:U,defines:{K:bezKarty?30:mobil?30:56},vertexShader:'varying vec2 v;void main(){v=position.xy;gl_Position=vec4(position.xy,0.,1.);}',
    fragmentShader:`precision highp sampler3D;varying vec2 v;${MRAKY}
void main(){float r=dot(v,v);if(r>1.02){gl_FragColor=vec4(0.,0.,0.,1.);return;}vec3 d=vec3(2.*v.x,max(1.-r,.0),2.*v.y)/(1.+r);float j=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))));gl_FragColor=mraky(normalize(d),j);}`});
  const sc=new THREE.Scene(),kam=new THREE.OrthographicCamera(-1,1,1,-1,0,1);sc.add(new THREE.Mesh(new THREE.PlaneGeometry(2,2),krok));sc.children[0].frustumCulled=false;
  const uni={tA:{value:null},tB:{value:null},uAB:{value:0},uDA:{value:new THREE.Vector2()},uDB:{value:new THREE.Vector2()},uJas:{value:1}};
  const mat=new THREE.ShaderMaterial({name:'mraky',side:THREE.BackSide,transparent:true,depthWrite:false,fog:false,toneMapped:false,blending:THREE.CustomBlending,blendSrc:THREE.OneFactor,blendDst:THREE.SrcAlphaFactor,blendSrcAlpha:THREE.ZeroFactor,blendDstAlpha:THREE.OneFactor,uniforms:uni,
    vertexShader:'varying vec3 d;void main(){d=position;vec4 p=projectionMatrix*vec4(mat3(viewMatrix)*position,1.);gl_Position=p.xyww;}',
    // mapa: bod polokoule promítnutý zdola na kruh. Posun = o kolik mraky od jejího výpočtu uletěly.
    fragmentShader:`uniform sampler2D tA,tB;uniform float uAB,uJas;uniform vec2 uDA,uDB;varying vec3 d;
vec4 m(sampler2D t,vec3 r,vec2 p){float H=1.25;vec3 q=normalize(vec3(r.xz/r.y*H+p,H)).xzy;return texture2D(t,q.xz/(1.+q.y)*.5+.5);}
void main(){vec3 r=normalize(d);if(r.y<.03)discard;gl_FragColor=mix(m(tA,r,uDA),m(tB,r,uDB),uAB);gl_FragColor.rgb*=uJas;}`});
  const o=new THREE.Mesh(new THREE.BoxGeometry(2000,2000,2000),mat);o.name='mraky';o.frustumCulled=false;o.castShadow=o.receiveShadow=false;o.raycast=()=>{};o.userData.lo=true;o.renderOrder=-5;o.visible=false;
  const pos=new THREE.Vector3(0,0,0);let n=0,f=1,cas=.6,t0=0,mam=false;
  const dil=(c,i)=>{const a=renderer.getRenderTarget(),ac=renderer.autoClear;c.viewport.set(0,0,V,V);c.scissorTest=true;c.scissor.set((i%D)*P,(i/D|0)*P,P,P);renderer.autoClear=false;renderer.setRenderTarget(c);renderer.render(sc,kam);renderer.setRenderTarget(a);renderer.autoClear=ac;};
  const vse=c=>{U.uPos.value.copy(pos);c.pos.copy(pos);const a=renderer.getRenderTarget(),ac=renderer.autoClear;c.scissorTest=false;renderer.autoClear=false;renderer.setRenderTarget(c);renderer.render(sc,kam);renderer.setRenderTarget(a);renderer.autoClear=ac;};
  // jiná hodina, počasí nebo vypnutí: celá mapa hned
  const Z={o,pos,vel:V,nastav(on){o.visible=Z.zap=on;mam=on;if(!on)return;if(!A){A=cil();B=cil();C=cil();}vse(B);uni.tA.value=uni.tB.value=B.texture;uni.uAB.value=1;uni.uDA.value.set(0,0);uni.uDB.value.set(0,0);Z.cer=null;n=0;f=1;},
    // smer, vitr = odkud a jak fouká; hybe = mraky plují; kazdy = dílec jednou za tolik snímků
    tick(dt,{smer,vitr,hybe,kazdy=1,jas=1}){if(!mam)return;uni.uJas.value=jas;if(!hybe||bezKarty&&!window.__mraky)return;
      const r=.006+.010*Math.min(1.6,vitr);pos.x-=smer.x*r*dt;pos.y-=smer.y*r*dt;pos.z+=.0011*dt;t0+=dt;f=Math.min(1,f+dt/cas);
      if((Z.i=(Z.i||0)+1)%kazdy===0&&n<D*D){if(!n)C.pos.copy(pos);const z=pos.clone();U.uPos.value.copy(C.pos);dil(C,n++);U.uPos.value.copy(z);}
      if(n>=D*D&&f>=1){const a=A;A=B;B=C;C=a;uni.tA.value=A.texture;uni.tB.value=B.texture;cas=Math.max(.35,t0);t0=0;n=0;f=0;}
      const P0=A.pos,P1=B.pos;uni.uAB.value=f;if(uni.tA.value===uni.tB.value)uni.uDA.value.set(pos.x-P1.x,pos.y-P1.y);else uni.uDA.value.set(pos.x-P0.x,pos.y-P0.y);uni.uDB.value.set(pos.x-P1.x,pos.y-P1.y);}};
  return Z;}
