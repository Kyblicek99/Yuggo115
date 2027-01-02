# Interiér: z původního modelu ze SolidWorks udělá interier.glb (int.pkl vyrobí vyber.py, v repozitáři není)
import pickle,re,json,numpy as np,trimesh,fast_simplification as fs,unicodedata,collections
from PIL import Image
from trimesh.visual.material import PBRMaterial
from trimesh.visual import TextureVisuals
P=pickle.load(open('int.pkl','rb'))
SHELL=re.compile(r'^(SKLEP_SKLEP|FLOOR PLAN|D.*BYT|3NPWALL|4NPWALL|4NP$|D.*3NP$|FAS|NOS)',re.I)
def norm(s): return unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().replace('\x08','').replace('\x0c','').replace('\x04','')
R=[ # (vzor, materiál)
 (r'^RAKEV','int_rakev'),(r'^PNEUMATIKA','int_pneu'),(r'^HRANOL','int_kvh'),(r'^Ikea Box','int_box_p'),      # garáž: střešní box Thule, pneumatiky, trámky KVH a průhledné boxy (#274, #276, #277)
 (r'^PRACOVNST|ST - TIMBER|^DESK','int_stul'),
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
M={'int_pracka':([.89,.89,.90],.22,0),'int_gumove':([.10,.10,.105],.7,0),'int_nerez':([.52,.51,.50],.32,.55),'int_lednice':([.90,.91,.92],.35,0),'int_kuchyn_v':([.70,.67,.61],.5,0),'int_sklo_n':([.86,.90,.91],.05,0),'int_robot':([.735,.640,.500],.22,0),'int_drevo_t':([.40,.24,.13],.7,0),
 'int_omitka':([.90,.885,.855],.95,0),'int_strop':([.93,.93,.92],.95,0),'int_sklep_z':([.90,.895,.88],.95,0),
 'int_podlaha':(None,.42,0),'int_dlazba':(None,.5,0),'int_tablet':(None,.25,0),'int_oblozeni':([.80,.775,.715],.72,0),'int_schod':(None,.5,0),'int_podlaha_s':(None,.42,0),'int_beton':(None,.24,0),'int_beton_s':(None,.32,0),'int_teraco_t':(None,.22,0),'int_stul':(None,.42,0),'int_rohoz':(None,.9,0),'int_dub':(None,.45,0),
 'int_obklad_s':(None,.35,0),'int_zelene':(None,.10,0),'int_kremove':(None,.10,0),'int_travertin':(None,.5,0),'int_stuk':(None,.75,0),'int_obklad_v':(None,.55,0),'int_dlazba_v':(None,.42,0),'int_joy_m':([.055,.30,.46],.45,0),'int_joy_c':([.72,.13,.075],.45,0),'int_sokl':([.84,.83,.80],.5,0),'int_ocel':([.021,.022,.024],.58,.5),'int_bronz':([.33,.185,.085],.34,1),'int_bronz_s':([.40,.235,.115],.40,.45),'int_mosaz':([0.612,0.388,0.133],.28,1),
 'int_svetlo':([.98,.93,.84],.4,0),'int_zrcadlo':([.82,.85,.87],.04,1),'int_zelen':([0.148,0.190,0.082],.8,0),'int_keramika':([.66,.585,.485],.7,0),
 'int_zaves':([0.699,0.629,0.516],.95,0),'int_koberec':(None,1,0),'int_textil_s':([0.793,0.745,0.646],.95,0),'int_textil_b':([.80,.75,.67],.95,0),'int_textil_w':([.86,.85,.83],.95,0),'int_textil_t':([0.516,0.442,0.337],.9,0),
 'int_okno':([.024,.024,.027],.45,.2),'int_vrata':([.024,.024,.024],.55,.1),'int_svetlo_h':([.98,.93,.84],.4,0),'int_stinidlo_h':([.95,.89,.78],.9,0),'int_cerna':([.035,.035,.04],.5,.1),'int_bila':([.88,.88,.87],.35,0),'int_kov':([.55,.56,.58],.35,.8),'int_kov_b':([.74,.75,.76],.38,.35),'int_drevo':(None,.5,0),'int_kasmir':([0.736,0.681,0.579],.45,0),
 'int_box':([.55,.60,.64],.6,0),'int_obraz':(None,.8,0),'int_terazo':(None,.3,0),'int_osb':(None,.8,0),'int_dub_s':(None,.5,0),'int_stena_b':([0.612,0.555,0.456],.8,0),'int_stena_s':([.640,.560,.450],.8,0),'int_med':([.37,.215,.118],.34,1),'int_keramika_b':([.92,.91,.89],.12,0),'int_kuchyn_m':([.004,.004,.004],.95,0),'int_kuchyn_g':([.30,.30,.31],.38,.5),**{'int_kuchyn_'+q:([0.664,0.604,0.508],.4,0) for q in 'dho'},'int_kuchyn_p':(None,.42,0),'int_kuchyn_q':(None,.42,0),'int_kuchyn_n':(None,.5,0),'int_kuchyn_z':(None,.5,0),'int_kuchyn_s':([.55,.56,.58],.35,.8),'int_kuchyn_b':([.37,.215,.118],.34,1),'int_kuchyn_k':([0.516,0.442,0.337],.9,0),'int_antracit':([.11,.115,.12],.35,.4),
 'int_rimsa':([.55,.55,.56],.9,0),'int_sklo':([.80,.88,.87],.05,0),'int_sklo_r':([.93,.89,.80],.2,0),'int_stinidlo':([.93,.83,.68],.9,0),'int_oliva':([.155,.150,.080],.95,0),'int_ruzova':([0.612,0.388,0.337],.95,0),'int_hneda':([0.218,0.061,0.015],.4,0),'int_zluta':([0.718,0.428,0.013],.5,0),'int_papir':([.93,.92,.89],.9,0),'int_kura':([.30,.24,.17],.9,0),
 'int_kniha0':([0.774,0.718,0.595],.8,0),'int_kniha1':([0.148,0.156,0.087],.8,0),'int_kniha2':([0.428,0.258,0.133],.8,0),'int_kniha3':([0.061,0.056,0.052],.8,0),'int_kniha4':([0.579,0.500,0.375],.8,0),'int_kniha5':([0.237,0.112,0.066],.8,0),'int_textil_m':([.045,.06,.115],.95,0),'int_textil_d':([.115,.18,.29],.95,0),'int_textil_g':([.33,.33,.34],.95,0),'int_textil_c':([.42,.27,.13],.95,0),'int_textil_v':([.20,.035,.045],.95,0),'int_textil_n':([.42,.54,.68],.95,0),'int_sklo_c':([.012,.012,.014],.08,0),'int_sklo_t':([.045,.035,.028],.06,0),'int_popis':([.55,.55,.56],.5,0),'int_displej':([.85,.93,1.],.4,0),'int_stroj':([.16,.30,.36],.5,.4),'int_stena_k':([.755,.680,.580],.8,0),'int_textil_k':([.605,.500,.385],.95,0),'int_oliva_h':([.205,.165,.090],.95,0),'int_prehoz_o':([.255,.225,.140],.95,0),'int_prehoz_t':([.330,.265,.195],.95,0),'int_prehoz_r':([.640,.420,.360],.95,0),
 'int_vafle':([.800,.745,.650],.95,0),'int_vzor':(None,.95,0),'int_koberec_p':(None,1,0),'int_plys':([.80,.745,.66],1,0),'int_plys_h':([.40,.25,.13],1,0),'int_kos':([.47,.33,.19],.9,0),'int_houba':([.62,.42,.20],1,0),'int_vosk':([.88,.80,.66],.6,0),'int_plamen':([1.,.62,.22],.5,0),
 'int_keramika_p':([.655,.570,.460],.75,0),'int_keramika_c':([.050,.044,.038],.6,0),'int_sklo_h':([.115,.040,.012],.08,0),'int_sklo_z':([.52,.60,.44],.12,0),'int_sklo_o':([.62,.50,.16],.08,0),'int_sklo_t2':([.055,.050,.045],.06,0),'int_hruska':([.390,.370,.075],.5,0),'int_stonek':([.30,.36,.17],.8,0),
 'int_travertin_m':([.62,.53,.41],.5,0),'int_dub_m':([.56,.385,.225],.5,0),'int_stul_m':([.36,.195,.085],.45,0),'int_rakev':([.012,.012,.014],.10,0),'int_mahagon':(None,.34,0),'int_mramor_k':([.80,.735,.61],.16,0),'int_mramor_z':([.63,.54,.42],.2,0),'int_pruh_m':([.30,.36,.43],.95,0),'int_pivonka':([.78,.30,.38],.9,0),'int_pivonka_t':([.50,.075,.16],.9,0),'int_pneu':([.026,.026,.028],.86,0),'int_kvh':(None,.62,0),'int_box_p':([.86,.90,.93],.22,0),'int_mramor':([.030,.026,.024],.15,0),'int_kuze_h':([.085,.036,.020],.45,0),'int_hlinik':([.62,.62,.63],.3,1),'int_jine':([.66,.64,.61],.7,0)}
B=collections.defaultdict(list);drop=0
def area(T): return np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1)/2
def sm(T):
    c=T.mean(1);n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);n/=np.linalg.norm(n,axis=1)[:,None]+1e-9;y=c[:,1];x=c[:,0];z=c[:,2]
    m=np.full(len(T),'int_omitka',object);up=n[:,1]>.9;m[n[:,1]<-.9]='int_strop';m[y<2090]='int_sklep_z';m[(y<2110)&(n[:,1]<-.9)]='int_strop'
    m[up]='int_podlaha';m[up&(y<2100)]='int_dlazba'
    m[up&(np.abs(y-8600)<40)&(x<2170)&(z>5000)]='int_dlazba';m[up&(np.abs(y-11400)<40)&(x>2400)&(x<4520)&(z>900)&(z<3100)]='int_dlazba'
    m[(x<2240)&(z<3300)&(y>8602)&(y<11402)&(up|(np.abs(n[:,2])>.9)&(np.ptp(T[:,:,1],axis=1)<170)&(z>900))]='int_podlaha_s';m[(m=='int_podlaha_s')&(z<0)]='int_dub';m[(m=='int_podlaha_s')&up&((z<905)|(z>3180)|(y>11380))]='int_podlaha';return m      # schody v bytě mají stejný vinyl jako podlaha, podesta rybinu (#360)
