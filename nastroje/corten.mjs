// split the garden 'zidka' mesh: low terrain edges along paths/beds -> corten steel edging (#99),
// the low edge under the brick row of the pergola terrace -> the same bricks, real walls stay brick
import {NodeIO} from '@gltf-transform/core';import {ALL_EXTENSIONS} from '@gltf-transform/extensions';import {MeshoptDecoder,MeshoptEncoder} from 'meshoptimizer';
await MeshoptDecoder.ready;await MeshoptEncoder.ready;
const io=new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({'meshopt.decoder':MeshoptDecoder,'meshopt.encoder':MeshoptEncoder});
const [src,dst]=process.argv.slice(2);const d=await io.read(src);const root=d.getRoot();
const node=root.listNodes().find(n=>n.getName()==='zidka');const M=node.getWorldMatrix();
const brick=root.listMaterials().find(m=>m.getName()==='cihla_kus2');
let corten=root.listMaterials().find(m=>m.getName()==='corten');
if(!corten)corten=d.createMaterial('corten').setBaseColorFactor([0.40,0.16,0.06,1]).setRoughnessFactor(0.78).setMetallicFactor(0.35).setDoubleSided(true);
const st={brick:0,corten:0,terr:0,ground:{}};
// ground triangles (lawn, paving, mulch, hoggin): a flat 'zidka' patch level with one of them within 0.35 m is ground, not a wall top
const mul=(M,v)=>[M[0]*v[0]+M[4]*v[1]+M[8]*v[2]+M[12],M[1]*v[0]+M[5]*v[1]+M[9]*v[2]+M[13],M[2]*v[0]+M[6]*v[1]+M[10]*v[2]+M[14]];
const G=new Map(),GC=0.5;
const nrmY=(a,b,c)=>{const u=[b[0]-a[0],b[1]-a[1],b[2]-a[2]],v=[c[0]-a[0],c[1]-a[1],c[2]-a[2]];const n=[u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]];const L=Math.hypot(...n);return L?Math.abs(n[1])/L:0;};
for(const n of root.listNodes()){if(!/^(trava|dlazba|mulc|mlat)$/.test(n.getName()))continue;const W=n.getWorldMatrix();for(const p of n.getMesh().listPrimitives()){const P=p.getAttribute('POSITION'),U=p.getAttribute('TEXCOORD_0'),A=p.getIndices().getArray();
  for(let t=0;t<A.length;t+=3){const v=[0,1,2].map(k=>mul(W,P.getElement(A[t+k],[])));if(nrmY(...v)<0.7)continue;const cx=(v[0][0]+v[1][0]+v[2][0])/3,cy=(v[0][1]+v[1][1]+v[2][1])/3,cz=(v[0][2]+v[1][2]+v[2][2])/3;if(cz<8.6)continue;
    const T={n:n.getName(),mat:p.getMaterial(),v,uv:U?[0,1,2].map(k=>U.getElement(A[t+k],[])):null,c:[cx,cy,cz]};
    const x0=Math.floor(Math.min(v[0][0],v[1][0],v[2][0])/GC),x1=Math.floor(Math.max(v[0][0],v[1][0],v[2][0])/GC),z0=Math.floor(Math.min(v[0][2],v[1][2],v[2][2])/GC),z1=Math.floor(Math.max(v[0][2],v[1][2],v[2][2])/GC);
    for(let x=x0;x<=x1;x++)for(let z=z0;z<=z1;z++){const k=x+'_'+z;if(!G.has(k))G.set(k,[]);G.get(k).push(T);}}}}
