// Interiér domu: na webu ani v repozitáři není. Majitel si vlastní soubor (GLB) otevře z disku a prohlížeč si ho uloží
// jen u sebe (IndexedDB). Nikam se neposílá, ani v hlášeních chyb.
// Soubor pozná podle značky jug115_interier v extras scény. Z extras čte i otvory (dveře, které jdou otevřít),
// místa pro pohledy a světla, takže tady o vnitřku domu nic není.
const DB='jug115_soubory',ST='soubory',KL='interier';
const db=()=>new Promise((ok,ne)=>{const r=indexedDB.open(DB,1);r.onupgradeneeded=()=>r.result.createObjectStore(ST);r.onsuccess=()=>ok(r.result);r.onerror=()=>ne(r.error);});
const akce=async(m,f)=>{const d=await db();try{return await new Promise((ok,ne)=>{const t=d.transaction(ST,m),q=f(t.objectStore(ST));t.oncomplete=()=>ok(q.result);t.onerror=t.onabort=()=>ne(t.error);});}finally{d.close();}};
export const ulozeny=()=>akce('readonly',s=>s.get(KL)),uloz=b=>akce('readwrite',s=>s.put(b,KL)),smaz=()=>akce('readwrite',s=>s.delete(KL));
const cislo=a=>Array.isArray(a)&&a.every(Number.isFinite);

export function vytvorInterier(THREE,{parse,uni,jenDen,lampy}){
  const pokoj={value:new THREE.Color(1,1,1)},I={pokoj:pokoj.value,obj:null,data:null,otevreno:true,box:new THREE.Box3()};
  // otvory: v těchto kvádrech se nekreslí dům (vrata, dveře) a dá se jimi projít
  // uvnitř nesvítí obloha ze všech stran: místo ní je rovnoměrné světlo pokoje, přímé slunce oknem zůstává
  function svit(m,zrcadlo){m.onBeforeCompile=s=>{s.uniforms.uPokoj=pokoj;s.fragmentShader='uniform vec3 uPokoj;\n'+s.fragmentShader.replace('#include <opaque_fragment>',`{vec3 w=inverseTransformDirection(normal,viewMatrix);float k=.80+.20*abs(w.z)-.10*max(-w.y,0.)+.06*max(w.y,0.);
outgoingLight=reflectedLight.directDiffuse+reflectedLight.directSpecular+totalEmissiveRadiance+reflectedLight.indirectSpecular*${zrcadlo?'.9':'.3'}+diffuseColor.rgb*uPokoj*k;}\n#include <opaque_fragment>`);};m.customProgramCacheKey=()=>'pokoj'+(zrcadlo?1:0);}
  const otvory=()=>{const L=I.data&&I.obj.visible&&I.otevreno?I.data.otevrit:[];uni.uOtN.value=L.length;L.forEach((b,i)=>{uni.uOtA.value[i].set(b[0],b[1],b[2]);uni.uOtB.value[i].set(b[3],b[4],b[5]);});};
  I.otvory=otvory;
  // zevnitř se stěny domu z veřejného modelu nekreslí, nahradí je stejné stěny ze souboru (materiály dup_*)
  I.zevnitr=on=>{if(on===I.byl)return;I.byl=on;uni.uVnN.value=on&&I.data.vnitrek?1:0;if(I.data)I.obj.children.forEach(m=>{if(m.material.name.startsWith('dup_'))m.visible=on;});};
  I.vOtvoru=(x,y,z)=>!!I.data&&I.otevreno&&I.data.otevrit.some(b=>x>b[0]&&x<b[3]&&y>b[1]&&y<b[4]&&z>b[2]&&z<b[5]);
  I.uvnitr=p=>!!I.data&&I.box.containsPoint(p);
  I.odeber=()=>{if(!I.obj)return null;const o=I.obj;o.traverse(m=>{if(m.isMesh){m.geometry.dispose();m.material.map?.dispose();m.material.dispose();}});for(let i=lampy.length;i--;)if(lampy[i].vnitrni)lampy.splice(i,1);I.obj=I.data=null;uni.uOtN.value=uni.uVnN.value=0;I.byl=null;return o;};
  I.nacti=async buf=>{let g;try{g=await parse(buf);}catch(e){throw new Error('Tohle není 3D model, který umím otevřít.');}
    const x=g.scene.userData||{};if(!x.jug115_interier)throw new Error('V souboru není interiér tohoto domu.');
    const D={vnitrek:cislo(x.vnitrek)&&x.vnitrek.length===6?x.vnitrek:null,otevrit:(x.otevrit||[]).filter(b=>cislo(b)&&b.length===6).slice(0,4),pohledy:(x.pohledy||[]).filter(p=>cislo(p[1])&&cislo(p[2])).slice(0,12),svetla:(x.svetla||[]).filter(cislo).slice(0,60)};
    const grp=new THREE.Group(),L=[];g.scene.updateMatrixWorld(true);g.scene.traverse(o=>{if(o.isMesh)L.push(o);});
    for(const o of L){o.matrix.copy(o.matrixWorld);o.matrixAutoUpdate=false;const m=o.material;m.side=THREE.DoubleSide;o.receiveShadow=true;o.castShadow=!/^dup_/.test(m.name)&&/omitka|strop|podlaha|dlazba|sklep|schod|kasmir|drevo/.test(m.name);
      svit(m,/zrcadlo/.test(m.name));if(m.map)m.map.anisotropy=4;
      if(/svetlo/.test(m.name)){m.emissive.copy(m.color);m.emissiveIntensity=.9;}
      grp.add(o);}
    grp.name='interier';I.obj=grp;I.data=D;I.box.setFromObject(grp);I.box.expandByScalar(.05);
    for(const [a,b,c] of D.svetla)lampy.push({p:new THREE.Vector3(a,b,c),R:5.5,c:[1,.80,.58],dolu:0,k:1,vnitrni:true});
    if(D.vnitrek){uni.uVnA.value.fromArray(D.vnitrek);uni.uVnB.value.fromArray(D.vnitrek,3);}I.byl=null;I.zevnitr(false);otvory();return grp;};
  return I;}