import detaily as D_, dvere as DV_, vysky, sirka
D_.okna([(norm(str(p[-1])),T) for p,T in P])
CASTI={};UV=collections.defaultdict(list)
nez=collections.Counter()
for path,T in P:
    n=norm(str(path[-1]));full=norm(' '.join(map(str,path[1:])))
    if n.startswith('LEV NA MLO') and T[:,:,2].min()>9749 and T[:,:,1].min()<9200: T=T+np.array([0,78.,0])   # lahvičky stojí na obložené špaletě okna u vany
    if 'SKLEP_SKLEP' in n: T=T[~((T[:,:,2].min(1)>430)&(T[:,:,2].max(1)<515)&(T[:,:,0].min(1)>5400)&(T[:,:,0].max(1)<7950))]
    if re.match(r'(DUP )?D.*3NP$',n): continue   # pomocná deska přes celé patro, zakrývá i schodiště
    ext=np.ptp(T.reshape(-1,3),axis=0)
    if ext.max()<60 or 'PROSTOR DVE' in n: drop+=len(T);continue
    if T[:,:,1].min()>11000 and re.search('wieltje|verstelling|sterpoot|armleuning|beugel|rugleuning|schelp|zitting|bevest|zuiger',full): continue   # kancelářské židle v podkroví nahradila čalouněná křesla (dekorace.py)
    if re.match('OKEN|PARAPET_',n) and 'PARAPET' not in n: continue
    if ''.join(c for c in n if c.isprintable()).startswith('DVE_'): DV_.z_modelu(T,D_.deleni(n,full,T));continue
    if re.match(r'DR\W?.{0,3} ?KOL',n) and T[:,:,1].max()<2150: continue   # deska na stěně garáže odstraněná (#275)
    if n.startswith('OKNO') and DV_.ven(T): continue
    if n.startswith('OKNO'):
        g=trimesh.Trimesh(T.reshape(-1,3),np.arange(len(T)*3).reshape(-1,3),process=False);g.merge_vertices(digits_vertex=1);keep=np.ones(len(g.faces),bool)
        for f in g.facets:
            q=g.triangles[f];d=np.sort(np.ptp(q.reshape(-1,3),axis=0));a_=area(q).sum()
            if d[1]>230 and a_>.75*d[1]*d[2]: keep[f]=False
        B['dup_int_okno'].append(g.triangles[keep]);continue
    if n.startswith('DUP '):
        T,m=D_.steny(T,sm)
        for k in set(m): B['dup_'+k].append(T[m==k])
        continue
    if SHELL.match(n):
        T,m=D_.steny(T,sm)
        for k in set(m): B[k].append(T[m==k])
        continue
    if n.startswith('Rohova'): CASTI['Rohova']=T
    if n.startswith('KNIHOVNA') and T[:,:,1].min()>8500: CASTI['KNIHOVNA']=T
    if n.startswith('Dvoul'): CASTI['Mija']=T
    if n.startswith('POSTEL IKEA') and T[:,:,1].min()>11000: CASTI['MALM1' if T[:,:,0].mean()<4000 else 'MALM2']=T
    k=next((b for a,b in R if a.search(n)),None) or next((b for a,b in R if a.search(full)),None)
    if not k: nez[n]+=len(T);k='int_jine'
    d=D_.deleni(n,full,T)
    for k,T in ([(k,T)] if d is None else d):
        if not len(T): continue
        if len(T)>160 and not n.startswith('UMYVADLO'):      # umyvadla zůstávají v plném tvaru, zjednodušené rohy házely skvrnité odlesky (#382)
            V,F=trimesh.grouping.unique_rows(np.round(T.reshape(-1,3),2))[0:2];Vv=T.reshape(-1,3)[V];Ff=F.reshape(-1,3);Ff=Ff[(Ff[:,0]!=Ff[:,1])&(Ff[:,1]!=Ff[:,2])&(Ff[:,0]!=Ff[:,2])];ext=np.ptp(T.reshape(-1,3),axis=0)
            cil=int(max(120,min(5200,len(Ff)*(.05 if re.search('STEP|stp',full) else .20 if len(Ff)>900 else .45),ext.max()*(3 if ext.max()>300 else 1.6))))
            if len(Ff)>cil: v2,f2=fs.simplify(Vv.astype('f'),Ff.astype('i4'),target_count=cil,agg=5);T=v2[f2].astype(float)
        if k=='int_stul' and T[:,:,1].min()>11300 and T[:,:,0].max()<3500: k='int_drevo'      # dětský stůl je ze světlého dubu
        if k.split('~')[-1] in ('int_stul','int_drevo','int_kuchyn_p','int_kuchyn_q','int_kuchyn_n','int_kvh'): UV[k]+=D_.podel(T);continue   # kresba dřeva běží po délce dílu
        B[k].append(T)
