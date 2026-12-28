// Počasí: déšť a bouřka. Kapky, dopady na zem a blesky; mokré povrchy a kaluže kreslí sezona.js přes uniformu uDst.
// Kam neprší, říká stejná výšková mapa shora jako u sněhu (pod střechou, balkonem ani v garáži kapky nejsou).
export function vytvorPocasi(THREE,{scene,sz,mobil=false,klid=false,hrom,zmena}){
  const P={typ:null,m:0,mokro:0,blesk:0,grp:new THREE.Group()},U=sz.uni,D=U.uDst.value;P.grp.name='pocasi';P.grp.visible=false;scene.add(P.grp);
  const pu={uT:{value:0},uV:{value:new THREE.Vector3(0,-8.5,0)},uK:{value:0},uB:{value:new THREE.Color(1,1,1)}};let sd=91;const rnd=()=>{sd=(sd*16807)%2147483647;return sd/2147483647;};
  const TOP='uniform vec4 uSzO;uniform vec2 uSzY;uniform highp sampler2D tSzV;vec2 szUv(vec2 p){return (p-uSzO.xy)*uSzO.z;}float szIn(vec2 q){vec2 e=min(q,1.-q);return step(.002,min(e.x,e.y));}float szTop(vec2 q){return uSzY.x-texture2D(tSzV,vec2(q.x,1.-q.y)).r*uSzY.y;}\n';
  let kapky=null,dopady=null,klikata=null;
  const ctverec=N=>{const g=new THREE.InstancedBufferGeometry(),a=new Float32Array(N*4);for(let i=0;i<N*4;i++)a[i]=rnd();g.setAttribute('position',new THREE.Float32BufferAttribute([-1,0,0,1,0,0,1,1,0,-1,1,0],3));g.setIndex([0,1,2,0,2,3]);g.setAttribute('aR',new THREE.InstancedBufferAttribute(a,4));g.instanceCount=N;return g;};
  const pridej=(g,vs,fs,jm)=>{const o=new THREE.Mesh(g,new THREE.ShaderMaterial({transparent:true,depthWrite:false,side:THREE.DoubleSide,uniforms:{...pu,uSzO:U.uSzO,uSzY:U.uSzY,tSzV:U.tSzV},vertexShader:TOP+vs,fragmentShader:fs}));o.name=jm;o.frustumCulled=false;o.raycast=()=>{};o.userData.lo=true;o.renderOrder=4;P.grp.add(o);return o;};
  function vyrob(){const N=mobil?2600:15000,M=mobil?260:1500;
    kapky=pridej(ctverec(N),`attribute vec4 aR;uniform float uK;uniform vec3 uV;uniform float uT;varying float vA;varying vec2 vQ;
void main(){float vr=aR.w<.45?1.:aR.w<.78?2.2:4.6;vec3 K=vec3(9.,9.,9.)*vr;float r=fract(aR.w*31.7);vec3 V=uV*(.88+.24*r);vec3 p=cameraPosition+mod(aR.xyz*K+V*uT-cameraPosition,K)-K*.5;
float d=distance(p,cameraPosition),L=.13+.10*r;vec3 s=normalize(V),b=normalize(cross(s,normalize(p-cameraPosition)))*(.0011+.00055*d);vQ=vec2(position.x,position.y);
vec2 q=szUv(p.xz);float t=szIn(q)>.5?szTop(q):-99.;vec3 e=abs(p-cameraPosition)/(K*.5);vA=uK*step(fract(aR.w*7.31),.35+.65*uK)*smoothstep(.35,1.,d)*(1.-smoothstep(.7,1.,max(e.x,max(e.y,e.z))))*(.30+.10*r)/(1.+d*.022);
vec3 w=p-s*L*(1.-position.y)+b*position.x;if(p.y<t+.02)vA=0.;gl_Position=vA<.004?vec4(2.,2.,2.,1.):projectionMatrix*viewMatrix*vec4(w,1.);}`,
      `uniform vec3 uB;varying float vA;varying vec2 vQ;void main(){float a=vA*(1.-vQ.x*vQ.x)*smoothstep(0.,.25,vQ.y)*(1.-smoothstep(.7,1.,vQ.y));gl_FragColor=vec4(uB,a);}`,'pocasi_kapky');
    // dopad kapky: krátká korunka z několika drobných kapiček
    dopady=pridej(ctverec(M),`attribute vec4 aR;uniform float uK,uT;varying float vA,vF;varying vec2 vQ;
void main(){float B=${mobil?'9.':'16.'},t=uT*(2.6+aR.w)+aR.z*17.,k=floor(t),f=fract(t);vec2 h=fract(sin(vec2(k*12.99+aR.x*78.2,k*39.35+aR.y*11.1))*43758.5),c=cameraPosition.xz,p=c+mod(h*B-c,B)-B*.5,q=szUv(p);float y=szTop(q);vec3 o=vec3(p.x,y+.004,p.y);
float d=distance(o,cameraPosition);vF=f;vQ=vec2(position.x,position.y);vA=uK*szIn(q)*(1.-smoothstep(B*.3,B*.5,distance(p,c)))*smoothstep(.4,.9,d)*(1.-f)*.55;float sx=.012+.030*f+.0006*d,sy=.040*sin(f*2.6)+.004;
vec3 r=normalize(vec3(viewMatrix[0][0],viewMatrix[1][0],viewMatrix[2][0]));vec3 w=o+r*position.x*sx+vec3(0.,position.y*sy,0.);gl_Position=vA<.004?vec4(2.,2.,2.,1.):projectionMatrix*viewMatrix*vec4(w,1.);}`,
      `uniform vec3 uB;varying float vA,vF;varying vec2 vQ;void main(){float v=vQ.y,s=abs(vQ.x),o=1.-smoothstep(.10,.34,abs(s-(.25+.6*v)));o*=.55+.45*step(.5,fract(s*3.7+v*2.3));gl_FragColor=vec4(uB,vA*o*(1.-v*.55));if(gl_FragColor.a<.01)discard;}`,'pocasi_dopady');
    klikata=new THREE.Mesh(new THREE.BufferGeometry(),new THREE.MeshBasicMaterial({color:0xdfe6ff,transparent:true,fog:false,side:THREE.DoubleSide,depthWrite:false}));klikata.name='pocasi_blesk';klikata.frustumCulled=false;klikata.raycast=()=>{};klikata.visible=false;klikata.userData.lo=true;P.grp.add(klikata);}
  // klikatý blesk: pás stále tenčích úseků od mraků k obzoru, dvě větve
  function novyBlesk(cam){const a=Math.random()*6.283,R=700+Math.random()*500,p=[],I=[],sm=new THREE.Vector3(-Math.sin(a),0,Math.cos(a));const vetev=(x,y,s,n,dl,sklon)=>{for(let i=0;i<=n;i++){const w=s*(1-i/n*.6),b=p.length/3;for(const z of [-w,w])p.push(cam.position.x+Math.cos(a)*R+sm.x*(x+z),y,cam.position.z+Math.sin(a)*R+sm.z*(x+z));if(i<n)I.push(b,b+1,b+2,b+1,b+3,b+2);if(dl&&i&&i%5===0)vetev(x,y,s*.45,6,0,(Math.random()-.5)*30);x+=(Math.random()-.5)*34+sklon;y-=(dl||14)*(.6+.8*Math.random());}};
    vetev(0,330,2.1,16,24,(Math.random()-.5)*10);klikata.geometry.dispose();const g=klikata.geometry=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(p,3));g.setIndex(I);return R;}
  let dalsi=5,zab=9;
  P.prsi=()=>!!P.typ;P.nastav=t=>{P.typ=t;dalsi=2.5+Math.random()*4;if(t&&!kapky)vyrob();zmena(t);};
  // pov = počasí se smí ukazovat (ne ve studii stínu a ve fotorealistickém režimu)
  P.tick=(dt,{pov,smer,vitr,jas,cam})=>{const c=P.typ&&pov?P.typ==='bourka'?1:.62:0,k=klid||P.hned?1:Math.min(1,dt*1.4);P.m+=(c-P.m)*k;if(Math.abs(P.m-c)<.004)P.m=c;
    const cm=c?1:0;P.mokro=!pov||P.hned?cm:Math.max(0,Math.min(1,P.mokro+(cm?dt/5:-dt/14)));D.set(P.mokro,P.m,(D.z+(klid?0:dt))%600,P.typ==='bourka'?1:.8);P.blesk=0;P.grp.visible=P.m>.01;if(!P.grp.visible)return;
    pu.uT.value=klid?0:D.z;pu.uV.value.set(smer.x*vitr*2.6,-8.5,smer.y*vitr*2.6);pu.uK.value=P.m;pu.uB.value.copy(jas).multiplyScalar(.9).addScalar(.02);dopady.visible=!klid;
    if(P.typ==='bourka'&&P.m>.7){zab+=dt;if((dalsi-=dt)<0){dalsi=9+Math.random()*17;zab=0;const R=novyBlesk(cam);P.vid=Math.random()<.7;if(hrom)hrom(R);}
      if(!klid&&zab<.9)P.blesk=(Math.exp(-zab*9)+.55*Math.exp(-Math.abs(zab-.28)*16))*(P.vid?1:.7);}
    klikata.visible=P.blesk>.12&&P.vid;klikata.material.opacity=Math.min(1,P.blesk*1.3);};
  return P;}
