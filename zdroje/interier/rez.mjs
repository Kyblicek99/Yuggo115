// úseky stěn ve výšce řezu z modelu domu a interiéru, vstup pro rez.py: node rez.mjs dum.glb interier.glb rez.json
import {NodeIO} from '@gltf-transform/core';import {ALL_EXTENSIONS} from '@gltf-transform/extensions';import {MeshoptDecoder} from 'meshoptimizer';import fs from 'fs';
const [dum,inte,ven]=process.argv.slice(2);await MeshoptDecoder.ready;const io=new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({'meshopt.decoder':MeshoptDecoder});
const Y={S:1.25,A:3.65,B:6.75,C:10.2,D:13.05},R=Object.fromEntries(Object.keys(Y).map(k=>[k,{}]));
for(const f of [dum,inte]){const d=await io.read(f);for(const n of d.getRoot().listNodes()){const m=n.getMesh();if(!m||/^d[vp]\d+~/.test(n.getName()))continue;const M=n.getWorldMatrix();for(const p of m.listPrimitives()){const mt=p.getMaterial().getName();if(/tráva|trava|mulc|kacirek|zabradli|sklo|zaluzie|zaclona|zeleň|zelen$/.test(mt))continue;const q=p.getAttribute('POSITION'),I=p.getIndices(),W=[];
 for(let i=0;i<q.getCount();i++){const e=q.getElement(i,[]);W.push([0,1,2].map(r=>M[r]*e[0]+M[4+r]*e[1]+M[8+r]*e[2]+M[12+r]));}
 for(const [k,y] of Object.entries(Y))for(let i=0;i<I.getCount();i+=3){const T=[0,1,2].map(j=>W[I.getScalar(i+j)]),P=[];for(let j=0;j<3;j++){const a=T[j],b=T[(j+1)%3];if((a[1]>y)!==(b[1]>y)){const t=(y-a[1])/(b[1]-a[1]);P.push(a[0]+(b[0]-a[0])*t,a[2]+(b[2]-a[2])*t);}}if(P.length===4)(R[k][mt]||=[]).push(...P.map(v=>+v.toFixed(3)));}}}}
fs.writeFileSync(ven,JSON.stringify({Y,R}));for(const k in R)console.log(k,Object.entries(R[k]).map(([m,v])=>m+' '+v.length/4).join(', '));