OKNO_S=.102   # posun střešního okna k ulici na střed chodby, stejný jako v scripts/build_house_v6.py (#361)
print('bez zařazení',nez.most_common(25))
def kv(x0,x1,y0,y1,z0,z1): return trimesh.creation.box(bounds=[[x0,y0,z0],[x1,y1,z1]]).triangles
# ---- domovní schodiště podle skutečnosti (schody.py) ----
import schody,textury
def vyrad(f):
    for k in list(B): B[k]=[T[~f(T)] if len(T) else T for T in B[k]]
vyrad(lambda T:(T[:,:,0].min(1)>1070)&(T[:,:,0].max(1)<1210)&(T[:,:,2].min(1)>1005)&(T[:,:,2].max(1)<3230)&(T[:,:,1].max(1)<2105))   # stěna mezi rameny sahá v modelu nad stupně
vyrad(lambda T:(np.abs(T[:,:,0]-337)<4).all(1)&(T[:,:,1].max(1)<2105)&(T[:,:,2].max(1)<4560))
vyrad(lambda T:(np.abs(T[:,:,1]-2100)<4).all(1)&(T[:,:,0].max(1)<545))
NOVE=collections.defaultdict(list);UVN=collections.defaultdict(list)   # díly už v nových výškách
for f in (schody.dum,schody.horni):
    schody.OUT.clear();f()
    for k,L in schody.OUT.items():
        for T,uv in L:
            if f is schody.horni: T=T.copy();T[...,1]=vysky.f(T[...,1]/1000,vysky.SCH)*1000
            if uv is None: NOVE[k].append(T)
            else: UVN[k].append((T,uv))
