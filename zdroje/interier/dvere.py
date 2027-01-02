"""Dveře, které se otevírají: každé křídlo je samostatný díl se závěsem. Rozměry v mm v souřadnicích modelu, výstup v metrech scény.
Popis: o = směr otevřeného křídla od závěsu, c = směr zavřeného křídla, p = závěs. V otevřené poloze je tloušťka křídla od závěsu ve směru c."""
import os, sys, numpy as np, trimesh, collections, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts')); import vysky
from komp import komp
X, mX, Z, mZ = (1, 0), (-1, 0), (0, 1), (0, -1)
# název, podlaha, střed nakresleného křídla (x, z), závěs, c, o, nakresleno otevřené
MODEL = [('Dveře', 8600, (641, 3321), (1041, 3336), mX, Z, 0), ('Dveře', 8600, (1827, 5830), (2177, 5845), mZ, mX, 1), ('Dveře', 8600, (2192, 6545), (2177, 6895), mZ, mX, 0),
         ('Dveře', 8600, (2531, 7534), (2516, 7184), X, Z, 1), ('Dveře', 11400, (6460, 4256), (6110, 4271), mZ, X, 1), ('Dveře', 11400, (5086, 5184), (5071, 4834), X, Z, 1),
         ('Dveře', 11400, (2736, 5234), (2721, 4834), X, Z, 1), ('Dveře', 11400, (3616, 3123), (3316, 3108), X, mZ, 0), ('posuv', 8600, (6623, 9349), None, None, None, 0)]
# prosklené dveře ven: podlaha, střed, závěs, c, o, otvor v domě (scéna, m)
VEN = [('Vchodové dveře', 1050, (987, -264), (537, -229), X, Z, [.54, 1.06, -.75, 1.834, 3.148, -.2]), ('Dveře na zahradu', 0, (7163, 9189), (7613, 9154), mX, mZ, [6.20, .01, 8.60, 7.63, 1.95, 9.22]),
       ('Balkonové dveře', 2400, (7080, 8839), (7510, 8804), mX, mZ, [6.652, 2.402, 8.40, 7.508, 4.752, 8.66]), ('Balkonové dveře', 5500, (7080, 8839), (7510, 8804), mX, mZ, [6.652, 5.502, 8.40, 7.508, 7.852, 8.66]),
       ('Balkonové dveře', 11400, (6425, 732), (6025, 767), X, Z, [6.027, 11.402, .33, 6.823, 13.598, .56]),
       ('Okno v koupelně', 11400, (3516, 732), (3918, 767), mX, Z, [3.118, 11.402, .33, 3.914, 13.598, .56])]
# dveře s opačnou stranou pantů, než má nakreslené křídlo: index v MODEL (hlášení #178, #179, #182, #183)
OPACNE = {0, 2, 6, 7}
PEVNE = {(1050, 1637): 0, (0, 6463): 1}                               # pevné světlíky vedle křídla
# křídla užší nebo širší než futra: index v MODEL -> světlost futer v mm (z v souřadnicích modelu); mezera u kliky (#250)
FUTRA = {1: (5144.8, 5845.), 4: (3570.6, 4270.5), 6: (2721., 3421.9)}
D = []; POUZITO = set()
def stred(T): b = T.reshape(-1, 3); a, c = b.min(0), b.max(0); return a[1], (a[0] + c[0]) / 2, (a[2] + c[2]) / 2
def uhel(c, o): return float(np.arctan2(c[1] * o[0] - c[0] * o[1], c[0] * o[0] + c[1] * o[1]))
def pridej(n, p, c, o, t0, casti, ven=None, posun=None): D.append(dict(n=n, p=p, a=uhel(c, o) if c else 0, t0=t0, m=casti, ven=ven, posun=posun, pevne={}, **(dict(c=c, o=o) if c else {}))); return D[-1]
def opacne(m, p, c, o, t0):
    """zavře křídlo a zrcadlově ho otočí podle středu, aby panty byly na druhé straně a klika na opačném konci"""
    a = -uhel(c, o) if t0 else 0; ca, sa = np.cos(a), np.sin(a); R = {}
    for k, t in m.items():
        x, z = t[..., 0] - p[0], t[..., 2] - p[1]; R[k] = np.stack([p[0] + x * ca + z * sa, t[..., 1], p[1] - x * sa + z * ca], -1)
    i = 0 if c[0] else 2; q = R['int_drevo'][..., i]; stred2 = q.min() + q.max(); T = {}
    for k, t in R.items(): t = t.copy(); t[..., i] = stred2 - t[..., i]; T[k] = t[:, ::-1]
    j = 0 if c[0] else 1; p = list(p); p[j] = float(stred2 - p[j]); return T, tuple(p), (-c[0], -c[1])
