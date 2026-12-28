// Zvedne číslo verze (1.0.1 -> 1.0.2) v index.html a založí pro ni oddíl v dokumentace/ZMENY.md.
// Zároveň přepočítá otisky souborů (otisky.js a mapa modulů v index.html), aby prohlížeč po vydání nepoužil starý uložený soubor.
// Spouští se z kořene repozitáře jednou před každým nahráním: node nastroje/verze.mjs
import fs from 'fs';import path from 'path';import {createHash} from 'crypto';
const re=/(<meta name="version" content=")(\d+)\.(\d+)\.(\d+)(">)/;let s=fs.readFileSync('index.html','utf8');const m=re.exec(s);if(!m)throw new Error('V index.html chybí <meta name="version">.');
const n=+m[4]+1;
const v=`${m[2]}.${m[3]}.${n}`;s=s.replace(re,`$1${v}$5`);
const otisk=p=>createHash('sha1').update(fs.readFileSync(p)).digest('hex').slice(0,8),vse=d=>fs.readdirSync(d,{withFileTypes:true}).flatMap(e=>e.isDirectory()?vse(path.posix.join(d,e.name)):[path.posix.join(d,e.name)]);
const O=Object.fromEntries(vse('modely').sort().map(p=>[p.slice(7),otisk(p)]));
fs.writeFileSync('otisky.js',`// Vyrábí nastroje/verze.mjs, ručně neupravovat. Otisk obsahu každého souboru v modely/ se přidává do adresy, takže se změněný soubor vždy stáhne znovu.
window.ot=(O=>u=>{const f=typeof u==='string'&&u.startsWith('modely/')&&O[u.slice(7)];return f?u+'?v='+f:u;})(${JSON.stringify(O)});
{const f=window.fetch.bind(window);window.fetch=(u,o)=>f(window.ot(u),o);}
`);
const im=/(<script type="importmap">)(.*?)(<\/script>)/s,M=JSON.parse(im.exec(s)[2]);for(const k of Object.keys(M.imports))if(k.startsWith('./'))delete M.imports[k];
for(const p of fs.readdirSync('.').filter(p=>p.endsWith('.js')&&p!=='otisky.js'&&p!=='sw.js').sort())M.imports['./'+p]='./'+p+'?v='+otisk(p);
s=s.replace(im,(_,a,b,c)=>a+JSON.stringify(M)+c).replace(/otisky\.js\?v=[^"]*/,'otisky.js?v='+otisk('otisky.js'));fs.writeFileSync('index.html',s);
const f='dokumentace/ZMENY.md',z=fs.readFileSync(f,'utf8'),i=z.indexOf('\n## ');const d=new Intl.DateTimeFormat('cs-CZ',{timeZone:'Europe/Prague',day:'numeric',month:'numeric',year:'numeric'}).format(new Date());
fs.writeFileSync(f,z.slice(0,i)+`\n## ${v} · ${d}\n- \n`+z.slice(i));console.log(v);
