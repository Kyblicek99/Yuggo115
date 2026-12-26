// Vítr: společný pohyb květin, trávy a listí. Všechno se řídí stejnými poryvy, které zahradou postupují po směru větru.
// Posunuje se až hotová poloha na obrazovce (po project_vertex). Stíny se proto počítají z klidové polohy a neblikají.
export function vytvorVitr(THREE){
  const uni={uDen:{value:1},uVcas:{value:0},uVsila:{value:0},uVsmer:{value:new THREE.Vector2(.94,.34)}};
  const glsl=`uniform float uVcas,uVsila;uniform vec2 uVsmer;
float vH(vec2 p){p=fract(p*vec2(.1031,.1030));p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.x);}
float vN(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(vH(i),vH(i+vec2(1.,0.)),f.x),mix(vH(i+vec2(0.,1.)),vH(i+vec2(1.,1.)),f.x),f.y);}
float vPoryv(vec2 p){vec2 q=p-uVsmer*uVcas*2.6;float a=vN(q*.16+7.)*.65+vN(q*.43)*.35;return .22+1.05*smoothstep(.30,.78,a);}
`;
  // rostlina: pata b, výška vrcholu nad patou h. Ohýbá se s výškou, tenké konce se navíc chvějí
  const kvet=glsl+`vec3 vKvet(vec3 b,vec3 w){float h=max(w.y-b.y,0.);float r=vH(floor(b.xz*37.)+.5),g=vPoryv(b.xz);
  float o=h*min(h*1.15,1.)*uVsila;float k=sin(uVcas*(1.9+1.3*r)+r*40.+b.x*1.7)*.55+sin(uVcas*(3.7+r)+r*17.)*.2;
  vec2 d=uVsmer*(.16*g+.10*g*k)+vec2(-uVsmer.y,uVsmer.x)*.055*g*sin(uVcas*(1.5+r)+r*23.);d*=o;
  d+=vec2(sin(uVcas*6.3+w.x*41.+w.y*23.),cos(uVcas*5.7+w.z*39.+w.y*19.))*.0045*g*uVsila*smoothstep(.04,.35,h);
  return vec3(d.x,-dot(d,d)/(2.*max(h,.05)),d.y);}
`;
  // listí stromů a keřů: větve se vlní zvolna, listy drobně
  const list=glsl+`vec3 vList(vec3 w){float g=vPoryv(w.xz*.6)*uVsila,t=uVcas;vec3 q=w*vec3(.55,.8,.55);
  vec3 a=vec3(sin(t*1.25+q.x+q.y*1.3),.45*sin(t*1.05+q.z*1.4+q.x),cos(t*1.4+q.z+q.y*.9))*.030;
  a+=vec3(sin(t*4.1+w.y*5.+w.z*3.),.8*sin(t*4.9+w.x*5.3),cos(t*4.5+w.x*4.1+w.y*3.7))*.010;a.xz+=uVsmer*.045*g;return a*g;}
`;
  const po=(v,k)=>v.replace('#include <project_vertex>','#include <project_vertex>\n'+k);
  const pohni=`mvPosition.xyz+=(viewMatrix*vec4(vD,0.)).xyz;gl_Position=projectionMatrix*mvPosition;`;
  return {uni,glsl,
    kvetina(s){Object.assign(s.uniforms,uni);s.vertexShader=kvet+po(s.vertexShader,`#ifdef USE_INSTANCING
{mat4 vM=modelMatrix*instanceMatrix;vec3 vD=vKvet(vM[3].xyz,(vM*vec4(transformed,1.)).xyz);${pohni}}
#endif`);},
    // průchod pro zastínění v koutech kreslí vše jedním materiálem: květiny pozná podle značky v matici (viz ZNACKA)
    normaly(s){Object.assign(s.uniforms,uni);s.vertexShader=kvet+po(s.vertexShader,`#ifdef USE_INSTANCING
if(instanceMatrix[0][3]>5e-7){mat4 vM=modelMatrix*instanceMatrix;vec3 vD=vKvet(vM[3].xyz,(vM*vec4(transformed,1.)).xyz);${pohni}}
#endif`);},
    listi(s){Object.assign(s.uniforms,uni);s.vertexShader=list+po(s.vertexShader,`{vec4 vP=vec4(transformed,1.);
#ifdef USE_BATCHING
vP=batchingMatrix*vP;
#endif
#ifdef USE_INSTANCING
vP=instanceMatrix*vP;
#endif
vec3 vD=vList((modelMatrix*vP).xyz);${pohni}}`);},
    tick(dt,sila){uni.uVcas.value=(uni.uVcas.value+dt)%3600;const a=uni.uVsila;a.value+=(sila-a.value)*Math.min(1,dt*1.5);}};}
export const ZNACKA=1e-6;   // neviditelná značka v matici instance: „toto je květina“
