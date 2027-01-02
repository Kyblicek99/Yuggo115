// Karoserie vzdálenějších aut (modely/auta_lo.glb): lak se zjednoduší z podrobných aut (auta.glb) podle tvaru i normál.
// Bez normál by velké trojúhelníky lesklého plechu vypadaly pomačkaně. Spuštění: node auta_lo.mjs /cesta/k/repozitari [podíl trojúhelníků]
import {NodeIO} from '@gltf-transform/core';import {ALL_EXTENSIONS} from '@gltf-transform/extensions';import {MeshoptDecoder,MeshoptEncoder,MeshoptSimplifier as S} from 'meshoptimizer';
const K=process.argv[2]+'/modely/',POD=+(process.argv[3]||.15);await MeshoptDecoder.ready;await MeshoptEncoder.ready;await S.ready;
const io=new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({'meshopt.decoder':MeshoptDecoder,'meshopt.encoder':MeshoptEncoder}),hi=await io.read(K+'auta.glb'),lo=await io.read(K+'auta_lo.glb');
const cesty=d=>{const M=new Map(),jdi=(n,c)=>{c+='/'+n.getName();if(n.getMesh())M.set(c,n);for(const q of n.listChildren())jdi(q,c);};for(const s of d.getRoot().listScenes())for(const n of s.listChildren())jdi(n,'');return M;};
const H=cesty(hi),L=cesty(lo),buf=lo.getRoot().listBuffers()[0];let n0=0,n1=0,chybi=0;
for(const [c,n] of L){const pl=n.getMesh().listPrimitives().filter(p=>/lak$/.test(p.getMaterial()?.getName()||''));if(!pl.length)continue;const h=H.get(c);if(!h){chybi++;console.log('chybí',c);continue;}
  // síť s více materiály: lak dostane vlastní uzel, protože podrobný model má jiné měřítko souřadnic
  let u0=n;if(n.getMesh().listPrimitives().length!==pl.length){const m=lo.createMesh(n.getMesh().getName()+'_lak');for(const p of pl){n.getMesh().removePrimitive(p);m.addPrimitive(p);}u0=lo.createNode(n.getName()+'_lak').setMesh(m);n.getParentNode().addChild(u0);}
  u0.setTranslation(h.getTranslation());u0.setRotation(h.getRotation());u0.setScale(h.getScale());
  for(const p of pl){const q=h.getMesh().listPrimitives().find(x=>x.getMaterial().getName()===p.getMaterial().getName()),A=q.getAttribute('POSITION'),N=q.getAttribute('NORMAL'),I=new Uint32Array(q.getIndices().getArray()),P=new Float32Array(A.getCount()*3),Q=new Float32Array(A.getCount()*3),e=[];
    for(let i=0;i<A.getCount();i++){P.set(A.getElement(i,e),i*3);Q.set(N.getElement(i,e),i*3);}
    // stejné body se stejným směrem plochy (do 30°) se spojí, jinak by švy spotřebovaly většinu trojúhelníků
    const sh=new Map(),re=new Uint32Array(A.getCount()),me=Math.max(...[0,1,2].map(k=>{let a=1e9,b=-1e9;for(let i=k;i<P.length;i+=3){a=Math.min(a,P[i]);b=Math.max(b,P[i]);}return b-a;}))/4e3;
    for(let i=0;i<re.length;i++){const k=[0,1,2].map(j=>Math.round(P[i*3+j]/me)).join(),l=sh.get(k)||[];let r=l.find(v=>Q[v*3]*Q[i*3]+Q[v*3+1]*Q[i*3+1]+Q[v*3+2]*Q[i*3+2]>.866);if(r===undefined){r=i;l.push(i);sh.set(k,l);}re[i]=r;}
    for(let i=0;i<I.length;i++)I[i]=re[I[i]];
    const cil=Math.max(36,Math.floor(I.length*POD*(/^\/p_superb3\//.test(c)?2:1)/3)*3),[ix,err]=S.simplifyWithAttributes(I,P,3,Q,3,[.5,.5,.5],null,cil,.05,['Prune','Permissive']);n0+=p.getIndices().getCount()/3;n1+=ix.length/3;
    const m=new Map(),u=new Uint32Array(ix.length);ix.forEach((v,i)=>{if(!m.has(v))m.set(v,m.size);u[i]=m.get(v);});
    for(const k of p.listSemantics())p.setAttribute(k,null);for(const [k,B] of [['POSITION',A],['NORMAL',N]]){const z=B.getArray(),s=B.getElementSize(),w=new z.constructor(m.size*s);for(const [v,i] of m)w.set(z.subarray(v*s,v*s+s),i*s);p.setAttribute(k,lo.createAccessor().setType(B.getType()).setArray(w).setNormalized(B.getNormalized()).setBuffer(buf));}
    p.setIndices(lo.createAccessor().setType('SCALAR').setArray(m.size>65535?u:new Uint16Array(u)).setBuffer(buf));}}
for(const a of lo.getRoot().listAccessors())if(a.listParents().every(p=>p.propertyType==='Root'))a.dispose();
console.log('lak',n0,'→',n1,'chybí',chybi);await io.write(process.argv[4]||K+'auta_lo.glb',lo);
