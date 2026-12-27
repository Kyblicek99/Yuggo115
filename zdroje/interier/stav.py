# Interiér: z původního modelu ze SolidWorks udělá interier.glb (int.pkl vyrobí vyber.py, v repozitáři není)
import pickle,re,json,numpy as np,trimesh,fast_simplification as fs,unicodedata,collections
from PIL import Image
from trimesh.visual.material import PBRMaterial
from trimesh.visual import TextureVisuals
P=pickle.load(open('int.pkl','rb'))
SHELL=re.compile(r'^(SKLEP_SKLEP|FLOOR PLAN|D.*BYT|3NPWALL|4NPWALL|4NP$|D.*3NP$|FAS|NOS)',re.I)
def norm(s): return unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().replace('\x08','').replace('\x0c','').replace('\x04','')
R=[ # (vzor, materiál)
 (r'SV.?TLO|SVITIDLO|NYMANE LIGHT|LED|ZAROV','int_svetlo'),(r'ZRCADLO','int_zrcadlo'),
 (r'Yaprak|STROMEK|branch','int_zelen'),(r'Stone|Vazo|Pot|podstava','int_keramika'),
 (r'^Z.{0,3}(\b|$)|Z.{0,2} - NEW|ZAV.S|ZACLON','int_zaves'),(r'KOBEREC','int_koberec'),
 (r'Rohov.*seda|GAU|LAVI.?A$|POLST','int_textil_s'),(r'postel|POSTEL|MATRACE','int_textil_b'),
 (r'wieltje|verstelling|sterpoot|armleuning|beugel|rugleuning|schelp|zitting|bevest','int_cerna'),
 (r'CHAIR|IDLE|SEDACKA','int_textil_t'),
 (r'televiz|MONITOR|PC CASE|SOUNDBAR|REPRODUKTOR|DECO|UPPSPEL','int_cerna'),
 (r'UMYVADLO|VANA|JIKA|WC|SPRCHOV.*KOUT|LYRA|LAUFEN|PRA.?A|WASHTOWER|DV.*_|DVE|OBLO|radiator|TOPN|KLIMAT|PANELING|PANELY|LI.?TA|STROPN','int_bila'),
 (r'REG_|RAKEV|EHLPRKNO|SUVKA|zuiger|COVER','int_kov'),(r'SYMFON|SUBWOOF|Q930|VYSAVA|NYMANE','int_cerna'),(r'^D.?4NP|LAVI|PRACOVNST','int_drevo'),(r'PRA.?.?A|PARAPET|LEV','int_bila'),(r'BATERIE|KOHOUTEK|UPE|NOSN|LEV NA|DR.|VODA|TOPEN|VZDUCH|REG_','int_kov'),
 (r'PODLAHA|ST. |TIMBER|KNIHOVNA|STOLEK|DESK|EKET|BESTA|BOTN|POLICE|DUB|KUCHY.*DV|SK.*KOUPELNA|KUCHYNSKA|PRACOVNI|NON','int_drevo'),
 (r'PAX|KUCHY|ZHOD|ZACHOD|Z.CHOD|SKR','int_kasmir'),(r'Ikea Box','int_box'),(r'OBRAZ','int_obraz'),
 (r'STEP|stp|Pillar|Rueda|Motor|HOLDER|JAW|SCREW|BEAM|COLUMN|GUIDE|roulement|PNEU|MCJQ|compressor|Predet','int_stroj'),
 (r'LAMPA|Z.SUVKA|VYP|ZASUV','int_kov')]
