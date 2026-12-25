// Zvedne číslo verze (1.0.1 -> 1.0.2) v index.html a založí pro ni oddíl v dokumentace/ZMENY.md.
// Spouští se z kořene repozitáře jednou před každým nahráním: node nastroje/verze.mjs
import fs from 'fs';
const re=/(<meta name="version" content=")(\d+)\.(\d+)\.(\d+)(">)/;let s=fs.readFileSync('index.html','utf8');const m=re.exec(s);if(!m)throw new Error('V index.html chybí <meta name="version">.');
const n=+m[4]+1;
const v=`${m[2]}.${m[3]}.${n}`;fs.writeFileSync('index.html',s.replace(re,`$1${v}$5`));
const f='dokumentace/ZMENY.md',z=fs.readFileSync(f,'utf8'),i=z.indexOf('\n## ');const d=new Intl.DateTimeFormat('cs-CZ',{timeZone:'Europe/Prague',day:'numeric',month:'numeric',year:'numeric'}).format(new Date());
fs.writeFileSync(f,z.slice(0,i)+`\n## ${v} · ${d}\n- \n`+z.slice(i));console.log(v);
