// Grafika: obloha s mraky ve vysokém rozsahu jasu, měkké stíny, rovinné odrazy ve skle, prosvítání listů a květů,
// drobný povrch materiálů bez textury, odraz ulice na autech, záře a filmové barvy.
import {FullScreenQuad} from 'three/addons/postprocessing/Pass.js';
const svet='(cameraPosition+(vec4(-vViewPosition,0.)*viewMatrix).xyz)';   // místo ve světě z pohledových souřadnic

// ---- měkké stíny ----
// Čím dál je předmět, který stíní, tím širší je polostín, jako u skutečného slunce. Zapíná se záporným shadow.radius,
// kladný nechá původní filtr. Úzký polostín (pod 3 body mapy) kreslí taky původní filtr, protože nemá zrno.
const SLUNCE_T=.0075,HLOUBKA=899;   // poloměr polostínu na metr vzdálenosti (skutečné slunce 0,0047, trochu víc působí přirozeněji); rozsah stínové kamery
export function mekkeStiny(THREE,mobil){if(mobil)return;const k='shadowmap_pars_fragment',C=THREE.ShaderChunk;
  C[k]=C[k].replace('float getShadow(',`vec2 mkV(int i,float n,float a){float r=sqrt((float(i)+.5)/n),t=float(i)*2.3999632+a;return r*vec2(cos(t),sin(t));}
	float mekky(sampler2D m,vec2 vel,float R,vec3 c,vec3 dx,vec3 dy){float tx=1./vel.x,S=max(R*${(24/HLOUBKA).toFixed(6)},2.*tx),a=6.2831853*fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))));
	float det=dx.x*dy.y-dx.y*dy.x;vec2 sk=abs(det)>1e-14?vec2(dy.y*dx.z-dx.y*dy.z,dx.x*dy.z-dy.x*dx.z)/det:vec2(0.);float lim=2.5*${SLUNCE_T.toFixed(4)}/R;sk=clamp(sk,-lim,lim);
	float s=0.,n=0.;for(int i=0;i<10;i++){vec2 p=mkV(i,10.,a)*S;float d=unpackRGBAToDepth(texture2D(m,c.xy+p));if(d<c.z+dot(sk,p)){s+=d;n+=1.;}}
	if(n<.5)return 1.;float P=min((c.z-s/n)*R,S);if(P<3.*tx)return -1.;if(n>9.5)return 0.;
	float o=0.;for(int i=0;i<18;i++){vec2 p=mkV(i,18.,a)*P;o+=step(c.z+dot(sk,p),unpackRGBAToDepth(texture2D(m,c.xy+p)));}return o/18.;}
	float getShadow(`).replace('if ( frustumTest ) {','vec3 mkX=dFdx(shadowCoord.xyz),mkY=dFdy(shadowCoord.xyz);if(frustumTest&&shadowRadius<0.)shadow=mekky(shadowMap,shadowMapSize,-shadowRadius,shadowCoord.xyz,mkX,mkY);\n		if ( frustumTest && ( shadowRadius >= 0. || shadow < 0. ) ) {');}
export const polostin=R=>-SLUNCE_T*HLOUBKA/(2*R);

// ---- prosvítání: světlo, které projde tenkým listem nebo okvětním plátkem ----
// Zadní strana svítí barvou listu posunutou do žluta, nejvíc proti slunci. Stín platí i pro prošlé světlo.
export function prosvit(s,{sila=.55,barva=[1.12,1.05,.45]}={}){const f=v=>v.toFixed(3);
  s.fragmentShader=s.fragmentShader.replace('#include <lights_physical_pars_fragment>',`#include <lights_physical_pars_fragment>
void RE_Direct_Pr(const in IncidentLight l,const in vec3 p,const in vec3 n,const in vec3 v,const in vec3 cn,const in PhysicalMaterial m,inout ReflectedLight r){RE_Direct_Physical(l,p,n,v,cn,m,r);
float z=clamp(.25-dot(n,l.direction)*.75,0.,1.),q=pow(clamp(dot(v,-l.direction),0.,1.),5.);r.directDiffuse+=l.color*m.diffuseColor*vec3(${barva.map(f)})*(z*${f(sila*.3183)}+q*${f(sila*.42)});}
#undef RE_Direct
#define RE_Direct RE_Direct_Pr`);}

// ---- drobný povrch: omítka, dřevo, kov, beton, látka ----
// Předlohy jsou fotografie povrchů (modely/povrchy.webp, zdroje/scripts/foto_povrchy.py), kov a pletenina se počítají. Než se soubor načte, platí výpočet.
// Materiály bez textury dostanou reliéf a proměnlivou drsnost ze tří stran podle polohy ve světě. Dál než 14 m zmizí.
const DRUHY=[['drevo',/drevo|prkn|prkna|dvere|lavice|pergol|rakos|vrata_spara|int_podlaha/,.9,.55],['kov',/kov|plech|klemp|ram|sloupek$|zabradli|vrata|zlab|med|garaz|poklop|solar_ram|lampa|stroj/,1.4,.22],
  ['beton',/beton|tvarn|podhrab|kamen|kacirek|sokl|schody|komin|terakota|asfalt|spara|chodnik|truhlik|keramika/,.7,.6],['latka',/textil|koberec|zaves|zaclona/,.3,.5],['omitka',/omitka|rims|ostenie|parapet|strop|sklep|stena|_c_|kasmir|box|jine|hala|kulna/,.45,.5],['malba',/^$/,.6,.045,0],['pletenina',/int_prehoz/,.13,.95],['vafle',/int_vafle/,.3,.85],['plys',/int_(plys|houba)/,.3,.8],
  ['rez',/corten/,.8,.5,.6],['kuze',/kuze|leather/,.3,.45],['kura',/int_kura|pol_kura/,.35,.9,.9],['kartac',/^$/,.3,.10,.10],['plast',/^$/,.10,.16,.06]];
