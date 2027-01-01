"""Materiály interiéru podle místností a doplněné vybavení. Rozměry v mm, souřadnice modelu (scéna = model, z o 300 mm menší)."""
import re, numpy as np, trimesh, collections, dvere as DV_
from komp import komp
N3, N4 = 8600., 11400.
def nor(T): n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); return n / (np.linalg.norm(n, axis=1)[:, None] + 1e-9)
def plo(T): return np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) / 2
def rez(T, osa, h):
    """rozřízne trojúhelníky rovinou osa = h"""
    d = T[:, :, osa] - h; k = (d.min(1) < -.5) & (d.max(1) > .5); o = [T[~k]]
    for t, e in zip(T[k], d[k]):
        L, P = [], []
        for i in range(3):
            a, b, u, v = t[i], t[(i + 1) % 3], e[i], e[(i + 1) % 3]; (L if u < 0 else P).append(a)
            if (u < 0) != (v < 0): q = a + (b - a) * u / (u - v); L.append(q); P.append(q)
        for Q in (L, P): o += [np.array([[Q[0], Q[i], Q[i + 1]]]) for i in range(1, len(Q) - 1)]
    return np.concatenate(o)
def steny(T, zaklad):
    """obklady, barvy stěn a podlahy podle toho, do které místnosti plocha kouká"""
    for osa, h in ((1, 9610), (0, 1300), (2, 6000), (2, 2330), (0, 3190), (0, 4250), (2, 4600), (1, 11380)): T = rez(T, osa, h)
    m = zaklad(T); n = nor(T); p = T.mean(1) + n * 70; x, y, z = p.T; st = np.isin(m, ['int_omitka', 'int_sklep_z']); po = np.isin(m, ['int_podlaha', 'int_dlazba'])
    R = lambda a, b, c, d, e, f: (x > a) & (x < b) & (z > c) & (z < d) & (y > e) & (y < f)
    p3, p4 = (N3 - 60, 11110), (N4 - 40, 14300)
    def s(k, mat): m[st & k] = mat
    s(R(150, 8400, -400, 9800, *p4), 'int_stena_k'); s(R(150, 8600, -400, 10100, *p3), 'int_stena_b'); s(R(150, 2180, -420, 3250, *p3) | R(150, 2180, -420, 4610, *p4) | R(2170, 6000, 3240, 4610, *p4) | R(150, 2180, -420, 3250, 11000, 11500), 'int_stena_s')      # i celé ostění okna až k rámu (#330)
    b3 = R(150, 2180, 6090, 10010, *p3); s(b3, 'int_obklad_v'); s(b3 & (n[:, 2] > .7) & (z < 6400), 'int_zelene'); m[po & b3] = 'int_dlazba_v'
    wc = R(150, 2330, 5040, 5945, *p3); s(wc, 'int_stuk'); s(wc & (y < 9610), 'int_zelene'); m[po & wc] = 'int_dlazba_v'      # zelený obklad končí všude v rovině s kapotáží záchodu (#303)
    b4 = R(2400, 4530, 690, 3100, *p4); s(b4, 'int_obklad_v'); s(b4 & ((x < 3190) & (z > 2330) | (n[:, 0] > .7) & (x < 2520) | (n[:, 2] < -.7) & (z > 2990)), 'int_kremove'); m[po & b4] = 'int_dlazba_v'      # malé obkladačky ze sprchy pokračují na stěnu s dveřmi a s umyvadlem (#319)
    s(R(2400, 3300, 515, 2005, -20, 2110) | R(330, 1300, 5010, 5120, -20, 2110) | R(330, 440, 5010, 6000, -20, 2110) | (R(3390, 4250, 2790, 2900, -20, 2110) & (n[:, 2] > .7)), 'int_obklad_s')
    c = T.mean(1); m[(c[:, 0] > 2660) & (c[:, 0] < 2972) & (c[:, 2] > 3098) & (c[:, 2] < 3202) & (c[:, 1] > 12435) & (c[:, 1] < 12985)] = 'int_kremove'      # výklenek ve sprše má stejné obkladačky jako stěna (#333)
    return parapety(T, m)
OKNA = []; PARAP = {}
def okna(P):
    """okna s parapetem: x od–do, spodní hrana, tloušťka rámu v ose z, strana místnosti"""
    for n, T in P:
        b = T.reshape(-1, 3); a, c = b.min(0), b.max(0); y = a[1]
        if n.startswith('OKNO') and 2400 < y and min(abs(y - f) for f in (2400, 5500, N3, N4)) > 200 and a[0] > 2166 or n.startswith('OKNO') and (y in (3364., 6464., 9230.) or y > 11600 and a[2] > 4000) and a[0] <= 2166: OKNA.append((a[0], c[0], y, a[2], c[2], 1 if c[2] < 4000 else -1))
def parapety(T, m):
    """parapet uvnitř je z masivu, venku za rámem má materiál římsy (#189)"""
    for x0, x1, y, z0, z1, s in OKNA:
        c = T.mean(1); k = (nor(T)[:, 1] > .9) & (np.abs(c[:, 1] - y) < 130) & (c[:, 0] > x0 - 40) & (c[:, 0] < x1 + 40) & (np.abs(c[:, 2] - z0) < 700)
        if not k.any(): continue
        q = rez(rez(T[k], 2, z0), 2, z1); e = q.mean(1)[:, 2]; vni = e > z1 if s > 0 else e < z0; ven = e < z0 if s > 0 else e > z1; mm = np.where(vni, '_pryc', np.where(ven, 'int_rimsa', '_pryc')).astype(object)
        if vni.any(): d = q[vni][:, :, 2]; p = PARAP.setdefault((x0, x1, y, z0, z1, s), [d.min(), d.max(), q[vni][:, :, 1].max()]); p[0] = min(p[0], d.min()); p[1] = max(p[1], d.max())
        T = np.concatenate([T[~k], q]); m = np.concatenate([m[~k], mm])
    k = m != '_pryc'; return T[k], m[k]
UVO = []                                                               # (materiál, trojúhelníky, uv v metrech textury)
def deska(m, x0, x1, y0, y1, z0, z1, osa=0, mer=1.2):
    """dřevěná deska s kresbou podél osy (0 = x, 2 = z)"""
    t = trimesh.creation.box(bounds=[[x0, y0, z0], [x1, y1, z1]]).triangles; o = 2 - osa; n = np.abs(nor(t)); q = np.where(n[:, 1:2] > .5, t[:, :, o], t[:, :, 1]) / 1000 / mer; UVO.append((m, t, np.stack([q, t[:, :, osa] / 1000 / mer], -1)))
def podel(T):
    """dřevěné díly: kresba podél nejdelší vodorovné strany každého dílu, u stojek svisle"""
    o = []
    for t in komp(T):
        d = np.ptp(t.reshape(-1, 3), axis=0); a = 1 if d[1] > 1.6 * max(d[0], d[2]) else 0 if d[0] >= d[2] else 2; n = np.abs(nor(t)); j = np.argsort(-n, axis=1); u = np.where(j == a, 9, j)          # druhá osa: ta, která neleží ve směru normály
        k = np.array([next(q for q in (0, 1, 2) if q != a and q != j[i, 0]) if j[i, 0] != a else (0 if a != 0 else 1) for i in range(len(t))]); v = np.take_along_axis(t, k[:, None, None].repeat(3, 1), 2)[..., 0]; s = (abs(hash((round(float(t[..., 0].mean())), round(float(t[..., 2].mean()))))) % 97) / 97
        o.append((t, np.stack([v / 1200 + s, t[:, :, a] / 1200 + s * 3], -1)))
    return o