def do_futer(m, p, c, o, t0, lo, hi, spara=2.):
    """roztáhne nebo zúží křídlo na světlost futer; klika si drží vzdálenost od kraje a závěs jde s ním"""
    a = -uhel(c, o) if t0 else 0; j = 0 if c[0] else 1; i = 2 * j; lo += spara; hi -= spara; p = list(p)
    def otoc(t, q, a): x, z = t[..., 0] - q[0], t[..., 2] - q[1]; return np.stack([q[0] + x * np.cos(a) + z * np.sin(a), t[..., 1], q[1] - x * np.sin(a) + z * np.cos(a)], -1)
    R = {k: otoc(t, p, a) for k, t in m.items()}; w = R['int_drevo'][..., i]; a0, b0 = w.min(), w.max(); q = list(p); q[j] = float(lo if c[j] > 0 else hi)
    for k, t in R.items(): v = t[..., i]; t[..., i] = lo + (v - a0) * (hi - lo) / (b0 - a0) if k == 'int_drevo' else v + (lo - a0 if abs(v.mean() - a0) < abs(v.mean() - b0) else hi - b0); R[k] = otoc(t, q, -a)
    return R, tuple(q)
def zavrene(d):
    """box zavřeného křídla v mm"""
    P = np.concatenate([t.reshape(-1, 3) for t in (d['m'] or d['obsah']).values()]); lim = P
    if d['p'] and d['t0']: a = -d['a']; x, z = P[:, 0] - d['p'][0], P[:, 2] - d['p'][1]; lim = np.stack([d['p'][0] + x * np.cos(a) + z * np.sin(a), P[:, 1], d['p'][1] - x * np.sin(a) + z * np.cos(a)], 1)
    return lim.min(0), lim.max(0)
def z_modelu(T, casti):
    """díl DVE_: vybere jedno křídlo pro každý otvor, druhé nakreslené zahodí"""
    y, x, z = stred(T)
    for i, (n, y0, s, p, c, o, t0) in enumerate(MODEL):
        if i not in POUZITO and abs(y - y0) < 30 and abs(x - s[0]) < 30 and abs(z - s[1]) < 30:
            POUZITO.add(i); m = collections.defaultdict(list)
            for k, t in casti: m[k].append(t)
            m = {k: np.concatenate(v) for k, v in m.items()}
            if i == 0:
                m = {('int_cerna' if k == 'int_bronz' else k): v for k, v in m.items()}; q = m['int_drevo'].reshape(-1, 3); m['int_drevo'] = trimesh.creation.box(bounds=[q.min(0) + [2, 4, 0], q.max(0) - [2, 2, 0]]).triangles      # vchod do bytu má tmavé kování, ostatní dveře bronzové (#241)
            if n == 'posuv':      # pod novou mušlí zůstal v dřevě vykrojený ovál starého madla: hrana křídla se nahradí plným vlysem (#396)
                import detaily; q = m['int_drevo']; a, b = q.reshape(-1, 3).min(0), q.reshape(-1, 3).max(0); h = b[2] - 65.5; q = detaily.rez(q, 2, h); q = q[q.mean(1)[:, 2] < h]; l = q.reshape(-1, 3); m['int_drevo'] = np.concatenate([q, trimesh.creation.box(bounds=[[l[:, 0].min(), a[1], h], [l[:, 0].max(), b[1], b[2]]]).triangles])
            if i in OPACNE: (m, p, c), t0 = opacne(m, p, c, o, t0), 0
            if i in FUTRA: m, p = do_futer(m, p, c, o, t0, *FUTRA[i])
            pridej('Dveře', p, c, o, t0, m, posun=[0, 0, -.56] if n == 'posuv' else None)['mi'] = i; return
