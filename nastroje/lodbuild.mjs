// Builds the streamed package: base (all tiles at low detail + small textures), per-tile detail geometry, full textures, manifest.
import {NodeIO,Document} from '@gltf-transform/core';import {ALL_EXTENSIONS} from '@gltf-transform/extensions';
import {MeshoptDecoder,MeshoptSimplifier} from 'meshoptimizer';import sharp from 'sharp';import fs from 'fs';import crypto from 'crypto';
await MeshoptDecoder.ready;await MeshoptSimplifier.ready;
const io=new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({'meshopt.decoder':MeshoptDecoder});
const [CTX,HOUSE,OUT]=process.argv.slice(2);
fs.mkdirSync(OUT+'/dlazdice',{recursive:true});fs.mkdirSync(OUT+'/textury',{recursive:true});
const TS=50;const tileOf=(x,z)=>`${Math.floor(x/TS)}_${Math.floor(z/TS)}`;
const man={ts:TS,tiles:{},mats:{}};
// ---------- textures ----------
const texDone=new Map();   // sha -> {file, lo:Uint8Array}
async function texFiles(t,loW=256){const img=t.getImage();const sha=crypto.createHash('sha1').update(img).digest('hex').slice(0,12)+'_'+loW;
  if(texDone.has(sha))return texDone.get(sha);
  const meta=await sharp(img).metadata();const W=Math.min(2048,meta.width);
  const hi=await sharp(img).resize({width:W,withoutEnlargement:true}).webp({quality:80}).toBuffer();
  const file=`textury/${sha.split('_')[0]}.webp`;fs.writeFileSync(OUT+'/'+file,hi);
  const lo=await sharp(img).resize({width:Math.min(loW,meta.width),withoutEnlargement:true}).webp({quality:72}).toBuffer();
  const r={file,lo,w:meta.width};texDone.set(sha,r);return r;}
// ---------- geometry helpers ----------
function readPrim(p,M){const P=p.getAttribute('POSITION'),N=p.getAttribute('NORMAL'),U=p.getAttribute('TEXCOORD_0'),C=p.getAttribute('COLOR_0');const n=P.getCount();
  const pos=new Float32Array(n*3),nor=N?new Float32Array(n*3):null,uv=U?new Float32Array(n*2):null,col=C?new Float32Array(n*4):null;const v=[0,0,0,0];
  // normal matrix (inverse transpose of upper 3x3)
  const a=M;const m00=a[0],m01=a[1],m02=a[2],m10=a[4],m11=a[5],m12=a[6],m20=a[8],m21=a[9],m22=a[10];
  const det=m00*(m11*m22-m12*m21)-m01*(m10*m22-m12*m20)+m02*(m10*m21-m11*m20);
  const inv=[(m11*m22-m12*m21)/det,(m02*m21-m01*m22)/det,(m01*m12-m02*m11)/det,(m12*m20-m10*m22)/det,(m00*m22-m02*m20)/det,(m02*m10-m00*m12)/det,(m10*m21-m11*m20)/det,(m01*m20-m00*m21)/det,(m00*m11-m01*m10)/det];
  for(let i=0;i<n;i++){P.getElement(i,v);pos[i*3]=a[0]*v[0]+a[4]*v[1]+a[8]*v[2]+a[12];pos[i*3+1]=a[1]*v[0]+a[5]*v[1]+a[9]*v[2]+a[13];pos[i*3+2]=a[2]*v[0]+a[6]*v[1]+a[10]*v[2]+a[14];
    if(N){N.getElement(i,v);const x=inv[0]*v[0]+inv[1]*v[1]+inv[2]*v[2],y=inv[3]*v[0]+inv[4]*v[1]+inv[5]*v[2],z=inv[6]*v[0]+inv[7]*v[1]+inv[8]*v[2],l=Math.hypot(x,y,z)||1;nor[i*3]=x/l;nor[i*3+1]=y/l;nor[i*3+2]=z/l;}
    if(U){U.getElement(i,v);uv[i*2]=v[0];uv[i*2+1]=v[1];}
    if(C){C.getElement(i,v);col[i*4]=v[0];col[i*4+1]=v[1];col[i*4+2]=v[2];col[i*4+3]=C.getElementSize()>3?v[3]:1;}}
  const I=p.getIndices();const idx=I?Uint32Array.from(I.getArray()):Uint32Array.from({length:n},(_,i)=>i);
  return {pos,nor,uv,col,idx,csize:C?C.getElementSize():0};}
