// Vodní prvek v záhonu u ohniště: balvan, ze kterého nahoře vyvěrá voda, stéká po stěnách a mizí v kamínkách (nádrž s čerpadlem je pod nimi).
// Tvar i povrch jsou počítané. V zimě voda neteče.
export const KAMEN={x:3.85,y:2.285,z:40.05,r:.55};
export function vytvorKamen(THREE,{klid=false,malo=false}={}){
  const grp=new THREE.Group();grp.name='vodni_kamen';grp.position.set(KAMEN.x,KAMEN.y,KAMEN.z);
  const fr=v=>v-Math.floor(v),h3=(x,y,z)=>fr(Math.sin(x*127.1+y*311.7+z*74.7)*43758.5453),sm=t=>t*t*(3-2*t);
  const n3=(x,y,z)=>{const i=Math.floor(x),j=Math.floor(y),k=Math.floor(z),a=sm(x-i),b=sm(y-j),c=sm(z-k),l=(p,q,t)=>p+(q-p)*t;let r=[];for(let e=0;e<2;e++)r.push(l(l(h3(i,j,k+e),h3(i+1,j,k+e),a),l(h3(i,j+1,k+e),h3(i+1,j+1,k+e),a),b));return l(r[0],r[1],c)*2-1;};
  // balvan: zaoblený kvádr s boulemi, nahoře zploštělý, uprostřed vyvrtaný otvor
  const telo=(o,x,y,z)=>{const q=Math.pow(Math.pow(Math.abs(x),2.5)+Math.pow(Math.abs(y),2.5)+Math.pow(Math.abs(z),2.5),-1/2.5)*(1+.15*n3(x*1.5+3,y*1.5,z*1.5)+.05*n3(x*3.7,y*3.7+5,z*3.7)+.014*n3(x*11,y*11,z*11+2));
    let X=x*q*.43,Y=y*q*.31+.14,Z=z*q*.35;X+=Y*.10;const d=Math.hypot(X-.02,Z);if(Y>.36)Y=.36+(Y-.36)*.35;if(y>0)Y-=.045*Math.exp(-d*d/.0016)+.012*Math.exp(-d*d/.012);return o.set(X,Y,Z);};
  const NU=malo?56:96,NV=malo?36:64,P=[],I=[],v=new THREE.Vector3();for(let j=0;j<=NV;j++)for(let i=0;i<NU;i++){const f=Math.pow(j/NV,.86)*Math.PI*.80,a=i/NU*Math.PI*2;telo(v,Math.sin(f)*Math.cos(a),Math.cos(f),Math.sin(f)*Math.sin(a));P.push(v.x,v.y,v.z);if(j<NV){const p=j*NU+i,q=j*NU+(i+1)%NU;I.push(p,q,p+NU,q,q+NU,p+NU);}}
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(P,3));g.setIndex(I);g.computeVertexNormals();
  const U={uCas:{value:0},uTece:{value:1}},SUM=`float kh(vec3 p){return fract(sin(dot(p,vec3(127.1,311.7,74.7)))*43758.5453);}
float kn(vec3 p){vec3 i=floor(p),f=fract(p);f*=f*(3.-2.*f);return mix(mix(mix(kh(i),kh(i+vec3(1,0,0)),f.x),mix(kh(i+vec3(0,1,0)),kh(i+vec3(1,1,0)),f.x),f.y),mix(mix(kh(i+vec3(0,0,1)),kh(i+vec3(1,0,1)),f.x),mix(kh(i+vec3(0,1,1)),kh(i+vec3(1,1,1)),f.x),f.y),f.z);}
`;
  const m=new THREE.MeshStandardMaterial({color:0xffffff,roughness:.85,metalness:0,envMapIntensity:1.1});m.name='vodni_kamen';
  m.onBeforeCompile=s=>{Object.assign(s.uniforms,U);s.vertexShader='varying vec3 vKa;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nvKa=position;');
    s.fragmentShader='varying vec3 vKa;uniform float uCas,uTece;\n'+SUM+`// tenká vrstva vody: vlnky běží od otvoru dolů po stěně
float kv(vec3 p){float d=length(p.xz-vec2(.02,0.)),l=d+max(0.,.34-p.y)*1.15,a=atan(p.z,p.x-.02);vec2 k=vec2(cos(a),sin(a));return kn(vec3(k*7.,l*16.-uCas*5.5))*.6+kn(vec3(k*17.+3.,l*30.-uCas*9.))*.4;}
`+s.fragmentShader.replace('#include <color_fragment>',`#include <color_fragment>
  float kz=kn(vKa*9.),kj=kn(vKa*150.),kk=kn(vKa*70.+7.);vec3 kc=mix(vec3(.30,.29,.275),vec3(.43,.41,.375),kz);kc=mix(kc,vec3(.62,.60,.56),smoothstep(.70,.86,kj)*.7);kc*=mix(1.,.45,smoothstep(.72,.88,kk));
  kc=mix(kc,vec3(.16,.20,.09),smoothstep(.55,.8,kn(vKa*6.+11.))*smoothstep(.16,.02,vKa.y)*.7);                       // mech u země
  float ksuch=smoothstep(.62,.74,kn(vec3(normalize(vKa.xz+1e-4)*2.3,vKa.y*2.)+4.))*smoothstep(.34,.24,vKa.y),kmok=uTece*(1.-ksuch);diffuseColor.rgb=kc*mix(1.,.50,kmok);`)
    .replace('#include <roughnessmap_fragment>','float roughnessFactor=mix(.86,.10,kmok);')
    .replace('#include <normal_fragment_maps>',`#include <normal_fragment_maps>
  {vec3 e=vec3(.004,0.,0.);float a=kv(vKa);vec3 gr=vec3(kv(vKa+e.xyy),kv(vKa+e.yxy),kv(vKa+e.yyx))-a;float b=kn(vKa*60.);vec3 gb=vec3(kn(vKa*60.+vec3(.24,0.,0.)),kn(vKa*60.+vec3(0.,.24,0.)),kn(vKa*60.+vec3(0.,0.,.24)))-b;
  float bl=smoothstep(14.,2.,length(vViewPosition));normal=normalize(normal-mat3(viewMatrix)*(gr*kmok*.85+gb*(1.-kmok*.8)*.55)*bl);}`);};
  const bal=new THREE.Mesh(g,m);bal.name='vodni_kamen';bal.castShadow=bal.receiveShadow=true;grp.add(bal);
  // vyvěrající voda: nízká chvějící se kopule nad otvorem
  
  const kr=[],kI=[],KR=10,KA=36;for(let j=0;j<=KR;j++)for(let i=0;i<KA;i++){const r=j/KR*.085,a=i/KA*Math.PI*2;kr.push(Math.cos(a)*r,0,Math.sin(a)*r);if(j<KR){const p=j*KA+i,q=j*KA+(i+1)%KA;kI.push(p,p+KA,q,q,p+KA,q+KA);}}
  const vg=new THREE.BufferGeometry();vg.setAttribute('position',new THREE.Float32BufferAttribute(kr,3));vg.setAttribute('normal',new THREE.Float32BufferAttribute(kr.map((_,i)=>i%3===1?1:0),3));vg.setIndex(kI);
  let hl=0;{let b=1e9;for(let i=0;i<P.length;i+=3){const d=Math.abs(Math.hypot(P[i]-.02,P[i+2])-.075);if(d<b&&P[i+1]>.2){b=d;hl=P[i+1];}}}
  const wm=new THREE.MeshStandardMaterial({color:0xcfe0e2,transparent:true,opacity:.42,roughness:.04,metalness:0,envMapIntensity:1.4,depthWrite:false});wm.name='voda_kamen';
  wm.onBeforeCompile=s=>{Object.assign(s.uniforms,U);s.vertexShader='uniform float uCas;\n'+SUM+`float kop(vec2 p){float r=length(p)/.085;return (1.-r*r)*(.030+.007*sin(uCas*7.3)+.005*sin(uCas*11.9+1.))+(1.-r)*.016*(kn(vec3(p*42.,uCas*3.6))-.5)-.004*r;}
`+s.vertexShader.replace('#include <beginnormal_vertex>',`float k0=kop(position.xz);vec3 objectNormal=normalize(vec3(kop(position.xz-vec2(.004,0.))-kop(position.xz+vec2(.004,0.)),.008,kop(position.xz-vec2(0.,.004))-kop(position.xz+vec2(0.,.004))));`).replace('#include <begin_vertex>','vec3 transformed=vec3(position.x,k0,position.z);');};
  const kop=new THREE.Mesh(vg,wm);kop.name='voda_kamen';kop.position.set(.02,hl,0);kop.renderOrder=3;grp.add(kop);
  // kamínky kolem, pod nimi mizí voda
  const kn=malo?170:420,sg=new THREE.SphereGeometry(1,7,5),km=new THREE.MeshStandardMaterial({color:0xffffff,roughness:.42,metalness:0,envMapIntensity:.8}),ks=new THREE.InstancedMesh(sg,km,kn),M=new THREE.Matrix4(),Q=new THREE.Quaternion(),E=new THREE.Euler(),S=new THREE.Vector3(),C=new THREE.Color();km.name='vodni_kaminky';ks.name='vodni_kaminky';
  for(let i=0;i<kn;i++){const u=h3(i,1,2),a=i*2.39996,r=.28+Math.sqrt((i+.5)/kn)*(.255+.04*h3(i,8,1)),s=.016+.026*u*u+.006*h3(i,5,3);E.set(h3(i,2,2)*.7,h3(i,3,2)*6.3,h3(i,4,2)*.7);Q.setFromEuler(E);S.set(s*(1+.5*h3(i,6,2)),s*.62,s);M.compose(v.set(Math.cos(a)*r*1.06,.004+.008*h3(i,7,2),Math.sin(a)*r),Q,S);ks.setMatrixAt(i,M);const c=.13+.34*h3(i,9,2);ks.setColorAt(i,C.setRGB(c*1.03,c,c*(.90+.1*h3(i,9,5))));}
  ks.castShadow=false;ks.receiveShadow=true;ks.raycast=()=>{};kop.raycast=()=>{};grp.add(ks);
  return {grp,bal,tece:1,tick(dt,zima,vid){grp.visible=vid;if(!vid)return;const c=zima?0:1;this.tece+=(c-this.tece)*Math.min(1,dt*1.5);U.uTece.value=this.tece;kop.visible=this.tece>.3;if(!klid)U.uCas.value=(U.uCas.value+dt*this.tece)%600;}};
}