def profil(d, e=.8):
    """uzavřený obrys s méně body, odchylka do e mm"""
    def rdp(p):
        if len(p) < 3: return p
        a, b = p[0], p[-1]; s = b - a; l = np.hypot(*s[:2]); q = p - a; h = np.abs(q[:, 0] * s[1] - q[:, 1] * s[0]) / l if l > 1e-6 else np.hypot(q[:, 0], q[:, 1]); i = int(h.argmax()); return np.concatenate([rdp(p[:i + 1])[:-1], rdp(p[i:])]) if h[i] > e else p[[0, -1]]
    return rdp(d)
def lista_schody(T):
    """stropní lišta nad schodištěm ve 4. NP: na stěně k ulici pod šikmým stropem byl profil pootočený a dolní hranou odstával 5 cm od zdi.
    Boční lišty se protáhnou až do rohu a na stěně k ulici se stejný profil vytáhne znovu, svisle opřený o zeď, s pokosem v obou rozích (#331)"""
    ZR, YR, ZD = 300., 12535., 35.; yc = lambda z: YR + z - ZD; q = rez(T, 2, ZR); T = q[q.mean(1)[:, 2] > ZR]; o = [T]      # strop stoupá pod 45° od rohu (YR, ZD)
    m = trimesh.Trimesh(q.reshape(-1, 3), np.arange(len(q) * 3).reshape(-1, 3), process=False); m.merge_vertices(digits_vertex=2); L = sorted((np.asarray(d) for d in m.section([0, 0, 1], [0, 0, ZR + 60]).discrete), key=len)[-2:]
    def pas(P, Q):
        t = np.concatenate([np.stack([P[:-1], P[1:], Q[1:]], 1), np.stack([P[:-1], Q[1:], Q[:-1]], 1)]); s = (P.mean(0) + Q.mean(0)) / 2; v = ((t.mean(1) - s) * np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])).sum(1).sum(); return t if v > 0 else t[:, ::-1]
    K = []
    for d in L:
        d = profil(d); pr = d[:, 0].mean() > 1170; w = d[:, 0].max() if pr else d[:, 0].min(); u = np.abs(d[:, 0] - w); h = yc(ZR + 60) - d[:, 1]; K.append((pr, w, u, h)); z = ZD + u
        o.append(pas(np.stack([d[:, 0], yc(ZR) - h, np.full(len(d), ZR)], 1), np.stack([d[:, 0], yc(z) - h, z], 1)))
    (_, xl, u, h), (_, xp, _, _) = sorted(K, key=lambda k: k[0]); z = ZD + u; y = yc(z) - h; o.append(pas(np.stack([xl + u, y, z], 1), np.stack([xp - u, y, z], 1))); return o      # po kusech, spojené by je zjednodušení sítě ve stav.py pokazilo
def sprcha_dvere(y0):
    """dvě skleněná křídla sprchového koutu, která se potkají v rohu a otevírají se spolu ven, aby se dalo vejít dovnitř (#327)"""
    B = lambda *q: trimesh.creation.box(bounds=[[q[0], q[2], q[4]], [q[1], q[3], q[5]]]).triangles; t = lambda a, b, r: trimesh.creation.cylinder(radius=r, segment=[a, b], sections=12).triangles; a, b = y0 + 22, y0 + 1998; i = len(DV_.D); L = []
    for osa in (0, 1):
        P = (lambda h, y, v: [3185 + h, y, 2323 + v]) if osa == 0 else (lambda h, y, v: [3180 - v, y, 2328 - h]); g = B(3180, 3190, a, b, 2326, 2684) if osa == 0 else B(2829, 3177, a, b, 2323, 2333); K = []
        for s in (1, -1): K += [t(P(s * 32, y0 + 960, 50), P(s * 32, y0 + 1220, 50), 7)] + [t(P(0, y, 50), P(s * 32, y, 50), 6) for y in (y0 + 985, y0 + 1195)]
        for y in (y0 + 190, y0 + 1830): K.append(B(3176, 3194, y - 26, y + 26, 2646, 2690) if osa == 0 else B(2822, 2866, y - 26, y + 26, 2319, 2337))      # panty
        L.append((g, np.concatenate(K)))
    for j, ((g, k), p, c, o) in enumerate(zip(L, ((3185., 2687.), (2826., 2328.)), ((0, -1), (1, 0)), ((1, 0), (0, -1)))): d = DV_.pridej('Sprchový kout', p, c, o, 0, {'int_sklo': g, 'int_med': k}); d.update(maly=1, par=i + 1 - j)
def drez(k): c = k.mean(1); return (np.abs(c[:, 0] - 2656) < 232) & (np.abs(c[:, 2] - 959) < 302) & (c[:, 1] > 9330) & (c[:, 1] < 9521) & (k[:, :, 0].max(1) < 2890)
def kde_kuchyn(q):
    """skupina skříněk, do které patří bod: ostrůvek, spodní řada linky, vysoké a horní skříňky (#256)"""
    return 'int_kuchyn_o' if q[0] > 3500 else 'int_kuchyn_d' if q[1] < 8600 + 1300 and 350 < q[2] < 2050 else 'int_kuchyn_h'
def skrinka_um(T, y0):
    """skříňka pod umyvadlem nově podle svého obrysu: v modelu z ní trčely dubové tyče a na bocích byla kresba dřeva roztažená (#382); dno je 17 cm nad zemí pro robotický vysavač (#366)"""
    import shapely.geometry as sg
    m = trimesh.Trimesh(T.reshape(-1, 3), np.arange(len(T) * 3).reshape(-1, 3), process=True); P = max((sg.Polygon(l[:, [0, 2]]).buffer(0) for l in m.section([0, 1, 0], [0, y0 + 700, 0]).discrete), key=lambda p: p.area).simplify(.15)
    if P.geom_type != 'Polygon': P = max(P.geoms, key=lambda p: p.area)
    def plast(P, a, b):
        g = np.array(sg.polygon.orient(P).exterior.coords)[:, :2]; l = np.r_[0, np.cumsum(np.hypot(*np.diff(g, axis=0).T))]; t, u = [], []
        for (p, q), (s, e) in zip(zip(g, g[1:]), zip(l, l[1:])): A, B, C, D_ = [p[0], a, p[1]], [q[0], a, q[1]], [q[0], b, q[1]], [p[0], b, p[1]]; t += [[A, C, B], [A, D_, C]]; w = lambda y, k: [y / 1200, k / 1200]; u += [[w(a, s), w(b, e), w(a, e)], [w(a, s), w(b, s), w(b, e)]]
        c = trimesh.creation.extrude_polygon(P, 1.).triangles; c = c[np.ptp(c[:, :, 2], axis=1) < .5]; h = c[:, :, 2] > .5; c = np.stack([c[:, :, 0], np.where(h, b, a), c[:, :, 1]], -1); d = nor(c)[:, 1]; z = (d > 0) != h[:, 0]; c[z] = c[z][:, ::-1]
        return np.concatenate([np.array(t, float), c]), np.concatenate([np.array(u, float), c[:, :, [0, 2]] / 1200])
    for a, b in ((170, 278), (281, 576), (579, 812)) if P.bounds[3] - P.bounds[1] > 1000 else ((170, 812),): t, u = plast(P, y0 + a, y0 + b); UVO.append(('int_drevo', t, u))      # u velkého umyvadla jsou spáry zásuvek
    if P.bounds[3] - P.bounds[1] > 1000: t, u = plast(P.buffer(-9), y0 + 200, y0 + 800); UVO.append(('int_drevo', t, u))