D_.doplnky(CASTI)
import vybaveni;vybaveni.vse();import kotelna;kotelna.vse();import lampy;lampy.vse(B,[t for L in NOVE.values() for t in L]+[t for L in UVN.values() for t,_ in L])
import jidelna;jidelna.vse();import dekorace;dekorace.vse(B,UV);import doplnky3;doplnky3.vse();import stolek;stolek.vse();import gauc;gauc.vse()
NIKA=lambda T:(T[:,:,0].min(1)>5338)&(T[:,:,0].max(1)<8066)&(T[:,:,1].max(1)<1870)&(T[:,:,2].max(1)<452)   # výklenek před garážovými vraty kreslí model domu (#222)
vyrad(NIKA)
PRAH=lambda T:(np.abs(T[:,:,1]-11400)<4).all(1)&(T[:,:,0].min(1)>2300)   # podlaha 4. NP končí u oken na balkon, dál je dlažba (#216, #218)
for k in list(B):
    if k.startswith('dup_'): continue
    q=[]
    for T in B[k]:
        m=PRAH(T)&(T[:,:,2].min(1)<697) if len(T) else np.zeros(0,bool)
        if m.any(): T=np.concatenate([T[~m],(lambda r:r[r[:,:,2].min(1)>696])(D_.rez(T[m],2,697.))])
        q.append(T)
    B[k]=q
for k,L in D_.OUT.items():
    if k=='int_mahagon': UV[k]+=D_.podel(np.concatenate(L))      # toaletní stolek: kresba dřeva po délce dílu
    else: B[k]+=L
for t,u in D_.OBR: UV['int_obraz'].append((t,u))
for m_,t,u in D_.UVO: UV[m_].append((t,u))
for m_,t,u in D_.NOVE_UV: UVN[m_].append((t,u))
def srovnej(T):
    """stěny schodiště pod 1. NP v jedné rovině s tím, co je nad nimi: jižní stěna pokračuje pod stropem dál do šachty (#325), zeď mezi schody do sklepa a do 1. NP lícuje se schodnicí (#324)"""
    T=np.array(T,float);x,y,z=T[...,0].copy(),T[...,1],T[...,2]
    j=(abs(x-2237)<4)&(y<2106)&(z<3020)&(z>-5);T[...,0][j]=2166
    s=(y<2425)&(z>1000)&(z<3260)&((abs(x-1200.3)<2.5)|(abs(x-1080.4)<2.5));T[...,0][s]-=35.6;return T
for k in('int_sklep_z','int_omitka','int_dlazba','int_schod'):
    B[k]=[srovnej(t) if len(t) else t for t in B[k]]
    if k in NOVE: NOVE[k]=[srovnej(t) if len(t) else t for t in NOVE[k]]
    for D in(UV,UVN):
        if k in D: D[k]=[(srovnej(t),u) for t,u in D[k]]
_s=D_.sokl_sklep(np.concatenate(B['int_sklep_z']));_c=_s.mean(1);B['int_dlazba'].append(_s[~((_c[:,0]>1150)&(_c[:,0]<2180)&(_c[:,2]>2015)&(_c[:,2]<3025))])   # u paty schodů je soklík ze stejného materiálu jako schody (#405)
OT=[[.54,1.08,-.75,1.83,3.12,-.2],[5.50,.03,-.70,7.875,1.785,.14],[6.20,.03,8.60,7.63,1.95,9.22]]
UZ,DVL,ZAV=DV_.hotovo()
sc=trimesh.Scene();cel=0;PEC=[]
S_=B.pop('int_svetlo')   # dvě skupiny světel: stropní panely ve sklepě patří k hlavnímu světlu, ostatní původní svítidla k náladovému (lampy.py)
for t in S_:
    for q in D_.komp(t):
        v_=np.ptp(q.reshape(-1,3),axis=0);B['int_svetlo_h' if q[...,1].max()<2150 and v_[1]<40 and v_.max()>400 else 'int_svetlo'].append(q)
for u,k,t in UZ: B[u]=[t]
import rozvadece;rozvadece.vyrez(B,D_.rez)      # zapuštěné skříně (#383, #391)
for k in [k for k in B if k.startswith(('lv0~','bz','zz~'))]: B[k]=[vysky.uvnitr(np.concatenate(B[k])/1000)*1000]      # stojací lampa v obýváku, místo ní může stát vánoční stromeček (stromecek.js)
for i,q in doplnky3.VAR.items():
    for k,t in q.items(): B[f'st{i}~{k}']=[vysky.uvnitr(t/1000)*1000]      # varianty konferenčního stolku (#283)