// ušlechtilé kovy jsou kartáčované, plasty a guma mají jemný dezén, knihy a stínidla plátno
const PODLE=[[9,/corten/],[10,/kuze|i_leather/],[11,/int_kura|pol_kura/],[12,/int_(mosaz|bronz|med|nerez|hlinik|ocel|kov)|int_kuchyn_[sbg]|^nerez/],[13,/int_(cerna|antracit|jine|joy|robot|pracka|bila|hneda|zluta|pneu|gumove|lednice|box_p)|popelnice|kont_|per_(guma|bila|seda|zelena)|detail_(kos|hriste)|^p_(cerna|int)/],[3,/int_(kniha|stinidlo)|ratan/],[2,/malta|vodni_ka|fv_zatez|dvur_(seda|lem)|int_keramika_p/],[0,/pol_celo|int_dub_m|int_hruska|int_drevo_t/],[4,/^ostatni/]];
export const druhPovrchu=n=>{for(const [i,r] of PODLE)if(r.test(n))return i;if(/int_keramika/.test(n))return -1;if(/int_(stena|strop|omitka|sklep_z|kasmir|box|rimsa|sokl)/.test(n))return 5;if(/int_prehoz/.test(n))return 6;if(/int_kuchyn_[sbk]/.test(n))return n.endsWith('k')?3:1;if(/int_vafle/.test(n))return 7;if(/int_(plys|houba)/.test(n))return 8;if(/int_(oliva|ruzova|kos)/.test(n))return 3;const i=DRUHY.findIndex(d=>d[1].test(n));return i<0||/sklo|int_beton|int_teraco|int_stul|voda|svetlo|zelen|tuje|plot[0-9]?$|zivy|listi|pletivo|zrcadlo|obraz/.test(n)?-1:i;};
export function vytvorPovrch(THREE,{mobil=false}={}){const N=256,T=[];let sd=5;const rnd=()=>{sd=(sd*16807)%2147483647;return sd/2147483647;};
  const sum=(fx,fy)=>{const G=new Float32Array(fx*fy).map(rnd),o=new Float32Array(N*N);for(let y=0;y<N;y++)for(let x=0;x<N;x++){const u=x/N*fx,v=y/N*fy,i=u|0,j=v|0;let a=u-i,b=v-j;a=a*a*(3-2*a);b=b*b*(3-2*b);const g=(p,q)=>G[(q%fy)*fx+p%fx];o[y*N+x]=(g(i,j)*(1-a)+g(i+1,j)*a)*(1-b)+(g(i,j+1)*(1-a)+g(i+1,j+1)*a)*b-.5;}return o;};
  const mix=(...L)=>{const o=new Float32Array(N*N);for(const [k,a] of L)for(let i=0;i<o.length;i++)o[i]+=k*a[i];return o;};
  const tex=(h,al,sk)=>{const d=new Uint8Array(N*N*4),q=v=>Math.max(0,Math.min(255,Math.round(127.5+127.5*v)));for(let y=0;y<N;y++)for(let x=0;x<N;x++){const i=(y*N+x)*4,X=(a,b)=>h[((y+b+N)%N)*N+(x+a+N)%N];d[i]=q((X(1,0)-X(-1,0))*sk);d[i+1]=q((X(0,1)-X(0,-1))*sk);d[i+2]=q(h[y*N+x]);d[i+3]=q(al[y*N+x]);}
    const t=new THREE.DataTexture(d,N,N);t.wrapS=t.wrapT=THREE.RepeatWrapping;t.magFilter=THREE.LinearFilter;t.minFilter=THREE.LinearMipmapLinearFilter;t.generateMipmaps=true;t.anisotropy=4;t.needsUpdate=true;return {value:t};};
  const n4=sum(4,4),n9=sum(9,9),n24=sum(24,24),n64=sum(64,64),n128=sum(128,128);
  T.push((()=>{const v=mix([.5,sum(40,2)],[.6,sum(96,3)],[.35,sum(128,8)]);return tex(v,mix([.5,sum(14,2)],[.45,v]),1.6);})());            // dřevo: vlákna podél osy v
  T.push(tex(mix([.9,n4],[.35,n9],[.10,sum(3,128)]),mix([.12,n9],[.08,n24]),2.4));                                                        // kov: mělké vlny a škrábance
  T.push(tex(mix([.25,n9],[.4,n24],[.5,n64],[.35,n128]),mix([.35,n4],[.3,n24],[.25,n128]),1.7));                                             // beton a kámen
  T.push((()=>{const o=new Float32Array(N*N);for(let y=0;y<N;y++)for(let x=0;x<N;x++){const a=Math.sin(x/N*Math.PI*32),b=Math.sin(y/N*Math.PI*32);o[y*N+x]=.35*((((x>>3)+(y>>3))&1)?Math.abs(a):Math.abs(b));}return tex(mix([1,o],[.2,n128]),mix([.3,o],[.15,n24]),1.2);})());   // látka
  T.push(tex(mix([.22,n24],[.5,n64],[.55,n128]),mix([.16,n4],[.10,n24],[.10,n128]),1.5));                                                   // omítka
  T.push(tex(mix([.5,n24],[.3,n64]),mix([1,n4]),1));                                                                                       // malba na hladké sádrové omítce: skoro bez reliéfu a bez flekatosti (#187)
  const kresli=f=>{const o=new Float32Array(N*N);for(let y=0;y<N;y++)for(let x=0;x<N;x++)o[y*N+x]=f(x/N,y/N);return o;},fr=v=>v-Math.floor(v);
  T.push((()=>{const v=kresli((u,w)=>{const a=fr(u*8)-.5,b=fr(w*12+Math.abs(a)*1.1)-.5;return .85*Math.sqrt(Math.max(0,1-4*a*a))*(.55+.45*Math.cos(b*6.283))-.4;});return tex(mix([1,v],[.25,n128]),mix([.75,v],[.25,n24]),1.1);})());   // pletenina: sloupky ok
  T.push((()=>{const v=kresli((u,w)=>{const a=Math.abs(fr(u*8)-.5)*2,b=Math.abs(fr(w*8)-.5)*2;return Math.pow(Math.max(a,b),2.2)*1.1-.55;});return tex(mix([1,v],[.2,n128]),mix([.55,v],[.15,n24]),1.1);})());   // vaflová látka: jamky s vyvýšenou mřížkou
  T.push(tex(mix([.8,n24],[1,n64],[.8,n128]),mix([.6,n24],[.5,n64]),1.6));   // plyš a houba
  for(let i=9;i<12;i++)T.push(tex(mix([.5,n24],[.4,n64]),mix([.4,n9]),1));                                                                    // rez, kůže a kůra, než se načtou fotografie
  T.push(tex(mix([.9,sum(3,128)],[.5,sum(5,96)],[.25,n128]),mix([.3,sum(3,64)],[.2,n9]),1.4));                                              // kartáčovaný kov: rovnoběžné rysky
  T.push(tex(mix([.8,n128],[.5,n64]),mix([.5,n24]),1.3));                                                                                  // plast a guma: jemný dezén
  const FOTO=[1,0,1,1,1,1,0,1,1,1,1,1],PS=FOTO.length;(async()=>{const i=await createImageBitmap(await(await fetch('modely/povrchy.webp')).blob(),{colorSpaceConversion:'none',premultiplyAlpha:'none'}),n=mobil?256:512,c=document.createElement('canvas');c.width=n*PS;c.height=n*2;
    const g=c.getContext('2d',{willReadFrequently:true});g.imageSmoothingQuality='high';g.drawImage(i,0,0,n*PS,n*2);i.close();
    for(let k=0;k<PS;k++){if(!FOTO[k])continue;const a=g.getImageData(k*n,0,n,n),b=g.getImageData(k*n,n,n,n).data,d=new Uint8Array(a.data.buffer);for(let q=3;q<d.length;q+=4)d[q]=b[q-1];
      const o=T[k].value,t=new THREE.DataTexture(d,n,n);for(const v of ['wrapS','wrapT','magFilter','minFilter','generateMipmaps','anisotropy'])t[v]=o[v];t.needsUpdate=true;T[k].value=t;o.dispose();await new Promise(r=>setTimeout(r,8));}})().catch(e=>console.warn('povrchy',e));
  return function povrch(m,druh){if(druh==null||druh<0||m.userData.mk!==undefined||!m.isMeshStandardMaterial)return;m.userData.mk=druh;const [,,mer,sila,barva=.55]=DRUHY[druh],pred=m.onBeforeCompile,klic=m.customProgramCacheKey;
    m.onBeforeCompile=(s,r)=>{if(pred)pred.call(m,s,r);s.uniforms.tMk=T[druh];s.uniforms.uMk=POVRCH;
      s.fragmentShader='uniform sampler2D tMk;uniform float uMk;vec3 mkP=vec3(0.);\n'+s.fragmentShader.replace('#include <metalnessmap_fragment>',`#include <metalnessmap_fragment>
{float mkF=uMk*(1.-smoothstep(6.,14.,length(vViewPosition)));if(mkF>.01){vec3 w=${svet}*${(1/mer).toFixed(4)},g=normalize((vec4(cross(dFdx(vViewPosition),dFdy(vViewPosition)),0.)*viewMatrix).xyz),k=pow(abs(g),vec3(4.));k/=k.x+k.y+k.z;
vec4 a=texture2D(tMk,w.zy)*2.-1.,b=texture2D(tMk,w.xz)*2.-1.,c=texture2D(tMk,w.xy)*2.-1.,q=a*k.x+b*k.y+c*k.z;
mkP=(vec3(0.,a.y,a.x)*k.x+vec3(b.x,0.,b.y)*k.y+vec3(c.x,c.y,0.)*k.z)*mkF*${sila.toFixed(2)};roughnessFactor=clamp(roughnessFactor*(1.+q.z*.35*mkF),.03,1.);diffuseColor.rgb*=1.+q.w*${barva.toFixed(2)}*mkF;}}`)
        .replace('#include <normal_fragment_maps>','#include <normal_fragment_maps>\nnormal=normalize(normal-(viewMatrix*vec4(mkP,0.)).xyz);');};
    m.customProgramCacheKey=()=>klic.call(m)+'|mk'+druh;};}
