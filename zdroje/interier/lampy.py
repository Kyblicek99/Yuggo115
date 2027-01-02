"""Návrh osvětlení domu: svítidla ve stylu bytu a jejich světelný tok. Světla v místnosti tvoří dvě skupiny: hlavní (materiály int_svetlo_h, int_stinidlo_h) a náladovou (int_svetlo, int_stinidlo).
Skupiny, scény i stmívání řeší chytré žárovky a chytré LED pásky, elektroinstalace zůstává běžná, bez zvláštních okruhů. Svítidla mají proto patice E27, E14 a GU10.
Místa jsou v metrech scény (x, z), model má z o 300 mm větší. Stropy se nezasekávají: 3. NP má železobeton s omítkou, proto je všechno přisazené.
Seznam LAMPY čte svetlo.py (tok v lumenech, směr a úhel bodovek) a skládá z něj i modely/osvetleni.json."""
import numpy as np, detaily as D
LAMPY = []; T_ = None; POCET = {}
PODL = dict(S=(-60., 2150.), A=(2400., 5400.), B=(5500., 8500.), C=(8600., 11330.), D=(11400., 14200.))
def paprsek(p, d):
    """nejbližší plocha stavby ve směru d"""
    a, e1, e2 = T_[:, 0], T_[:, 1] - T_[:, 0], T_[:, 2] - T_[:, 0]; d = np.array(d, float); h = np.cross(d, e2); q = (e1 * h).sum(1); ok = np.abs(q) > 1e-6; f = 1 / np.where(ok, q, 1); s = np.array(p, float) - a; u = f * (s * h).sum(1); w = np.cross(s, e1); v = f * (d * w).sum(1); t = f * (e2 * w).sum(1); ok &= (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6) & (t > 1); return t[ok].min() if ok.any() else None
def zapis(typ, p, lm, h=1, R=60, dolu=0):
    LAMPY.append(dict(t=typ, p=[float(v) for v in p], lm=lm, h=h, R=R / 1000, u=dolu))
def strop(k, x, z):
    t = paprsek([x * 1000, PODL[k][0] + 1500, z * 1000 + 300], [0, 1, 0])
    if t is None or t > 1900: print('SVÍTIDLO bez stropu', k, x, z, t); return None
    return PODL[k][0] + 1500 + t
def pocitej(typ): POCET[typ] = POCET.get(typ, 0) + 1
def prstenec(x, z, y, r, t, kov, n=40):
    a = np.linspace(0, 2 * np.pi, n + 1); [D.tyc(kov, [x + r * np.cos(b), y, z + r * np.sin(b)], [x + r * np.cos(c), y, z + r * np.sin(c)], t, 8) for b, c in zip(a, a[1:])]
def koule(m, x, z, y, r):
    w = np.linspace(-np.pi / 2, np.pi / 2, 17); D.soust(m, x, z, [(max(.01, r * np.cos(q)), r * np.sin(q)) for q in w], 28, y)
# ---- typy svítidel
def opal(k, x, z, r, lm, kov='int_mosaz'):
    """přisazené opálové svítidlo s kovovým prstencem (koupelny, WC, chodby, šatna)"""
    y = strop(k, x, z); x, z = x * 1000, z * 1000 + 300
    if y is None: return
    D.soust(kov, x, z, [(0, 0), (r + 7, 0), (r + 9, -5), (r + 9, -26), (r + 5, -31), (r - 3, -31), (r - 3, 0)], 40, y); D.soust('int_svetlo_h', x, z, [(r - 4, -24), (r - 6, -44), (r * .88, -62), (r * .6, -76), (.01, -82)], 40, y); zapis('opal', [x, y - 95, z], lm, R=r * .8); pocitej('opal')