SAT_Y = 380.
def deleni(n, full, T):
    n = ''.join(c for c in n if c.isprintable())
    # [(materiál, trojúhelníky)] pro díly složené z více materiálů, None = platí obecná pravidla
    b = T.reshape(-1, 3); y0 = b[:, 1].min(); y1 = b[:, 1].max(); c = T.mean(1); N = nor(T); hor = y0 > 8500
    if n.startswith('SUBWOOF'): return [('int_cerna', T + [10., 0, 75. - b[:, 2].min()])]      # do rohu u knihovní stěny a okna do ulice, za jídelní stůl: vyrovnanější basy podle akustika.py
    if n.startswith('PARAPET'): return []                                          # nahrazuje deska z masivu (#189)
    if n.startswith('Kopie SPODNLITA - SCHODIT4NP'): return []                     # druhá kopie panelů posunutá o 29 cm, překrývala se (#196)
    if n == 'DESKA' and y0 > 11000: return []                                    # stropní deska původních lamp nad stolem
    if n.startswith('LAMPA - S') or n.startswith('OBRAZ') and hor: return []
    if n.startswith('OBRAZ'): return [('int_papir', T)]
    if n.startswith('TALUZA') and hor: return []
    if re.search(r'KOUPELNOV', n): return []                                       # svítidla v koupelnách dělá doplnky()
    if n.startswith('NONA'): return []                                            # noční stolky dělá skrinky.py (#358)
    if n.startswith('BOTN'): q = rez(T, 0, 1166.); return [('int_drevo', q[q.mean(1)[:, 0] > 1166])]      # skříň vedle lavice dělá skrinky.py (#370)
    if n.startswith('OBLOKY'): return [] if b[:, 0].max() < 1200 and b[:, 2].max() < 4200 and 8500 < y0 < 8700 else [('int_drevo', T)]      # vchod do bytu č. 3 má hranatou zárubeň z byt_zaruben (#278)
    if n.startswith('DVE_'):
        o = []
        for k in komp(T): o.append(('int_bronz' if np.ptp(k.reshape(-1, 3), axis=0).max() < 220 else 'int_drevo', k))
        return o
    if n.startswith('LI') and 'SCHODI' in n and 'STROPN' in n: return [('int_bila', t) for t in lista_schody(T)]
    if re.search('LITA STROPN|STROPNPROFIL', n): return [('int_bila', T)]
    if re.search(r'PANELY|SCHODIT|^D\^4NP', n): return [('int_stena_s', T)]
    if re.search(r'PANELING|panneling|OBACPOKOJ|^D\^3NP|SPODNLITA', n): return [('int_stena_b' if hor else 'int_bila', T)]
    if re.match(r'UMYVADLO - (NEW|ZHOD)', n):
        o = []
        for k in komp(T):
            q = k.reshape(-1, 3)
            if q[:, 1].max() - y0 < 910 and np.ptp(q[:, 1]) > 500: o.append(('int_keramika_b', k[k[:, :, 1].min(1) > y0 + 808])); skrinka_um(k, y0)
            elif len(k) != 224: o.append(('int_med', k))                          # tyč s ručníkem dělá dekorace.py
        return o
    if n.startswith('ZRCADLO'):
        a = int(np.ptp(b, axis=0).argmin()); s = np.zeros(len(T), bool); pl = plo(T); f = np.abs(N[:, a]) > .9; B = np.ptp(b, axis=0); A = np.prod(np.delete(B, a)); d = c[:, a].round()
        for v in set(d[f]):
            k = f & (d == v)
            if pl[k].sum() > .45 * A: s |= k
        return [('int_zrcadlo', T[s]), ('int_med' if hor else 'int_cerna', T[~s])]
    if n.startswith('SPRCHOVA BATERIE') and y0 < 10000: return []                 # u vany hlavová sprcha není (#225)
    if n.startswith('VANOV'): import koupelna; return [('int_med', koupelna.pevne_x(T))]
    if re.search('BATERIE|TOPNEBK|TOPN EBK', n): return [('int_med', T)]
    if n == 'VANA':
        s = (c[:, 1] > y0 + 640) | (np.abs(N[:, 1]) < .1) & (N[:, 2] < -.2) & (c[:, 2] < 8862) & (c[:, 1] < y0 + 560)      # i oblé rohy pod vanou (#192)
        s |= (N[:, 1] > .9) & (np.abs(c[:, 1] - y0 - 560) < 4)                                                             # odkládací plocha kolem vany je obložená (#226)
        import koupelna; koupelna.obezdivka(T[~s]); return [('int_keramika_b', T[~s])]      # obklad je kreslený znovu, v modelu byl vlnitý a s posunutými spárami (#305)
    if n.startswith('ZTA'): return []                                                   # u vany není zástěna ani sprcha, jen vanová baterie s ruční sprškou (#225)
    if n.startswith('SPRCHOVKOUT'): T = np.concatenate([k for k in komp(T) if not (len(k) == 88 and k[:, :, 0].min() > 2800)]); sprcha_dvere(y0); s = np.ptp(T[:, :, 1], axis=1) > 90; return [('int_sklo', T[s]), ('int_keramika_b', T[~s])]
    if n.startswith('ZHOD') or n.startswith('ZACHOD'):
        zz = b[:, 2].min() + np.ptp(b[:, 2]) / 2; tl = (T[:, :, 1].min(1) > y0 + 766) & (T[:, :, 1].max(1) < y0 + 934) & (np.abs(T[:, :, 2] - zz).max(1) < 124); PL = T[tl]; T = T[~tl]; c = c[~tl]; N = N[~tl]      # splachovací tlačítko je z bronzu
        if y0 > 11000: k = (T[:, :, 0].max(1) > 2570) | (T[:, :, 0].min(1) > 2560) & (T[:, :, 1].max(1) < y0 + 900) & (np.abs(N[:, 0]) < .9); return [('int_med', PL), ('int_keramika_b', T[k])]      # předezdívku a skříňku dělá skrinky.py (#367)
        s = (c[:, 1] < y0 + 1010); w = s & ((c[:, 0] > b[:, 0].min() + 300) | (np.abs(N[:, 0]) < .9) & (c[:, 0] > b[:, 0].min() + 200) & (c[:, 1] < y0 + 460)); return [('int_med', PL), ('int_keramika_b', T[w]), ('int_zelene' if n[1] == 'H' else 'int_obklad_v', T[s & ~w]), ('int_drevo', T[~s])]
    if n.startswith('SKIO KOUPELNA'):
        import vybaveni; 
        if b[:, 0].max() < 1100: UVO.extend(('int_drevo', t, u) for t, u in podel(vybaveni.celo_skrine(T))); return []
        return []                                                                       # skříně ve 4. NP dělá skrinky.py (#368)
    if n.startswith('VYSAV') and y0 > 9000: return []                                  # vysavač ve skříni dělá koupelna.py (#302)
    if n.startswith('KNIHOVNA') and hor: import knihovna, skrinky; UVO.extend(('int_drevo', t, u) for t, u in podel(skrinky.bez_cel_tv(knihovna.bez_poklopu(T)))); return []      # poklopy přihrádek se otevírají (#307)
    if n.startswith('WASHTOWER'): return []                                            # pračku a sušičku LG dělá doplnky3.py (#282)
    if n.startswith('PAX - MODULAR'): import vybaveni; vybaveni.PAXY.append((b.min(0), b.max(0))); return []      # skříně, spotřebiče a prkno dělá vybaveni.py (#191, #195, #197)
    if n.startswith('TROUBA') or n.startswith('EHLPRKNO'): return []
    if n.startswith('KUCHY-'): import kuchyn; kuchyn.CELA.append(T); return []      # čela se otevírají, rozdělí je kuchyn.py
    if n == 'KUCHY':
        o = []
        for k in komp(T):
            linka = k.reshape(-1, 3)[:, 0].min() < 3500
            if linka:                                                    # skříň linky je jeden kus: rozřízne se na spodní, vysoké a horní skříňky (#256)
                for osa, h in ((2, 350.), (2, 2050.), (1, y0 + 1300.)): k = rez(k, osa, h)
            else: import jidelna, kuchyn; k, q = jidelna.ostruvek(k); kuchyn.BLOK.append(('int_kuchyn_o', k)); UVO.extend(('int_kuchyn_q', t_, u_) for t_, u_ in podel(q)); continue      # deska přesahuje skříňky o 29 cm, aby se u ní dalo pohodlně sedět (#373)
            t = k.mean(1)[:, 1] - y0; d = (t > 874) & (t < 925); s = drez(k); o += [('int_kuchyn_p' if linka else 'int_kuchyn_q', k[d]), ('int_kuchyn_s', k[~d & s])]
            z = np.array([kde_kuchyn(q) for q in k.mean(1)], object); import kuchyn; [kuchyn.BLOK.append((m, k[~d & ~s & (z == m)])) for m in ('int_kuchyn_d', 'int_kuchyn_h', 'int_kuchyn_o')]
        return o
    if n.startswith('CHAIR') and y0 < 9000: import jidelna; jidelna.zidle(T, c, y0); return []      # u jídelního stolu (#378)
    if n.startswith('ST') and 'TIMBER' in n and y0 < 9000: return []               # rozkládací stůl dělá jidelna.py (#378)
    if n.startswith('ZADN') and 'REPRODUKTOR' in n:                                # satelity: ozvučnice ve výšce uší nad opěradlem (#379), levý dál od průchodu kolem ostrůvku (#380)
        T = T.copy(); T[..., 1][T[..., 1] > y0 + 200] += SAT_Y; T += [250. if b[:, 0].mean() < 6000 else 0., 0, -72. if b[:, 0].mean() < 6000 else -40.]; return [('int_cerna', T)]
    if n.startswith('CHAIR'): s = c[:, 1] > y0 + 330; return [('int_textil_t', T[s]), ('int_drevo', T[~s])]
    if n.startswith('BAROVA'): i = int(round((b[:, 2].min() - 144) / 665)); return [(f'bz{i}~int_kuchyn_' + ('n' if len(k) > 2500 else 'k'), k) for k in komp(T)]      # samostatné díly: při sednutí se židle odsune od ostrůvku (#337)
    if n.startswith('Dvoul'): return [('int_textil_w', T)]      # postel v ložnici je celá bíle čalouněná (#249)
    if n.startswith('SV') and n.endswith('STOLEK'):             # závěsná světla u postele: mléčná skleněná koule, bronzová tyč a bílý kabel (#248)
        x, z = b[:, 0].min() + np.ptp(b[:, 0]) / 2, b[:, 2].min() + np.ptp(b[:, 2]) / 2; w = np.linspace(-np.pi / 2, np.pi / 2, 19); y = y0 + 75
        soust('int_svetlo', x, z, [(max(.01, 75 * np.cos(q)), 75 * np.sin(q)) for q in w], 36, y); soust('int_bronz_s', x, z, [(.01, 66), (24, 66), (24, 82), (15, 90), (7, 94), (7, 370), (5, 380), (.01, 380)], 24, y)
        soust('int_bila', x, z, [(3.2, 376), (3.2, y1 - y - 24)], 10, y); soust('int_bila', x, z, [(.01, y1 - y - 28), (44, y1 - y - 26), (48, y1 - y - 20), (48, y1 - y)], 28, y); return []
    if n.startswith('POSTEL IKEA') and hor: return [('int_textil_b' if len(k) > 200 else 'int_drevo', k) for k in komp(T)]
    if n.startswith('LAMPA ROLLER') and hor: s = c[:, 1] > y0 + 1080; return [('lv0~int_stinidlo', T[s]), ('lv0~int_drevo', T[~s])]
    if n.startswith('PRACOVNST') and y0 > 11000 and b[:, 0].mean() > 6500 and b[:, 2].mean() < 6000: s = T[:, :, 1].min(1) > y0 + 736; return [('int_stul', T[s]), ('int_bila', T[~s])]      # dřevěná deska, bílé nohy (#244, #245)
    if n.startswith('LAVI') and hor: lavice(b.min(0), b.max(0)); return []            # čalouněná lavička v šatně (#240)
    if y1 < 2350:
        if re.match(r'SVLO', n): s = N[:, 1] < -.9; return [('int_svetlo', T[s]), ('int_cerna', T[~s])]
        if n.startswith('UPE'): return [('int_sklep_z', T)]
        if n.startswith('REG_'):
            if b[:, 2].max() > 4000: regal(b.min(0), b.max(0))                       # čtyři regály v místnosti u garáže majitel odstranil (#205)
            return []
        if n.startswith('FRENCH'): return [('int_osb', T)]
    return None