export const POVRCH={value:1};
// Materiály s texturou, které nemají vlastní mapu drsnosti: drsnost se odvodí z kresby (tmavší léta a póry jsou matnější) a ze sklonu
// normálové mapy (spáry jsou matné, glazura hladká). Kde chybí i normálová mapa, udělá se z kresby mělký reliéf. Nic navíc se nestahuje.
export function zKresby(m,relief=.0006){if(!m.map||m.roughnessMap||m.userData.zk||!m.isMeshStandardMaterial)return;m.userData.zk=1;const pred=m.onBeforeCompile,klic=m.customProgramCacheKey,nor=!!m.normalMap;
  m.onBeforeCompile=(s,r)=>{if(pred)pred.call(m,s,r);s.uniforms.uMk=POVRCH;const G=s.fragmentShader;
    s.fragmentShader=(/uniform float uMk;/.test(G)?'':'uniform float uMk;')+`float zkJ(vec3 c){return dot(c,vec3(.3,.59,.11));}\n`+G.replace('#include <metalnessmap_fragment>',`#include <metalnessmap_fragment>
float zkF=uMk*(1.-smoothstep(6.,14.,length(vViewPosition))),zkA=zkJ(texture2D(map,vMapUv).rgb);if(zkF>.01){float b=zkJ(texture2D(map,vMapUv,4.).rgb);roughnessFactor*=1.-clamp((zkA-b)/(b+.05),-.6,.6)*.55*zkF;${nor?'roughnessFactor+=(1.-clamp(texture2D(normalMap,vNormalMapUv).z*2.-1.,0.,1.))*1.1*zkF;':''}roughnessFactor=clamp(roughnessFactor,.04,1.);}`)
      .replace('#include <normal_fragment_maps>','#include <normal_fragment_maps>'+(nor?'':`
if(zkF>.01){vec2 dU=dFdx(vMapUv),dV=dFdy(vMapUv);float hx=zkJ(texture2D(map,vMapUv+dU).rgb)-zkA,hy=zkJ(texture2D(map,vMapUv+dV).rgb)-zkA;vec3 sx=dFdx(-vViewPosition),sy=dFdy(-vViewPosition),R1=cross(sy,normal),R2=cross(normal,sx);float de=dot(sx,R1);
vec3 g=sign(de)*(hx*R1+hy*R2)*${relief.toFixed(5)}*zkF,q=abs(de)*normal-g;if(dot(q,q)>0.)normal=normalize(q);}`));};
  m.customProgramCacheKey=()=>klic.call(m)+'|zk'+(nor?1:0)+relief;m.needsUpdate=true;}

