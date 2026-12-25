import {NodeIO} from '@gltf-transform/core';import {ALL_EXTENSIONS} from '@gltf-transform/extensions';import {MeshoptDecoder,MeshoptEncoder} from 'meshoptimizer';
import {meshopt,dedup,prune} from '@gltf-transform/functions';import fs from 'fs';
await MeshoptDecoder.ready;await MeshoptEncoder.ready;
const io=new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({'meshopt.decoder':MeshoptDecoder,'meshopt.encoder':MeshoptEncoder});
const files=process.argv.slice(2);let tot=0;
for(const f of files){const d=await io.read(f);await d.transform(prune({keepAttributes:true,keepLeaves:false}),meshopt({encoder:MeshoptEncoder,level:'medium'}));await io.write(f,d);tot+=fs.statSync(f).size;}
console.log('files',files.length,'bytes',tot);
