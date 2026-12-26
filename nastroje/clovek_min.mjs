// zabalí postavu ze zdroje/scripts/clovek.py pro prohlížeč: node clovek_min.mjs vstup.glb modely/clovek.glb
import {NodeIO} from '@gltf-transform/core';import {ALL_EXTENSIONS} from '@gltf-transform/extensions';import {meshopt} from '@gltf-transform/functions';import {MeshoptEncoder,MeshoptDecoder} from 'meshoptimizer';
await MeshoptEncoder.ready;await MeshoptDecoder.ready;const [A,B]=process.argv.slice(2);
const io=new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({'meshopt.encoder':MeshoptEncoder,'meshopt.decoder':MeshoptDecoder});
const d=await io.read(A);await d.transform(meshopt({encoder:MeshoptEncoder,level:'high',quantizePosition:14}));await io.write(B,d);
