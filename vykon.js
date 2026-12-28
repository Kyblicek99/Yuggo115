// Výkon: levnější podklad pro stíny v koutech, jednodušší postavy v dálce, matice počítané jednou za snímek.
// three.js r170 se u sloučených sítí ptá na colorTexture, ta se ale jmenuje _colorsTexture: bez tohoto se při každém kreslení znovu skládal klíč programu
export function opravSloucene(THREE){if(!('colorTexture' in THREE.BatchedMesh.prototype))Object.defineProperty(THREE.BatchedMesh.prototype,'colorTexture',{get(){return this._colorsTexture;}});}
// ---- podklad pro stíny v koutech (GTAO): jen okolí kamery a jen věci větší než pár obrazových bodů ----
// Kreslí se vlastní kamerou s krátkým dohledem, takže vzdálená část města vůbec nepřijde na řadu. Stín v koutě široký 90 cm by na ní stejně nebyl vidět.
export function podkladAO(THREE,{gtao,scene,cam,dohled=95}){
  const K=new THREE.PerspectiveCamera(),N=gtao.normalMaterial,V=new Map(),S=[],H=[],sp=new THREE.Sphere(),p=new THREE.Vector3();K.matrixAutoUpdate=K.matrixWorldAutoUpdate=false;gtao.camera=K;
  // jeden materiál pro každý druh sítě: three.js by jinak při každém střídání znovu skládal klíč programu
  const mat=o=>{const g=o.geometry,k=(o.isBatchedMesh?1:0)|(o.isInstancedMesh?2:0)|(o.isSkinnedMesh?4:0)|(o.isInstancedMesh&&o.instanceColor?8:0)|(o.isBatchedMesh&&o._colorsTexture?16:0)|(g.morphAttributes.position?32:0);let m=V.get(k);if(!m){m=N.clone();m.blending=N.blending;m.side=N.side;m.onBeforeCompile=N.onBeforeCompile;V.set(k,m);}return m;};
  const A={V,sklo:false},nejde=m=>(m.alphaTest>0||m.transparent)&&!(A.sklo&&m.name==='sklo');   // zvenku se sklo oken počítá jako plocha, jinak se do místnosti za ním otisknou kouty zadní fasády (#269)
  function projdi(o){if(!o.visible)return;if(o.userData.bezAO){o.visible=false;H.push(o);return;}if(o.isSprite||o.isPoints||o.isLine){if(o.material){o.visible=false;H.push(o);return;}}
    else if(o.isMesh){const m=o.material;let pryc=!m||(Array.isArray(m)?m.some(nejde):nejde(m))||/^travnik|^kocka|vlasy|^zahon_.*_(lo|md)$/.test(o.name||'');
      if(!pryc&&o.frustumCulled&&!o.isSkinnedMesh){if(o.isInstancedMesh||o.isBatchedMesh){if(o.boundingSphere)sp.copy(o.boundingSphere);else sp.radius=-1;}else{const g=o.geometry;if(!g.boundingSphere)g.computeBoundingSphere();sp.copy(g.boundingSphere);}
        if(sp.radius>0){sp.applyMatrix4(o.matrixWorld);const d=sp.center.distanceTo(p)-sp.radius;if(d>dohled||!o.isInstancedMesh&&!o.isBatchedMesh&&d>4&&sp.radius<d*.012)pryc=true;}}
      if(pryc){o.visible=false;H.push(o);return;}S.push(o,m);o.material=mat(o);}
    const c=o.children;for(let i=0;i<c.length;i++)projdi(c[i]);}
  gtao.overrideVisibility=()=>{K.fov=cam.fov;K.aspect=cam.aspect;K.zoom=cam.zoom;K.near=cam.near;K.far=Math.min(cam.far,dohled);if(cam.view)K.view={...cam.view};else K.view=null;K.layers.mask=cam.layers.mask;K.updateProjectionMatrix();K.matrixWorld.copy(cam.matrixWorld);K.matrixWorldInverse.copy(cam.matrixWorldInverse);p.setFromMatrixPosition(cam.matrixWorld);S.length=H.length=0;projdi(scene);};
  gtao.restoreVisibility=()=>{for(const o of H)o.visible=true;for(let i=0;i<S.length;i+=2)S[i].material=S[i+1];S.length=H.length=0;};
  const cl=new THREE.Color();gtao.renderOverride=(r,_,rt,barva,alfa)=>{r.getClearColor(cl);const a=r.getClearAlpha(),ac=r.autoClear,bg=scene.background;scene.background=null;   // obloha je v three.js krabice kolem kamery, nesmí se počítat jako plocha
    r.setRenderTarget(rt);r.autoClear=false;r.setClearColor(barva);r.setClearAlpha(alfa);r.clear();r.render(scene,K);r.autoClear=ac;r.setClearColor(cl);r.setClearAlpha(a);scene.background=bg;};
  // na konci dohledu stíny v koutech plynule zmizí
  const g=gtao.gtaoMaterial;g.fragmentShader=g.fragmentShader.replace('gl_FragColor = FRAGMENT_OUTPUT;',`ao=mix(ao,1.,smoothstep(${(dohled*.62).toFixed(1)},${(dohled*.97).toFixed(1)},-viewPos.z));\ngl_FragColor = FRAGMENT_OUTPUT;`);g.needsUpdate=true;
  return A;}