R=[(re.compile(a,re.I),b) for a,b in R]
M={'int_omitka':([.90,.885,.855],.95,0),'int_strop':([.93,.93,.92],.95,0),'int_sklep_z':([.86,.85,.83],.95,0),
 'int_podlaha':(None,.55,0),'int_dlazba':(None,.45,0),'int_schod':([.62,.47,.33],.55,0),
 'int_svetlo':([.98,.93,.84],.4,0),'int_zrcadlo':([.82,.85,.87],.04,1),'int_zelen':([.13,.27,.09],.8,0),'int_keramika':([.62,.58,.53],.7,0),
 'int_zaves':([.70,.66,.60],.95,0),'int_koberec':([.72,.69,.64],1,0),'int_textil_s':([.42,.43,.43],.95,0),'int_textil_b':([.80,.78,.74],.95,0),'int_textil_t':([.24,.30,.29],.9,0),
 'int_okno':([.05,.05,.055],.45,0),'int_cerna':([.035,.035,.04],.5,.1),'int_bila':([.88,.88,.87],.35,0),'int_kov':([.55,.56,.58],.35,.8),'int_drevo':([.50,.35,.22],.55,0),'int_kasmir':([.72,.69,.63],.45,0),
 'int_box':([.55,.60,.64],.6,0),'int_obraz':([.35,.42,.46],.8,0),'int_stroj':([.16,.30,.36],.5,.4),'int_jine':([.66,.64,.61],.7,0)}
def prkna(n=512):
    r=np.random.default_rng(3);a=np.zeros((n,n,3));k=8;w=n//k
    y,x=np.mgrid[0:n,0:n]
    for i in range(k):
        s=slice(i*w,(i+1)*w);o=r.integers(0,n);yy=(y[:,s]+o)%n
        for h in range(2):
            m=(yy//(n//2))==h;b=np.array([.60,.44,.29])*(.86+.22*r.random());g=np.zeros_like(yy,float)
            for f in (1,2,4): g+=np.sin((x[:,s]/w*2*np.pi*f*1.7+3*np.sin(2*np.pi*yy/n*f+r.random()*6)))/f
            g=g*.028+r.normal(0,.012,yy.shape);a[:,s][m]=(b*(1+g[...,None]))[m]
        a[:,i*w:i*w+2]*=.55
        for h in (0,n//2): a[(h-o)%n,s]*=.55
    return Image.fromarray((a.clip(0,1)**1*255).astype('uint8'))
def dlazba(n=512):
    r=np.random.default_rng(4);a=np.zeros((n,n,3));h=n//2
    for i in range(2):
        for j in range(2):
            b=np.array([.60,.59,.57])*(.95+.1*r.random());q=r.normal(0,1,(16,16));q=np.array(Image.fromarray(q.astype('f')).resize((h,h),3));a[i*h:(i+1)*h,j*h:(j+1)*h]=b*(1+.035*q[...,None])
    for k in (0,h): a[k:k+3]=.42;a[:,k:k+3]=.42
    return Image.fromarray((a.clip(0,1)*255).astype('uint8'))
TEX={'int_podlaha':prkna(),'int_dlazba':dlazba()}
B=collections.defaultdict(list);drop=0
def area(T): return np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1)/2
def sm(T):
    c=T.mean(1);n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);n/=np.linalg.norm(n,axis=1)[:,None]+1e-9;y=c[:,1];x=c[:,0];z=c[:,2]
    m=np.full(len(T),'int_omitka',object);up=n[:,1]>.9;m[n[:,1]<-.9]='int_strop';m[y<2090]='int_sklep_z';m[(y<2110)&(n[:,1]<-.9)]='int_strop'
    m[up]='int_podlaha';m[up&(y<2100)]='int_dlazba'
    m[up&(np.abs(y-8600)<40)&(x<2170)&(z>5000)]='int_dlazba';m[up&(np.abs(y-11400)<40)&(x>2400)&(x<4520)&(z>900)&(z<3100)]='int_dlazba'
    m[up&(x<2240)&(z<3300)&((y>8610)&(y<11390))]='int_schod';return m