// ---- obloha: přechod barev z výpočtu, mraky jako skutečný objem nasvícený sluncem ----
export function vytvorOblohu(THREE,renderer,{mobil=false}={}){
  const dbg=renderer.getContext().getExtension('WEBGL_debug_renderer_info'),bezKarty=!!dbg&&/swiftshader|llvmpipe|software|basic render/i.test(renderer.getContext().getParameter(dbg.UNMASKED_RENDERER_WEBGL));
  const vel=window.__obloha||(bezKarty?256:mobil?512:1024);let sum=null;
  function sum3(){const N=48,d=new Uint8Array(N*N*N),o=[];let sd=77;const rnd=()=>{sd=(sd*16807)%2147483647;return sd/2147483647;};for(const f of [4,8,16])o.push([f,new Float32Array(f*f*f).map(rnd)]);
    const S=(f,G,x,y,z)=>{const u=x/N*f,v=y/N*f,w=z/N*f,i=u|0,j=v|0,k=w|0,e=t=>t*t*(3-2*t),a=e(u-i),b=e(v-j),c=e(w-k),g=(p,q,r)=>G[((r%f)*f+q%f)*f+p%f],l=(p,q,t)=>p+(q-p)*t;return l(l(l(g(i,j,k),g(i+1,j,k),a),l(g(i,j+1,k),g(i+1,j+1,k),a),b),l(l(g(i,j,k+1),g(i+1,j,k+1),a),l(g(i,j+1,k+1),g(i+1,j+1,k+1),a),b),c);};
    for(let z=0,q=0;z<N;z++)for(let y=0;y<N;y++)for(let x=0;x<N;x++)d[q++]=255*(.55*S(...o[0],x,y,z)+.29*S(...o[1],x,y,z)+.16*S(...o[2],x,y,z));
    const t=new THREE.Data3DTexture(d,N,N,N);t.format=THREE.RedFormat;t.wrapS=t.wrapT=t.wrapR=THREE.RepeatWrapping;t.magFilter=t.minFilter=THREE.LinearFilter;t.unpackAlignment=1;t.needsUpdate=true;return t;}
  const U={tB:{value:null},tS:{value:null},uS:{value:new THREE.Vector3()},uC:{value:new THREE.Color()},uA:{value:new THREE.Color()},uH:{value:new THREE.Color()},uM:{value:1}};
  const mat=new THREE.ShaderMaterial({side:THREE.BackSide,depthTest:false,depthWrite:false,uniforms:U,defines:{K:mobil||bezKarty?22:44},vertexShader:'varying vec3 p;void main(){p=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
    fragmentShader:`precision highp sampler3D;uniform sampler2D tB;uniform sampler3D tS;uniform vec3 uS,uC,uA,uH;uniform float uM;varying vec3 p;
const float A0=1.,TL=.62;
float hu(vec3 q,bool j){float h=(q.y-A0)/TL;if(h<0.||h>1.)return 0.;float v=texture(tS,vec3(q.x*.052+.31,.17,q.z*.052)).r,b=texture(tS,q*vec3(.23,.33,.23)).r;
float t=mix(.66,.42,smoothstep(.40,.62,v));t+=.30*h*h+.16*smoothstep(.12,0.,h);float d=b-t;if(d<=-.08)return 0.;if(j){d-=.17*(texture(tS,q*1.13).r-.42)+.075*(texture(tS,q*3.1).r-.42);}return clamp(d*7.,0.,1.);}
float hg(float m,float g){return (1.-g*g)/pow(1.+g*g-2.*g*m,1.5);}
void main(){vec3 d=normalize(p);vec2 u=vec2(atan(d.z,d.x)*.15915494+.5,asin(clamp(d.y,-1.,1.))*.31830989+.5);vec3 c=textureLod(tB,u,0.).rgb;
if(uM>.01&&d.y>.035){float mu=dot(d,uS),vol=smoothstep(.985,.90,mu);
  // řasy vysoko
  vec2 q=d.xz/(d.y+.12);float r1=texture(tS,vec3(q.x*.09+q.y*.05,.5,q.y*.16-q.x*.03)).r,r2=texture(tS,vec3(q.x*.9+q.y*.42,.2,q.y*.21-q.x*.1)).r;float ci=smoothstep(.50,.72,r1)*smoothstep(.34,.72,r2)*.42*smoothstep(.06,.3,d.y);c=mix(c,uA*.55+uC*.62,ci*uM*mix(.5,1.,vol));
  // kupy: krokování vrstvou, světlo se v každém kroku zeslabí cestou ke slunci
  float t0=A0/d.y,t1=min((A0+TL)/d.y,t0+3.2),dt=(t1-t0)/float(K),T=1.;vec3 s=vec3(0.);float j=fract(sin(dot(d.xz,vec2(127.1,311.7)))*43758.5453)*.6;
  float f=mix(hg(mu,.55),hg(mu,-.15),.6)*.55+.35;
  for(int i=0;i<K;i++){vec3 x=d*(t0+dt*(float(i)+j));float a=hu(x,true);if(a>.004){float o=0.;for(int k=1;k<=4;k++)o+=hu(x+uS*float(k*k)*.028,k<3)*float(k)*.6;float h=(x.y-A0)/TL;
    vec3 l=uC*(exp(-o*1.05)+.28*exp(-o*.28))*f*(1.-.45*exp(-a*7.))+uA*(.34+.50*h);float e=exp(-a*dt*15.);s+=T*(1.-e)*l;T*=e;if(T<.02)break;}}
  float w=smoothstep(.035,.20,d.y)*uM*vol;vec3 dal=mix(uH*(1.-T),s,smoothstep(.05,.32,d.y));c=mix(c,c*T+dal,w);}
gl_FragColor=vec4(c,1.);}`});
  const sc=new THREE.Scene();sc.add(new THREE.Mesh(new THREE.BoxGeometry(10,10,10),mat));
  const cil=n=>new THREE.WebGLCubeRenderTarget(n,{type:THREE.HalfFloatType,generateMipmaps:false,minFilter:THREE.LinearFilter,depthBuffer:false}),mala=cil(mobil?128:256);let velka=null;
  const kam=t=>{const k=new THREE.CubeCamera(.1,20,t);k.update(renderer,sc);};
  // zaklad: rovnoúhlá mapa barev oblohy bez mraků; vrátí krychli pro světlo, pozadí se dokreslí do velké krychle
  return {mrak:1,bezKarty,vel,kresli(zaklad,S,{slunce,okoli,obzor,mraky}){if(!U.tS.value&&mraky)U.tS.value=sum3();U.tB.value=zaklad;U.uS.value.copy(S);U.uC.value.setRGB(...slunce);U.uA.value.setRGB(...okoli);U.uH.value.setRGB(...obzor);U.uM.value=mraky;
      if(!velka)velka=cil(vel);kam(mala);kam(velka);return {svetlo:mala.texture,pozadi:velka.texture};}};}