def plise(k, x, z, r, lm, v=150):
    """přisazené svítidlo s plisovaným plátěným stínidlem a opálovým krytem dole (pokoje, ložnice)"""
    y = strop(k, x, z); x, z = x * 1000, z * 1000 + 300
    if y is None: return
    y -= 12; D.soust('int_mosaz', x, z, [(0, 12), (70, 12), (70, -6), (0, -6)], 32, y); [D.tyc('int_mosaz', [x, y - 3, z], [x + r * np.cos(a), y - 6, z + r * np.sin(a)], 4, 6) for a in (0, 2.094, 4.189)]
    n = 72; a = np.linspace(0, 2 * np.pi, 2 * n + 1); q = r - 5 * (np.arange(2 * n + 1) % 2); A, B = (np.stack([x + q * np.cos(a) * g, np.full(len(a), h), z + q * np.sin(a) * g], 1) for h, g in ((y - v, 1.), (y - 4, .96))); D.add('int_stinidlo_h', np.concatenate([np.stack([A[:-1], B[:-1], B[1:]], 1), np.stack([A[:-1], B[1:], A[1:]], 1)]))
    prstenec(x, z, y - v, r + 1, 3.4, 'int_mosaz', 48); prstenec(x, z, y - 4, r * .96 + 1, 3.4, 'int_mosaz', 48); D.soust('int_svetlo_h', x, z, [(r - 9, -v + 8), (r * .7, -v + 1), (.01, -v - 3)], 40, y); D.soust('int_mosaz', x, z, [(.01, -v - 14), (9, -v - 9), (11, -v - 2), (0, -v - 2)], 16, y); zapis('plise', [x, y - v - 14, z], lm, R=r * .7); pocitej('plise')
def lustr(k, x, z, lm, n=5, r=235, natoc=.3):
    """přisazený lustr: mosazný kruh a opálové koule, celá výška 25 cm"""
    y = strop(k, x, z); x, z = x * 1000, z * 1000 + 300
    if y is None: return
    M = 'int_mosaz'; D.soust(M, x, z, [(0, 0), (66, 0), (66, -10), (54, -20), (16, -26), (12, -34), (12, -112), (20, -118), (20, -132), (9, -142), (0, -146)], 32, y); prstenec(x, z, y - 124, r * .62, 5, M)
    for i in range(n):
        a = natoc + i * 2 * np.pi / n; c, s = np.cos(a), np.sin(a); D.tyc(M, [x + 14 * c, y - 124, z + 14 * s], [x + r * c, y - 124, z + r * s], 6, 10); X, Z = x + r * c, z + r * s; D.soust(M, X, Z, [(0, -112), (8, -112), (12, -118), (12, -130), (27, -138), (27, -146), (0, -146)], 20, y); koule('int_svetlo_h', X, Z, y - 196, 58); zapis('lustr', [X, y - 196, Z], lm / n, R=58)
    pocitej('lustr')
def bod(k, x, z, lm=400, uhel=40, kov='int_mosaz'):
    """přisazená válcová bodovka se zapuštěným zdrojem, svítí jen dolů"""
    y = strop(k, x, z); x, z = x * 1000, z * 1000 + 300
    if y is None: return
    D.soust(kov, x, z, [(0, 0), (44, 0), (44, -5), (37, -7), (37, -94), (34, -97), (31, -94), (30, -76), (0, -76)], 28, y); D.soust('int_svetlo_h', x, z, [(29, -77), (18, -80), (.01, -81)], 20, y); zapis('bod', [x, y - 100, z], lm, R=30, dolu=uhel); pocitej('bod')
def zavesne(k, x, z, v, lm, r=105):
    """opálová koule na mosazné tyči nad ostrůvkem (#336); v = výška spodní hrany nad podlahou nad 1,2 m, spodek je 80 cm nad deskou"""
    y = strop(k, x, z); x, z = x * 1000, z * 1000 + 300
    if y is None: return
    s = PODL[k][0] + 1200 + v + r; M = 'int_mosaz'; D.soust(M, x, z, [(0, 0), (58, 0), (58, -12), (50, -20), (9, -24), (9, -34), (0, -34)], 32, y); D.tyc(M, [x, y - 20, z], [x, s + r + 20, z], 5, 10)
    D.soust(M, x, z, [(0, r + 34), (9, r + 34), (14, r + 26), (40, r + 14), (47, r - 4), (47, r - 14), (0, r - 14)], 32, s); koule('int_svetlo_h', x, z, s, r); zapis('zavesne', [x, s, z], lm, R=r); pocitej('zavesne')