for u,k,t in UZ:
    if k in('int_mahagon','int_stul') or k=='int_drevo' and u[1]=='v' and (DVL[int(u[2:].split('~')[0])]['n'] in('Žehlicí prkno','Sušák') or DV_.D[int(u[2:].split('~')[0])].get('kresba')): B[u]=[];UVN[u]+=D_.podel(t)      # čela přihrádek mají kresbu dřeva stejně jako skříň
for k in (*UV,*UVN,*NOVE): B.setdefault(k,[])
def hladke(T):
    """normály vyhlazené přes sousední trojúhelníky, aniž by se změnilo jejich pořadí (kvůli uv)"""
    v=T.reshape(-1,3);n=np.repeat(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),3,0);_,i=np.unique(np.round(v,5),axis=0,return_inverse=True);i=i.reshape(-1);s=np.zeros((i.max()+1,3))
    for a in range(3): s[:,a]=np.bincount(i,n[:,a])
    s=s[i];return s/(np.linalg.norm(s,axis=1)[:,None]+1e-12)
def obly(T):
    """hladké normály jen tam, kde se plocha stáčí o málo (soustružené nohy), hrany zůstanou ostré"""
    h=hladke(T);n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);n=np.repeat(n/(np.linalg.norm(n,axis=1)[:,None]+1e-15),3,0);return np.where(((h*n).sum(1)>.84)[:,None],h,n)
def rampa(T):
    """co z domu vyčnívá do zahrady pod 3. NP (rampa, zídky, římsa), kreslí veřejný model; tady to končí na líci fasády (#177)"""
    m=T[:,:,1].max(1)<8300;o=[]
    for q,mez in ((T[m],9222.),(T[~m],9999.)):                             # od 3. NP po líc oken, dál zase dům
        if len(q) and (q[:,:,2].max(1)>mez+.5).any(): g=trimesh.Trimesh(q.reshape(-1,3),np.arange(len(q)*3).reshape(-1,3),process=False);v,f,_=trimesh.intersections.slice_faces_plane(g.vertices,g.faces,[0,0,-1.],[0,0,mez]);q=v[f]
        o.append(q)
    T=np.concatenate(o);m=(T[:,:,1].min(1)>11390)&(T[:,:,0].min(1)>2300)&(T[:,:,2].min(1)<695)     # podlaha a stěny končí u rámu, dál je dlažba balkonu (#198)
    if m.any(): g=trimesh.Trimesh(T[m].reshape(-1,3),np.arange(m.sum()*3).reshape(-1,3),process=False);v,f,_=trimesh.intersections.slice_faces_plane(g.vertices,g.faces,[0,0,1.],[0,0,695.]);T=np.concatenate([T[~m],v[f]])
    return T
def uvnitr_zdi(T):
    """skryté plochy mezi dvěma díly, které na sebe doléhají; jejich hrana jinak prosvítá na stěně jako čárkovaná linka (#259)"""
    n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);l=np.linalg.norm(n,axis=1)+1e-15;n=n/l[:,None];pryc=np.zeros(len(T),bool)
    W=np.array([[.98,.01,.01],[.01,.98,.01],[.01,.01,.98],[.49,.49,.02],[.02,.49,.49],[.49,.02,.49],[.34,.33,.33],[.6,.2,.2],[.2,.6,.2],[.2,.2,.6]])
    for ax in range(3):
        i=np.where(np.abs(n[:,ax])>.9999)[0];o=[q for q in range(3) if q!=ax];h=collections.defaultdict(list);d=T[i,0,ax]
        for j,v in zip(i,d): h[(int(np.floor(v/.5)),n[j,ax]>0)].append(j)
        for (b,z),L in h.items():
            P_=np.array(sum((h.get((b+e,not z),[]) for e in (-1,0,1)),[]),int)
            if not len(P_): continue
            A=T[P_][:,:,o];e0=A[:,1]-A[:,0];e1=A[:,2]-A[:,0];D=e0[:,0]*e1[:,1]-e0[:,1]*e1[:,0]
            for j in L:
                q=(W@T[j][:,o])[:,None]-A[:,0];u=(q[...,0]*e1[:,1]-q[...,1]*e1[:,0])/D;w=(e0[:,0]*q[...,1]-e0[:,1]*q[...,0])/D
                pryc[j]=((u>-1e-3)&(w>-1e-3)&(u+w<1.001)).any(1).all()
    return pryc
STAVBA=[k for k in B if '~' not in k and re.match('(dup_)?int_(stena|omitka|strop|sklep_z|podlaha|dlazba|schod|dub|travertin|obklad)',k) and sum(map(len,B[k]))]
_T=[np.concatenate(B[k]) for k in STAVBA];_m=np.split(~uvnitr_zdi(np.concatenate(_T)),np.cumsum([len(t) for t in _T])[:-1])
for k,t,m in zip(STAVBA,_T,_m): B[k]=[t[m]]
def schodovky(T):
    """lamely vinylu na schodech v bytě: jedna přes celou šířku stupně, první začíná u hrany, podstupnice na ni navazuje (#360)"""
    c=T.mean(1);n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);up=np.abs(n[:,1])>.7*np.linalg.norm(n,axis=1);uv=np.zeros((len(T),3,2));jih=c[:,0]>1172;top=T[...,1].max(1);dole=T[...,1].min(1)
    for j in (False,True):
        for y in np.unique(np.round(top[(jih==j)&up])):
            k=(jih==j)&np.where(up,np.abs(top-y)<9,(top<y+9)&(top>y-160)&(dole<y-9));q=k&up      # podstupnice je rozdělená, všechny díly patří ke stupni nad sebou
            if not q.any(): continue
            h=T[q][...,2].max() if j else T[q][...,2].min();i=int(round(y/164));uv[q,:,0]=np.abs(T[q][...,2]-h)/1200+i*.25;r=k&~up;v=T[r];v[...,1][np.abs(v[...,1]-y)<9]=T[q][...,1].max();T[r]=v;uv[r,:,0]=(y-T[r][...,1])/1200+i*.25+.5;uv[k,:,1]=T[k][...,0]/1200+i*.37
    return uv
