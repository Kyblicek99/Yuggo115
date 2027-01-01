"""překážky pro stěhování z hotového modelu: stavba, zábradlí, zárubně; křídla vysazená, nábytek pryč"""
import trimesh,numpy as np,json
import sys
S=sys.argv[1]   # složka se sestaveným interiérem (i0.glb a extra.json)
s=trimesh.load(S+'/i0.glb');E=json.load(open(S+'/extra.json'));E=E if isinstance(E,dict) else E[0]
STAVBA={'int_stena_s','int_strop','int_sklep_z','int_omitka','int_dlazba','int_podlaha','int_obklad_s','int_stena_b','int_dlazba_v','int_obklad_v','int_podlaha_s','int_dub','int_stuk','int_stena_k','int_kremove','int_schod','int_okno','int_rimsa','int_sokl'}
VEN={'int_zelen','int_papir','int_textil_b','int_kvet','int_zelene'}
DV=[d for d in E['dvere'] if d['n'] in('Dveře',) and d['b'][1]>8.9];A=[]
for n in s.graph.nodes_geometry:
    if '~' in n: continue
    M,g=s.graph[n];m=s.geometry[g];k=m.visual.material.name;T=trimesh.transform_points(m.vertices,M)[m.faces];c=T.mean(1);a,b=T.min(1),T.max(1)
    q=np.zeros(len(T),bool);sch=(c[:,0]<2.3)&(c[:,2]<3.25)
    if k not in VEN: q|=sch&(c[:,1]>.9)
    if k in STAVBA: q|=(c[:,1]>8.9)
    else:
        for d in DV:
            B=d['b'];lo=np.array([B[0]-.12,B[1]-.05,B[2]-.12]);hi=np.array([B[3]+.12,B[4]+.15,B[5]+.12]);q|=((a>=lo)&(b<=hi)).all(1)
        q&=~((k in('int_textil_t',))&~sch)
    A.append(T[q])
bx=lambda a,b:trimesh.creation.box(bounds=[a,b]).triangles
A+=[bx([1.44,1.05,-.6],[1.86,3.16,-.5]),bx([.53,3.15,-.6],[1.86,3.5,-.5])]
A+=[bx([.1,3.5,-.62],[2.25,14.6,-.5]),bx([2.3,8.9,-.62],[8.4,11.6,-.5]),bx([.1,8.9,9.5],[8.4,14.6,9.6]),bx([2.3,11.7,.4],[8.4,14.6,.5])]      # okna: ven z domu se nevyklání
T=np.concatenate(A);np.save('prekazky.npy',T);print(len(T))
