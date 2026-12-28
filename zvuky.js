// Zvuky okolí: vítr, déšť, hrom, ptáci podle denní doby a ročního období, cvrčci, oheň. Vše se skládá přímo v prohlížeči, žádné nahrávky.
export function vytvorZvuky({zmena}){
  const Z={on:false};let ctx=null,out=null,tlum=null,sum=null,V={},cas=2,cvr=0,pra=0,S={};
  const ram=(p,v,t=.6)=>p.setTargetAtTime(v,ctx.currentTime,t),R=(a,b)=>a+(b-a)*Math.random();
  function start(){ctx=new (window.AudioContext||window.webkitAudioContext)();out=ctx.createGain();out.gain.value=0;const k=ctx.createDynamicsCompressor();tlum=ctx.createBiquadFilter();tlum.type='lowpass';tlum.frequency.value=16000;tlum.connect(out);out.connect(k);k.connect(ctx.destination);
    const n=ctx.sampleRate*6;sum=ctx.createBuffer(2,n,ctx.sampleRate);for(let c=0;c<2;c++){const d=sum.getChannelData(c);for(let i=0;i<n;i++)d[i]=Math.random()*2-1;for(let i=0;i<4000;i++){const q=i/4000;d[i]=d[i]*Math.sqrt(q)+d[n-4000+i]*Math.sqrt(1-q);}}
    const hluk=(typ,f,q,cil=tlum)=>{const s=ctx.createBufferSource();s.buffer=sum;s.loop=true;s.loopStart=0;s.loopEnd=6-4000/ctx.sampleRate;const b=ctx.createBiquadFilter();b.type=typ;b.frequency.value=f;b.Q.value=q;const g=ctx.createGain();g.gain.value=0;s.connect(b);b.connect(g);g.connect(cil);s.start(0,Math.random()*4);return {b,g:g.gain};};
    V={vitr:hluk('lowpass',320,.6),listi:hluk('bandpass',2600,.45),dest:hluk('highpass',1700,.3),destH:hluk('bandpass',620,.5),strecha:hluk('bandpass',900,.7,out),ohen:hluk('lowpass',420,.5)};}
  // jeden tón: kmitočty v čase [[t,f],…], síla, tvar a poloha mezi reproduktory
  function ton(t0,F,g,{typ='sine',pan=0,n=.012,cil=tlum}={}){const o=ctx.createOscillator(),a=ctx.createGain(),p=ctx.createStereoPanner?ctx.createStereoPanner():null,k=F[F.length-1][0];o.type=typ;o.frequency.setValueAtTime(F[0][1],t0);for(const [t,f] of F)o.frequency.linearRampToValueAtTime(f,t0+t);
    a.gain.setValueAtTime(0,t0);a.gain.linearRampToValueAtTime(g,t0+Math.min(n,k*.3));a.gain.setValueAtTime(g,t0+k*.65);a.gain.linearRampToValueAtTime(0,t0+k);o.connect(a);if(p){p.pan.value=pan;a.connect(p);p.connect(cil);}else a.connect(cil);o.start(t0);o.stop(t0+k+.02);}
  const PTACI={
    kos(t,g,o){for(let i=0,n=4+Math.random()*4|0;i<n;i++){const d=R(.10,.26),f=R(1700,2700);ton(t,[[0,f],[d*.5,f*R(.9,1.14)],[d,f*R(.86,1.1)]],g,{...o,n:.025});t+=d+R(.02,.10);}for(let i=0;i<4;i++){ton(t,[[0,R(3800,5200)],[.04,R(3200,6000)]],g*.35,o);t+=.05;}},
    konadra(t,g,o){const a=R(3700,4300),b=a*R(.74,.82);for(let i=0,n=3+Math.random()*4|0;i<n;i++){ton(t,[[0,a],[.09,a*.99]],g*.8,o);ton(t+.13,[[0,b],[.12,b*.99]],g*.8,o);t+=.31;}},
    vrabec(t,g,o){for(let i=0,n=2+Math.random()*7|0;i<n;i++){const f=R(3300,4300);ton(t,[[0,f*.8],[.02,f*1.15],[.075,f*.72]],g*.6,{...o,typ:'triangle'});t+=R(.16,.42);}},
    budnicek(t,g,o){for(let i=0,n=6+Math.random()*6|0;i<n;i++){const f=Math.random()<.5?4300:5200;ton(t,[[0,f*1.2],[.03,f],[.10,f*.96]],g*.5,o);t+=.24;}},
    hrdlicka(t,g,o){const f=R(470,540);for(let i=0;i<3;i++){ton(t,[[0,f*.94],[.22,f]],g*1.1,{...o,n:.06});ton(t+.30,[[0,f],[.25,f*1.06],[.58,f*.98]],g*1.4,{...o,n:.08});ton(t+1.0,[[0,f*.95],[.26,f*.92]],g*1.1,{...o,n:.06});t+=1.75;}}};
  const cvrcek=(t,g,o)=>{const f=R(4300,4900);for(let i=0,n=5+Math.random()*9|0;i<n;i++){for(let j=0;j<3;j++)ton(t+j*.022,[[0,f],[.016,f*.99]],g*(.6+.2*j),{...o,n:.004});t+=.19;}};
  function rana(t,dl,f,g,typ='lowpass',cil=tlum,pan=0){const s=ctx.createBufferSource();s.buffer=sum;const b=ctx.createBiquadFilter(),a=ctx.createGain();b.type=typ;b.frequency.setValueAtTime(f,t);if(dl>.3)b.frequency.exponentialRampToValueAtTime(f*.3,t+dl);a.gain.setValueAtTime(0,t);a.gain.linearRampToValueAtTime(g,t+Math.min(.12,dl*.1));a.gain.exponentialRampToValueAtTime(.0004,t+dl);s.connect(b);b.connect(a);if(ctx.createStereoPanner){const p=ctx.createStereoPanner();p.pan.value=pan;a.connect(p);p.connect(cil);}else a.connect(cil);s.start(t,Math.random()*1.5,dl+.05);}
  Z.hrom=R0=>{if(!Z.on||!ctx||ctx.state!=='running')return;const t=ctx.currentTime+R0/340,g=R(.7,1.);if(R0<950)rana(t,.5,1900,.35*g);rana(t,4.2,260,1.5*g);rana(t+.5,3.6,170,1.2*g);rana(t+1.3,3.,120,1.*g);};
  Z.zapni=on=>{Z.on=on;try{if(on&&!ctx)start();if(ctx){if(on)ctx.resume();ram(out.gain,on?1.5:0,.25);if(!on)setTimeout(()=>{if(!Z.on)ctx.suspend();},900);}}catch(e){Z.on=false;Z.chyba=true;}zmena();};
  document.addEventListener('visibilitychange',()=>{if(ctx&&Z.on)document.hidden?ctx.suspend():ctx.resume();});
  // s: vyska slunce ve stupních, mes, hod, vitr, dest, uvnitr, listi, ohen (vzdálenost v m, nebo null), vyska kamery
  Z.tick=(dt,s)=>{if(!Z.on||!ctx||ctx.state!=='running')return;S=s;if((cvr-=dt)<0){cvr=.25;ram(tlum.frequency,s.uvnitr?620:16000,.35);const kol=.75+.35*Math.sin(ctx.currentTime*.23)+.25*Math.sin(ctx.currentTime*.071+1);
      ram(V.vitr.g,(.05+.13*s.vitr)*kol);ram(V.listi.g,.020*s.vitr*kol*s.listi*(s.vyska>40?.3:1));ram(V.dest.g,.10*s.dest);ram(V.destH.g,.13*s.dest);ram(V.strecha.g,s.uvnitr?.030*s.dest:0);const o=s.ohen==null?0:1/(1+Math.pow(s.ohen/2.2,2));ram(V.ohen.g,.16*o);S.o=o;}
    const t=ctx.currentTime+.03;if(S.o>.02&&(pra-=dt)<0){pra=R(.03,.42);rana(t,R(.008,.05),R(1500,5200),R(.10,.5)*S.o,'bandpass');}
    if((cas-=dt)>0)return;const jaro=s.mes>=3&&s.mes<=6,den=s.slunce>-4,rano=s.slunce>-4&&s.slunce<22&&s.hod<12;
    if(s.dest>.25){cas=3;return;}const o={pan:R(-.85,.85)},d=R(.25,1);
    if(den){const L=jaro?['kos','kos','konadra','budnicek','vrabec','hrdlicka']:s.mes>=7&&s.mes<=9?['vrabec','vrabec','hrdlicka','konadra']:['vrabec','konadra'];PTACI[L[Math.random()*L.length|0]](t,.045*d,o);cas=(jaro?R(.7,3.6):s.mes>=7&&s.mes<=9?R(2,7):R(6,16))*(rano?.55:1);}
    else if(s.mes>=6&&s.mes<=9){cvrcek(t,.014*d,o);cas=R(.3,1.5);}else cas=4;};
  Z._=()=>({ctx,V,PTACI,cvrcek});
  return Z;}
