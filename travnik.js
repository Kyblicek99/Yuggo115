// 3D trávník v zahradě: směs VV-3/2 (Agrostis), tedy jen kostřava červená a drsnolistá.
// Jemná jehlicovitá stébla, tmavě zelený stejnoměrný porost, posekaný na 3–4 cm. Dál od kamery stébla plynule zmizí v textuře.
// divoka = nesečená tráva na veřejné zeleni v ulici: trsy 5–15 cm, širší ohnuté listy, sem tam suchá stébla s klasem, vidět je z větší dálky.
// Plocha a výška se berou ze sítí trávníku v modelu, takže tráva končí přesně na okraji.
import {prosvit} from './grafika.js';
export function vytvorTravnik(THREE,site,{mobil=false,vitr=null,krok=.03,tri=null,divoka=false}={}){
  // ---- maska plochy: výška povrchu a příznak trávníku po 3 cm ----
  const T=krok,box=new THREE.Box3();const TR=[];const a=new THREE.Vector3(),b=new THREE.Vector3(),c=new THREE.Vector3(),n=new THREE.Vector3();
  for(const o of site){o.updateWorldMatrix(true,false);const P=o.geometry.attributes.position,I=o.geometry.index,m=I?I.count:P.count;for(let i=0;i<m;i+=3){const g=k=>I?I.getX(i+k):i+k;a.fromBufferAttribute(P,g(0)).applyMatrix4(o.matrixWorld);b.fromBufferAttribute(P,g(1)).applyMatrix4(o.matrixWorld);c.fromBufferAttribute(P,g(2)).applyMatrix4(o.matrixWorld);
      n.subVectors(b,a).cross(c.clone().sub(a));const l=n.length();if(l<1e-9||Math.abs(n.y)/l<.6)continue;TR.push([a.x,a.y,a.z,b.x,b.y,b.z,c.x,c.y,c.z]);box.expandByPoint(a);box.expandByPoint(b);box.expandByPoint(c);}}
  if(tri)for(let i=0;i<tri.length;i+=9){const t=Array.from(tri.subarray(i,i+9),v=>v*.002);TR.push(t);for(let k=0;k<9;k+=3)box.expandByPoint(a.fromArray(t,k));}
  if(!TR.length)return null;
  const x0=box.min.x-.1,z0=box.min.z-.1,W=Math.ceil((box.max.x-x0+.1)/T),H=Math.ceil((box.max.z-z0+.1)/T),D=new Float32Array(W*H*4);
  for(const [ax,ay,az,bx,by,bz,cx,cy,cz] of TR){const d=(bz-cz)*(ax-cx)+(cx-bx)*(az-cz);if(Math.abs(d)<1e-10)continue;
    const i0=Math.max(0,Math.floor((Math.min(ax,bx,cx)-x0)/T-.5)),i1=Math.min(W-1,Math.ceil((Math.max(ax,bx,cx)-x0)/T)),j0=Math.max(0,Math.floor((Math.min(az,bz,cz)-z0)/T-.5)),j1=Math.min(H-1,Math.ceil((Math.max(az,bz,cz)-z0)/T));
    for(let j=j0;j<=j1;j++)for(let i=i0;i<=i1;i++){const x=x0+(i+.5)*T,z=z0+(j+.5)*T,u=((bz-cz)*(x-cx)+(cx-bx)*(z-cz))/d,v=((cz-az)*(x-cx)+(ax-cx)*(z-cz))/d,w=1-u-v;if(u<-1e-4||v<-1e-4||w<-1e-4)continue;const y=u*ay+v*by+w*cy,k=(j*W+i)*4;if(!D[k+1]||y>D[k]){D[k]=y;D[k+1]=1;}}}
  const mask=new THREE.DataTexture(D,W,H,THREE.RGBAFormat,THREE.FloatType);mask.minFilter=mask.magFilter=THREE.NearestFilter;mask.needsUpdate=true;
  // ---- čtverce trávníku ----
  const S=.5,nx=Math.ceil(W*T/S),nz=Math.ceil(H*T/S),CE=[],q=Math.round(S/T);   // tri = trojúhelníky z modely/trava_ulice.bin místo sítí
  for(let j=0;j<nz;j++)for(let i=0;i<nx;i++){let s=0,y=0;for(let v=0;v<=q;v+=2)for(let u=0;u<=q;u+=2){const X=Math.min(W-1,Math.floor(i*S/T)+u),Z=Math.min(H-1,Math.floor(j*S/T)+v),k=(Z*W+X)*4;if(D[k+1]){s++;y+=D[k];}}if(s)CE.push([x0+i*S,y/s,z0+j*S,(Math.sin(i*127.1+j*311.7)*43758.5453%1+1)%1]);}
  // ---- jedno stéblo: near = ohnuté (3 trojúhelníky), far = jeden trojúhelník ----
  const uni={uMask:{value:mask},uO:{value:new THREE.Vector2(x0,z0)},uS:{value:new THREE.Vector2(1/(W*T),1/(H*T))}};
  const ring=(N,near,r0,r1,r2,r3,max)=>{let sd=near?7:91;const rnd=()=>{sd=(sd*16807)%2147483647;return sd/2147483647;};
    const B=[],V=[],I=[];const L=near?[[-1,0],[1,0],[-.8,.55],[.8,.55],[0,1]]:[[-1,0],[1,0],[0,1]];const g0=Math.ceil(Math.sqrt(N));let k=0;
    for(let i=0;i<N;i++){const u=((i%g0)+rnd())/g0*S,v=(Math.floor(i/g0)+rnd())/g0*S,az=rnd()*6.2832,r=rnd();for(const [s,t] of L){B.push(u,v,az,r);V.push(s,t);}
      if(near)I.push(k,k+1,k+2,k+2,k+1,k+3,k+2,k+3,k+4);else I.push(k,k+1,k+2);k+=L.length;}
    const g=new THREE.InstancedBufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(new Float32Array(k*3),3));g.setAttribute('aB',new THREE.Float32BufferAttribute(B,4));g.setAttribute('aV',new THREE.Float32BufferAttribute(V,2));g.setIndex(I);
    const A=new THREE.InstancedBufferAttribute(new Float32Array(max*3),3);A.setUsage(THREE.DynamicDrawUsage);g.setAttribute('aP',A);g.instanceCount=0;g.boundingSphere=new THREE.Sphere(new THREE.Vector3(),1e4);
    const m=new THREE.MeshStandardMaterial({color:0xffffff,roughness:.78,metalness:0,side:THREE.DoubleSide,envMapIntensity:.8});m.name='travnik_vv32';const uR={value:new THREE.Vector4(r0,r1,r2,r3)};
    m.onBeforeCompile=s=>{Object.assign(s.uniforms,uni,{uR},vitr?vitr.uni:{});
      s.vertexShader=`attribute vec4 aB;attribute vec2 aV;attribute vec3 aP;uniform sampler2D uMask;uniform vec2 uO,uS;uniform vec4 uR;varying vec3 vT;
${vitr?vitr.glsl:''}float gH(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
float gN(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(gH(i),gH(i+vec2(1,0)),f.x),mix(gH(i+vec2(0,1)),gH(i+vec2(1,1)),f.x),f.y);}
`+s.vertexShader.replace('#include <beginnormal_vertex>',`vec2 gc=aB.xy;if(aP.z>.75)gc=vec2(${S}-gc.y,gc.x);else if(aP.z>.5)gc=${S}-gc;else if(aP.z>.25)gc=vec2(gc.y,${S}-gc.x);
vec2 gw=aP.xy+gc;vec4 gM=texture2D(uMask,(gw-uO)*uS);vec3 g0=vec3(gw.x,gM.r,gw.y);vec3 gv=cameraPosition-g0;float gd=length(gv),g1=fract(aB.w*7.13+aP.z*3.7),g2=fract(aB.w*23.7+aP.z);
float gf=gM.g*smoothstep(uR.x,uR.y,gd)*(1.-smoothstep(uR.z,uR.w,gd));${divoka?'float gk=gN(gw*1.3+3.1)*.6+gN(gw*4.7)*.4,gz=step(.972,g1);float gh=mix((.045+.05*g1)*(.55+1.1*gk),.15+.09*g2,gz)*gf,':'float gh=(.026+.017*g1)*gf,'}ga=aB.z+aP.z*40.,gl=${divoka?'.35+.95*g2':'.25+.75*g2'};vec2 gd2=vec2(cos(ga),sin(ga));
vec3 gs=normalize(vec3(gv.z,0.,-gv.x)+1e-5);float gb=aV.y;vec3 gp=g0+vec3(0.,gh*gb*(1.-.18*gl*gb),0.)+vec3(gd2.x,0.,gd2.y)*gh*gl*gb*gb+gs*aV.x*(${divoka?'(gz>.5?.0007+(gb>.5?.0012:0.):.0013+.0011*g2)+.00050*gd':'.00042+.00046*gd'})*smoothstep(.02,.45,gf);
${vitr?'{float gq=vPoryv(gw)*uVsila;gp.xz+=uVsmer*gh*gb*gb*gq*(.22+.16*sin(uVcas*5.+g1*30.+gw.x*3.));}':''}
vec3 objectNormal=normalize(vec3(gd2.x*.45*gl*gb,1.,gd2.y*.45*gl*gb)+normalize(gv)*.12);
float gn=gN(gw*1.7)*.6+gN(gw*6.)*.4;vec3 gt=${divoka?'mix(vec3(.088,.150,.036),vec3(.128,.196,.058),g2)':'mix(vec3(.082,.150,.040),vec3(.105,.182,.074),step(.7,g2))'};gt*=.78+.5*gn;gt=mix(gt,vec3(.36,.31,.14),${divoka?'max(gz*.9,step(.9,g2)*.35)':'step(.965,g1)*.75'});vT=gt*mix(mix(1.,.34,gf),1.28,pow(gb,.8));`)
        .replace('#include <begin_vertex>','vec3 transformed=gp;');
      s.uniforms.uDen=vitr?vitr.uni.uDen:{value:1};s.fragmentShader='varying vec3 vT;uniform float uDen;\n'+s.fragmentShader.replace('#include <color_fragment>','diffuseColor.rgb*=vT;').replace('#include <opaque_fragment>','outgoingLight+=diffuseColor.rgb*.07*uDen;\n#include <opaque_fragment>');prosvit(s,{sila:.5});};
    m.customProgramCacheKey=()=>'travnik'+(near?1:0)+(divoka?'d':'');
    const o=new THREE.Mesh(g,m);o.name='travnik3d';o.frustumCulled=false;o.receiveShadow=true;o.castShadow=false;o.matrixAutoUpdate=false;o.raycast=()=>{};o.userData.lo=true;return {o,g,A,max,near:r0-S,far:r3+S};};
  const R=mobil?[ring(420,true,-2,-1,1.8,2.6,60),ring(210,false,1.8,2.6,4.2,7,260)]:divoka?[ring(760,true,-2,-1,4.4,6,300),ring(300,false,4.4,6,16,26,1500)]:[ring(1500,true,-2,-1,3,4.4,140),ring(640,false,3,4.4,9,15,900)];
  const grp=new THREE.Group();grp.name='travnik';R.forEach(r=>grp.add(r.o));
  const F=new THREE.Frustum(),M=new THREE.Matrix4(),sp=new THREE.Sphere(new THREE.Vector3(),S*.75),L=new THREE.Matrix4();
  // každý snímek jen vybere čtverce v dosahu a v záběru
  const Z={grp,maska:uni,plocha:CE.length*S*S,vyska(x,z){const i=Math.floor((x-x0)/T),j=Math.floor((z-z0)/T),k=(j*W+i)*4;return i>=0&&j>=0&&i<W&&j<H&&D[k+1]?D[k]:null;},tick(cam){if(L.equals(M.multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse)))return;L.copy(M);F.setFromProjectionMatrix(M);const p=cam.position,far=R[1].far,n=[0,0];
    if(p.x>x0-far&&p.x<x0+W*T+far&&p.z>z0-far&&p.z<z0+H*T+far)for(const e of CE){const dx=e[0]+S/2-p.x,dy=e[1]-p.y,dz=e[2]+S/2-p.z,d=Math.sqrt(dx*dx+dy*dy+dz*dz);if(d>far+S)continue;sp.center.set(e[0]+S/2,e[1],e[2]+S/2);if(!F.intersectsSphere(sp))continue;
      for(let i=0;i<2;i++){const r=R[i];if(d<r.near-S||d>r.far||n[i]>=r.max)continue;const k=n[i]++*3;r.A.array[k]=e[0];r.A.array[k+1]=e[2];r.A.array[k+2]=e[3];}}
    R.forEach((r,i)=>{r.g.instanceCount=n[i];r.o.visible=n[i]>0;if(n[i]){r.A.clearUpdateRanges();r.A.addUpdateRange(0,n[i]*3);r.A.needsUpdate=true;}});},stav:()=>R.map(r=>r.g.instanceCount*r.g.index.count/3)};
  return Z;}
