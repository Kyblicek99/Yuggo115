"""python3 sloz.py ../../../modely/stehovani.json – složí modely/stehovani.json: nejlepší cesta (největší ověřená vůle) každého předmětu, zbytečné body pryč, závěrečná kontrola srážek"""
import json,glob,sys,numpy as np
from rrt import *
N={'pax':('Skříň PAX v balíku','PAX 246 cm','krabice','Korpus se nese rozložený a složí se až v pokoji. Krabici nesou dva lidé.'),
 'matrace90':('Matrace 90 × 200','Matrace','matrace','Větší matrace 180 × 200 projde jen ohnutá nebo srolovaná.'),
 'celo':('Čelo postele','Čelo postele','latka','Postel se nese po dílech, čelo je největší z nich.'),
 'tv75':('Televize 75″ v krabici','Televize 75″','krabice','Televize se má nést nastojato, nikdy naležato displejem dolů.'),
 'tv85':('Televize 85″ v krabici','Televize 85″','krabice','Televize se má nést nastojato, nikdy naležato displejem dolů.'),
 'lednice':('Lednice vysoká 203 cm','Lednice','bila','Po nesení šikmo nechat několik hodin stát, než se zapne. Přesnou dobu udává návod.'),
 'pohovkadil':('Díl pohovky','Díl pohovky','latka','Pohovku vybrat takovou, která se dá rozložit na díly.'),
 'stul':('Deska jídelního stolu','Deska stolu','drevo','Nohy se nesou zvlášť.'),
 'ostruvek':('Deska ostrůvku','Deska ostrůvku','drevo','Deska z jednoho kusu. Kámen silný 5 cm by vážil kolem 350 kg, po schodech se nese jen dřevo nebo tenká deska.'),
 'vana':('Vana','Vana','bila',''),'pracka':('Pračka','Pračka','bila','Před nesením zajistit buben přepravními šrouby.')}
T=np.load('prekazky.npy');O={}
def chyba(a,b,m,L):
    d=b[:3]-a[:3];n=np.linalg.norm(d)
    best=9
    for t in np.linspace(0,1,21):
        y=np.r_[a[:3]+t*d,slerp(a[3:],b[3:],t)];e=np.linalg.norm(y[:3]-m[:3])+L*2*np.arccos(min(1,abs(y[3:]@m[3:])));best=min(best,e)
    return best
for k,(n,s,m,t) in N.items():
    c=[json.load(open(f)) for f in glob.glob(f'v_{k}_*.json')];ok=[x for x in c if x['ok']]
    if not ok: print(k,'NEMÁ CESTU',[(x['v'],x['etapa']) for x in c]);continue
    x=max(ok,key=lambda q:q['v']);C=np.array(x['C']);L=max(x['d'])/2;o=[0];i=0;w=Svet(T,x['d'],0)
    while i<len(C)-1:
        j=min(i+1,len(C)-1)
        while j+1<len(C) and j-i<25 and all(chyba(C[i],C[j+1],C[q],L)<.004 for q in range(i+1,j+1)): j+=1
        o.append(j);i=j
    D=C[o];s_=0
    for a,b in zip(D,D[1:]):
        nn=max(2,int(np.ceil((np.linalg.norm(a[:3]-b[:3])+L*2*np.arccos(min(1,abs(a[3:]@b[3:]))))/.01)))
        s_+=sum(w.kol(a[:3]+q*(b[:3]-a[:3]),slerp(a[3:],b[3:],q)) for q in np.linspace(0,1,nn))
    O[k]=dict(n=n,s=s,m=m,d=x['d'],ok=1,v=x['v'],cil=x['cil'],C=[[round(float(v),4) for v in q] for q in D],**(dict(t=t) if t else {}));print(k,'vůle',x['v'],len(C),'->',len(D),'srážky',s_)
json.dump(O,open(sys.argv[1],'w'),ensure_ascii=False,separators=(',',':'))