# ---------------------------------------------------------------- doplněné kusy
def vzdy(x, y, z):
    """místnosti bez oken: tam se svítí i ve dne"""
    return y < 2150 or (y > 11400 and x < 6000 and 3200 < z < 4620) or (8600 < y < 11100 and x < 2320 and 5000 < z < 5960)
OUT = collections.defaultdict(list); RNG = np.random.default_rng(11); BARVY = {}
def add(m, T): OUT[m].append(np.asarray(T, float))
def box(m, x0, x1, y0, y1, z0, z1): add(m, trimesh.creation.box(bounds=[[x0, y0, z0], [x1, y1, z1]]).triangles)
def soust(m, x, z, prof, n=28, y=0, rz=None):
    """rotační těleso, prof = [(poloměr, výška)]"""
    a = np.linspace(0, 2 * np.pi, n + 1); P = np.array([[[x + r * np.cos(t), y + h, z + r * np.sin(t)] for t in a] for r, h in prof]); T = []
    for i in range(len(prof) - 1): A, B, C, D = P[i, :-1], P[i, 1:], P[i + 1, 1:], P[i + 1, :-1]; T += [np.stack([A, C, B], 1), np.stack([A, D, C], 1)]
    add(m, np.concatenate(T))
def tyc(m, a, b, r=8, n=8): add(m, trimesh.creation.cylinder(radius=r, segment=[a, b], sections=n).triangles)
def regal(a, b):
    """kovový regál s pěti policemi z OSB"""
    x0, y0, z0 = a; x1, y1, z1 = b; y1 = min(y1, y0 + 1800)
    for x in (x0, x1 - 34):
        for z in (z0, z1 - 34): box('int_kov', x, x + 34, y0, y1, z, z + 2.5) if z == z0 else box('int_kov', x, x + 34, y0, y1, z + 31.5, z + 34); box('int_kov', *((x, x + 2.5) if x == x0 else (x + 31.5, x + 34)), y0, y1, z, z + 34)
    for i in range(5):
        y = y0 + 90 + i * (y1 - y0 - 100) / 4; box('int_osb', x0 + 4, x1 - 4, y, y + 9, z0 + 4, z1 - 4)
        for z in (z0 + 2, z1 - 5): box('int_kov', x0, x1, y - 28, y + 10, z, z + 3)
        for x in (x0 + 2, x1 - 5): box('int_kov', x, x + 3, y - 28, y + 10, z0, z1)