_k2=[k for k in ('int_podlaha_s','dup_int_podlaha_s') if sum(map(len,B.get(k,[])))];_q=np.concatenate([t for k in _k2 for t in B[k]]);_u=schodovky(_q);_n=0      # stupeň a jeho podstupnice mohou být v různých skupinách
for _k in _k2: _m2=sum(map(len,B[_k]));UV[_k].append((_q[_n:_n+_m2],_u[_n:_n+_m2]));_n+=_m2;B[_k]=[np.zeros((0,3,3))]
print('skryté plochy',{k:int((~m).sum()) for k,m in zip(STAVBA,_m)})
for k in [k for k in B if k.startswith('dup_')]: B[k]=[rampa(np.concatenate(B[k]))]
for k,L in sorted(B.items(),key=lambda i:'int_stena_s' not in i[0]):
    T=np.concatenate(L+[np.zeros((0,3,3))])/1000.;T=T if '~' in k else np.concatenate([vysky.uvnitr(T),*[t/1000. for t in NOVE.pop(k,[])]]);a=area(T);T=T[a>1e-7];T[:,:,2]-=.30
    if k in('int_stena_s','dup_int_stena_s'): T,q=vysky.spolecne(T);NOVE['int_omitka'].append((q+[0,0,.3])*1000)   # společné schodiště je celé bílé, malba bytu začíná až nad ním
    for b in ([] if '~' in k else OT): c=T.mean(1);T=T[~((c>np.array(b[:3])).all(1)&(c<np.array(b[3:])).all(1))]
    q=DV_.D[int(re.match(r'd[vo](\d+)~',k)[1])] if re.match(r'd[vo]\d+~',k) else None
    if q and q['p'] and q['t0'] and len(T): p=[q['p'][0]/1000,float(T[...,1].mean()),q['p'][1]/1000-.3];T[...,0]+=sirka.bod(p)[0]-p[0]   # otevřené křídlo se posune celé, zmáčknutím do šířky by se zkrátilo a po zavření vznikla mezera (#310)
    elif k.startswith('dp') and int(k[2:].split('~')[0]) in rozvadece.ZED: T=T+[.01,0,0]
    else: T=sirka.uvnitr(T)   # šířka podle pasportu
    if k.startswith('dup_') and len(T):   # ostění střešního okna: jedna čistá šachta místo stěn rozdělených na dva materiály (#243)
        T=T[~((T[:,:,1].min(1)>14.335)&(T[:,:,0].min(1)>2.86)&(T[:,:,0].max(1)<4.9)&(T[:,:,2].min(1)>3.3)&(T[:,:,2].max(1)<4.14))]
        h_=(T[...,1]>14.33)&(T[...,0]>2.86)&(T[...,0]<4.9)&(T[...,2]>3.3)&(T[...,2]<4.14);T[...,2][h_]-=OKNO_S      # otvor ve stropě se posouvá s oknem na střed chodby (#361)
        if k=='dup_int_omitka':
            q=[(x_,z_-OKNO_S) for x_,z_ in ((2.877,3.322),(4.877,3.322),(4.877,4.122),(2.877,4.122))];t=[]
            for (a,b),(c_,d_) in zip(q,q[1:]+q[:1]): A,B_,C_,D__=[a,14.338,b],[c_,14.338,d_],[c_,15.012,d_],[a,15.012,b];t+=[[A,C_,B_],[A,D__,C_]]
            t=np.array(t);s_=np.array([3.88,14.67,3.72-OKNO_S]);n_=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);z_=((s_-t.mean(1))*n_).sum(1)<0;t[z_]=t[z_][:,::-1];T=np.concatenate([T,t])
    if not len(T) and not UV.get(k) and not UVN.get(k): continue
    k0=k;k=k.replace('dup_','').split('~')[-1];c,r,me=M[k];kn=k if '~' in k0 else k0;T0=len(T);uv=None
    ROVNE=k in textury.VSE or k in('int_omitka','int_strop','int_sklep_z','int_sokl')
    if k in textury.VSE:
        E=[(sirka.uvnitr(t,False),u) for t,u in [(vysky.uvnitr(t/1000.,False)-[0,0,.3],u) for t,u in UV.get(k0,[])]+[(t/1000.-[0,0,.3],u) for t,u in UVN.get(k0,[])]];n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);ax=np.abs(n).argmax(1);me_=textury.MERITKO[textury.VSE[k][1]]
        uv=np.where((ax==1)[:,None,None],T[:,:,[0,2]],np.where((ax==0)[:,None,None],T[:,:,[2,1]],T[:,:,[0,1]]))/me_
        if k in('int_obklad_v','int_dlazba_v','int_zelene') and '~' not in k0 and len(T):   # spáry vycházejí od podlahy a od osy místnosti (#303, #304)
            c_=T.mean(1);o4=c_[:,1]>11.6;y0_=np.where(o4,11.84,8.98)[:,None];svis=ax!=1
            if k=='int_obklad_v': uv[svis,:,1]=((T[:,:,1]-y0_)/me_)[svis];uv[ax==0,:,0]=((T[:,:,2]-np.where(o4,.65,9.291)[:,None])/me_)[ax==0];uv[ax==2,:,0]=((T[:,:,0]-np.where(o4,2.42,1.208)[:,None])/me_)[ax==2]
            if k=='int_obklad_v':      # šikmý strop: řady pokračují ze stěny po délce šikminy, jinak se vzorek roztáhne (#364)
                j_=n/(np.linalg.norm(n,axis=1)[:,None]+1e-15);sk=(np.abs(j_[:,1])>.12)&(np.abs(j_[:,1])<.97)
                if sk.any():
                    vz=np.abs(j_[:,2])>np.abs(j_[:,0]);y_=T[sk][...,1].min();s_=np.sqrt(1-j_[:,1]**2)[:,None];uv[sk,:,1]=((y_-y0_+(T[:,:,1]-y_)/s_)/me_)[sk];uv[sk,:,0]=(np.where(vz[:,None],T[:,:,0]-np.where(o4,2.42,1.208)[:,None],T[:,:,2]-np.where(o4,.65,9.291)[:,None])/me_)[sk]
            elif k=='int_dlazba_v': uv=np.stack([T[:,:,0]-np.where(o4,3.47,1.208)[:,None],T[:,:,2]-np.where(o4,.65,5.65)[:,None]],-1)/me_
            else:
                w_=(c_[:,0]<2.4)&(c_[:,2]>4.6)&(c_[:,2]<5.72)&~o4   # WC: čtyři celé řady k horní hraně kapotáže, sloupce od osy záchodu
                uv[w_&svis,:,1]=((T[:,:,1]-8.98)/1.01*4/3)[w_&svis];uv[w_&(ax==0),:,0]=((T[:,:,2]-5.195)/me_)[w_&(ax==0)];uv[w_&~svis]=np.stack([T[:,:,2]-5.195,T[:,:,0]],-1)[w_&~svis]/me_
        if E: T=np.concatenate([T]+[t for t,_ in E]);uv=np.concatenate([uv]+[u for _,u in E])
        if not len(T): continue
        uv=uv-np.floor(uv.mean(1,keepdims=True)*0);uv[...,1]=1-uv[...,1]
    if '~' not in k0 or k0.startswith(('st0~','lv0~','bz','zz~')) or k0.startswith('dv') and DV_.D[int(k0[2:].split('~')[0])].get('pec'): PEC.append((k0.split('~')[-1],T.astype('f4'),textury.prumer(k) if k in textury.VSE else np.array(c)))
    if k0.startswith('zz~'): continue      # zazdívka zapuštěných skříní je jen ve výpočtu světla
    if ROVNE: m=trimesh.Trimesh(T.reshape(-1,3),np.arange(len(T)*3).reshape(-1,3),process=False,vertex_normals=hladke(T) if k=='int_vzor' else obly(T) if k=='int_mahagon' else None)
    else:
        m=trimesh.Trimesh(T.reshape(-1,3),np.arange(len(T)*3).reshape(-1,3),process=False);m.merge_vertices(digits_vertex=5);m.update_faces(m.nondegenerate_faces());m=trimesh.graph.smooth_shade(m,angle=np.radians(32))
    n=np.asarray(m.vertex_normals)
    if uv is not None: m=trimesh.Trimesh(m.vertices,m.faces,vertex_normals=n,visual=TextureVisuals(uv=uv.reshape(-1,2),material=PBRMaterial(name=kn,baseColorTexture=textury.tex(k),roughnessFactor=r,metallicFactor=0,**(dict(normalTexture=textury.NORM[k]()) if k in textury.NORM else {}))),process=False)
    else: m=trimesh.Trimesh(m.vertices,m.faces,vertex_normals=n,visual=TextureVisuals(material=PBRMaterial(name=kn,baseColorFactor=[int(255*v) for v in c]+[{'int_sklo':45,'int_box_p':70,'int_sklo_n':60}.get(k,255)],roughnessFactor=r,metallicFactor=me,**(dict(alphaMode='BLEND') if k in ('int_sklo','int_box_p','int_sklo_n') else {}))),process=False)
    cel+=len(m.faces);sc.add_geometry(m,node_name=k0,geom_name=k0)
