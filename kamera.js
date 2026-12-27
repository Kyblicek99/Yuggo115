// Projekce při chůzi. Obyčejná perspektiva při širokém výhledu zmenší střed obrazu a roztáhne okraje, dům pak působí jako model.
// Panini (válcová) projekce nechá stejně široký výhled, svislice zůstanou svislé a střed je při 90° o pětinu větší.
// Scéna se kreslí běžnou kamerou, převod proběhne až ve výstupním shaderu; T = tangens poloviny vodorovného úhlu, d = síla převodu 0 až 1.
export function vytvorKameru(THREE,{output,composer,cam}){
  const U={uPn:{value:new THREE.Vector4(0,1,1,1)},uPnR:{value:new THREE.Vector2(1,1)}},K={d:0,uni:U};
  // obrazovka -1..1 -> obraz kamery -1..1 (stejný výpočet jako v shaderu, používá ho klikání)
  K.zpet=v=>{const d=K.d;if(d<=0)return v;const [,T,A,xe]=U.uPn.value.toArray(),x=v.x*xe,y=v.y*xe/A,k=x*x/((d+1)*(d+1)),c=(-k*d+Math.sqrt(Math.max(0,k*k*d*d-(k+1)*(k*d*d-1))))/(k+1),s=(d+1)/(d+c)*c;v.set(x/s/T,y/s*A/T);return v;};
  // kolikrát je střed obrazu větší než u obyčejné perspektivy se stejně širokým výhledem
  K.zvetseni=()=>{const q=U.uPn.value;return q.y/q.w;};
  K.tick=(dt,zap)=>{const c=zap?1:0;U.uPnR.value.set(composer.renderTarget1.width,composer.renderTarget1.height);if(K.d!==c)K.d=c>K.d?Math.min(1,K.d+dt/.6):Math.max(0,K.d-dt/.6);
    const e=K.d*K.d*(3-2*K.d),A=cam.aspect,T=Math.tan(cam.fov*Math.PI/360)*A,co=1/Math.sqrt(1+T*T);K.dd=e;U.uPn.value.set(e,T,A,(e+1)/(e+co)*T*co);};
  const zp=K.zpet;K.zpet=v=>{const d=K.d;K.d=K.dd||0;zp(v);K.d=d;return v;};
  const m=output.material;Object.assign(m.uniforms,U);
  // vše, co se čte z obrazu (barva, hloubka pro lampy, paprsky, záře), musí číst ze stejného převedeného místa pU; jen ztmavení rohů patří k obrazovce
  const ZN='#ROHY#',ROHY='(vUv-.5)*vec2(min(uPom',DEK='varying vec2 vUv;';let f=m.fragmentShader;
  if(!f.includes('texture2D( tDiffuse, vUv )')||!f.includes(DEK)||!f.includes('void main() {')){console.warn('Kamera: výstupní shader má jinou podobu, projekce se nepoužije');K.tick=()=>{};return K;}
  f=f.replace('texture2D( tDiffuse, vUv )','pnBarva()').replace(DEK,'#DEK#').replace(ROHY,ZN).replace(/\bvUv\b/g,'pU').replace(ZN,ROHY).replace('#DEK#',DEK+'vec2 pU;').replace('void main() {',`uniform vec4 uPn;uniform vec2 uPnR;
vec2 pnUv(vec2 uv){float d=uPn.x;if(d<=0.)return uv;vec2 p=(uv*2.-1.)*vec2(uPn.w,uPn.w/uPn.z);float k=p.x*p.x/((d+1.)*(d+1.));float c=(-k*d+sqrt(max(0.,k*k*d*d-(k+1.)*(k*d*d-1.))))/(k+1.);float s=(d+1.)/(d+c)*c;return vec2(p.x/s,p.y/s*uPn.z)/uPn.y*.5+.5;}
vec3 pnT(vec2 q){vec3 c=max(texture2D(tDiffuse,q).rgb,0.);return c/(1.+max(c.r,max(c.g,c.b)));}
// zvětšený střed se čte Catmullovým-Romovým filtrem, ať zůstane ostrý
vec4 pnBarva(){if(uPn.x<=0.)return texture2D(tDiffuse,vUv);vec2 r=uPnR,p=pU*r,a=floor(p-.5)+.5,f=p-a;
  vec2 w0=f*(-.5+f*(1.-.5*f)),w1=1.+f*f*(-2.5+1.5*f),w2=f*(.5+f*(2.-1.5*f)),w3=f*f*(-.5+.5*f),w=w1+w2,b=(a+w2/w)/r,l=(a-1.)/r,h=(a+2.)/r;
  vec3 v=pnT(b)*w.x*w.y+pnT(vec2(l.x,b.y))*w0.x*w.y+pnT(vec2(h.x,b.y))*w3.x*w.y+pnT(vec2(b.x,l.y))*w.x*w0.y+pnT(vec2(b.x,h.y))*w.x*w3.y;
  v/=w.x*w.y+w0.x*w.y+w3.x*w.y+w.x*w0.y+w.x*w3.y;v=clamp(v,0.,.9995);return vec4(v/(1.-max(v.r,max(v.g,v.b))),1.);}
void main() {pU=pnUv(vUv);`);
  m.fragmentShader=f;m.needsUpdate=true;
  return K;}