def polstar(m, x, y, z, sx, sy, sz, ry=0, rx=0, e=.55):
    """měkký oblý kvádr (polštář, sedák)"""
    s = trimesh.creation.icosphere(subdivisions=3); v = s.vertices; v = np.sign(v) * np.abs(v) ** e; v = v * [sx / 2, sy / 2, sz / 2]
    a, b = np.radians(rx), np.radians(ry); v = v @ np.array([[1, 0, 0], [0, np.cos(a), -np.sin(a)], [0, np.sin(a), np.cos(a)]]).T; v = v @ np.array([[np.cos(b), 0, np.sin(b)], [0, 1, 0], [-np.sin(b), 0, np.cos(b)]]).T
    add(m, (v + [x, y, z])[s.faces])
def vaza(x, y, z, h=230, r=85, v=420, k=9):
    """keramická váza s olivovými větvičkami"""
    soust('int_keramika', x, z, [(0, 0), (r * .6, 0), (r, h * .35), (r * .95, h * .6), (r * .42, h * .88), (r * .5, h), (r * .36, h), (r * .3, h * .8)], 20, y); L = []
    for _ in range(k):
        a = RNG.random() * 6.28; s = .25 + RNG.random() * .55; u = np.array([np.cos(a) * s, 1, np.sin(a) * s]); u /= np.linalg.norm(u); p0 = np.array([x, y + h * .9, z]); d = v * (.6 + .5 * RNG.random()); tyc('int_kura', p0, p0 + u * d, 2.2, 4)
        for i in range(13):
            p = p0 + u * d * (.22 + .78 * i / 12); q = RNG.normal(size=3); q[1] = abs(q[1]) * .6; q -= u * (q @ u) * .5; q /= np.linalg.norm(q); w = np.cross(q, u); w /= np.linalg.norm(w) + 1e-6; l = 48 + 26 * RNG.random(); A, B, C, D = p, p + q * l * .5 + w * 8, p + q * l, p + q * l * .5 - w * 8; L += [[A, B, C], [A, C, D]]
    add('int_zelen', L)
def ram(osa, w, u, y, s, v, sm, kov='int_mosaz', obr=None, pas=.13):
    """obraz na stěně: osa kolmá na stěnu, w = líc stěny, u = střed podél stěny, sm = směr do místnosti"""
    def kv(m, a0, a1, y0, y1, h0, h1):
        A = sorted((w + sm * h0, w + sm * h1)); box(m, *(A if osa == 0 else (a0, a1)), y0, y1, *((a0, a1) if osa == 0 else A))
    kv(kov, u - s / 2, u + s / 2, y - v / 2, y + v / 2, 1, 16); f = 18; kv('int_papir', u - s / 2 + f, u + s / 2 - f, y - v / 2 + f, y + v / 2 - f, 2, 18)
    p = s * pas + f; a0, a1, b0, b1 = u - s / 2 + p, u + s / 2 - p, y - v / 2 + p * 1.2, y + v / 2 - p * 1.2; h = w + sm * 19.; i = obr or 0; k = i % OBRAZU; c = lambda a, b, tu, tv: ([h, b, a] if osa == 0 else [a, b, h], [(k + .02 + .96 * tu) / OBRAZU, tv])
    fl = (sm > 0) == (osa == 0); q = [c(a0, b0, fl, .995), c(a1, b0, not fl, .995), c(a1, b1, not fl, .005), c(a0, b1, fl, .005)]; I = [[0, 1, 2], [0, 2, 3]]
    OBR.append((np.array([[q[j][0] for j in t] for t in I], float), np.array([[q[j][1] for j in t] for t in I], float)))
OBR = []; OBRAZU = 12; CASTI_ = {}
def svitnik(osa, w, u, y, sm, kov='int_mosaz'):
    """nástěnné svítidlo: válec z rýhovaného skla v kovových objímkách"""
    P = lambda h, yy, du=0: np.array([w + sm * h, yy, u + du] if osa == 0 else [u + du, yy, w + sm * h]); q = P(75, 0); tyc(kov, P(0, y), P(14, y), 38, 18); tyc(kov, P(10, y), P(75, y), 7)
    soust('int_svetlo', q[0], q[2], [(0, -98), (34, -98), (34, 98), (0, 98)], 20, y)
    for i in range(18): a = i * np.pi / 9; d = np.array([np.cos(a) * 38, 0, np.sin(a) * 38]); tyc('int_sklo_r', q + d + [0, y - 98, 0], q + d + [0, y + 98, 0], 5, 5)
    for e in (-1, 1): soust(kov, q[0], q[2], [(0, 98), (46, 98), (46, 112), (34, 124), (0, 128)][::1] if e > 0 else [(0, -128), (34, -124), (46, -112), (46, -98), (0, -98)], 20, y)
def svitnik_k(osa, w, u, y, sm, kov='int_med', sklo='int_sklo_r', s=1., sv=1.):
    """svítidlo do koupelny: kulatá rozeta, tenké rameno a rýhovaný skleněný válec dole otevřený; s = měřítko tloušťky, sv = výšky (úzké k zrcadlu)"""
    P = lambda h, yy, du=0: np.array([w + sm * h, yy, u + du] if osa == 0 else [u + du, yy, w + sm * h]); V = 105 * s; q = P(V, 0); H = 95 * sv
    tyc(kov, P(0, y + H), P(12, y + H), 46 * s, 24); tyc(kov, P(10, y + H), P(V, y + H), 6 * s); tyc(kov, P(V, y + 70 * sv), P(V, y + H + 6 * s), 7 * s)
    k = lambda L: [(r * s, h * sv) for r, h in L]; soust(kov, q[0], q[2], k([(0, 84), (20, 84), (42, 76), (42, 60), (0, 60)]), 24, y); soust('int_svetlo', q[0], q[2], k([(0, -62), (22, -56), (28, -10), (20, 48), (0, 58)]), 14, y)
    a = np.linspace(0, 2 * np.pi, 73); r = s * (40 + 2.2 * np.cos(a * 18)); A, B = (np.stack([q[0] + r * np.cos(a), np.full(73, y + h * sv), q[2] + r * np.sin(a)], 1) for h in (-100, 62)); add(sklo, np.concatenate([np.stack([A[:-1], B[:-1], B[1:]], 1), np.stack([A[:-1], B[1:], A[1:]], 1)]))