function subset(g,tris){   // triangles (list of tri ids) -> compact geometry
  const map=new Map(),o=[];const idx=new Uint32Array(tris.length*3);let k=0;
  for(const t of tris)for(let j=0;j<3;j++){const vi=g.idx[t*3+j];let ni=map.get(vi);if(ni===undefined){ni=o.length;map.set(vi,ni);o.push(vi);}idx[k++]=ni;}
  const pick=(A,s)=>{if(!A)return null;const r=new Float32Array(o.length*s);o.forEach((vi,i)=>{for(let c=0;c<s;c++)r[i*s+c]=A[vi*s+c];});return r;};
  return {pos:pick(g.pos,3),nor:pick(g.nor,3),uv:pick(g.uv,2),col:pick(g.col,4),idx,csize:g.csize};}
function weld(g){const key=i=>{let s=g.pos[i*3].toFixed(4)+','+g.pos[i*3+1].toFixed(4)+','+g.pos[i*3+2].toFixed(4);if(g.uv)s+=','+g.uv[i*2].toFixed(4)+','+g.uv[i*2+1].toFixed(4);if(g.nor)s+=','+g.nor[i*3].toFixed(2)+','+g.nor[i*3+1].toFixed(2)+','+g.nor[i*3+2].toFixed(2);return s;};
  const m=new Map(),rep=new Uint32Array(g.pos.length/3);const keep=[];for(let i=0;i<rep.length;i++){const k=key(i);let r=m.get(k);if(r===undefined){r=keep.length;m.set(k,r);keep.push(i);}rep[i]=r;}
  const pick=(A,s)=>{if(!A)return null;const r=new Float32Array(keep.length*s);keep.forEach((vi,i)=>{for(let c=0;c<s;c++)r[i*s+c]=A[vi*s+c];});return r;};
  return {pos:pick(g.pos,3),nor:pick(g.nor,3),uv:pick(g.uv,2),col:pick(g.col,4),idx:g.idx.map(i=>rep[i]),csize:g.csize};}
function simplify(g,ratio,err,sloppy){const w=weld(g);const tgt=Math.max(3,Math.floor(w.idx.length*ratio/3)*3);
  let [ix]=MeshoptSimplifier.simplify(w.idx,w.pos,3,tgt,err,['LockBorder']);
  if(sloppy&&ix.length>tgt*1.5){const r=MeshoptSimplifier.simplifySloppy(w.idx,w.pos,3,null,tgt,err*3);ix=r[0];}
  let s={...w,idx:ix};
  if(!s.uv&&!s.nor){   // untextured, no normals: flat lo geometry with face normals (the viewer shades these flat anyway)
    const n=ix.length,pos=new Float32Array(n*3),nor=new Float32Array(n*3),col=s.col?new Float32Array(n*4):null;
    for(let t=0;t<n;t+=3){const a=ix[t],b=ix[t+1],c=ix[t+2];const A=[w.pos[a*3],w.pos[a*3+1],w.pos[a*3+2]],B=[w.pos[b*3],w.pos[b*3+1],w.pos[b*3+2]],C=[w.pos[c*3],w.pos[c*3+1],w.pos[c*3+2]];
      const ux=B[0]-A[0],uy=B[1]-A[1],uz=B[2]-A[2],vx=C[0]-A[0],vy=C[1]-A[1],vz=C[2]-A[2];let nx=uy*vz-uz*vy,ny=uz*vx-ux*vz,nz=ux*vy-uy*vx;const l=Math.hypot(nx,ny,nz)||1;nx/=l;ny/=l;nz/=l;
      [A,B,C].forEach((V,j)=>{pos.set(V,(t+j)*3);nor.set([nx,ny,nz],(t+j)*3);if(col)col.set(w.col.subarray([a,b,c][j]*4,[a,b,c][j]*4+4),(t+j)*4);});}
    s={pos,nor,uv:null,col,idx:Uint32Array.from({length:n},(_,i)=>i),csize:s.csize};}
  return s;}
