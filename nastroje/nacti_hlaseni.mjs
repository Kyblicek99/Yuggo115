// Načte hlášení odeslaná z prohlížeče (GitHub Issues) a doplní je do hlaseni.json.
// Použití: node nastroje/nacti_hlaseni.mjs [hlaseni.json]
// Bere jen hlášení založená vlastníkem repozitáře: issue ve veřejném repozitáři může založit kdokoliv.
import fs from 'fs';import {pathToFileURL} from 'url';
export const API='https://api.github.com/repos/Kyblicek99/Yuggo115/issues',OWNER='Kyblicek99';
export function parse(issue,comments){const m=/```json\n([\s\S]*?)\n```/.exec(issue.body||'');if(!m)return null;let r;try{r=JSON.parse(m[1]);}catch(e){return null;}
  if(!r||typeof r.id!=='string'||!Array.isArray(r.p))return null;
  const parts=[];let all=0;for(const c of comments){const q=/^obrázek (\d+)\/(\d+)\n\n```\n([\s\S]*?)\n```/.exec(c.body||'');if(q){parts[+q[1]-1]=q[3];all=+q[2];}}
  const img=parts.join('');r.img=all&&parts.filter(Boolean).length===all&&/^data:image\/jpeg;base64,[A-Za-z0-9+/=]+$/.test(img)?img:'';r.gh=issue.number;return r;}
export function merge(list,add){const ids=new Set(list.map(r=>r.id)),nove=[];for(const r of add)if(r&&!ids.has(r.id)){ids.add(r.id);list.push(r);nove.push(r);}
  list.sort((a,b)=>(a.d||'').localeCompare(b.d||''));list.forEach((r,i)=>r.n=i+1);return nove;}
async function get(u){const out=[];for(let p=1;;p++){const q=await fetch(u+(u.includes('?')?'&':'?')+'per_page=100&page='+p,{headers:{Accept:'application/vnd.github+json'}});if(!q.ok)throw new Error(u+' '+q.status);const l=await q.json();out.push(...l);if(l.length<100)return out;}}
if(import.meta.url===pathToFileURL(process.argv[1]||'').href){const f=process.argv[2]||'hlaseni.json',L=JSON.parse(fs.readFileSync(f,'utf8')),A=[],MAM=new Set(L.map(r=>r.gh).filter(Boolean)),KDO=new Set(L.map(r=>r.id));
  for(const i of await get(API+'?state=open&creator='+OWNER)){if(i.pull_request||i.user.login!==OWNER||MAM.has(i.number)||KDO.has(parse(i,[])?.id))continue;A.push(parse(i,i.comments?(await get(i.comments_url)).filter(c=>c.user.login===OWNER):[]));}
  const n=merge(L,A);if(n.length)fs.writeFileSync(f,JSON.stringify(L));console.log('nová hlášení:',n.length);for(const r of n)console.log(`#${r.n} (issue ${r.gh}) ${r.t}${r.img?' [obrázek]':''}${r.pl?'\n   rostlina: '+JSON.stringify(r.pl):''}${r.posun?'\n   přesun: '+JSON.stringify(r.posun):''}`);}