const segD=(p,a,b)=>{const dx=b[0]-a[0],dz=b[2]-a[2],t=Math.max(0,Math.min(1,((p[0]-a[0])*dx+(p[2]-a[2])*dz)/(dx*dx+dz*dz||1)));return [Math.hypot(p[0]-a[0]-t*dx,p[2]-a[2]-t*dz),a[1]+t*(b[1]-a[1])];};
function ground(c){let best=null,bd=0.35;const gx=Math.floor(c[0]/GC),gz=Math.floor(c[2]/GC);for(let x=gx-1;x<=gx+1;x++)for(let z=gz-1;z<=gz+1;z++)for(const T of G.get(x+'_'+z)||[])for(let k=0;k<3;k++){const [d,y]=segD(c,T.v[k],T.v[(k+1)%3]);if(d<bd&&Math.abs(y-c[1])<0.06){bd=d;best=T;}}return best;}
const uvAt=(T,p)=>{const [a,b,c]=T.v,D=(b[2]-c[2])*(a[0]-c[0])+(c[0]-b[0])*(a[2]-c[2]);const l=((b[2]-c[2])*(p[0]-c[0])+(c[0]-b[0])*(p[2]-c[2]))/D,m=((c[2]-a[2])*(p[0]-c[0])+(a[0]-c[0])*(p[2]-c[2]))/D,n=1-l-m;return [0,1].map(i=>l*T.uv[0][i]+m*T.uv[1][i]+n*T.uv[2][i]);};
const gr={};
for(const p of node.getMesh().listPrimitives().slice()){
  const P=p.getAttribute('POSITION'),I=p.getIndices();const A=I.getArray();const keep=[],cor=[],ter=[];
  for(let t=0;t<A.length;t+=3){const ix=[A[t],A[t+1],A[t+2]],v=ix.map(i=>mul(M,P.getElement(i,[])));const [a,b,c]=v;
    const ymin=Math.min(a[1],b[1],c[1]),ymax=Math.max(a[1],b[1],c[1]),C=[(a[0]+b[0]+c[0])/3,(a[1]+b[1]+c[1])/3,(a[2]+b[2]+c[2])/3],cx=C[0],cz=C[2];
    if(cz>8.6&&nrmY(a,b,c)>=0.5){const T=ground(C);if(T){(gr[T.n]??={mat:T.mat,P:[],U:[]});for(const q of v){gr[T.n].P.push(...q);gr[T.n].U.push(...(T.uv?uvAt(T,q):[0,0]));}st.ground[T.n]=(st.ground[T.n]||0)+1;continue;}}
    const ramp=cx>5.85&&cx<8.0&&cz>10.0&&cz<15.7, nearHouse=cz<11.2&&((cx>0.55&&cx<0.95)||(cx>3.05&&cx<3.45));
    const low=ymax-ymin<0.3&&cz>8.6&&!ramp&&!nearHouse;
    if(low&&cz>45.2){ter.push(...ix);st.terr++;}else if(low){cor.push(...ix);st.corten++;}else{keep.push(...ix);st.brick++;}}
  const mk=(arr,mat)=>{if(!arr.length)return;const q=p.clone();q.setIndices(d.createAccessor().setType('SCALAR').setArray(new Uint32Array(arr)).setBuffer(I.getBuffer()));q.setMaterial(mat);
    // own node per material so that the viewer and the LOD tools can tell them apart by name
    const nn=d.createNode(mat===corten?'corten':'zidka_terasa').setMesh(d.createMesh(mat===corten?'corten':'zidka_terasa').addPrimitive(q)).setMatrix(M);root.listScenes()[0].addChild(nn);};
  mk(cor,corten);mk(ter,brick||p.getMaterial());I.setArray(new Uint32Array(keep));}
const buf=root.listBuffers()[0];
for(const [n,g] of Object.entries(gr)){const N=new Float32Array(g.P.length);for(let i=1;i<N.length;i+=3)N[i]=1;
  const q=d.createPrimitive().setMaterial(g.mat).setAttribute('POSITION',d.createAccessor().setType('VEC3').setArray(new Float32Array(g.P)).setBuffer(buf)).setAttribute('NORMAL',d.createAccessor().setType('VEC3').setArray(N).setBuffer(buf)).setAttribute('TEXCOORD_0',d.createAccessor().setType('VEC2').setArray(new Float32Array(g.U)).setBuffer(buf)).setIndices(d.createAccessor().setType('SCALAR').setArray(Uint32Array.from({length:g.P.length/3},(_,i)=>i)).setBuffer(buf));
  root.listScenes()[0].addChild(d.createNode(n).setMesh(d.createMesh(n).addPrimitive(q)));}
console.log(JSON.stringify(st));await io.write(dst,d);