function bboxOf(g){const mn=[1e9,1e9,1e9],mx=[-1e9,-1e9,-1e9];for(let i=0;i<g.pos.length;i+=3)for(let c=0;c<3;c++){mn[c]=Math.min(mn[c],g.pos[i+c]);mx[c]=Math.max(mx[c],g.pos[i+c]);}return [mn,mx];}
// ---------- output documents ----------
function newDoc(){const d=new Document();d.createBuffer();const s=d.createScene();d.getRoot().setDefaultScene(s);return d;}
function addMesh(d,name,g,mat){const b=d.getRoot().listBuffers()[0];const p=d.createPrimitive();
  p.setAttribute('POSITION',d.createAccessor().setType('VEC3').setArray(g.pos).setBuffer(b));
  if(g.nor)p.setAttribute('NORMAL',d.createAccessor().setType('VEC3').setArray(g.nor).setBuffer(b));
  if(g.uv)p.setAttribute('TEXCOORD_0',d.createAccessor().setType('VEC2').setArray(g.uv).setBuffer(b));
  if(g.col){let c=g.col;if(g.csize===3){c=new Float32Array(c.length/4*3);for(let i=0,j=0;i<g.col.length;i+=4){c[j++]=g.col[i];c[j++]=g.col[i+1];c[j++]=g.col[i+2];}}
    p.setAttribute('COLOR_0',d.createAccessor().setType(g.csize===3?'VEC3':'VEC4').setArray(c).setBuffer(b));}
  p.setIndices(d.createAccessor().setType('SCALAR').setArray(g.idx.length>65535||g.pos.length/3>65535?g.idx:Uint16Array.from(g.idx)).setBuffer(b));
  p.setMaterial(mat);const m=d.createMesh(name).addPrimitive(p);const n=d.createNode(name).setMesh(m);d.getRoot().listScenes()[0].addChild(n);return n;}
const matCopies=new Map();   // doc -> Map(key -> material)
async function matIn(d,src,key,withTex,loW=256){let mm=matCopies.get(d);if(!mm){mm=new Map();matCopies.set(d,mm);}if(mm.has(key))return mm.get(key);
  const m=d.createMaterial(src.getName()).setBaseColorFactor(src.getBaseColorFactor()).setMetallicFactor(src.getMetallicFactor()).setRoughnessFactor(src.getRoughnessFactor())
    .setEmissiveFactor(src.getEmissiveFactor()).setAlphaMode(src.getAlphaMode()).setAlphaCutoff(src.getAlphaCutoff()).setDoubleSided(src.getDoubleSided()).setExtras({lodKey:key});
  if(withTex){const ent={};
    for(const [slot,get,set] of [['map','getBaseColorTexture','setBaseColorTexture'],['normalMap','getNormalTexture','setNormalTexture'],['roughnessMap','getMetallicRoughnessTexture','setMetallicRoughnessTexture']]){
      const t=src[get]();if(!t)continue;const f=await texFiles(t,loW);ent[slot]=f.file;
      const lt=d.createTexture(f.file).setImage(f.lo).setMimeType('image/webp');m[set](lt);}
    if(src.getNormalTexture())m.setNormalScale(src.getNormalScale());
    if(Object.keys(ent).length)man.mats[key]=ent;}
  mm.set(key,m);return m;}
