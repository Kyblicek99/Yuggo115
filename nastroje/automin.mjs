// čtvrtá (nejvzdálenější) úroveň zaparkovaných aut: jedna síť na model, barvy ve vrcholech, lak bílý (barvu dá prohlížeč)
// node automin.mjs auta_lo.glb auta_min.glb [cíl trojúhelníků]
import {NodeIO,Document} from '@gltf-transform/core';import {ALL_EXTENSIONS} from '@gltf-transform/extensions';import {MeshoptDecoder,MeshoptSimplifier} from 'meshoptimizer';
await MeshoptDecoder.ready;await MeshoptSimplifier.ready;const [A,B,T='420']=process.argv.slice(2);
const io=new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({'meshopt.decoder':MeshoptDecoder});
const d=await io.read(A),o=new Document(),buf=o.createBuffer(),sc=o.createScene();const mat=o.createMaterial('auto_dal').setRoughnessFactor(.45).setMetallicFactor(.1);
for(const nm of ['p_octavia','p_combi','p_superb','p_superb3']){const root=d.getRoot().listNodes().find(n=>n.getName()===nm);if(!root)continue;const P=[],C=[],I=[];
  root.traverse(n=>{const m=n.getMesh();if(!m)return;const M=n.getWorldMatrix();for(const p of m.listPrimitives()){const mn=p.getMaterial().getName();if(mn==='p_int')continue;const a=p.getAttribute('POSITION'),ix=p.getIndices(),b=P.length/3,v=[0,0,0];
    const c=mn==='p_lak'?[1,1,1]:mn==='p_kov'?[.35,.35,.36]:mn==='p_sklo'?[.035,.04,.045]:[.02,.02,.02];
    for(let i=0;i<a.getCount();i++){a.getElement(i,v);for(let k=0;k<3;k++)P.push(M[k]*v[0]+M[4+k]*v[1]+M[8+k]*v[2]+M[12+k]);C.push(...c);}
    for(let i=0;i<ix.getCount();i++)I.push(b+ix.getScalar(i));}});
  const pos=Float32Array.from(P),idx=Uint32Array.from(I),byc=new Map();let out=[];
  // každou barvu zvlášť, aby okna a kola nezmizely v laku
  for(let t=0;t<idx.length;t+=3){const k=C[idx[t]*3];(byc.get(k)||byc.set(k,[]).get(k)).push(idx[t],idx[t+1],idx[t+2]);}
  for(const [k,a] of byc){const share=k===1?.55:k<.03?.2:k<.04?.2:.05;const [r]=MeshoptSimplifier.simplifySloppy(Uint32Array.from(a),pos,3,null,Math.floor(+T*share)*3,.2);out.push(...r);}
  const fp=[],fn=[],fc=[];for(let t=0;t<out.length;t+=3){const q=[0,1,2].map(j=>[P[out[t+j]*3],P[out[t+j]*3+1],P[out[t+j]*3+2]]);const u=q[1].map((x,i)=>x-q[0][i]),w=q[2].map((x,i)=>x-q[0][i]);const n=[u[1]*w[2]-u[2]*w[1],u[2]*w[0]-u[0]*w[2],u[0]*w[1]-u[1]*w[0]],l=Math.hypot(...n);if(l<1e-9)continue;for(let j=0;j<3;j++){fp.push(...q[j]);fn.push(...n.map(x=>x/l));fc.push(C[out[t+j]*3],C[out[t+j]*3+1],C[out[t+j]*3+2]);}}
  const ac=(a,t)=>o.createAccessor().setType(t).setArray(Float32Array.from(a)).setBuffer(buf);
  const pr=o.createPrimitive().setAttribute('POSITION',ac(fp,'VEC3')).setAttribute('NORMAL',ac(fn,'VEC3')).setAttribute('COLOR_0',ac(fc,'VEC3')).setMaterial(mat);sc.addChild(o.createNode(nm).setMesh(o.createMesh(nm).addPrimitive(pr)));console.log(nm,idx.length/3,'->',fp.length/9);}
await io.write(B,o);