def knihy(x0, x1, z0, z1, y, h, osa=2, plnost=.62):
    """police: knihy stojaté i ležící, vázy; čelo je na straně x0"""
    a = z0 + 25; konec = z1 - 25
    while a < konec - 60:
        r = RNG.random()
        if r < plnost:
            for _ in range(int(RNG.integers(4, 10))):
                t = RNG.uniform(18, 42); v = min(h - 40, RNG.uniform(190, 285)); g = RNG.uniform(140, 200)
                if a + t > konec: break
                box('int_kniha%d' % RNG.integers(0, 6), x0 + 25, min(x1, x0 + 25 + g), y, y + v, a, a + t - 1.5); a += t
            a += RNG.uniform(30, 120)
        elif r < plnost + .14:
            yy = y
            if a + 240 > konec: break
            for _ in range(int(RNG.integers(2, 5))): t = RNG.uniform(20, 40); d = RNG.uniform(0, 14); box('int_kniha%d' % RNG.integers(0, 6), x0 + 30 + d, x0 + 200 + d, yy, yy + t - 1, a + d, a + 230 - d); yy += t
            soust('int_keramika', x0 + 110, a + 115, [(0, 0), (30, 0), (48, 30), (40, 62), (20, 80), (24, 92), (0, 90)], 16, yy); a += 280
        else:
            q = RNG.uniform(.75, 1.15); w = 75 * q
            if a + 2 * w > konec: break
            soust(('int_keramika', 'int_keramika_b', 'int_antracit')[RNG.integers(0, 3)], x0 + 120, a + w, [(0, 0), (40 * q, 0), (72 * q, 70 * q), (62 * q, 130 * q), (24 * q, 175 * q), (30 * q, 200 * q), (0, 198 * q)], 18, y); a += 2 * w + 50
def nahore(T, x, z):
    """nejvyšší bod plochy nad místem (x, z)"""
    a, b, c = T[:, 0][:, [0, 2]], T[:, 1][:, [0, 2]], T[:, 2][:, [0, 2]]; p = np.array([x, z]); cr = lambda u, v: u[:, 0] * v[:, 1] - u[:, 1] * v[:, 0]; D = cr(b - a, c - a); D = np.where(np.abs(D) < 1e-6, 1e-6, D); s = cr(p - a, c - a) / D; t = cr(b - a, p - a) / D; k = (s >= -1e-3) & (t >= -1e-3) & (s + t <= 1.001)
    return (T[:, 0, 1] + s * (T[:, 1, 1] - T[:, 0, 1]) + t * (T[:, 2, 1] - T[:, 0, 1]))[k].max() if k.any() else None
def deka(m, S, x0, x1, z0, z1, dole, tr=10):
    """přehoz položený přes nábytek"""
    X = np.arange(x0, x1 + 1, 45); Z = np.arange(z0, z1 + 1, 45); H = np.array([[max(dole, nahore(S, x, z) or dole) for z in Z] for x in X])
    from scipy.ndimage import maximum_filter, gaussian_filter
    H = np.maximum(H, gaussian_filter(maximum_filter(H, 3), .5)) + tr; H += np.array([[6 * np.sin(x * .045 + z * .01) for z in Z] for x in X]); P = np.stack(np.meshgrid(X, Z, indexing='ij') + [H], -1)[..., [0, 2, 1]] if False else np.stack([np.repeat(X[:, None], len(Z), 1), H, np.repeat(Z[None], len(X), 0)], -1)
    A, B, C, D = P[:-1, :-1], P[1:, :-1], P[1:, 1:], P[:-1, 1:]; add(m, np.concatenate([np.stack([A, C, B], 2).reshape(-1, 3, 3), np.stack([A, D, C], 2).reshape(-1, 3, 3)]))
NOVE_UV = []                                                           # totéž pro díly, které už jsou v nových výškách (vysky.py je neposouvá)
def byt_zaruben(osa, w0, w1, u0, u1, y0, y1, s=90, d=20, nove=False):
    """hranatá dubová zárubeň vchodu do bytu (#278): světlost u0–u1 a y0–y1, obložka široká s a vystouplá d před zeď"""
    for a, b, c, e in ((u0 - s, u0, y0, y1), (u1, u1 + s, y0, y1), (u0 - s, u1 + s, y1, y1 + s)):
        p, q = ([w0 - d, c, a], [w1 + d, e, b]) if osa == 0 else ([a, c, w0 - d], [b, e, w1 + d]); (NOVE_UV if nove else UVO).extend(('int_drevo', t, u) for t, u in podel(trimesh.creation.box(bounds=[p, q]).triangles))
def dvere(osa, w0, w1, u0, u1, y0, v, mat, ramm, strana, smer, kov='int_bronz', uhel=88):
    """zárubeň v otvoru a otevřené křídlo; osa kolmá na zeď, w0–w1 tloušťka zdi, u0–u1 otvor, strana = hrana se závěsy (0/1), smer = kam se otevírá"""
    kv = lambda m, a0, a1, b0, b1, c0, c1: box(m, *((a0, a1) if osa == 0 else (c0, c1)), b0, b1, *((c0, c1) if osa == 0 else (a0, a1)))
    for a, b in ((u0 - 45, u0 + 28), (u1 - 28, u1 + 45)) if ramm else (): kv(ramm, w0 - 8, w1 + 8, y0, y0 + v + 45, a, b)
    if ramm: kv(ramm, w0 - 8, w1 + 8, y0 + v - 28, y0 + v + 45, u0 - 45, u1 + 45)
    else: byt_zaruben(osa, w0, w1, u0 + 28, u1 - 28, y0, y0 + v - 28)
    s = u1 - u0 - 62; h = w1 + 8 if smer > 0 else w0 - 8; u = u1 - 30 if strana else u0 + 30; e = 1 if strana else -1; A = sorted((h, h + smer * s)); C = sorted((u, u - e * 42)); kv(mat, *A, y0 + 6, y0 + v - 30, *C)
    k = h + smer * (s - 60); zp = len(OUT[kov])
    for d in (C[0] - 50, C[1] + 50): q = lambda a, uu: np.array([a, y0 + 1030, uu] if osa == 0 else [uu, y0 + 1030, a]); m_ = sum(C) / 2; tyc(kov, q(k, m_), q(k, d), 9); tyc(kov, q(k, d), q(k - smer * 125, d), 9)
    kl = np.concatenate(OUT[kov][zp:]); del OUT[kov][zp:]; kr = OUT[mat].pop(); v2 = lambda a, b: (a, b) if osa == 0 else (b, a); DV_.pridej('Dveře', v2(h, u), v2(0, -1 if strana else 1), v2(smer, 0), 1, {mat: kr, kov: kl})