def ramove(a, c, s=85, d=95, h=90):
    """prosklené křídlo: rám místo plné desky z modelu"""
    B_ = [((a[0], a[1]), (a[0] + s, c[1])), ((c[0] - s, a[1]), (c[0], c[1])), ((a[0] + s, a[1]), (c[0] - s, a[1] + d)), ((a[0] + s, c[1] - h), (c[0] - s, c[1]))]
    return np.concatenate([trimesh.creation.box(bounds=[[p[0], p[1], a[2]], [q[0], q[1], c[2]]]).triangles for p, q in B_])
def ven(T):
    """okno nebo dveře z modelu: když je to křídlo dveří ven, převezme ho a vrátí True"""
    y, x, z = stred(T); b = T.reshape(-1, 3); a, c_ = b.min(0), b.max(0)
    if any(abs(y - q[1]) < 40 and abs(z - q[2][1]) < 60 and a[0] > q[6][0] * 1000 - 40 and c_[0] < q[6][3] * 1000 + 40 for q in VEN): T = ramove(a, c_)
    sk = lambda: trimesh.creation.box(bounds=[[a[0] + 85, a[1] + 95, (a[2] + c_[2]) / 2 - 3], [c_[0] - 85, c_[1] - 90, (a[2] + c_[2]) / 2 + 3]]).triangles
    for (n, y0, s, p, c, o, box) in VEN:
        if abs(y - y0) < 40 and abs(x - s[0]) < 40 and abs(z - s[1]) < 60:
            d = pridej(n, p, c, o, 0, {'int_okno': T, 'int_sklo': sk()}, box); u = p[0] + c[0] * (c_[0] - a[0] - 48); L = []
            for zz, sm in ((a[2], -1), (c_[2], 1)): L += [trimesh.creation.cylinder(radius=9, segment=[[u, y + 1030, zz], [u, y + 1030, zz + sm * 48]], sections=9).triangles, trimesh.creation.cylinder(radius=9, segment=[[u, y + 1030, zz + sm * 48], [u - c[0] * 125, y + 1030, zz + sm * 48]], sections=9).triangles]
            d['m']['int_kov' if n.startswith('Vchod') else 'int_bronz'] = np.concatenate(L); d['sy'] = y0; return True
    for (y0, xs), i in PEVNE.items():
        if abs(y - y0) < 40 and abs(x - xs) < 40 and abs(z - VEN[i][2][1]) < 60: PEV.append((y0, T, sk())); return True
    return False
