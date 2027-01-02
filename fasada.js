// Barvy a materiály fasády: přepínají se přímo v shaderu omítky, říms a plechu domu, geometrie se nemění.
// Cihlový pásek a plech na nástavbě se kreslí podle polohy v metrech, takže sedí v rozích i kolem oken.
import {VYCH} from './vychozi.js';
export const OMITKY=[['Současná',null],['Bílá','#ece9e2'],['Smetanová','#e6d9bd'],['Pískově béžová','#cdb795'],['Světle šedá','#c3c3bf'],['Šedozelená','#a3ab98'],['Terakota','#b9745a'],['Antracit','#4b4d50']];
export const NASTAVBY=[['Stejná jako dům','stejna'],['Bílá','#ece9e2'],['Světle šedá','#c3c3bf'],['Antracit','#4b4d50'],['Cihlový pásek červený','cihla#9a5140'],['Cihlový pásek šedý','cihla#8d8780'],['Plech s drážkou, šedý','plech#75797c'],['Plech s drážkou, měděný','plech#9a6648']];
export const RIMSY=[['Současné',null],['Bílé','#efede8'],['Pískovec','#c9b28c'],['Světle šedé','#b9b9b6'],['Antracit','#46484b']];
export const STRECHY=[['Současná',null],['Antracit','#3a3d41'],['Titanzinek','#8f9699'],['Měděná hnědá','#7a4a36'],['Zelená patina','#7fa08e']];
const VYB=[['omitka','Dům, 1. a 2. NP',OMITKY],['nastavba','Nástavba, 3. a 4. NP',NASTAVBY],['rimsa','Římsy a okolí oken',RIMSY],['plech','Plechová střecha',STRECHY]];
const GL=`uniform float uFaOn;uniform vec4 uFaA,uFaN;uniform float uFaM,uFaL;
float faH(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
void fasada(inout vec3 c,vec3 p,vec3 g,inout float dr,inout float ko){if(uFaOn<.5)return;float n=step(8.32,p.y)*step(.5,uFaM);vec4 t=n>.5?uFaN:uFaA;if(t.a<.5)return;float l=clamp(dot(c,vec3(.2126,.7152,.0722))/uFaL,.55,1.5);
if(n<.5||uFaM<1.5){c=t.rgb*mix(1.,l,.85);return;}
vec2 q=abs(g.x)>abs(g.z)?vec2(p.z,p.y):vec2(p.x,p.y);if(abs(g.y)>.75)q=p.xz;float w=max(length(fwidth(q)),1e-4);
if(uFaM<2.5){vec2 b=vec2(.25,.0767);float r=floor(q.y/b.y);q.x+=mod(r,2.)*.125;vec2 i=vec2(floor(q.x/b.x),r),f=(fract(q/b)-.5)*b;vec2 d=b*.5-abs(f);float m=1.-smoothstep(.0045-w*.5,.0065+w*.5,min(d.x,d.y));m=mix(m,.16,smoothstep(.02,.07,w));float h=faH(i),h2=faH(i+7.3);
c=mix(t.rgb*(.74+.5*h)*mix(vec3(1.),vec3(1.10,.97,.90),h2)*mix(1.,l,.6),vec3(.52,.50,.47),m);dr=.93;ko=0.;return;}
float x=abs(fract(q.x/.5+.5)-.5)*.5,s=1.-smoothstep(.006,.012+w,x),st=smoothstep(.006,.02,x)*(1.-smoothstep(.02,.05+w,x));c=t.rgb*(1.+.35*s-.28*st)*mix(1.,l,.2);dr=.46;ko=.35;}
`;
export function vytvorFasadu(THREE,{materialy,zmena}){
  const F={on:false,volba:{omitka:0,nastavba:0,rimsa:0,plech:0},hotovo:new Set()},vek=h=>{const c=new THREE.Color(h);return new THREE.Vector4(c.r,c.g,c.b,1);},NIC=()=>new THREE.Vector4(0,0,0,0),uOn={value:0},U={};
  for(const k of ['omitka','rimsa','plech'])U[k]={uFaOn:uOn,uFaA:{value:NIC()},uFaN:{value:NIC()},uFaM:{value:0},uFaL:{value:.6}};F.uOn=uOn;
  function jas(m){const i=m.map&&m.map.image;let l=1;if(i&&i.width)try{const c=document.createElement('canvas');c.width=c.height=16;const g=c.getContext('2d',{willReadFrequently:true});g.drawImage(i,0,0,16,16);const d=g.getImageData(0,0,16,16).data;let s=0;for(let q=0;q<d.length;q+=4)s+=.2126*Math.pow(d[q]/255,2.2)+.7152*Math.pow(d[q+1]/255,2.2)+.0722*Math.pow(d[q+2]/255,2.2);l=s/256;}catch(e){}return Math.max(.04,l*(.2126*m.color.r+.7152*m.color.g+.0722*m.color.b));}
  function navaz(){for(const m of materialy()){const k=/^(omitka|rimsa|plech)/.exec(m.name)?.[1];if(!k||F.hotovo.has(m))continue;F.hotovo.add(m);const u={...U[k],uFaL:{value:jas(m)}},prev=m.onBeforeCompile,kl=m.customProgramCacheKey;
      m.onBeforeCompile=(s,r)=>{prev.call(m,s,r);Object.assign(s.uniforms,u);s.vertexShader='varying vec3 vFaP;\n'+s.vertexShader.replace('#include <project_vertex>','#include <project_vertex>\n{vec4 fq=vec4(transformed,1.);\n#ifdef USE_BATCHING\nfq=batchingMatrix*fq;\n#endif\nvFaP=(modelMatrix*fq).xyz;}');
        s.fragmentShader='varying vec3 vFaP;\n'+GL+s.fragmentShader.replace('#include <roughnessmap_fragment>','#include <roughnessmap_fragment>\nfloat faK=-1.;{float r=roughnessFactor;fasada(diffuseColor.rgb,vFaP,normalize(cross(dFdx(vFaP),dFdy(vFaP))),r,faK);roughnessFactor=r;}').replace('#include <metalnessmap_fragment>','#include <metalnessmap_fragment>\nif(faK>=0.)metalnessFactor=faK;');};
      m.customProgramCacheKey=()=>(kl?kl.call(m):'')+'|fasada';m.needsUpdate=true;}}
  F.pouzij=()=>{const v=F.volba,o=OMITKY[v.omitka][1],n=NASTAVBY[v.nastavba][1],a=U.omitka;F.on=Object.values(v).some(x=>x);if(F.on)navaz();uOn.value=F.on?1:0;
    a.uFaA.value=o?vek(o):NIC();const [dr,b]=n==='stejna'?['',null]:n[0]==='#'?['',n]:n.split('#');a.uFaM.value=n==='stejna'?0:dr==='cihla'?2:dr==='plech'?3:1;a.uFaN.value=b?vek('#'+b.replace('#','')):NIC();
    for(const [k,L] of [['rimsa',RIMSY],['plech',STRECHY]]){const c=L[v[k]][1];U[k].uFaA.value=c?vek(c):NIC();}
    VYCH.pis('jug115_fasada',F.on?JSON.stringify(v):null);zmena();};
  F.znovu=()=>{if(F.on)navaz();};
  F.nastav=(k,i)=>{F.volba[k]=i;F.pouzij();};F.vrat=()=>{for(const k in F.volba)F.volba[k]=0;F.pouzij();};
  const nacti=q=>{for(const k in F.volba)F.volba[k]=0;try{const v=JSON.parse(q||'null');if(v)for(const [k,,L] of VYB)if(L[v[k]])F.volba[k]=v[k];}catch(e){}};nacti(VYCH.cti('jug115_fasada'));F.obnov=q=>{nacti(q);F.pouzij();};
  const vzor=c=>!c||c==='stejna'?'linear-gradient(135deg,#d9d3c5 50%,#b9b4a8 50%)':c[0]==='#'?c:c.startsWith('cihla')?`repeating-linear-gradient(0deg,#0000 0 5px,#d8d2c8 5px 6px),repeating-linear-gradient(90deg,#${c.split('#')[1]} 0 11px,#d8d2c8 11px 12px)`:`repeating-linear-gradient(90deg,#${c.split('#')[1]} 0 7px,#0005 7px 8px)`;
  F.karta=()=>VYB.map(([k,t,L])=>`<div class="faR"><b>${t}</b><span>${L[F.volba[k]][0]}</span><div>${L.map(([n,c],i)=>`<button type="button" data-fa="${k}" data-i="${i}" aria-label="${t}: ${n}" aria-pressed="${F.volba[k]===i}" style="background:${vzor(c)}"></button>`).join('')}</div></div>`).join('');
  return F;}