def lavice(a, c):
    """čalouněná lavička: dřevěné nohy, rám potažený látkou a sedák se dvěma švy"""
    x0, y0, z0 = a; x1, y1, z1 = c; m = 'int_textil_s'; L = z1 - z0
    for x in (x0 + 45, x1 - 45):
        for z in (z0 + 60, z1 - 60): soust('int_drevo', x, z, [(0, 0), (13, 0), (19, 270), (0, 270)], 14, y0)
    polstar(m, (x0 + x1) / 2, y0 + 300, (z0 + z1) / 2, x1 - x0 - 6, 90, L - 6, e=.16)
    for i in range(3): polstar(m, (x0 + x1) / 2, y0 + 392, z0 + L * (i + .5) / 3, x1 - x0 + 6, 126, L / 3 + 4, e=.26)
def pohovka(m, x0, x1, z0, z1, y):
    """pohovka zády k x0"""
    d = 190; polstar(m, x0 + d / 2, y + 430, (z0 + z1) / 2, d, 760, z1 - z0, e=.3); box('int_drevo', x0 + 60, x1 - 60, y, y + 90, z0 + 60, z1 - 60); polstar(m, (x0 + x1) / 2, y + 200, (z0 + z1) / 2, x1 - x0, 250, z1 - z0, e=.25)
    for z in (z0 + d / 2, z1 - d / 2): polstar(m, (x0 + x1) / 2, y + 340, z, x1 - x0, 540, d, e=.3)
    p = (z1 - z0 - 2 * d) / 2
    for i in (0, 1): polstar(m, (x0 + d + x1) / 2 + 10, y + 390, z0 + d + p * (i + .5), x1 - x0 - d + 20, 190, p - 8, e=.35); polstar(m, x0 + d + 70, y + 620, z0 + d + p * (i + .5), 170, 420, p - 20, e=.45)