nez=collections.Counter()
for path,T in P:
    n=norm(str(path[-1]));full=norm(' '.join(map(str,path[1:])))
    if 'SKLEP_SKLEP' in n: T=T[~((T[:,:,2].min(1)>430)&(T[:,:,2].max(1)<515)&(T[:,:,0].min(1)>5400)&(T[:,:,0].max(1)<7950))]
    if re.match(r'(DUP )?D.*3NP$',n): continue   # pomocná deska přes celé patro, zakrývá i schodiště
    if n.startswith('DV') and abs(T[:,:,1].min()-8600)<20 and T[:,:,0].min()<300 and T[:,:,0].max()<1100: print('otevřené dveře',n);continue
    ext=np.ptp(T.reshape(-1,3),axis=0)
    if ext.max()<60 or 'PROSTOR DVE' in n: drop+=len(T);continue
    if re.match('OKEN|PARAPET_',n) and 'PARAPET' not in n: continue
    if n.startswith('OKNO'):
        g=trimesh.Trimesh(T.reshape(-1,3),np.arange(len(T)*3).reshape(-1,3),process=False);g.merge_vertices(digits_vertex=1);keep=np.ones(len(g.faces),bool)
        for f in g.facets:
            q=g.triangles[f];d=np.sort(np.ptp(q.reshape(-1,3),axis=0));a_=area(q).sum()
            if d[1]>230 and a_>.75*d[1]*d[2]: keep[f]=False
        B['dup_int_okno'].append(g.triangles[keep]);continue
    if n.startswith('DUP '):
        m=sm(T)
        for k in set(m): B['dup_'+k].append(T[m==k])
        continue
    if SHELL.match(n):
        m=sm(T)
        for k in set(m): B[k].append(T[m==k])
        continue
    if len(T)>160:
        V,F=trimesh.grouping.unique_rows(np.round(T.reshape(-1,3),2))[0:2];Vv=T.reshape(-1,3)[V];Ff=F.reshape(-1,3);Ff=Ff[(Ff[:,0]!=Ff[:,1])&(Ff[:,1]!=Ff[:,2])&(Ff[:,0]!=Ff[:,2])]
        cil=int(max(120,min(5200,len(Ff)*(.05 if re.search('STEP|stp',full) else .20 if len(Ff)>900 else .45),ext.max()*(3 if ext.max()>300 else 1.6))))
        if len(Ff)>cil:
            v2,f2=fs.simplify(Vv.astype('f'),Ff.astype('i4'),target_count=cil,agg=5);T=v2[f2].astype(float)
    k=next((b for a,b in R if a.search(n)),None) or next((b for a,b in R if a.search(full)),None)
    if not k: nez[n]+=len(T);k='int_jine'
    B[k].append(T)
print('bez zařazení',nez.most_common(25))
def kv(x0,x1,y0,y1,z0,z1): return trimesh.creation.box(bounds=[[x0,y0,z0],[x1,y1,z1]]).triangles
# schodiště, která v modelu nejsou: dopočtená podle řezu A-A (odhad)
def rameno(x0,x1,z0,z1,y0,y1,n):
    h=(y1-y0)/n;d=(z1-z0)/(n-1) if n>1 else 0
    for i in range(n-1):
        a,b=sorted((z0+i*d,z0+(i+1)*d));t=y0+(i+1)*h;B['int_schod'].append(kv(x0,x1,t-35,t,a-(20 if d<0 else 20),b+20));B['int_omitka'].append(kv(x0+4,x1-4,t-h-90,t-35,a,b))
rameno(170,1190,330,2212,1050,2400,8)
for y,zk in ((2400,2212),(5500,3247)):
    B['int_schod'].append(kv(168,2166,y-35,y,2205,3061));B['int_strop'].append(kv(168,2166,y-190,y-35,2205,3061))
    p=y+9*3100/18;rameno(1230,2166,2212,720,y,p,9);B['int_schod'].append(kv(170,2166,p-35,p,40,740));B['int_omitka'].append(kv(170,2166,p-160,p-35,40,740))
    rameno(170,1190,720,zk,p,y+3100,9)
