// Sezení a ležení v chůzi (#227): židle, pohovky, postele a lavičky. Místa v domě jsou v modely/interier.glb (zdroje/interier/sezeni.py), venkovní níž.
// Místo: název ve 4. pádě, sed/leh, bod na sedáku, směr pohledu.
const VENKU=[['lavici u ohniště','sed',[5.35,2.59,38.62],[0,-1]],['lavici u ohniště','sed',[6.0,2.59,38.62],[0,-1]],['kládovou lavičku','sed',[1.77,1.78,18.95],[1,0]],['kládovou lavičku','sed',[1.77,1.78,19.75],[1,0]]];
const DOSAH=2.4,SED=.74,LEH=.17;   // výška očí nad sedákem u člověka 175 cm, vleže s hlavou na polštáři
export function vytvorSezeni(THREE){
  const I={M:[],ted:null,na:null};const w=new THREE.Vector3();
  const misto=(q,vDome)=>({n:q[0],druh:q[1],p:new THREE.Vector3(...q[2]),yaw:Math.atan2(-q[3][0],-q[3][1]),dir:new THREE.Vector3(q[3][0],0,q[3][1]),vDome});
  I.M=VENKU.map(q=>misto(q,false));
  I.nastav=L=>{I.M=I.M.filter(m=>!m.vDome).concat((L||[]).filter(q=>Array.isArray(q)&&q.length===4).map(q=>misto(q,true)));};
  // místo, na které se člověk dívá: na dosah, ve stejném patře a není za zdí
  I.pred=(p,s,noha,dum,vidi)=>{let best=null,bs=.90;for(const m of I.M){if(m.vDome&&!dum||Math.abs(m.p.y-noha-.5)>.7)continue;w.copy(m.p).sub(p);const l=w.length();if(l>DOSAH)continue;const k=w.dot(s)/(l||1);
    if(k>bs&&vidi(p,m.p.x,m.p.y+.3,m.p.z)){bs=k;best=m;}}return I.ted=best;};
  I.oko=(m,vyska)=>w.set(m.p.x,m.p.y+(m.druh==='leh'?LEH:SED*vyska/175),m.p.z);
  I.sklon=m=>m.druh==='leh'?.16:-.04;
  I.popis=m=>m.druh==='leh'?`Lehnout si na ${m.n}`:`Sednout si na ${m.n}`;
  return I;}