def kaskada(k, x, z, lm, L=(330, 570, 810)):
    """tři koule na různě dlouhých závěsech do prostoru schodiště"""
    y = strop(k, x, z); x, z = x * 1000, z * 1000 + 300
    if y is None: return
    D.soust('int_mosaz', x, z, [(0, 0), (120, 0), (120, -14), (112, -20), (0, -22)], 40, y)
    for (dx, dz), d in zip(((-55, -60), (55, -30), (0, 70)), L): D.tyc('int_mosaz', [x + dx, y - 20, z + dz], [x + dx, y - d + 92, z + dz], 2.6, 6); D.soust('int_mosaz', x + dx, z + dz, [(0, 98), (9, 98), (12, 92), (28, 78), (28, 66), (0, 66)], 20, y - d); koule('int_svetlo_h', x + dx, z + dz, y - d, 74); zapis('kaskada', [x + dx, y - d, z + dz], lm / 3, R=74)
    pocitej('kaskada')
def stena(k, osa, sm, x, z, v=1700, lm=420, typ='nastenne', hlavni=False, y=None, kov='int_mosaz', **k_):
    """nástěnné svítidlo na nejbližší stěně: osa 0 = stěna kolmá na x, sm = kam svítidlo ze stěny kouká; v = výška nad podlahou"""
    y = PODL[k][0] + v if y is None else y; p = [x * 1000, y, z * 1000 + 300]; d = [-sm, 0, 0] if osa == 0 else [0, 0, -sm]; t = paprsek(p, d)
    if t is None or t > 2600: print('SVÍTIDLO bez stěny', k, x, z, t); return
    w = p[0 if osa == 0 else 2] - sm * t; u = p[2] if osa == 0 else p[0]; (D.svitnik if typ == 'nastenne' else D.svitnik_k)(osa, w, u, y, sm, kov, **k_)
    if hlavni: D.OUT['int_svetlo_h'].append(D.OUT['int_svetlo'].pop())
    h = w + sm * 260      # pro výpočet dál od zdi, než je první buňka mřížky (20 cm), jinak by za svítidlem vyšla tmavá skvrna
    zapis(typ, [h, y, u] if osa == 0 else [u, y, h], lm, h=int(hlavni), R=40); pocitej(typ)
def pas(x0, x1, y, z0, z1, lm):
    """LED profil s mléčným krytem"""
    D.box('int_svetlo', x0, x1, y, y + 7, z0 * 1000 + 300, z1 * 1000 + 300); L = max(x1 - x0, (z1 - z0) * 1000); n = max(2, int(L / 400))
    for i in range(n): f = (i + .5) / n; zapis('pas', [x0 + (x1 - x0) * f if x1 - x0 > 100 else (x0 + x1) / 2, y - 25, (z0 + (z1 - z0) * f) * 1000 + 300], lm * L / 1000 / n, h=0, R=40)
def schod(x, z, y0, v=1950):
    t = paprsek([x * 1000, y0, z * 1000 + 300], [0, -1, 0]); return y0 - t + v if t else y0