// ---- rovinné odrazy v oknech domu ----
// Okna sousedů do 35 m se přidávají po domech (soused = střed), ostatní sklo odráží oblohu se stejnou silou.
// Scéna se zrcadlí přes rovinu skla, které je právě nejvíc vidět, do obrázku s polovičním rozlišením. Ostatní skla odráží oblohu.
// zrcadlo = zrcadla uvnitř domu: menší plochy, bez zvlnění, plný odraz a větší rozlišení (#190)
export function vytvorOdrazy(THREE,{renderer,scene,cam,skryj,zrcadlo=false,videt=null}){
  const U={tZr:{value:null},uZrM:{value:new THREE.Matrix4()},uZrP:{value:new THREE.Vector4(0,0,1,0)},uZrS:{value:0}},rt=new THREE.WebGLRenderTarget(8,8,{type:THREE.HalfFloatType,samples:2});U.tZr.value=rt.texture;
  const R=[],zk=new THREE.PerspectiveCamera(),F=new THREE.Frustum(),m4=new THREE.Matrix4(),a=new THREE.Vector3(),b=new THREE.Vector3(),c=new THREE.Vector3(),n=new THREE.Vector3(),sp=new THREE.Sphere(),rov=new THREE.Plane(),kv=new THREE.Box3(),sz=new THREE.Vector3(),q4=new THREE.Vector4(),kp=new THREE.Vector4();
  let akt=null,i=0,posl=new THREE.Matrix4();
  const Z={U,rt,zk,roviny:R,
    // rozdělí sklo na roviny: stejný směr a poloha do 40 cm
    pridej(o,soused=false){o.updateWorldMatrix(true,false);const P=o.geometry.attributes.position,I=o.geometry.index,m=I?I.count:P.count;for(let t=0;t<m;t+=3){const v=(w,k)=>w.fromBufferAttribute(P,I?I.getX(t+k):t+k).applyMatrix4(o.matrixWorld);v(a,0);v(b,1);v(c,2);n.crossVectors(b.sub(a),c.sub(a));const S=n.length()/2;if(S<(zrcadlo?1e-5:.02))continue;n.normalize();if(Math.abs(n.y)>.2)continue;
        if(soused&&a.distanceToSquared(soused)>1225)continue;
        for(const s of soused?[1]:[1,-1]){const nn=n.clone().multiplyScalar(s),d=-nn.dot(a);let r=R.find(r=>!!soused===!!r.soused&&r.n.dot(nn)>.995&&Math.abs(r.d/r.S-d)<(zrcadlo?.015:soused?.1:.4)&&(!soused||kv.copy(r.b).expandByPoint(a).getSize(sz).length()<14));if(!r)R.push(r={n:nn,d:0,S:0,b:new THREE.Box3(),soused:!!soused});r.d+=d*S;r.S+=S;v(a,0);r.b.expandByPoint(a);r.b.expandByPoint(b.add(a));r.b.expandByPoint(c.add(a));b.sub(a);c.sub(a);}}},
    hotovo(){for(let k=R.length-1;k>=0;k--){const r=R[k];if(r.S<(zrcadlo?.12:1.2)){R.splice(k,1);continue;}r.d/=r.S;r.S1=r.S;r.S=1;r.s=r.b.getBoundingSphere(new THREE.Sphere());}},
    tick(on){i++;const u=U.uZrS;if(!on||!R.length){u.value=0;akt=null;return;}
      if(i%8===1||!akt){F.setFromProjectionMatrix(m4.multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse));let best=null,bs=0;for(const r of R){const h=r.n.dot(cam.position)+r.d;if(h<(zrcadlo?.03:.15)||zrcadlo&&Math.abs(r.s.center.y-cam.position.y)>1.9||!F.intersectsSphere(r.s))continue;const l=r.s.center.distanceTo(cam.position),s=(zrcadlo?1/(l*l+.3):r.S1*h/l/(l*l+20))*(r===akt?1.25:1);if(l<(zrcadlo?9:45)&&s>bs&&(!videt||videt(r))){bs=s;best=r;}}if(best!==akt){akt=best;u.value=0;posl.identity();}}
      if(!akt){u.value=0;return;}
      cam.updateMatrixWorld();const hyb=!posl.equals(cam.matrixWorld);if(!(hyb?i%2===0||u.value===0:i%6===0))  {u.value=Math.min(1,u.value+.12);return;}posl.copy(cam.matrixWorld);
      const w=Math.round(zrcadlo?Math.min(1600,renderer.domElement.width*.8):Math.min(960,renderer.domElement.width*.5)),hh=Math.round(w*renderer.domElement.height/renderer.domElement.width);if(rt.width!==w||rt.height!==hh)rt.setSize(w,hh);
      rov.set(akt.n,akt.d);const zrc=v=>v.addScaledVector(akt.n,-2*rov.distanceToPoint(v));a.setFromMatrixPosition(cam.matrixWorld);b.set(0,0,-1).transformDirection(cam.matrixWorld).add(a);c.set(0,1,0).transformDirection(cam.matrixWorld);c.addScaledVector(akt.n,-2*c.dot(akt.n));zk.position.copy(zrc(a));zk.up.copy(c);zk.lookAt(zrc(b));zk.near=cam.near;zk.far=cam.far;zk.updateMatrixWorld();zk.projectionMatrix.copy(cam.projectionMatrix);
      U.uZrM.value.set(.5,0,0,.5,0,.5,0,.5,0,0,.5,.5,0,0,0,1).multiply(zk.projectionMatrix).multiply(zk.matrixWorldInverse);U.uZrP.value.set(akt.n.x,akt.n.y,akt.n.z,akt.d);
      rov.applyMatrix4(zk.matrixWorldInverse);kp.set(rov.normal.x,rov.normal.y,rov.normal.z,rov.constant-.02);const pm=zk.projectionMatrix.elements;q4.set((Math.sign(kp.x)+pm[8])/pm[0],(Math.sign(kp.y)+pm[9])/pm[5],-1,(1+pm[10])/pm[14]);kp.multiplyScalar(2/kp.dot(q4));pm[2]=kp.x;pm[6]=kp.y;pm[10]=kp.z+1;pm[14]=kp.w;zk.projectionMatrixInverse.copy(zk.projectionMatrix).invert();
      const vr=skryj(),t=renderer.getRenderTarget(),sa=renderer.shadowMap.autoUpdate,sn=renderer.shadowMap.needsUpdate;renderer.shadowMap.autoUpdate=false;renderer.shadowMap.needsUpdate=false;const us=u.value;u.value=0;U.tZr.value=null;renderer.setRenderTarget(rt);renderer.clear();renderer.render(scene,zk);renderer.setRenderTarget(t);U.tZr.value=rt.texture;u.value=us;renderer.shadowMap.autoUpdate=sa;renderer.shadowMap.needsUpdate=sn;vr();Z.n=(Z.n||0)+1;u.value=Math.min(1,u.value+.12);},
    // sklo mimo zrcadlenou rovinu odráží oblohu stejně silně jako rovinný odraz
    obloha(m){const pred=m.onBeforeCompile;m.onBeforeCompile=(s,r)=>{pred.call(m,s,r);s.fragmentShader=s.fragmentShader.replace('#include <lights_physical_fragment>','#include <lights_physical_fragment>\nmaterial.specularColor=max(material.specularColor,vec3(.24));');};},
    sklo(m){const pred=m.onBeforeCompile;m.onBeforeCompile=(s,r)=>{if(pred)pred.call(m,s,r);Object.assign(s.uniforms,U);s.fragmentShader=`uniform sampler2D tZr;uniform mat4 uZrM;uniform vec4 uZrP;uniform float uZrS;\n`+s.fragmentShader.replace('#include <lights_fragment_maps>',`#include <lights_fragment_maps>
vec3 zrW=${svet},zrB=vec3(0.);float zrA=0.;if(uZrS>0.){float h=dot(uZrP.xyz,zrW)+uZrP.w,zrK=smoothstep(.97,.992,abs(dot(normalize(cross(dFdx(zrW),dFdy(zrW))),uZrP.xyz)));if(abs(h)<${zrcadlo?'.03':'.45'}&&dot(cameraPosition-zrW,uZrP.xyz)>0.&&zrK>0.){vec4 q=uZrM*vec4(zrW-uZrP.xyz*h,1.);vec2 u=q.xy/q.w;zrA=uZrS*zrK;zrB=min(texture2D(tZr,u).rgb,vec3(6.));radiance*=1.-zrA;}}`)
        .replace('#include <opaque_fragment>',zrcadlo?`outgoingLight=mix(outgoingLight,zrB*vec3(.93,.95,.94),zrA);\n#include <opaque_fragment>`:`if(zrA>0.){float c=clamp(abs(dot(normalize(zrW-cameraPosition),uZrP.xyz)),0.,1.),F=(.13+.87*pow(1.-c,5.))*zrA;outgoingLight=outgoingLight*(1.-F)+zrB*F/max(diffuseColor.a,.2);}\n#include <opaque_fragment>`);};}};
  return Z;}

