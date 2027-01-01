"""kvádr mezi trojúhelníky domu: kontrola srážek (python-fcl) a hledání cesty dvěma stromy náhodných poloh proti sobě (RRT)"""
import numpy as np,fcl,time
from scipy.spatial.transform import Rotation as Ro
def bvh(T):
    T=T[np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1)>1e-8];V=T.reshape(-1,3);m=fcl.BVHModel();m.beginModel(len(V),len(T));m.addSubModel(V,np.arange(len(V)).reshape(-1,3));m.endModel();return fcl.CollisionObject(m)
RQ=fcl.CollisionRequest(num_max_contacts=1)
class Svet:
    def __init__(s,T,dim,vule=.01):
        s.env=bvh(T);s.box=fcl.CollisionObject(fcl.Box(*[d+2*vule for d in dim]));s.dim=np.array(dim);s.n=0;s.r=np.sort(dim)[::-1][:2];s.L=max(dim)/2
    def kol(s,p,q):
        s.n+=1;s.box.setTransform(fcl.Transform(q[[3,0,1,2]],p));return fcl.collide(s.env,s.box,RQ,fcl.CollisionResult())>0
def qdist(a,b): return 2*np.arccos(np.clip(np.abs(a@b.T if a.ndim>1 else a@b),0,1))
def slerp(a,b,t):
    d=a@b
    if d<0: b=-b;d=-d
    if d>.9995: q=a+t*(b-a)
    else: th=np.arccos(d);q=(np.sin((1-t)*th)*a+np.sin(t*th)*b)/np.sin(th)
    return q/np.linalg.norm(q)
PL=np.array([(.95,1.9,-1.6),(.9,2.0,-.2),(.7,2.2,.6),(.7,2.9,1.8),(1.2,3.3,2.2),(1.7,3.5,1.6),(1.7,4.4,.2),(1.2,5.0,.1),(.7,5.2,.5),(.7,6.3,1.8),(1.2,6.5,2.2),(1.7,6.6,1.6),(1.7,7.5,.2),(1.2,8,.1),(.7,8.3,.5),(.7,9.8,2.4),(.8,9.9,3.6),(2.5,9.9,3.6),(5,9.9,2.5)])
PL4=np.array([(.8,10.05,3.6),(1.7,10.1,3.3),(1.7,10.6,2.2),(1.7,11.3,1.0),(1.2,11.6,.3),(.7,11.8,.6),(.7,12.5,1.9),(.7,12.9,3.5),(2.,12.9,3.6),(3.05,12.9,4.0),(3.05,12.9,5.2),(2,13,6.5)])
def cara(P):
    global PL,_d
    PL=P;_d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
_d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(PL,axis=0),axis=1))]
_Z=[0,1]
def na_ceste(u): return np.array([np.interp(u*_d[-1],_d,PL[:,i]) for i in range(3)])
def bod(g,lo,hi):
    if g.random()<.1: return lo+g.random(3)*(hi-lo)
    
    for _ in range(50):
        p=na_ceste(g.random())+g.normal(size=3)*[.35,.4,.35]
        if (p>=lo).all() and (p<=hi).all(): return p
    return lo+g.random(3)*(hi-lo)
def box(a,b): import trimesh; return trimesh.creation.box(bounds=[a,b]).triangles
def natoc(g,dim):
    u=g.random()
    if u<.25: q=g.normal(size=4);return q/np.linalg.norm(q)
    k=int(np.argmax(dim));a=np.array([0,1.,0]) if u<.75 else np.array([g.normal()*.3,g.normal()*.6,1.]);a=a+g.normal(size=3)*(.25 if g.random()<.6 else .7);a/=np.linalg.norm(a)
    e=np.eye(3)[k];R0=Ro.align_vectors([a],[e])[0];return (Ro.from_rotvec(a*g.random()*2*np.pi)*R0).as_quat()
def hledej(w,start,cil,lo,hi,cas=60,seed=0,krok=.25,biasy=None):
    """obousměrný RRT; start, cil = (p,q)"""
    g=np.random.default_rng(seed);t0=time.time();W=.6*w.L
    A=[np.zeros((60000,7)),np.zeros(60000,int),1];B=[np.zeros((60000,7)),np.zeros(60000,int),1];A[0][0]=np.r_[start];B[0][0]=np.r_[cil];A[1][0]=B[1][0]=-1
    def bl(S,x): D=np.linalg.norm(S[0][:S[2],:3]-x[:3],axis=1)+W*2*np.arccos(np.clip(np.abs(S[0][:S[2],3:]@x[3:]),0,1));i=int(D.argmin());return i,D[i]
    def jdi(a,x,d):
        k=min(1,krok/d) if d>1e-9 else 1;n=max(1,int(np.ceil(k*d/.03)));last=None
        for j in range(1,n+1):
            t=k*j/n;y=np.r_[a[:3]+t*(x[:3]-a[:3]),slerp(a[3:],x[3:],t)]
            if w.kol(y[:3],y[3:]): return last,False
            last=y
        return last,k==1
    def pridej(S,i,y): S[0][S[2]]=y;S[1][S[2]]=i;S[2]+=1;return S[2]-1
    def cesta(S,i):
        o=[]
        while i>=0: o.append(S[0][i]);i=S[1][i]
        return o
    it=0;sw=False
    while time.time()-t0<cas and A[2]<59000 and B[2]<59000:
        it+=1;S,R=(A,B) if it%2 else (B,A);p=bod(g,lo,hi);q=natoc(g,w.dim);x=np.r_[p,q]
        i,d=bl(S,x);y,_=jdi(S[0][i],x,d)
        if y is None: continue
        k=pridej(S,i,y);i,d=bl(R,y)
        while True:
            z,ok=jdi(R[0][i],y,d)
            if z is None: break
            i=pridej(R,i,z);d=np.linalg.norm(z[:3]-y[:3])+W*2*np.arccos(min(1,abs(z[3:]@y[3:])))
            if d<1e-6:
                a=cesta(S,k)[::-1];b=cesta(R,i);c=a+b[1:];
                if S is B: c=c[::-1]
                return np.array(c),time.time()-t0,(A[2],B[2])
            if not ok and len(z)==0: break
            if not ok and d>=1e9: break
            if not ok:
                if np.linalg.norm(z-R[0][R[1][i]])<1e-9: break
                z2,_=jdi(z,y,d)
                if z2 is None: break
    hledej.A=A[0][:A[2]].copy();hledej.B=B[0][:B[2]].copy();return None,time.time()-t0,(A[2],B[2])
