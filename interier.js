// Interiér domu z modely/interier.glb (vyrábí zdroje/interier/). Značku, dveře (kreslí je dvere.js)
// a místa pro pohledy čte z extras scény.
try{indexedDB.deleteDatabase('jug115_soubory');}catch(e){}   // do verze 1.0.17 byl interiér soukromý soubor uložený v prohlížeči
const cislo=a=>Array.isArray(a)&&a.every(Number.isFinite);

export function vytvorInterier(THREE,{parse,uni,povrch,dvere}){
  const I={obj:null,data:null,box:new THREE.Box3()};
  // spočítané světlo domu (zdroje/interier/svetlo.py): x = den, y = lampy v místnostech bez oken, z = ostatní lampy; w = na jaké světlo je zvyklé oko (lx)
  const prazdna=()=>{const t=new THREE.Data3DTexture(new Uint8Array([90,128,128,128]),1,1,1);t.needsUpdate=true;return t;},S={uSv0:{value:prazdna()},uSv1:{value:prazdna()},uSv2:{value:prazdna()},uSvA:{value:new THREE.Vector3()},uSvR:{value:new THREE.Vector3(1,1,1)},uSvK:{value:.2},uSvZ:{value:-9},uSvV:{value:new THREE.Vector4(1,1,0,230)}};I.svetlo=S;const SVIT=[];
  I.nactiSvetlo=async buf=>{const u=new Uint8Array(await new Response(new Blob([buf]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()),n=new DataView(u.buffer).getUint32(0,true),h=JSON.parse(new TextDecoder().decode(u.subarray(4,4+n))),[a,b,c]=h.n,L=a*b*c*4;
    for(let i=0;i<3;i++){const t=new THREE.Data3DTexture(u.slice(4+n+i*L,4+n+(i+1)*L),a,b,c);t.format=THREE.RGBAFormat;t.type=THREE.UnsignedByteType;t.minFilter=t.magFilter=THREE.LinearFilter;t.unpackAlignment=1;t.needsUpdate=true;S['uSv'+i].value.dispose();S['uSv'+i].value=t;}
    S.uSvA.value.fromArray(h.a);S.uSvR.value.set(1/(a*h.k),1/(b*h.k),1/(c*h.k));S.uSvK.value=h.k;};
  I.nastavSvetlo=(den,vecer,oko)=>{S.uSvV.value.set(den,vecer>=0?1:0,Math.max(0,vecer),oko);for(const [m,druh,b] of SVIT)m.emissiveIntensity=b*(druh==='s'?(vecer>=0?1:0):Math.max(0,vecer));};
  // otvory: v těchto kvádrech se nekreslí dům (vrata, dveře) a dá se jimi projít
  // uvnitř nesvítí obloha ze všech stran: místo ní je rovnoměrné světlo pokoje, přímé slunce oknem zůstává
  function svit(m,zrcadlo){m.onBeforeCompile=s=>{Object.assign(s.uniforms,S);s.vertexShader='varying vec3 vPw;\n'+s.vertexShader.replace('#include <project_vertex>','#include <project_vertex>\nvPw=(modelMatrix*vec4(transformed,1.)).xyz;');
    s.fragmentShader=`varying vec3 vPw;uniform highp sampler3D uSv0,uSv1,uSv2;uniform vec3 uSvA,uSvR;uniform float uSvK,uSvZ;uniform vec4 uSvV;
float svE(highp sampler3D t,vec3 q,vec3 n){vec4 s=texture(t,q);float e=s.r*s.r;e*=e*20000.;return e*max(1.+2.*dot(s.gba*2.-1.,n),.06);}
`+s.fragmentShader.replace('#include <opaque_fragment>',`${/omitka|strop|sklep/.test(m.name)?'if(vPw.z<uSvZ)discard;':''}{vec3 gn=normalize(cross(dFdx(vPw),dFdy(vPw)));if(dot(gn,cameraPosition-vPw)<0.)gn=-gn;vec3 w=inverseTransformDirection(normal,viewMatrix);vec3 q=(vPw+gn*uSvK*1.25-uSvA)*uSvR;
vec3 E=vec3(0.);if(uSvV.x>.002)E+=vec3(.97,.99,1.)*uSvV.x*svE(uSv0,q,w);if(uSvV.y>.002)E+=vec3(1.05,1.,.90)*uSvV.y*svE(uSv1,q,w);if(uSvV.z>.002)E+=vec3(1.16,.98,.74)*uSvV.z*svE(uSv2,q,w);
float l=max(dot(E,vec3(.2126,.7152,.0722)),.01);E*=1.35/(l+uSvV.w);
outgoingLight=reflectedLight.directDiffuse+reflectedLight.directSpecular+totalEmissiveRadiance+reflectedLight.indirectSpecular*min(l*1.35/(l+uSvV.w)*${zrcadlo?'1.6':'.55'}+${zrcadlo?'.08':'0.'},1.)+diffuseColor.rgb*E;}\n#include <opaque_fragment>`);};m.customProgramCacheKey=()=>'pokoj4'+(zrcadlo?1:0)+(/omitka|strop|sklep/.test(m.name)?'z':'');}
  // zevnitř se stěny domu z veřejného modelu nekreslí, nahradí je stejné stěny ze souboru (materiály dup_*); zvenku to v místnosti za otevřenými dveřmi zařídí dvere.js
  I.zevnitr=on=>{if(on===I.byl)return;I.byl=on;dvere.jeUvnitr(on);S.uSvZ.value=on?-9:-.31;uni.uVnN.value=on&&I.data.vnitrek?1:0;};
  I.uvnitr=p=>!!I.data&&p.x>.05&&p.x<8.6&&p.y>-.6&&p.y<14.4&&p.z>(p.y>11.35?.42:-.42)&&p.z<8.86;   // jen mezi zdmi, balkon a zahrada u domu jsou venku (#170)
  I.nacti=async buf=>{let g;try{g=await parse(buf);}catch(e){throw new Error('Tohle není 3D model, který umím otevřít.');}
    const x=g.scene.userData||{};if(!x.jug115_interier)throw new Error('V souboru není interiér tohoto domu.');
    const D={vnitrek:cislo(x.vnitrek)&&x.vnitrek.length===6?x.vnitrek:null,dvere:x.dvere||[],pohledy:(x.pohledy||[]).filter(p=>cislo(p[1])&&cislo(p[2])).slice(0,12)};
    const grp=new THREE.Group(),L=[],DV=[];g.scene.updateMatrixWorld(true);g.scene.traverse(o=>{if(o.isMesh)L.push(o);});
    for(const o of L){o.matrix.copy(o.matrixWorld);o.matrixAutoUpdate=false;const m=o.material;m.side=THREE.DoubleSide;o.geometry.setAttribute('aVnitrni',new THREE.BufferAttribute(new Uint8Array(o.geometry.attributes.position.count).fill(1),1));o.receiveShadow=true;o.castShadow=!/^dup_/.test(m.name)&&/omitka|strop|podlaha|dlazba|sklep|stena|lino$|dub|zelene|kremove|travertin|obklad|kasmir|kuchyn|drevo/.test(m.name);
      svit(m,/zrcadlo/.test(m.name));if(m.map)m.map.anisotropy=4;else if(povrch)povrch(m);
      if(m.name==='int_sklo'){m.depthWrite=false;m.envMapIntensity=.5;}
      if(/svetlo|stinidlo/.test(m.name)&&!m.userData.sv){m.userData.sv=1;m.emissive.copy(m.color);SVIT.push([m,/_s$/.test(m.name)?'s':'v',/stinidlo/.test(m.name)?.8:1.5]);}
      if(/^d[vp]\d+~/.test(o.name)){DV.push(o);continue;}grp.add(o);}
    grp.name='interier';I.obj=grp;I.data=D;I.box.setFromObject(grp);I.box.expandByScalar(.05);
    dvere.nacti(D.dvere,DV);grp.add(dvere.grp);
    if(D.vnitrek){uni.uVnA.value.fromArray(D.vnitrek);uni.uVnB.value.fromArray(D.vnitrek,3);}I.byl=null;I.zevnitr(false);return grp;};
  return I;}