OT=[[.54,1.08,-.75,1.84,3.12,-.2],[5.40,.03,-.70,7.98,1.90,.12],[6.20,.03,8.60,7.63,1.95,9.22]]
sc=trimesh.Scene();cel=0
for k,L in B.items():
    T=np.concatenate(L)/1000.;a=area(T);T=T[a>1e-7];T[:,:,2]-=.30
    for b in OT: c=T.mean(1);T=T[~((c>np.array(b[:3])).all(1)&(c<np.array(b[3:])).all(1))]
    m=trimesh.Trimesh(T.reshape(-1,3),np.arange(len(T)*3).reshape(-1,3),process=False);m.merge_vertices(digits_vertex=5)
    m.update_faces(m.nondegenerate_faces());m=trimesh.graph.smooth_shade(m,angle=np.radians(32)) if k.replace('dup_','') not in('int_podlaha','int_dlazba','int_omitka','int_strop') else trimesh.Trimesh(m.triangles.reshape(-1,3),np.arange(len(m.faces)*3).reshape(-1,3),process=False)
    k0=k;k=k.replace('dup_','');c,r,me=M[k];n=np.asarray(m.vertex_normals)
    if k in TEX: mat=PBRMaterial(name=k0,baseColorTexture=TEX[k],roughnessFactor=r,metallicFactor=0);uv=m.vertices[:,[0,2]]/(1.12 if k=='int_podlaha' else 1.2);m=trimesh.Trimesh(m.vertices,m.faces,vertex_normals=n,visual=TextureVisuals(uv=uv,material=mat),process=False)
    else: m=trimesh.Trimesh(m.vertices,m.faces,vertex_normals=n,visual=TextureVisuals(material=PBRMaterial(name=k0,baseColorFactor=[int(255*(v**(1/2.2) if 0 else v)) for v in c]+[255],roughnessFactor=r,metallicFactor=me)),process=False)
    cel+=len(m.faces);sc.add_geometry(m,node_name=k0,geom_name=k0)
print('trojúhelníků',cel,{k:sum(map(len,v)) for k,v in B.items()},'vynecháno',drop)
extra={'jug115_interier':1,'vnitrek':[.10,-.02,-.535,8.42,14.3,9.75],'otevrit':OT,
 'pohledy':[['Garáž',[6.7,1.63,.6],[6.5,1.2,7]],['Sklep',[3.1,1.63,7.7],[.8,1.1,5.6]],['1. NP',[4.75,4.03,5.6],[7.7,3.2,7.0]],['2. NP',[4.75,7.13,3.6],[7.8,6.5,7.6]],
  ['Obývací pokoj',[3.4,10.23,4.6],[7.4,9.2,1.0]],['Ložnice',[2.9,10.23,8.7],[5.3,9.2,6.9]],['Pracovna',[5.2,13.03,1.2],[7.9,12.2,3.5]],['Pokoj v podkroví',[3.1,13.03,5.5],[1.0,12.0,7.8]]],
 'svetla':[[6.6,2.0,1.7],[6.6,2.0,5.2],[6.6,2.0,7.6],[1.9,2.0,6.6],[3.0,2.0,3.2],[1.3,2.0,3.2],[6.2,5.1,1.9],[6.4,5.1,5.8],[2.0,5.1,6.8],[3.1,5.1,2.6],[6.2,8.2,1.9],[6.4,8.2,5.8],[2.0,8.2,6.8],[3.1,8.2,2.6],[6.4,10.9,1.2],[5.6,10.9,4.2],[3.3,10.9,3.6],[1.2,10.9,6.6],[4.6,10.9,7.6],[7.4,10.9,7.8],[1.2,13.7,2.0],[3.4,13.7,1.7],[6.6,13.7,1.9],[4.0,13.7,3.7],[2.0,13.7,6.4],[6.9,13.7,6.4]]}
sc.metadata.update(extra);sc.export('i0.glb',extras=None) if 0 else open('i0.glb','wb').write(trimesh.exchange.gltf.export_glb(sc,include_normals=True))
json.dump(extra,open('extra.json','w'),ensure_ascii=False)