print('trojúhelníků',cel,{k:sum(map(len,v)) for k,v in B.items()},'vynecháno',drop)
extra={'jug115_interier':1,'vnitrek':[.10,-.02,-.535,8.42,14.74,9.70],'dole':[8.3,8.92],'balkon':[11.78,2.3,.405],'nika':[5.34,8.06,1.86,.152],
 # kvádry místností: při pohledu zvenku okny se v nich místo vnitřku veřejného modelu kreslí interiér (#199)
 'skrz':[[.10,-.02,-.545,2.25,12.84,8.56],[.10,12.74,0,2.25,13.14,8.5],[.10,13.04,.4,2.25,13.54,8.5],[.10,13.44,.8,2.25,13.94,8.5],[.10,13.84,1.2,2.25,14.12,8.5],[2.2,-.02,.20,8.42,2.15,8.595],[2.2,2.1,-.078,8.42,8.45,8.515],[2.2,8.4,-.545,8.42,11.74,9.645],[2.2,11.69,.455,8.42,14.12,9.645],[2.86,14.11,3.30-OKNO_S,4.90,15.001,4.14-OKNO_S],[.10,8.4,8.4,2.25,14.12,9.645],[6.05,-.02,8.59,7.80,2.04,8.856]],'otevrit':[],'voda':vybaveni.voda(P,norm),'dvere':DVL,
 'pohledy':[['Schodiště',[1.45,2.65,-.15],[1.0,1.35,1.9]],['Garáž',[6.7,1.63,.6],[6.5,1.2,7]],['Sklep',[3.1,1.63,7.7],[.8,1.1,5.6]],['1. NP',[4.75,4.03,5.6],[7.7,3.2,7.0]],['2. NP',[4.75,7.13,3.6],[7.8,6.5,7.6]],
  ['Obývací pokoj',[3.4,10.23,4.6],[7.4,9.2,1.0]],['Ložnice',[2.9,10.23,8.7],[5.3,9.2,6.9]],['Pracovna',[5.2,13.03,1.2],[7.9,12.2,3.5]],['Pokoj v podkroví',[3.1,13.03,5.5],[1.0,12.0,7.8]]],
 'svetla':[[6.6,2.0,1.7],[6.6,2.0,5.2],[6.6,2.0,7.6],[1.9,2.0,6.6],[3.0,2.0,3.2],[1.3,2.0,3.2],[6.2,5.1,1.9],[6.4,5.1,5.8],[2.0,5.1,6.8],[3.1,5.1,2.6],[6.2,8.2,1.9],[6.4,8.2,5.8],[2.0,8.2,6.8],[3.1,8.2,2.6],[6.4,10.9,1.2],[5.6,10.9,4.2],[3.3,10.9,3.6],[1.2,10.9,6.6],[4.6,10.9,7.6],[7.4,10.9,7.8],[1.2,13.7,2.0],[3.4,13.7,1.7],[6.6,13.7,1.9],[4.0,13.7,3.7],[2.0,13.7,6.4],[6.9,13.7,6.4]]}