// ---------- context ----------
const base=newDoc();const tileDocs=new Map();const tileDoc=id=>{let d=tileDocs.get(id);if(!d){d=newDoc();tileDocs.set(id,d);}return d;};
const tileBox=new Map();const grow=(id,bb)=>{const t=tileBox.get(id)||[[1e9,1e9,1e9],[-1e9,-1e9,-1e9]];for(let c=0;c<3;c++){t[0][c]=Math.min(t[0][c],bb[0][c]);t[1][c]=Math.max(t[1][c],bb[1][c]);}tileBox.set(id,t);};
const ctx=await io.read(CTX);let mk=0;const keyOf=new Map();
let triHi=0,triLo=0;
for(const node of ctx.getRoot().listNodes()){const mesh=node.getMesh();if(!mesh)continue;const nm=node.getName();
  if(/parkauto/.test(nm))continue;                                      // replaced by the owner's car models in the viewer
  for(const p of mesh.listPrimitives()){const src=p.getMaterial();if(!keyOf.has(src))keyOf.set(src,'c'+(mk++));const key=keyOf.get(src);
    const g=readPrim(p,node.getWorldMatrix());const nt=g.idx.length/3;const byTile=new Map();
    for(let t=0;t<nt;t++){let x=0,z=0;for(let j=0;j<3;j++){const v=g.idx[t*3+j];x+=g.pos[v*3];z+=g.pos[v*3+2];}const id=tileOf(x/3,z/3);let a=byTile.get(id);if(!a){a=[];byTile.set(id,a);}a.push(t);}
    const isTer=/teren|ulice/.test(nm),isDet=/_det_/.test(nm);
    for(const [id,tris] of byTile){const hi=subset(g,tris);const bb=bboxOf(hi);grow(id,bb);triHi+=tris.length;
      const tname=nm+'@'+id;
      if(/^(teren|budovy)_lo_/.test(nm)){triLo+=hi.idx.length/3;addMesh(base,tname,hi,await matIn(base,src,key,true,256)).setExtras({tile:id,lo:1});tileDoc(id);continue;}   // ready-made coarse ground
      addMesh(tileDoc(id),tname,hi,await matIn(tileDoc(id),src,key,false));
      if(/^(teren_|budovy_okna_)/.test(nm))continue;      // far away budovy_lo_okna shows the windows
      // low detail: terrain keeps its shape closely; buildings less; small details almost vanish
      const lo=simplify(hi,isTer?0.16:isDet?0.1:0.35,isTer?0.004:isDet?0.03:0.01,isDet);
      if(lo.idx.length>=3){triLo+=lo.idx.length/3;addMesh(base,tname,lo,await matIn(base,src,key,true,256)).setExtras({tile:id,lo:1});}}}}
// ---------- house: one more "tile" with its own detail file ----------
const hs=await io.read(HOUSE);const hd=newDoc();let hb=[[1e9,1e9,1e9],[-1e9,-1e9,-1e9]];let hHi=0,hLo=0;
for(const node of hs.getRoot().listNodes()){const mesh=node.getMesh();if(!mesh)continue;const nm=node.getName();
  if(/^auto0_/.test(nm)||nm==='spz')continue;                           // old car, replaced by the Superb model
  for(const p of mesh.listPrimitives()){const src=p.getMaterial();if(!keyOf.has(src))keyOf.set(src,'h'+(mk++));const key=keyOf.get(src);
    const g=readPrim(p,node.getWorldMatrix());const bb=bboxOf(g);for(let c=0;c<3;c++){hb[0][c]=Math.min(hb[0][c],bb[0][c]);hb[1][c]=Math.max(hb[1][c],bb[1][c]);}hHi+=g.idx.length/3;
    addMesh(hd,nm,g,await matIn(hd,src,key,false));
    if(/^(kvet|trvalk|trava_okras)/.test((src.getName()||nm).toLowerCase()))continue;   // flowers and grass blades: invisible from where the low detail is used
    const lo=simplify(g,0.07,0.008,true);hLo+=lo.idx.length/3;
    if(lo.idx.length>=3)addMesh(base,nm,lo,await matIn(base,src,key,true)).setExtras({tile:'dum',lo:1,house:1});}}
// ---------- write ----------
const wr=async(d,f)=>{await io.write(OUT+'/'+f,d);return fs.statSync(OUT+'/'+f).size;};
for(const [id,d] of tileDocs){const f=`dlazdice/${id}.glb`;await wr(d,f);man.tiles[id]={f,b:tileBox.get(id)};}
await wr(hd,'dum_detail.glb');man.tiles.dum={f:'dum_detail.glb',b:hb,house:1};
await wr(base,'zaklad.glb');
fs.writeFileSync(OUT+'/lod.json',JSON.stringify(man));
console.log('tiles',tileDocs.size,'ctx tris hi',triHi,'lo',triLo,'house hi',hHi,'lo',hLo,'textures',texDone.size);
