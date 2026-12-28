// Televize v obýváku: zapne se, když si člověk sedne nebo lehne na pohovku, a po vstání zhasne.
// Obraz se počítá tady (klidná krajina u jezera, která se pomalu mění), žádný cizí pořad.
// Obrazovka zároveň slabě svítí do místnosti (uTv* v interier.js).
export function vytvorTv(THREE,{svetlo,klid=false}){
  const m=new THREE.ShaderMaterial({uniforms:{t:{value:20},z:{value:0},p:{value:1.77}},vertexShader:'varying vec2 v;void main(){v=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
    fragmentShader:`varying vec2 v;uniform float t,z,p;
float h(vec2 q){return fract(sin(dot(q,vec2(127.1,311.7)))*43758.5453);}
float n(vec2 q){vec2 i=floor(q),f=fract(q);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+1.),f.x),f.y);}
float f(vec2 q){float s=0.,a=.5;for(int i=0;i<5;i++){s+=a*n(q);q=q*2.03+7.1;a*=.5;}return s;}
vec3 krajina(vec2 u,float c){float x=(u.x-.5)*p,d=.5+.5*cos(c),k=t*.012;vec3 dole=mix(vec3(1.,.62,.36),vec3(.80,.88,.95),d),nah=mix(vec3(.20,.30,.52),vec3(.22,.46,.80),d);
  float y=u.y,hl=.36;bool vo=y<hl;float yy=vo?hl+(hl-y)*1.15+(n(vec2(x*9.,y*120.-t*.8))-.5)*.030*smoothstep(0.,.3,hl-y):y;
  vec3 o=mix(dole,nah,pow(clamp((yy-hl)/.62,0.,1.),.7));vec2 s=vec2(.26,.50+.10*d);float r=length(vec2(x,yy)-s);o+=vec3(1.,.72,.42)*(exp(-r*r*900.)*1.6+exp(-r*4.)*.42);
  float m=smoothstep(.46,.78,f(vec2(x*2.1+k,yy*5.5-k*.3)))*smoothstep(hl+.06,hl+.30,yy);o=mix(o,mix(vec3(1.,.78,.66),vec3(1.),d),m*.72);
  for(int i=0;i<4;i++){float j=float(i),vh=hl+.235-.062*j+(.15-.028*j)*(f(vec2(x*(1.3+j*.75)+j*9.3+31.3+k*(.05+.1*j),j*3.7))-.5)*1.7;vec3 b=mix(mix(vec3(.55,.52,.62),vec3(.50,.63,.76),d),mix(vec3(.08,.10,.11),vec3(.09,.20,.13),d),(j+.4)/3.6);
    if(i==3)vh+=.030*n(vec2(x*46.,2.))*n(vec2(x*13.,5.));o=mix(o,b*(1.+.22*(f(vec2(x*18.,yy*30.+j))-.5)),smoothstep(.0035,-.0035,yy-vh));}
  if(vo){o=mix(o,vec3(.05,.12,.16),.26+.22*(hl-y)/hl);o+=vec3(1.,.8,.55)*pow(n(vec2(x*26.,y*210.-t*1.4)),14.)*.8*exp(-abs(x-s.x)*5.);}
  float tr=smoothstep(.010,-.004,y-.030-.085*pow(n(vec2(x*120.+70.+sin(t*.7+x*5.)*.35,1.)),3.)-.05*n(vec2(x*4.,8.)));return mix(o,vec3(.035,.055,.030),tr);}
void main(){if(z<.004){gl_FragColor=vec4(.0035,.0035,.004,1.);return;}vec2 u=v;float e=1.-pow(1.-clamp(z*1.6,0.,1.),3.);
  float a=t*.02,c=floor(a)*2.4,g=smoothstep(.86,1.,fract(a));vec2 w=(u-.5)*(.96-.03*sin(t*.05))+.5;vec3 o=krajina(w,c);if(g>0.)o=mix(o,krajina(w,c+2.4),g);
  o=pow(max(o,0.),vec3(1.65))*1.05*e*smoothstep(.0,.05,min(u.y,1.-u.y)+(z-.25)*.8);gl_FragColor=vec4(max(o,vec3(.0035)),1.);}`});
  const o=new THREE.Mesh(new THREE.PlaneGeometry(1,1),m);o.name='tv_obraz';o.visible=false;o.castShadow=false;let ma=false;
  return {obj:o,zap:false,m,
    nastav(q){if(!Array.isArray(q)||q.length!==5||!q.every(Number.isFinite))return;const [x0,y0,x1,y1,z]=q;o.position.set((x0+x1)/2,(y0+y1)/2,z);o.rotation.y=Math.PI;o.scale.set(x1-x0,y1-y0,1);m.uniforms.p.value=(x1-x0)/(y1-y0);svetlo.uTvP.value.copy(o.position);o.visible=true;ma=true;},
    // okolí = na jaké světlo je zvyklé oko: ve dne televize místnost skoro neovlivní, večer ano
    tick(dt,on){if(!ma)return;this.zap=on;const u=m.uniforms;u.z.value=Math.min(1,Math.max(0,u.z.value+(on?dt/.8:-dt/.25)));if(on&&!klid)u.t.value+=dt;const s=u.z.value*(.85+.15*Math.sin(u.t.value*.23));svetlo.uTvB.value.set(.80*s,.86*s,s).multiplyScalar(26);}};}