// ---- odraz ulice na autech: jednou po změně slunce se z ulice sejme okolí do krychle, jednu stěnu za snímek ----
export function vytvorSondu(THREE,{renderer,scene,misto,skryj,vel=256,near=.3,far=400}){const rt=new THREE.WebGLCubeRenderTarget(vel,{type:THREE.HalfFloatType,generateMipmaps:false,minFilter:THREE.LinearFilter}),kk=new THREE.CubeCamera(near,far,rt);kk.position.copy(misto);kk.updateMatrixWorld(true);let f=-1,pm=null,env=null;
  // odlesky slunce umí přetéct rozsah obrázku, před rozostřením se proto oříznou
  const cis=new THREE.WebGLCubeRenderTarget(vel,{type:THREE.HalfFloatType,generateMipmaps:false,minFilter:THREE.LinearFilter,depthBuffer:false}),cs=new THREE.Scene(),ck=new THREE.CubeCamera(.1,20,cis);cs.add(new THREE.Mesh(new THREE.BoxGeometry(5,5,5),new THREE.ShaderMaterial({side:THREE.BackSide,depthTest:false,depthWrite:false,uniforms:{t:{value:rt.texture}},vertexShader:'varying vec3 p;void main(){p=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:'uniform samplerCube t;varying vec3 p;void main(){vec3 c=textureCube(t,vec3(-p.x,p.yz)).rgb;bvec3 n=lessThan(c,vec3(12.));gl_FragColor=vec4(n.x?max(c.x,0.):12.,n.y?max(c.y,0.):12.,n.z?max(c.z,0.):12.,1.);}'})));
  return {znovu(){f=0;},get bezi(){return f>=0;},presun(p){kk.position.copy(p);kk.updateMatrixWorld(true);f=0;},get tex(){return env&&env.texture;},tick(hotovo){if(f<0)return;if(kk.coordinateSystem!==renderer.coordinateSystem){kk.coordinateSystem=renderer.coordinateSystem;kk.updateCoordinateSystem();kk.updateMatrixWorld(true);}
      if(f<6){const vr=skryj(),t=renderer.getRenderTarget(),sa=renderer.shadowMap.autoUpdate;renderer.shadowMap.autoUpdate=false;renderer.setRenderTarget(rt,f);renderer.clear();renderer.render(scene,kk.children[f]);renderer.setRenderTarget(t);renderer.shadowMap.autoUpdate=sa;vr();f++;return;}
      f=-1;pm=pm||new THREE.PMREMGenerator(renderer);const n=(ck.update(renderer,cs),pm.fromCubemap(cis.texture)),s=env;env=n;hotovo(n.texture);if(s)s.dispose();}};}

// ---- poslední průchod: rozmazání pohybu, přizpůsobení očí (automatická expozice), záře a filmové barvy ----
// Jas: z obrazu se udělá 32 × 18 vzorků, z nich jeden bod s přiměřenou expozicí, který se plynule dotahuje. Všechno zůstává v grafické kartě.
// Převod do barev obrazovky je ACES (renderer.toneMapping), expozice se násobí těsně před ním.
// Záře: obraz nad prahem se pětkrát zmenší a zase složí zpátky, takže má úzké jádro i měkký okraj.
// Rozmazání: každý bod se podle hloubky promítne do minulého snímku, rozmaže se jen pohyb kamery. Síla nezávisí na počtu snímků.
export function vytvorFilm(THREE,{output,composer,cam=null,mobil=false}){const o={type:THREE.HalfFloatType,depthBuffer:false},rt=(w=4,h=4,x={})=>new THREE.WebGLRenderTarget(w,h,{...o,...x}),PAT=5,DN=mobil?[]:Array.from({length:PAT},()=>rt()),UP=mobil?[]:Array.from({length:PAT-1},()=>rt());
  const NE={minFilter:THREE.NearestFilter,magFilter:THREE.NearestFilter},LUM=rt(32,18,NE),EX=[rt(1,1,NE),rt(1,1,NE)];let ei=0;
  const vs='varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,1.,1.);}',T1=(c,typ=THREE.UnsignedByteType,A=Uint8Array)=>{const t=new THREE.DataTexture(new A(c),1,1,THREE.RGBAFormat,typ);t.needsUpdate=true;return t;},cerna=T1([0,0,0,255]),jedna=T1([255,255,255,255]);
  const mat=(u,f)=>new THREE.ShaderMaterial({depthTest:false,depthWrite:false,uniforms:{t:{value:null},px:{value:new THREE.Vector2()},...u},vertexShader:vs,fragmentShader:'uniform sampler2D t;uniform vec2 px;varying vec2 v;\n'+f});
  const cis='vec3 cis(vec3 c,float m){return any(isnan(c))||any(isinf(c))?vec3(0.):clamp(c,vec3(0.),vec3(m));}\n';
  // první zmenšení: jen světlo nad prahem (po expozici), vážené tak, aby jednotlivé body neblikaly
  const J=mat({tE:{value:jedna},uPr:{value:new THREE.Vector2(1.35,3.4)}},cis+`uniform sampler2D tE;uniform vec2 uPr;vec3 k(vec2 o,float e){vec3 c=cis(texture2D(t,v+o*px).rgb,40.)*e;float l=max(c.r,max(c.g,c.b));c*=smoothstep(uPr.x,uPr.y,l);return min(c,vec3(14.));}
vec4 q(vec3 c){return vec4(c,1.)/(1.+max(c.r,max(c.g,c.b)));}
void main(){float e=texture2D(tE,vec2(.5)).r;vec4 s=q(k(vec2(-1.,-1.),e))+q(k(vec2(1.,-1.),e))+q(k(vec2(-1.,1.),e))+q(k(vec2(1.,1.),e));gl_FragColor=vec4(s.rgb/max(s.a,1e-4),1.);}`);
  const Z=mat({},'vec3 a(float x,float y){return texture2D(t,v+vec2(x,y)*px).rgb;}void main(){vec3 s=a(0.,0.)*.125+(a(-2.,2.)+a(2.,2.)+a(-2.,-2.)+a(2.,-2.))*.03125+(a(0.,2.)+a(-2.,0.)+a(2.,0.)+a(0.,-2.))*.0625+(a(-1.,1.)+a(1.,1.)+a(-1.,-1.)+a(1.,-1.))*.125;gl_FragColor=vec4(s,1.);}');
  const P=mat({d:{value:null},uM:{value:.8}},'uniform sampler2D d;uniform float uM;vec3 a(float x,float y){return texture2D(t,v+vec2(x,y)*px).rgb;}void main(){vec3 s=(a(0.,0.)*4.+(a(-1.,0.)+a(1.,0.)+a(0.,1.)+a(0.,-1.))*2.+a(-1.,1.)+a(1.,1.)+a(-1.,-1.)+a(1.,-1.))/16.;gl_FragColor=vec4(texture2D(d,v).rgb+s*uM,1.);}');
  const L=mat({},cis+'void main(){float s=0.;for(int y=0;y<4;y++)for(int x=0;x<4;x++){vec3 c=cis(texture2D(t,v+(vec2(float(x),float(y))-1.5)*px).rgb,6.);s+=log2(max(dot(c,vec3(.2126,.7152,.0722)),.004));}gl_FragColor=vec4(s/16.,0.,0.,1.);}');
  // průměr s větší vahou uprostřed a dole (obloha nahoře by jinak ztmavila celý obraz), vyrovná se jen část rozdílu a jen v mezích
  const E=mat({tM:{value:jedna},uK:{value:1},uRef:{value:-2.2},uMez:{value:new THREE.Vector2(-.6,.75)},uDil:{value:.7},uRy:{value:new THREE.Vector2(1,1)}},`uniform sampler2D tM;uniform float uK,uRef,uDil;uniform vec2 uMez,uRy;void main(){float s=0.,w=0.;for(int y=0;y<18;y++)for(int x=0;x<32;x++){vec2 q=(vec2(float(x),float(y))+.5)/vec2(32.,18.);vec2 d=(q-vec2(.5,.45))*vec2(1.5,1.7);float k=.12+exp(-dot(d,d)*2.6);s+=texture2D(t,q).r*k;w+=k;}
s/=w;float c=clamp((uRef-s)*uDil,uMez.x,uMez.y),m=log2(max(texture2D(tM,vec2(.5)).r,.01));if(uK<1.)c=mix(m,c,c<m?uRy.x:uRy.y);gl_FragColor=vec4(exp2(c),s,0.,1.);}`);
  const q=new FullScreenQuad(J),om=output.material,U=om.uniforms;Object.assign(U,{uFilm:{value:1},tZa:{value:cerna},uZare:{value:0},tEx:{value:jedna},uZrno:{value:0},uPom:{value:1.6},uNocF:{value:0},uRoz:{value:0},uRi:{value:new THREE.Matrix4()},uRm:{value:new THREE.Matrix4()}});if(!U.tHl)U.tHl={value:null};
  // hloubku si deklarovala už noc nebo mlha: deklarace se přesune před zdejší funkce, které jsou v programu výš
  om.fragmentShader=om.fragmentShader.replace(/uniform (highp )?sampler2D tHl;/g,'').replace('varying vec2 vUv;',`varying vec2 vUv;uniform highp sampler2D tHl;uniform sampler2D tZa,tEx;uniform float uFilm,uZare,uZrno,uPom,uNocF,uRoz;uniform mat4 uRi,uRm;
vec4 pohyb(sampler2D t){vec4 z=texture2D(t,vUv);if(uRoz<=0.)return z;vec4 n=vec4(vec3(vUv,texture2D(tHl,vUv).x)*2.-1.,1.),w=uRi*n;w/=w.w;vec4 a=uRm*w;if(a.w<=0.)return z;
float r=length(w.xyz-cameraStred());vec2 d=(vUv-(a.xy/a.w*.5+.5))*uRoz*smoothstep(.7,2.4,r);float l=length(d*vec2(uPom,1.));if(l<.0007)return z;d*=min(1.,.022/l);   // vlastní tělo zůstává ostré, nejvýš 2 % výšky obrazu
float j=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))-.5;vec3 s=z.rgb;for(int i=0;i<9;i++){vec2 u=clamp(vUv+d*((float(i)+.5+j)/9.-.5),vec2(.001),vec2(.999));s+=min(texture2D(t,u).rgb,vec3(20.));}return vec4(s*.1,z.a);}
vec3 film(vec3 c){vec3 z=c;float L=dot(c,vec3(.2126,.7152,.0722)),st=1.-smoothstep(0.,.45,L),sv=smoothstep(.45,1.,L);
float g=max(0.,c.g-max(c.r,c.b));c.r+=g*.24;c.g-=g*.05;                       // zeleň trochu do olivova
c+=st*vec3(-.012,.002,.020)*(1.-.6*uNocF)*smoothstep(0.,.10,L);c*=mix(vec3(1.),vec3(1.028,1.002,.950),sv*(1.-uNocF));   // stíny do modra, světla do tepla
c=clamp(c,0.,1.);c=mix(c,c*c*(3.-2.*c),.20*(1.-.6*uNocF));c=c*.985+.008;            // filmová křivka, černá není úplně černá
L=dot(c,vec3(.2126,.7152,.0722));float s=max(c.r,max(c.g,c.b))-min(c.r,min(c.g,c.b));c=mix(vec3(L),c,1.06-.20*s);
vec2 q=(vUv-.5)*vec2(min(uPom,1.9)/1.6,1.);c*=1.-.22*smoothstep(.32,.95,length(q));
float n=fract(sin(dot(gl_FragCoord.xy+uZrno,vec2(12.9898,78.233)))*43758.5453)-.5;c+=n*.018*(1.-.7*L);return mix(z,c,uFilm);}`.replace('cameraStred()','uRs')).replace('uniform mat4 uRi,uRm;','uniform mat4 uRi,uRm;uniform vec3 uRs;').replace('gl_FragColor = texture2D( tDiffuse, vUv );','gl_FragColor = pohyb( tDiffuse );')
    .replace('// tone mapping','gl_FragColor.rgb*=texture2D(tEx,vec2(.5)).r;if(uZare>0.)gl_FragColor.rgb+=texture2D(tZa,vUv).rgb*uZare;\n// tone mapping').replace(/#ifdef SRGB_TRANSFER[\s\S]*?#endif/,'$&\nif(uFilm>.01)gl_FragColor.rgb=film(clamp(gl_FragColor.rgb,0.,1.));');U.uRs={value:new THREE.Vector3()};om.needsUpdate=true;
  const F={on:true,zare:true,expo:true,roz:0,ref:-3.2,EX,LUM,U,E,skok(){novy=true;}},puv=output.render.bind(output);let noci=0,novy=true,te=0,tp=0;const PV=new THREE.Matrix4(),M=new THREE.Matrix4(),p0=new THREE.Vector3(1e9,0,0);
  output.render=function(re,wb,rb,...x){const W=rb.width,H=rb.height,ted=performance.now(),ac=re.autoClear;U.uFilm.value=F.on?1:0;U.uPom.value=W/Math.max(1,H);re.autoClear=false;const k=(m,t,px,py,c)=>{m.uniforms.t.value=t;m.uniforms.px.value.set(px,py);q.material=m;re.setRenderTarget(c);q.render(re);};
    // oči: do tmy si zvykají pomaleji než na světlo
    if(F.expo){const dt=(ted-te)/1000;if(novy||dt>.004){const u=E.uniforms,d=Math.min(dt,.1);te=ted;u.uK.value=novy||dt>1.5?1:0;u.uRy.value.set(1-Math.exp(-d*3.2),1-Math.exp(-d*1.5));u.uRef.value=F.ref;u.tM.value=EX[ei].texture;k(L,rb.texture,1/128,1/72,LUM);k(E,LUM.texture,0,0,EX[1-ei]);ei=1-ei;novy=false;}U.tEx.value=EX[ei].texture;}else{U.tEx.value=jedna;novy=true;}
    if(F.zare&&DN.length){let w=Math.max(16,W>>1),h=Math.max(16,H>>1);if(DN[0].width!==w||DN[0].height!==h)for(let i=0;i<PAT;i++){DN[i].setSize(w,h);if(UP[i])UP[i].setSize(w,h);w=Math.max(2,w>>1);h=Math.max(2,h>>1);}
      J.uniforms.tE.value=U.tEx.value;k(J,rb.texture,1/W,1/H,DN[0]);for(let i=1;i<PAT;i++)k(Z,DN[i-1].texture,1/DN[i-1].width,1/DN[i-1].height,DN[i]);
      for(let i=PAT-2;i>=0;i--){const t=i===PAT-2?DN[PAT-1]:UP[i+1];P.uniforms.d.value=DN[i].texture;k(P,t.texture,1/t.width,1/t.height,UP[i]);}U.tZa.value=UP[0].texture;J.uniforms.uPr.value.set(1.35-.8*noci,3.4-2.2*noci);U.uZare.value=.085+.085*noci;}else U.uZare.value=0;
    re.autoClear=ac;
    // rozmazání: jen plynulý pohyb, po skoku na jiné místo nebo po zaseknutí ne
    U.uRoz.value=0;if(cam){const dt=(ted-tp)/1000;if(dt>.004){M.multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse);if(F.roz>0&&U.tHl.value&&dt<.12&&p0.distanceToSquared(cam.position)<1){U.uRoz.value=F.roz/60/dt;U.uRm.value.copy(PV);U.uRi.value.copy(M).invert();U.uRs.value.copy(cam.position);}PV.copy(M);p0.copy(cam.position);tp=ted;}}
    puv(re,wb,rb,...x);};
  F.tick=(cas,noc)=>{U.uZrno.value=cas;U.uNocF.value=noc;noci=noc;F.ref=-3.2-1.2*noc;E.uniforms.uMez.value.set(-.6+.1*noc,1.3-1.0*noc);};return F;}
