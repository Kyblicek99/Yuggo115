// Výchozí výběr Konfigurátoru: změny platí hned, ale do příštího otevření se pamatují, až když je člověk uloží jako výchozí.
// Moduly (fasáda, kuchyň, schodiště, nábytek) si sem zapisují svůj stav stejně jako dřív do localStorage.
const KLICE=['jug115_fasada','jug115_schody','jug115_oblozeni','jug115_kuchyn','jug115_stolek','jug115_stul','jug115_gauc','jug115_stromek'];
const ls=k=>{try{return localStorage.getItem(k);}catch(e){return null;}},nic=v=>v==null||v==='0'?null:v,T={},U={};
for(const k of KLICE)T[k]=U[k]=nic(ls(k));
export const VYCH={cti:k=>T[k],pis(k,v){T[k]=nic(v==null?null:String(v));},ulozeno:k=>U[k],
  zmeneno:()=>KLICE.some(k=>T[k]!==U[k]),puvodni:()=>KLICE.every(k=>T[k]===null),maVychozi:()=>KLICE.some(k=>U[k]!==null),
  uloz(){try{for(const k of KLICE)T[k]===null?localStorage.removeItem(k):localStorage.setItem(k,T[k]);}catch(e){return false;}Object.assign(U,T);return true;}};
