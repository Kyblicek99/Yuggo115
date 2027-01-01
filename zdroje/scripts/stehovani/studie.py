"""cesta jednoho předmětu od vchodu do pokoje: python3 studie.py KLÍČ "(šířka,výška,délka)" CÍL VŮLE SEKUND; seznam předmětů je v predmety.txt

Nenalezená cesta není důkaz, že předmět neprojde, jen že ji program za daný čas nenašel."""
import rrt,sys,json,time
from rrt import *
T=np.load('prekazky.npy')
SCH=[(.95,2.3,-2.6),(1.2,3.5,2.2),(1.2,6.6,2.2),(1.2,8.1,.1),(.8,10.05,3.6)]
PO=[(.95,2.0,-2.6),(.95,1.9,-1.6)]+[tuple(p) for p in rrt.PL[1:16]]+[(.8,10.05,3.6)]
CIL={'obyvak':([(5.,10.2,2.5)],[(.8,10.05,3.6),(2.4,10.,3.6),(5,10.1,2.5)]),
 'loznice':([(3.0,10.1,5.2),(4.6,10.1,8.)],[(.8,10.05,3.6),(2.4,10.,3.65),(3.1,10,4.6),(2.9,10,6.2),(2.9,10,6.9),(3.1,10,7.5),(4.6,10,8.)]),
 'koupelna':([(3.2,10.1,4.9),(1.4,10.1,5.2)],[(.8,10.05,3.6),(2.4,10.,3.65),(3.2,10,4.5),(3.0,10,5.2),(2.2,10,5.2),(1.4,10,5.2)]),
 'technicka':([(3.2,10.1,5.6),(1.6,10.1,6.24)],[(.8,10.05,3.6),(2.4,10.,3.65),(3.2,10,4.5),(3.0,10,6.24),(2.2,10,6.24),(1.5,10,6.24)]),
 'pokoj4':([(1.0,11.9,.4),(1.2,13.1,3.7),(2.,13.,6.5)],[tuple(p) for p in rrt.PL4])}
def volna(w,p,sd,rov=False):
    g=np.random.default_rng(sd);k=int(np.argmax(w.dim))
    for i in range(30000):
        s=.15+.25*min(1,i/3000);r=np.array(p)+g.normal(size=3)*s
        if rov:
            a=Ro.from_euler('y',g.integers(0,4)*90,degrees=True);b=[Ro.identity(),Ro.from_euler('x',90,degrees=True),Ro.from_euler('z',90,degrees=True)][g.integers(0,3)];q=(a*b).as_quat()
        else: q=natoc(g,w.dim)
        if not w.kol(r,q): return np.r_[r,q]
def zkrat(w,C,sec=8,seed=0):
    g=np.random.default_rng(seed);t0=time.time();W=.6*w.L
    d=lambda a,b:np.linalg.norm(a[:3]-b[:3])+W*2*np.arccos(min(1,abs(a[3:]@b[3:])))
    def volno(a,b):
        n=max(2,int(np.ceil(d(a,b)/.025)))
        for j in range(1,n):
            t=j/n
            if w.kol(a[:3]+t*(b[:3]-a[:3]),slerp(a[3:],b[3:],t)): return False
        return True
    C=[c for i,c in enumerate(C) if i==0 or d(c,C[i-1])>1e-6]
    while time.time()-t0<sec:
        L=np.r_[0,np.cumsum([d(a,b) for a,b in zip(C,C[1:])])];u=np.sort(g.random(2)*L[-1])
        if g.random()<.7: u[1]=min(L[-1],u[0]+g.random()*2.5)
        i,j=np.searchsorted(L,u,side='right')-1;j=min(j,len(C)-2);i=min(i,len(C)-2)
        if i==j: continue
        P=[]
        for k,x in ((i,u[0]),(j,u[1])):
            t=(x-L[k])/max(1e-9,L[k+1]-L[k]);P.append(np.r_[C[k][:3]+t*(C[k+1][:3]-C[k][:3]),slerp(C[k][3:],C[k+1][3:],t)])
        if volno(P[0],P[1]): C=C[:i+1]+P+C[j+1:]
    L=np.r_[0,np.cumsum([d(a,b) for a,b in zip(C,C[1:])])];return np.array(C),L[-1]
def jed(dim,cil,cas=20,vule=.01,pok=2,hl=2):
    w=Svet(T,dim,vule);b,c=CIL[cil];B=SCH+b;C=[];a=volna(w,B[0],0,True);o=[]
    for i in range(1,len(B)):
        if i==1: rrt.cara(np.array(PO))
        if i==len(SCH): rrt.cara(np.array(c))
        ok=False
        for s in range(pok):
            e=volna(w,B[i],s+7*i,i==len(B)-1)
            if e is None: continue
            lo=np.minimum(B[i-1],B[i])-[1.3,1.2,1.5];hi=np.maximum(B[i-1],B[i])+[1.3,1.2,1.5]
            if i<len(SCH) or cil=='pokoj4': lo[2]=min(lo[2],-.8);hi[2]=max(hi[2],4.2)
            r,t,n=hledej(w,a,e,lo,hi,cas,s)
            if r is not None: C+=list(r);a=e;ok=True;o.append(round(t,1));break
        if not ok: return None,i,o
    return zkrat(w,C,12),len(B),o
if __name__=='__main__':
    k,d,cil=sys.argv[1],eval(sys.argv[2]),sys.argv[3];v=float(sys.argv[4]);c,i,o=jed(d,cil,float(sys.argv[5]),v)
    print(k,d,cil,v,'ANO %d bodů %.1f m'%(len(c[0]),c[1]) if c else 'NE v etapě %d'%i,o,flush=True)
    json.dump(dict(k=k,d=d,cil=cil,v=v,ok=bool(c),etapa=i,C=c[0].round(4).tolist() if c else None),open(f'v_{k}_{int(v*100)}.json','w'))