// ---- jednodušší postavy: kratší seznamy trojúhelníků nad stejnými vrcholy (modely/postavy_lod.bin, zdroje/scripts/lod_postavy.mjs) ----
export function vytvorLod(THREE){
  let M=null;const otisk=a=>{let h=2166136261;for(let i=0;i<a.length;i+=7){h^=a[i];h=Math.imul(h,16777619);}return (h>>>0).toString(36)+'_'+a.length;};
  // všechny úrovně jedné geometrie; vrcholy, kosti a barvy sdílejí
  function urovne(g){const U=g.userData;if(U.lod)return U.lod;const G=U.lod=[g],L=M&&g.index&&M.get(otisk(g.index.array));if(L)for(const ix of L){const n=new THREE.BufferGeometry();for(const k in g.attributes)n.setAttribute(k,g.attributes[k]);n.setIndex(new THREE.BufferAttribute(ix,1));n.boundingBox=g.boundingBox;n.boundingSphere=g.boundingSphere;n.userData.lod=G;G.push(n);}return G;}
  return {nacti(u){const n=new DataView(u.buffer,u.byteOffset).getUint32(0,true),H=JSON.parse(new TextDecoder().decode(u.subarray(4,4+n))),D=u.buffer.slice(u.byteOffset+4+n,u.byteOffset+u.length);M=M||new Map();for(const [k,L] of H)M.set(k,L.map(([o,c,b])=>b===4?new Uint32Array(D,o,c):new Uint16Array(D,o,c)));},
    // síť, která nejede v dávkách: připraví úrovně dřív, než si strom pro paprsky přeskládá trojúhelníky; paprsky dál trefují plný tvar
    pripoj(o){if(!M||!o.geometry.index||!M.has(otisk(o.geometry.index.array)))return false;const G=urovne(o.geometry),r=o.raycast;if(G.length<2)return false;o.userData.lod=1;o.raycast=function(a,b){const g=this.geometry;this.geometry=G[0];r.call(this,a,b);this.geometry=g;};return true;},
    // úroveň 0 = plná, 1 = pětina, 2 = dvacetina trojúhelníků
    nastav(o,n){const G=M?urovne(o.geometry):null;if(!G)return;const g=G[Math.min(n,G.length-1)];if(o.geometry!==g)o.geometry=g;},podleDalky:(d,k=1)=>!M||d<7*k?0:d<26*k?1:2,je:()=>!!M};}

// ---- matice se během jednoho snímku spočítají jednou, ne při každém z jeho kreslení ----
export function jednouZaSnimek(scene){const u=scene.updateMatrixWorld;let on=false,hot=false;scene.updateMatrixWorld=function(f){if(on&&hot&&!f)return;u.call(this,f);hot=true;};
  return {zacni(){on=true;hot=false;},znovu(){hot=false;},konec(){on=false;}};}
// skryté části (interiér zvenku, vypnuté vrstvy) se do matic vůbec nepočítají, dopočítají se při zapnutí
export function spiSkryte(o){const u=o.updateMatrixWorld;let spal=false,byl=false;o.updateMatrixWorld=function(f){if(!this.visible&&byl){spal=true;return;}byl=true;if(spal){spal=false;f=true;}u.call(this,f);};}