_b=lambda p:[p[0],round(vysky.bod(*p),3),p[2]]
extra['pohledy']=[[n,_b(a),_b(b)] for n,a,b in extra['pohledy']];extra['svetla']=[_b(p) for p in extra['svetla']]
for q in extra['voda']['nadoby']: q['y']=[round(vysky.bod(q['o'][0],y,q['o'][2]),3) for y in q['y']]
for q in extra['voda']['vytoky']: q['dno']=round(vysky.bod(q['p'][0],q['dno'],q['p'][2]),3);q['p']=_b(q['p'])
for d in DVL:
    for k in ('b','ven'):
        if d.get(k): b=d[k];m=[(b[i]+b[i+3])/2 for i in range(3)];q=sirka.uvnitr(np.array([[[b[0],m[1],m[2]],[b[3],m[1],m[2]],m]]),False)[0];b[0],b[3]=round(float(q[0,0]),4),round(float(q[1,0]),4)
    if d.get('preklop') and 'x' not in d['preklop']: b=d['b'];d['preklop'][0]=round(float(sirka.bod([d['preklop'][0],d['preklop'][1],(b[2]+b[5])/2])[0]),4)
    if d.get('p'): b=d['b'];q=sirka.uvnitr(np.array([[[d['p'][0],(b[1]+b[4])/2,d['p'][1]],[b[0],(b[1]+b[4])/2,b[2]],[b[3],(b[1]+b[4])/2,b[5]]]]),False)[0];d['p'][0]=round(float(q[0,0]),4)
extra['pohledy']=[[n,sirka.bod(a),sirka.bod(b)] for n,a,b in extra['pohledy']];extra['svetla']=[sirka.bod(p) for p in extra['svetla']]
for q in extra['voda']['nadoby']: q['o']=sirka.bod([q['o'][0],q['y'][0],q['o'][2]])[:1]+q['o'][1:]
for q in extra['voda']['vytoky']: q['p']=sirka.bod(q['p'])
import sezeni;_tv=next(T.reshape(-1,3) for p,T in P if 'Televize' in str(p[-1]) and T[:,:,1].min()>8600);_a,_c=_tv.min(0)/1000,_tv.max(0)/1000;_p=[sirka.bod([x,vysky.bod(x,y,_a[2]-.3),_a[2]-.3]) for x,y in ((_a[0]+.008,_a[1]+.012),(_c[0]-.008,_c[1]-.008))]
extra['tv']=[round(float(v),4) for v in (_p[0][0],_p[0][1],_p[1][0],_p[1][1],_a[2]-.3-.0025)]      # obrazovka televize v obýváku (tv.js)
extra['stul']=jidelna.SEZ
extra['sezeni']=sezeni.doloz(sezeni.seznam(P,norm),PEC)
sc.metadata.update(extra);sc.export('i0.glb',extras=None) if 0 else open('i0.glb','wb').write(trimesh.exchange.gltf.export_glb(sc,include_normals=True))
pickle.dump(dict(dily=PEC,zav=[sirka.uvnitr(t/1000.-[0,0,.3],False).astype('f4') for t in ZAV],body=extra['svetla'],lampy=[dict(l,p=sirka.bod(_b([l['p'][0]/1000,l['p'][1]/1000,l['p'][2]/1000-.3]))) for l in lampy.LAMPY]),open('pec.pkl','wb'));json.dump(extra,open('extra.json','w'),ensure_ascii=False)