PEV = []
def vrata():
    """sekční garážová vrata uvnitř za zdí (#208, #222): čtyři tuhé díly vysoké 46,5 cm, které se při vyjíždění lámou jen ve spárách (#273); s nimi vedení, pružinová hřídel a pohon u stropu"""
    x0, x1, z0, z1, H = 5432., 7942., 462., 492., 1860.
    bx = lambda p, q: trimesh.creation.box(bounds=[p, q]).triangles
    T = np.concatenate([bx([x0, H / 4 * k + (2.5 if k else 0), z0], [x1, H / 4 * (k + 1) - 2.5, z1]) for k in range(4)])
    S = np.concatenate([bx([x0 + 2, H / 4 * k - 14, z0 + 7], [x1 - 2, H / 4 * k + 5, z1 - 7]) for k in (1, 2, 3)])      # pero ve spáře patří spodnímu dílu
    d = pridej('Garážová vrata', None, None, None, 0, {'int_vrata': T, 'int_cerna': S, 'int_kov': bx([6600, 330, z0 - 30], [6780, 345, z0])}, [5.40, .006, .153, 7.99, 1.90, .30]); d['typ'] = 'vrata'; zs = (z0 + z1) / 2; K = []
    for a, b in ((5404, 5428), (7946, 7970)):                         # svislé vedení, oblouk 50 cm a vodorovná dráha se závěsem; horní kladka jede po vlastní dráze už od překladu
        K += [bx([a, 0, zs - 24], [b, 1470, zs + 24]), bx([a, 1946, zs + 110], [b, 1994, 2620]), bx([a + 8, 1994, 2560], [b - 8, 2100, 2590])]; t = np.linspace(0, np.pi / 2, 11)
        for u, v in zip(t[:-1], t[1:]):
            P = [(1470 + r * np.sin(w), zs + 500 - r * np.cos(w)) for w, r in ((u, 476), (u, 524), (v, 524), (v, 476))]; V = np.array([[x, *p] for x in (a, b) for p in P]); K.append(trimesh.convex.convex_hull(V).triangles)
    K += [trimesh.creation.cylinder(radius=13, segment=[[5404, 2062, 500], [7970, 2062, 500]], sections=12).triangles, *[trimesh.creation.cylinder(radius=26, segment=[[a, 2062, 500], [b, 2062, 500]], sections=16).triangles for a, b in ((5560, 6300), (7080, 7800))], *[bx([x - 4, 2030, 452], [x + 4, 2100, 530]) for x in (5500, 6687, 7880)]]
    K += [bx([7035, 2046, 500], [7065, 2076, 3260])]; d['pevne'] = {'int_kov': np.concatenate(K), 'int_antracit': np.concatenate([bx([6950, 1975, 3200], [7150, 2092, 3560])])}
def hotovo():
    """[(název uzlu, materiál, trojúhelníky mm)], popis pro prohlížeč a zavřená křídla pro výpočet světla"""
    vrata()
    for y0, T, s in PEV: d = next(d for d in D if d.get('sy') == y0 and d['ven']); d['pevne'] = {'int_okno': T, 'int_sklo': s}
    import kovani; print('kování', sum(kovani.dvere(d, d.get('mi')) for d in D))      # klika se zámkem na všech dveřích (#357, #359)
    U, L, zav = [], [], []
    for i, d in enumerate(D):
        for q in (d['m'], d['pevne'], d.get('obsah', {})):
            for k in q: q[k] = vysky.uvnitr(q[k] / 1000) * 1000
        a, b = zavrene(d); a[2] -= 300; b[2] -= 300
        if d['ven'] and d['ven'][1] > 11: d['ven'] = [round(vysky.bod(d['ven'][0], v, .4), 3) if j % 3 == 1 else v for j, v in enumerate(d['ven'])]
        if d.get('preklop'): q = d['preklop']; d['preklop'] = [q[0], round(vysky.bod(.4 if 'x' in q else q[0], q[1], b[2] / 1000), 4), *q[2:]]
        for k, t in d['m'].items(): U.append((f'dv{i}~{k}', k, t))
        for k, t in d['pevne'].items(): U.append((f'dp{i}~{k}', k, t))
        for k, t in d.get('obsah', {}).items(): U.append((f'do{i}~{k}', k, t))                # vidět jen při otevření
        L.append(dict(n=d['n'], typ=d.get('typ') or ('posuv' if d['posun'] else 'kridlo'), p=[d['p'][0] / 1000, d['p'][1] / 1000 - .3] if d['p'] else None, a=round(d['a'], 4), t0=d['t0'], posun=d['posun'], b=[round(float(v) / 1000, 3) for v in (*a, *b)], ven=d['ven'], **{k: d[k] for k in ('par', 'skryt', 'sl', 'maly', 'gauc', 'faze', 'preklop', 'cas', 'za', 'jen', 'nebo', 'na', 'rameno', 'pak', 'otoc', 'vzdy') if k in d}))
        if d['ven']: zav += [t for k, t in [*d['m'].items(), *d['pevne'].items()] if k != 'int_sklo']
    print('dveře', len(D), 'z modelu', len(POUZITO), 'ven', sum(1 for d in D if d['ven'])); return U, L, zav