POLICE = [(('k', 'v', 'k'), ('k', 'b', 'c', 'k'), ('k', 'l', 'k'), ('k', 'd', 'v')), (('k', 'r', 'k'), ('k', 'l', 'k'), ('k', 'c', 'k'), ('k', 'l', 'v')), (('k', 'v', 'k'), ('k', 'r', 'k'), ('p', 'r', 'k'), ('k', 'o', 'm')), (('k', 'c', 'k'), ('k', 'r', 'k'), ('k', 'v', 'd'), ('k', 'c', 'v')), (('k', 'o'), ('o', 'k'), ('k', 'o'), ('o', 'k'))]
def doplnky(casti):
    """casti: název → trojúhelníky původních dílů, o které se doplňky opírají"""
    import dekorace as DK, knihovna; CASTI_.update(casti)
    for i in range(2):                                                   # plochu prostředního křídla si mohla vzít sousední: převezme desku po nich, aby byl parapet v celé šířce (#255)
        for o in OKNA:
            v = [PARAP[q] for q in PARAP if q[2:] == o[2:] and min(abs(q[0] - o[1]), abs(q[1] - o[0])) < 5]
            if o not in PARAP and v: PARAP[o] = list(v[0])
    L = []
    for (x0, x1, y, z0, z1, s), (a, b, yy) in sorted(PARAP.items(), key=lambda q: (q[0][2], q[0][3], q[0][0])):      # křídla vedle sebe mají jednu desku
        q = L[-1] if L else None
        if q and q[2:6] == [y, z0, z1, s] and abs(q[1] - x0) < 5: q[1] = x1; q[6] = min(q[6], a); q[7] = max(q[7], b); q[8] = max(q[8], yy)
        else: L.append([x0, x1, y, z0, z1, s, a, b, yy])
    for x0, x1, y, z0, z1, s, a, b, yy in L:
        if y == 9230. and x0 < 2100 and z0 > 9000: continue   # okno u vany má obloženou špaletu z koupelna.py (#225, #226, #306)
        deska('int_dub', x0 - 4, x1 + 4, yy, yy + 22, *((z1 - 6, b + 28) if s > 0 else (a - 28, z0 + 6)))
    box('int_stena_s', 175, 2165, 12432, 12536, -5, 35)                        # zeď nad oknem schodiště: líc v rovině stěny, lišta na ni doléhá celou výškou (#260, #331)
    deska('int_dub', 508, 1822, 10812, 10846, -238, 63); NOVE_UV.append(UVO.pop())      # parapet okna schodiště v jednom kuse přes celou hloubku, výška už ve scéně (#329)
    # ---- garáž: složené věci v průhledných boxech
    G_ = ('int_textil_g', 'int_textil_d', 'int_textil_c', 'int_kniha0', 'int_textil_t', 'int_textil_w', 'int_oliva', 'int_textil_v')
    for i, x in enumerate((3570, 3985, 4400)):
        for j, y in enumerate((58, 558, 1058, 1558)):
            r_ = np.random.default_rng(i * 7 + j * 3 + 2); h_ = y + 14
            while h_ < y + r_.uniform(210, 340): d_ = r_.uniform(34, 70); a_, b_ = r_.uniform(28, 48, 2); box(G_[r_.integers(0, 8)], x + a_, x + 390 - b_, h_, h_ + d_ - 3, 457 + a_ + 12, 1027 - b_ - 12); h_ += d_
    # ---- obývací pokoj
    x, z = 7280., 1510.; tyc('int_bila', [x, 11100, z], [x, 10420, z], 4); soust('int_bila', x, z, [(0, 0), (60, 0), (60, 22), (0, 24)], 24, 11076)
    for P in ([(28, 330), (150, 318), (175, 285), (150, 292), (30, 318)], [(35, 262), (205, 236), (238, 196), (205, 210), (40, 246)], [(40, 180), (270, 130), (310, 74), (270, 98), (45, 164)], [(40, 60), (125, 40), (150, 4), (125, 20), (45, 48)]): soust('int_bila', x, z, P, 40, 10100)
    soust('int_svetlo', x, z, [(0, 60), (26, 62), (26, 310), (0, 312)], 16, 10100)
    box('int_koberec', 4600, 7650, N3 + 1, N3 + 12, 4150, 5880)
    vaza(7300 + 150, 9370, 1500, 240, 100, 420, 10); vaza(4450, 9517, 450, 230, 90, 420, 9)
    K = casti['KNIHOVNA']; n = nor(K); c = K.mean(1); k = (n[:, 1] > .9) & (c[:, 0] > 8000) & (plo(K) > 2000); ur = sorted(set((c[k, 1] / 4).round() * 4)); ur = [u for u in ur if u > N3 + 380]; ur = [u for i, u in enumerate(ur) if i == 0 or u - ur[i - 1] > 120]; print('police', ur)
    pol = [3185, 3870, 3950, 4650, 4730, 5430, 5505, 6200]
    for i, u in enumerate(ur):
        h = (ur[i + 1] if i + 1 < len(ur) else 11060) - u
        if h < 180: continue
        for j, (a, b) in enumerate(zip(pol[::2], pol[1::2])): knihovna.vzadu(j, a, b, u) if i == 0 else DK.knihy2(8010, 8315, a, b, u, h, -1, co=POLICE[i % 5][j]); s_ = u + h - 20 if i + 1 < len(ur) else 11029.; box('int_svetlo', 8056, 8064, s_ - 3, s_ - .5, a + 12, b - 12); box('int_drevo', 8037, 8045, s_ - 12, s_ + .5, a, b)      # LED pásek zapuštěný za předním okrajem police (#258)
    for i, zz in enumerate((1500,)): ram(0, 8312, zz, 10050, 560, 760, -1, 'int_drevo', i); tyc('int_mosaz', [8325, 10500, zz], [8200, 10520, zz], 6); tyc('int_mosaz', [8200, 10512, zz - 130], [8200, 10512, zz + 130], 14, 12); box('int_svetlo', 8190, 8210, 10492, 10497, zz - 110, zz + 110)
    box('int_kuchyn_z', 2317, 2327, 9517, 10281, 352, 2048); box('int_svetlo', 2560, 2580, 10270, 10278, 380, 2030)
    for u, i in ((806, 2), (1206, 0), (1606, 5)): ram(2, 5936, u, 10012, 300, 420, -1, 'int_drevo', i)
    # ---- koupelna a WC 3NP
    box('int_koberec', 900, 1550, N3 + 1, N3 + 16, 7350, 8350); vaza(2040, N3 + 905, 7820, 170, 55, 220, 6); [svitnik_k(0, w, u, y, sm) for w, u, y, sm in ((2166, 8433, 9935, -1), (2166, 7263, 9935, -1), (166, 9222, 10233, 1))]; svitnik_k(2, 5045, 1168, 10165, 1, 'int_med', 'int_sklo_z')
    for a, b, c, d, y, sm in ((1800, 2140, 7208, 7208, 9385, -1), (1800, 2140, 8498, 8498, 9385, 1), (2440, 2790, 2224, 2224, 12185, 1)): tyc('int_med', [a, y, c], [b, y, d], 8, 12); [tyc('int_med', [q, y, c], [q, y, {7208: 7266, 8498: 8440, 2224: 2127}[c]], 7, 10) for q in (a + 8, b - 8)]; DK.rucnik('int_vafle', [a + 40, y + 8, c], [b - 45, y + 8, c], 330, 2, .85, sm)
    vaza(420, 9238, 9860, 200, 75, 300, 8)
    # ---- 4NP: chodba
    box('int_koberec', 600, 5750, N4 + 1, N4 + 11, 3560, 4260)
    for u, i in ((1500, 2), (4250, 3)): ram(2, 4576, u, 12950, 430, 600, -1, 'int_mosaz', i)
    for u, i in ((2720, 4), (4700, 5)): ram(2, 3264, u, 12950, 430, 600, 1, 'int_mosaz', i)
    for w, s, L in ((4576, -1, (2280, 3850, 4880)), (3264, 1, (3080, 4180, 5500))):
        for u in L: svitnik(2, w, u, 13100, s)
    svitnik(0, 182, 3700, 10350, 1); svitnik(0, 182, 480, 11900, 1); svitnik(0, 2150, 480, 11900, -1)      # po stranách schodů vždy dvojice proti sobě, horní dvojici dělá lampy.py (#369)
    # ---- pracovna v podkroví
    global POHOVKA; pohovka('int_textil_k', 4920, 5760, 1130, 3010, N4); POHOVKA = len(OUT['int_textil_k']); box('int_koberec', 5000, 7250, N4 + 1, N4 + 12, 1050, 3150)
    x, z = 6200., 2050.
    for i in range(36): a = i * np.pi / 18; soust('int_drevo', x + 262 * np.cos(a), z + 262 * np.sin(a), [(21, 0), (21, 400)], 8, N4 + 12)
    soust('int_drevo', x, z, [(255, 0), (255, 400)], 36, N4 + 12); soust('int_travertin', x, z, [(0, 0), (330, 0), (336, 8), (336, 24), (330, 30), (0, 30)], 44, N4 + 412); vaza(x, N4 + 442, z, 170, 65, 270, 7)
    # ---- dětský pokoj
    for u, i in ((7480, 7), (7990, 10), (8500, 5)): ram(0, 167, u, 12960, 360, 480, 1, 'int_drevo', i)
    # ---- ložnice
    box('int_koberec', 3650, 6450, N3 + 1, N3 + 12, 7700, 9300)
    # ---- domovní schodiště: dveře bytů, elektroměry, parapety s květináči
    byt_zaruben(2, 3197, 3347, 241, 1041, 8980, 10980, nove=True)                      # vchody do všech tří bytů jsou stejné: hranatá dubová zárubeň, rovné křídlo a černá klika (#278)
    for y in (2400, 5500): dvere(0, 2166, 2316, 2230, 3010, y, 1980, 'int_drevo', None, 0, 1, 'int_cerna'); box('int_omitka', 2166, 2316, y + 1990, y + 2202, 2205, 3015)      # otvor ve zdi je o 15 cm vyšší než dveře, nad zárubní se zazdí
    box('int_bila', 170, 192, 2000, 2850, 230, 880); box('int_sokl', 192, 195, 2020, 2830, 250, 552); box('int_sokl', 192, 195, 2020, 2830, 558, 860); box('int_cerna', 2157, 2167, 2150, 2230, 1100, 1180)
    for y in (4500, 7520):
        box('int_bila', 500, 1870, y - 26, y + 2, -205, 75)
        for x in (900, 1350): soust('int_zluta', x, -60, [(0, 0), (52, 0), (70, 125), (74, 125), (74, 140), (62, 140), (60, 110), (0, 108)], 24, y + 2); vaza_l = [[np.array([x, y + 105, -60]), np.array([x, y + 105, -60]) + d * RNG.uniform(120, 210), np.array([x, y + 105, -60]) + d * 90 + np.cross(d, [0, 1, 0]) * 16] for d in (lambda q: q / np.linalg.norm(q, axis=1)[:, None])(np.abs(RNG.normal(size=(26, 3))) * np.stack([RNG.choice([-1, 1], 26), np.ones(26) * 1.3, RNG.choice([-1, 1], 26)], 1))]; add('int_zelen', vaza_l)
    # ---- sklep: dveře s dubovým dekorem v černých zárubních
    for a in ((0, 2240, 2400, 2165, 2965, 1, -1), (0, 2200, 2400, 3325, 4112, 0, -1), (0, 3297, 3397, 3435, 4230, 1, 1), (2, 2000, 2100, 2650, 3245, 0, -1), (2, 4712, 5012, 2410, 3138, 0, 1)): dvere(a[0], a[1], a[2], a[3], a[4], 0, 1975, 'int_dub_s', 'int_cerna', a[5], a[6])
    box('int_rohoz', 6350, 7500, 1, 13, 8250, 8800)
def sokl_sklep(T):
    """soklík 7 cm z dlaždic podél stěn sklepa"""
    n = nor(T); k = (np.abs(n[:, 1]) < .1) & (T[:, :, 1].min(1) < 30) & (T[:, :, 1].max(1) > 40); o = []
    for t, m in zip(T[k], n[k]):
        q = [t[i] + (t[(i + 1) % 3] - t[i]) * (35 - t[i][1]) / (t[(i + 1) % 3][1] - t[i][1]) for i in range(3) if (t[i][1] - 35) * (t[(i + 1) % 3][1] - 35) < 0]
        if len(q) != 2: continue
        a, b = (np.array([p[0], 0, p[2]]) for p in q); e = np.array([m[0], 0, m[2]]) * 9; u = np.array([0, 70., 0]); o += [[a + e, b + e, b + e + u], [a + e, b + e + u, a + e + u], [a + e + u, b + e + u, b + u], [a + e + u, b + u, a + u]]
    return np.array(o)
