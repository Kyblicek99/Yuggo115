// Panáček z tlačítka Chůze tažený za krk (#252): tlačítko zůstává na místě, za kurzorem visí jen postavička a kroužek pod ní ukazuje, kam dopadne.
// Sebere se z ikonky plynule: začíná ve velikosti ikonky na jejím místě a za třetinu vteřiny doroste do VEL a dojede ke kurzoru (#312).
// Tělo je pár hmotných bodů spojených pevnými délkami (Verletova integrace), takže se samo houpe podle pohybu kurzoru.
const NS='http://www.w3.org/2000/svg',NOHY=74,VEL0=.24;
export function vytvorPanacka({klid=false,barva='#ff9500',vel=.38}={}){
  const el=document.createElementNS(NS,'svg');el.id='svPan';el.setAttribute('aria-hidden','true');el.setAttribute('width','200');el.setAttribute('height','200');el.setAttribute('viewBox','-100 -60 200 200');
  el.style.cssText='position:fixed;left:0;top:0;z-index:40;pointer-events:none;overflow:visible;display:none;transform-origin:100px 60px;will-change:transform';document.body.appendChild(el);
  const mk=(n,a)=>{const e=document.createElementNS(NS,n);for(const k in a)e.setAttribute(k,a[k]);el.appendChild(e);return e;};
  const st=mk('ellipse',{cx:0,cy:NOHY,rx:15,ry:5.5,fill:'rgba(0,0,0,.28)',stroke:'#fff','stroke-width':2}),car=(w,b)=>mk('path',{fill:'none',stroke:b,'stroke-width':w,'stroke-linecap':'round','stroke-linejoin':'round'});
  const obr=car(13,'#fff'),telObr=car(17,'#fff'),hObr=mk('circle',{r:12.5,fill:'#fff'}),nohy=car(7.5,barva),ruceZ=car(6.5,`color-mix(in srgb,${barva} 86%,#000)`),telo=car(11.5,barva),ruce=car(6.5,barva),hl=mk('circle',{r:9.5,fill:barva}),oci=mk('path',{fill:'#fff',d:'M-3.6 -3.4a1.8 2.3 0 1 0 .01 0zM3.6 -3.4a1.8 2.3 0 1 0 .01 0z'}),pusa=mk('ellipse',{rx:1.7,ry:2.1,fill:'#fff'});
  // body: 0 krk (drží ho kurzor), 1 hlava, 2 pas, 3 4 levá ruka, 5 6 pravá ruka, 7 8 levá noha, 9 10 pravá noha
  const KLID=[[0,0],[0,-16],[0,28],[-12,8],[-19,18],[12,8],[19,18],[-7,44],[-10,60],[7,44],[10,60]],V=[[0,2,28],[0,3,14.4],[3,4,12.2],[0,5,14.4],[5,6,12.2],[2,7,17.5],[7,8,16.3],[2,9,17.5],[9,10,16.3]],P=[],Q=[];
  let on=false,cx=0,cy=0,kx=0,ky=0,cas=0,zb=0,raf=0,pad=null,sb=1,mx_=0,my_=0,sx=0,sy=0;   // kx, ky = krk v jednotkách kresby; mx_, my_ = kurzor, sx, sy = ikonka v bodech obrazovky
  const ruka=()=>{const e=1-(1-sb)**3;kx=(sx+(mx_-sx)*e)/vel;ky=(sy+(my_-sy)*e)/vel;},mer=()=>VEL0+(vel-VEL0)*(1-(1-sb)**2);
  function krok(h){cas+=h;const kop=Math.sin(cas*11)*Math.exp(-9*((cas%2.3)-.4)**2);   // občas sebou zatřepe
    for(let i=1;i<P.length;i++){const p=P[i],q=Q[i],mx=8,vx=Math.max(-mx,Math.min(mx,(p[0]-q[0])*.968)),vy=Math.max(-mx,Math.min(mx,(p[1]-q[1])*.968));q[0]=p[0];q[1]=p[1];const s=i===7||i===8?kop:i===9||i===10?-kop:i===4?-kop*.7:i===6?kop*.7:0;p[0]+=vx+s*1100*h*h;p[1]+=vy+2600*h*h;}
    // klouby se vracejí k uvolněnému postoji, hlava drží nad krkem ve směru těla a je maličko předkloněná
    const tx=P[2][0]-P[0][0],ty=P[2][1]-P[0][1],l=Math.hypot(tx,ty)||1,ux=tx/l,uy=ty/l;const cil=(i,r,b,k)=>{const x=P[b][0]+ux*(KLID[i][1]-KLID[b][1])+uy*(KLID[i][0]-KLID[b][0]),y=P[b][1]+uy*(KLID[i][1]-KLID[b][1])-ux*(KLID[i][0]-KLID[b][0]);P[i][0]+=(x-P[i][0])*k;P[i][1]+=(y-P[i][1])*k;};
    cil(1,0,0,.12);cil(3,0,0,.06);cil(5,0,0,.06);cil(7,0,2,.05);cil(9,0,2,.05);cil(4,0,3,.03);cil(6,0,5,.03);cil(8,0,7,.03);cil(10,0,9,.03);
    for(let n=0;n<6;n++)for(const [a,b,d] of V){const A=P[a],B=P[b],x=B[0]-A[0],y=B[1]-A[1],m=Math.hypot(x,y)||1e-3,e=(m-d)/m;if(a===0){B[0]-=x*e;B[1]-=y*e;}else{A[0]+=x*e*.5;A[1]+=y*e*.5;B[0]-=x*e*.5;B[1]-=y*e*.5;}}
    {const x=P[1][0]-P[0][0],y=P[1][1]-P[0][1],m=Math.hypot(x,y)||1;P[1][0]=P[0][0]+x/m*16;P[1][1]=P[0][1]+y/m*16;}}
  function kresli(){const f=i=>`${(P[i][0]-cx).toFixed(1)} ${(P[i][1]-cy).toFixed(1)}`,n=`M${f(2)}L${f(7)}L${f(8)}M${f(2)}L${f(9)}L${f(10)}`,a=`M${f(0)}L${f(3)}L${f(4)}`,b=`M${f(0)}L${f(5)}L${f(6)}`,t=`M${f(0)}L${f(2)}`;
    obr.setAttribute('d',n+a+b);telObr.setAttribute('d',t);nohy.setAttribute('d',n);ruceZ.setAttribute('d',a);ruce.setAttribute('d',b);telo.setAttribute('d',t);const hx=P[1][0]-cx,hy=P[1][1]-cy,u=Math.atan2(P[1][0]-P[0][0],-(P[1][1]-P[0][1]))*57.3;
    for(const h of [hObr,hl]){h.setAttribute('cx',hx);h.setAttribute('cy',hy);}oci.setAttribute('transform',`translate(${hx} ${hy-1}) rotate(${u})`);pusa.setAttribute('transform',`translate(${hx} ${hy}) rotate(${u}) translate(0 4.600)`);el.style.transform=`translate(${cx*vel-100}px,${cy*vel-60}px) scale(${mer()})`;}
  let t0=0;function smycka(t){if(!on&&!pad)return;raf=requestAnimationFrame(smycka);let dt=Math.min(.05,(t-t0)/1000);t0=t;
    if(pad){pad.t+=dt/.22;const k=Math.min(1,pad.t);el.style.opacity=1-k*k;el.style.transform=`translate(${cx*vel-100}px,${cy*vel-60+k*k*4}px) scale(${vel*(1-.25*k)})`;if(k>=1){pad=null;el.style.display='none';cancelAnimationFrame(raf);}return;}
    if(sb<1)sb=Math.min(1,sb+dt/.35);ruka();
    if(klid){P.forEach((p,i)=>{p[0]=kx+KLID[i][0];p[1]=ky+KLID[i][1];});cx=kx;cy=ky;return kresli();}
    zb+=dt;const n=Math.floor(zb*120);zb-=n/120;const ox=cx,oy=cy;for(let i=1;i<=n;i++){P[0][0]=ox+(kx-ox)*i/n;P[0][1]=oy+(ky-oy)*i/n;krok(1/120);}if(n){cx=kx;cy=ky;}kresli();}
  return {el,NOHY,get on(){return on;},zvedni(x,y,od){on=true;pad=null;mx_=x;my_=y;[sx,sy]=od||[x,y];sb=od&&!klid?0:1;ruka();cx=kx;cy=ky;cas=zb=0;P.length=Q.length=0;for(const [a,b] of KLID){P.push([cx+a,cy+b]);Q.push([cx+a,cy+b]);}el.style.display='';el.style.opacity=1;kresli();cancelAnimationFrame(raf);t0=performance.now();raf=requestAnimationFrame(smycka);},
    tahni(x,y){mx_=x;my_=y;},misto(x,y){return [x,y+NOHY*vel];},pust(dopadl){if(!on)return;on=false;if(dopadl)pad={t:0};else{el.style.display='none';cancelAnimationFrame(raf);}},stin(ok){st.style.opacity=ok?1:.25;}};}
