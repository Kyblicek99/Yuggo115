import pickle,lzma,numpy as np,re
A=pickle.load(open('../house_v3.pkl','rb'));B=pickle.load(lzma.open('/home/user/yuggo115/zdroje/house_v3.pkl.xz'))
key=lambda T:np.sort(np.round(T.reshape(len(T),-1,3)/2).astype(np.int64)@np.array([1,100003,10000600009]),axis=1)
pub=set()
for p in B:
    V=np.asarray(p[1]);F=np.asarray(p[2])
    if len(F): pub.update(map(tuple,key(V[F])))
out=[];seen=set()
for p in A:
    V=np.asarray(p[1],float);F=np.asarray(p[2]);n=str(p[0][-1])
    if not len(F): continue
    T=V[F];c=T.mean(1)
    if re.search('Superb|jant|Worker',n,re.I): continue
    i=(c[:,0]>-90)&(c[:,0]<8600)&(c[:,2]>-320)&(c[:,2]<10010)&(c[:,1]<14500)
    if not i.any(): continue
    if n.startswith('OKNO'):
        out.append((list(p[0])[:-1]+['OKNO '+n],T)) if ('o',n,tuple(V.min(0).round())) not in seen else None;seen.add(('o',n,tuple(V.min(0).round())));continue
    k=key(T);np_=np.array([tuple(q) not in pub for q in k])
    lo=T.min(1);hi=T.max(1);A0=np.array([100,-20,-150]);A1=np.array([8420,14300,10050]);v=((hi>A0)&(lo<A1)).all(1)&~np_&(not re.search('OKNO|OKEN|ZAHRADA|TERCA|BALK|POPEL',n))
    if v.any():
        sg=('d',n,len(F),tuple(V.min(0).round()))
        if sg not in seen: seen.add(sg);out.append((list(p[0])[:-1]+['DUP '+n],T[v]))
    i&=np_
    if not i.any(): continue
    sig=(n,tuple(V.min(0).round()),tuple(V.max(0).round()),len(F))
    if sig in seen: continue
    seen.add(sig);out.append((p[0],T[i]))
pickle.dump(out,open('int.pkl','wb'));print(len(out),sum(len(t) for _,t in out))
