// remove triangles of the far building set that lie on a surface of the near set (duplicate buildings -> z-fighting)
import {NodeIO} from '@gltf-transform/core';import {ALL_EXTENSIONS} from '@gltf-transform/extensions';import {MeshoptDecoder} from 'meshoptimizer';import {prune} from '@gltf-transform/functions';
await MeshoptDecoder.ready;const io=new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({'meshopt.decoder':MeshoptDecoder});
const [src,dst,nearRe,farRe]=process.argv.slice(2);const d=await io.read(src);const NR=new RegExp(nearRe||'^budovy_near'),FR=new RegExp(farRe||'^budovy_far');
const C=5,grid=new Map();const near=[];
function tris(n,cb){const m=n.getMesh();if(!m)return;const M=n.getWorldMatrix();for(const p of m.listPrimitives()){const P=p.getAttribute('POSITION'),I=p.getIndices();const nT=I?I.getCount()/3:P.getCount()/3;
  const w=i=>{const v=P.getElement(i,[]);return [M[0]*v[0]+M[4]*v[1]+M[8]*v[2]+M[12],M[1]*v[0]+M[5]*v[1]+M[9]*v[2]+M[13],M[2]*v[0]+M[6]*v[1]+M[10]*v[2]+M[14]];};
  for(let t=0;t<nT;t++){const ia=I?I.getScalar(3*t):3*t,ib=I?I.getScalar(3*t+1):3*t+1,ic=I?I.getScalar(3*t+2):3*t+2;cb(p,t,w(ia),w(ib),w(ic));}}}
const nrm=(a,b,c)=>{const u=[b[0]-a[0],b[1]-a[1],b[2]-a[2]],v=[c[0]-a[0],c[1]-a[1],c[2]-a[2]];const n=[u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]];const L=Math.hypot(...n);return L<1e-9?null:[n[0]/L,n[1]/L,n[2]/L,L/2];};
for(const n of d.getRoot().listNodes())if(NR.test(n.getName()))tris(n,(p,t,a,b,c)=>{const N=nrm(a,b,c);if(!N)return;const T={a,b,c,N};const i=near.push(T)-1;
  const x0=Math.floor(Math.min(a[0],b[0],c[0])/C),x1=Math.floor(Math.max(a[0],b[0],c[0])/C),z0=Math.floor(Math.min(a[2],b[2],c[2])/C),z1=Math.floor(Math.max(a[2],b[2],c[2])/C);
  for(let x=x0;x<=x1;x++)for(let z=z0;z<=z1;z++){const k=x+'_'+z;if(!grid.has(k))grid.set(k,[]);grid.get(k).push(i);}});
function covered(P,N){const k=Math.floor(P[0]/C)+'_'+Math.floor(P[2]/C);for(const i of grid.get(k)||[]){const T=near[i];if(Math.abs(T.N[0]*N[0]+T.N[1]*N[1]+T.N[2]*N[2])<0.98)continue;
  const dd=(P[0]-T.a[0])*T.N[0]+(P[1]-T.a[1])*T.N[1]+(P[2]-T.a[2])*T.N[2];if(Math.abs(dd)>0.06)continue;
  const q=[P[0]-dd*T.N[0],P[1]-dd*T.N[1],P[2]-dd*T.N[2]];const s=(a,b)=>{const u=[b[0]-a[0],b[1]-a[1],b[2]-a[2]],v=[q[0]-a[0],q[1]-a[1],q[2]-a[2]];return (u[1]*v[2]-u[2]*v[1])*T.N[0]+(u[2]*v[0]-u[0]*v[2])*T.N[1]+(u[0]*v[1]-u[1]*v[0])*T.N[2];};
  const e=-1e-4;if(s(T.a,T.b)>=e&&s(T.b,T.c)>=e&&s(T.c,T.a)>=e)return true;}return false;}
let rm=0,area=0,tot=0;
for(const n of d.getRoot().listNodes()){if(!FR.test(n.getName()))continue;const drop=new Map();
  tris(n,(p,t,a,b,c)=>{const N=nrm(a,b,c);tot++;if(!N)return;const pts=[[(a[0]+b[0]+c[0])/3,(a[1]+b[1]+c[1])/3,(a[2]+b[2]+c[2])/3]];
    for(const v of [a,b,c])pts.push([pts[0][0]*0.7+v[0]*0.3,pts[0][1]*0.7+v[1]*0.3,pts[0][2]*0.7+v[2]*0.3]);
    if(pts.filter(q=>covered(q,N)).length>=3){if(!drop.has(p))drop.set(p,new Set());drop.get(p).add(t);rm++;area+=N[3];}});
  for(const [p,set] of drop){const I=p.getIndices();const a=I.getArray();const out=[];for(let t=0;t<a.length/3;t++)if(!set.has(t))out.push(a[3*t],a[3*t+1],a[3*t+2]);I.setArray(new Uint32Array(out));}}
console.log('near tris',near.length,'far tris',tot,'removed',rm,'area m2',area.toFixed(0));
await d.transform(prune());await io.write(dst,d);