def vse(B, schody):
    global T_; q = np.concatenate(schody).copy(); q[..., 1] -= np.where(q[..., 1].min(1) > 8900, 380., 0)[:, None]      # stupně jsou už v nových výškách
    T_ = np.concatenate([q] + [t for k, L in B.items() if any(s in k for s in ('strop', 'omitka', 'stena', 'sklep_z', 'obklad', 'zelene', 'kremove', 'travertin', 'dlazba', 'podlaha')) for t in L if len(t)])
    # ---- byt ve 3. a 4. NP
    lustr('C', 5.55, 4.45, 2600); [zavesne('C', 4.45, z, 517, 700) for z in (.37, 1.07, 1.77)]; pas(4780, 7690, 8753, 5.66, 5.672, 260); [bod('C', x, z) for x, z in ((3.35, .5), (3.35, 1.6), (3.35, 2.7), (3.05, 3.8), (3.05, 5.0), (2.85, 6.2))]; stena('C', 0, 1, 2.8, 4.53)
    import stolek; x_, y_ = stolek.LAMPA; stena('C', 2, -1, x_ / 1000, 9.0, y_ - 8600, 350, 'koupelnove', kov='int_mosaz')                    # toaletní stolek: na zahradní stěně a proti ní na boku regálu
    D.svitnik_k(2, stolek.ZR1, x_, y_, 1, 'int_mosaz'); zapis('koupelnove', [x_, y_, stolek.ZR1 + 260], 350, h=0, R=40); pocitej('koupelnove')
    plise('C', 4.95, 8.75, 230, 2300); opal('C', 7.12, 7.9, 150, 1300); opal('C', 1.05, 7.0, 170, 1500, 'int_med'); opal('C', 1.05, 8.85, 130, 900, 'int_med'); opal('C', 1.2, 3.65, 140, 1100); opal('C', 1.1, 5.2, 110, 800, 'int_med')
    plise('D', 6.3, 1.75, 210, 2300); bod('D', 7.45, 3.1); bod('D', 7.45, 3.85); plise('D', 2.2, 6.6, 230, 2600); plise('D', 5.7, 6.6, 230, 2600); [stena('D', 0, -1, 7.9, z, 1250, 350) for z in (6.45, 8.8)]
    # koupelna 4. NP: u zrcadla je ke skříňce jen 9 cm, proto úzká svítidla; zeď za ním je štuk, který T_ jinak nezná
    opal('D', 3.45, 1.9, 160, 3300, 'int_med'); T0, T_ = T_, np.concatenate([T_, *(t for q in ('int_stuk', 'int_obklad_v') for t in B[q] if len(t))]); [stena('D', 0, 1, 2.8, z, 1680, 470, 'koupelnove', kov='int_med', s=.65, sv=1.35) for z in (1.2945, 1.7835)]; T_ = T0; [opal('D', x, 3.6, 110, 800) for x in (1.6, 5.4)]; kaskada('D', 1.17, 1.55, 1500)
    # ---- byty v 1. a 2. NP: stejná řada, víc hlavního světla, náladové na stěnách
    for k in 'AB':
        plise(k, 6.3, 6.8, 230, 2600); [bod(k, x, 4.0) for x in (5.3, 6.3, 7.3)]; [stena(k, 0, 1, 4.8, z) for z in (5.75, 7.75)]
        plise(k, 2.2, 6.5, 230, 2600); [stena(k, 0, 1, .6, z) for z in ((5.0, 8.0) if k == 'B' else ())]; plise(k, 6.3, 1.4, 200, 1900); stena(k, 0, -1, 7.9, .6, 1500, 350)
        opal(k, 1.15, 3.6, 160, 1600, 'int_med'); [opal(k, 3.3, z, 120, 850) for z in (1.75, 3.4)]; stena(k, 0, -1, 3.8, 2.45); opal(k, 2.86, .6, 100, 700, 'int_med')
    [bod('A', 1.0, z) for z in (5.6, 7.4)]
    # ---- sklep: panely zůstávají, pokoj a WC dostanou i tlumené světlo
    [stena('S', 0, 1, .9, z, 1600, 380) for z in (5.6, 7.3)]; stena('S', 0, -1, 3.0, .9, 1600, 350, 'koupelnove', kov='int_med')
    # ---- společné schodiště: nástěnná svítidla s čidlem pohybu
    for y0 in (2400., 5500.): stena('A', 2, -1, 1.15, 2.5, lm=800, hlavni=True, y=y0 + 1950); stena('A', 0, 1, .6, 1.2, lm=800, hlavni=True, y=schod(.5, 1.2, y0 + 1900))
    stena('A', 0, 1, .6, .15, lm=800, hlavni=True, y=schod(.6, .15, 2600.)); [stena('A', 0, s, x, z, lm=380, hlavni=True, y=y) for s, x, z, y in ((1, .6, .628, 12060.), (1, .6, 2.334, 12710.), (-1, 1.8, .628, 12110.), (-1, 1.8, 2.334, 11640.))]      # na střed polí obložení, proti sobě (#388), druhá dvojice o pole dál (#410)
    import rozvadece; zapis('obraz', rozvadece.svetlo_zrcadla(), 420, h=0, R=60); pocitej('obraz')
    print('svítidla', POCET)
