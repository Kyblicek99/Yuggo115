import {NodeIO} from '@gltf-transform/core';import {ALL_EXTENSIONS} from '@gltf-transform/extensions';import {MeshoptDecoder,MeshoptEncoder,MeshoptSimplifier} from 'meshoptimizer';
import {prune,dequantize,weld,compactPrimitive} from '@gltf-transform/functions';
await MeshoptDecoder.ready;await MeshoptEncoder.ready;await MeshoptSimplifier.ready;
const io=new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({'meshopt.decoder':MeshoptDecoder,'meshopt.encoder':MeshoptEncoder});
const d=await io.read(process.argv[2]);const R=d.getRoot();
await d.transform(dequantize());
const sc=R.listScenes()[0];
// hero kept: its far version is used when the camera is away from the house
await d.transform(prune(),weld());
let a=0,b=0;
for(const m of R.listMeshes())for(const p of m.listPrimitives()){const I=p.getIndices();if(!I)continue;const P=p.getAttribute('POSITION');
  const idx=Uint32Array.from(I.getArray()),pos=new Float32Array(P.getCount()*3);const v=[0,0,0];for(let i=0;i<P.getCount();i++){P.getElement(i,v);pos.set(v,i*3);}
  const tgt=Math.max(3,Math.floor(idx.length*0.02/3)*3);let [ix]=MeshoptSimplifier.simplify(idx,pos,3,tgt,0.01,[]);
  if(ix.length>tgt*1.5)ix=MeshoptSimplifier.simplifySloppy(idx,pos,3,null,tgt,0.03)[0];
  a+=idx.length/3;b+=ix.length/3;I.setArray(ix.length?ix:Uint32Array.from([0,0,0]));compactPrimitive(p);}
await d.transform(prune());
const {meshopt}=await import('@gltf-transform/functions');await d.transform(meshopt({encoder:MeshoptEncoder,level:'medium'}));
await io.write(process.argv[3],d);console.log('tris',a,'->',b);
