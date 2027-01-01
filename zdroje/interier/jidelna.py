"""Jídelní kout a konec ostrůvku ve 3. NP (#377, #378, #380).
Rozkládací stůl: pevná deska 2,0 x 0,96 m, pod ní přídavná deska 40 cm. Užší strana s nohama se vysune do místnosti, deska vyjede s ní a zvedne se do roviny.
Židle stojí u složeného stolu čtyři jako v modelu, u rozloženého jich je šest. Rozměry v mm v souřadnicích modelu."""
import numpy as np, trimesh
from shapely.geometry import Polygon, box as obd
import detaily as D, dvere as DV, vysky, sirka
N3 = 8600.; ZIDLE = []                                                  # židle z modelu: (textil, dřevo, střed, úhel)
SX0, SX1, SZ0, SZ1, TL = 6280., 8285., 1032., 1993., 28.; VYS = N3 + 770.; VYSUN = 400.
# ---------------------------------------------------------------- pomůcky
def hranol(P, y0, y1, f=0.):
    """svislý hranol nad půdorysem (shapely), f = zkosení horní a dolní hrany"""
    P = Polygon(P) if not isinstance(P, Polygon) else P; P = P.simplify(.05); q = P.buffer(-f, join_style=2) if f else P; a = np.array(P.exterior.coords)[:-1]
    o = []; v = lambda c, y: np.c_[c[:, 0], np.full(len(c), y), c[:, 1]]
    def pas(A, B): i = np.arange(len(A)); j = (i + 1) % len(A); o.append(np.stack([A[i], B[j], A[j]], 1)); o.append(np.stack([A[i], B[i], B[j]], 1))
    if not P.exterior.is_ccw: a = a[::-1]
    n = a - np.roll(a, 1, 0); n /= np.linalg.norm(n, axis=1)[:, None]; m = np.roll(n, -1, 0); nn = np.c_[-n[:, 1], n[:, 0]]; mm = np.c_[-m[:, 1], m[:, 0]]; s = nn + mm; s /= (1 + (nn * mm).sum(1))[:, None]; b = a + s * f      # vnitřní obrys bod proti bodu
    L = [v(b, y0), v(a, y0 + f), v(a, y1 - f), v(b, y1)] if f else [v(a, y0), v(a, y1)]
    for A, B in zip(L, L[1:]): pas(A, B)
    V, F = trimesh.creation.triangulate_polygon(Polygon(b if f else a), engine='earcut'); T = np.asarray(V)[F]
    u, w = T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]; n0 = u[:, 0] * w[:, 1] - u[:, 1] * w[:, 0] > 0; T[~n0] = T[~n0][:, ::-1]; d = lambda y: np.stack([T[..., 0], np.full(T.shape[:2], y), T[..., 1]], -1); o += [d(y1)[:, ::-1], d(y0)]
    return np.concatenate(o)
def drevo(T): D.UVO.extend(('int_stul', t, u) for t, u in D.podel(T))
def kv(x0, x1, y0, y1, z0, z1, f=0.): return hranol([(x0, z0), (x1, z0), (x1, z1), (x0, z1)], y0, y1, f)
def noha(x, z, sx, sz):
    """rovně řezaná noha zúžená k podlaze, vnější strany svislé, vnitřní šikmé"""
    o = []; y = (N3, N3 + 640., VYS - TL); w = (44., 72., 72.)
    for y0, y1, a, b in zip(y, y[1:], w, w[1:]):
        p = lambda q, h: np.array([[x, h, z], [x + sx * q, h, z], [x + sx * q, h, z + sz * q], [x, h, z + sz * q]]); o.append(np.concatenate([p(a, y0), p(b, y1)]))
    return trimesh.convex.convex_hull(np.concatenate(o)[[0, 1, 2, 3, 12, 13, 14, 15, 4, 5, 6, 7]]).triangles
# ---------------------------------------------------------------- židle
def zidle(T, c, y0):
    """původní židle u stolu: zapamatuje si ji, postaví ji vse()"""
    s = c[:, 1] > y0 + 330; ZIDLE.append((T[s] - [0, y0 - N3, 0], T[~s] - [0, y0 - N3, 0]))
def zjednodus(T, cil):
    import fast_simplification as fs; V, i = np.unique(np.round(T.reshape(-1, 3), 2), axis=0, return_inverse=True); F = i.reshape(-1, 3); F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]; v, f = fs.simplify(V.astype('f'), F.astype('i4'), target_count=int(cil), agg=5); return v[f].astype(float)
def uhel_z(A, B):
    """natočení B proti A (stejné trojúhelníky ve stejném pořadí)"""
    a, b = A.reshape(-1, 3), B.reshape(-1, 3); U, _, V = np.linalg.svd((a - a.mean(0)).T @ (b - b.mean(0))); R = (U @ V).T; return float(np.arctan2(R[0, 2], R[0, 0]))
def postav(T, c, x, z, w):
    q = T.copy(); u, v = q[..., 0] - c[0], q[..., 2] - c[1]; q[..., 0] = x + u * np.cos(w) + v * np.sin(w); q[..., 2] = z - u * np.sin(w) + v * np.cos(w); return q
def scena(x, z): return np.array([sirka.bod([x / 1000, 9.4, z / 1000 - .3])[0], z / 1000 - .3])
SEZ = []
def dil(n, m, d, **k): q = DV.pridej(n, None, None, None, 0, m, posun=[round(float(v), 4) for v in d]); q.update(maly=1, vzdy=1, cas=2.4, **k); return len(DV.D) - 1
def vse():
    # pevná část: deska, dvě nohy u stěny a rám
    drevo(kv(SX0, SX1, VYS - TL, VYS, SZ0, SZ1, 2.5)); [drevo(noha(SX1 - 10, z, -1, s)) for z, s in ((SZ0 + 10, 1), (SZ1 - 10, -1))]
    y0, y1 = VYS - TL - 88, VYS - TL; [drevo(kv(SX0 + 484, SX1 - 82, y0, y1, *z)) for z in ((SZ0 + 16, SZ0 + 38), (SZ1 - 38, SZ1 - 16))]; drevo(kv(SX1 - 36, SX1 - 14, y0, y1, SZ0 + 82, SZ1 - 82))
    # pohyblivá část: nohy, čelo rámu, bočnice pod přídavnou deskou a výsuvné lišty schované v rámu
    L = [noha(SX0 + 10, z, 1, s) for z, s in ((SZ0 + 10, 1), (SZ1 - 10, -1))]; h = y1 - TL - 2
    L = [np.where((t[..., 1] > h)[..., None], np.stack([t[..., 0], np.full(t.shape[:2], h), t[..., 2]], -1), t) for t in L]      # nohy končí pod přídavnou deskou
    L += [kv(SX0 + 14, SX0 + 36, y0, h, SZ0 + 82, SZ1 - 82)] + [kv(SX0 + 82, SX0 + 482, y0, h, *z) for z in ((SZ0 + 16, SZ0 + 38), (SZ1 - 38, SZ1 - 16))] + [kv(SX0 + 60, SX0 + 1180, y0 + 8, h - 6, *z) for z in ((SZ0 + 44, SZ0 + 74), (SZ1 - 74, SZ1 - 44))]
    dx = lambda a, x: float(scena(x + a, 1500)[0] - scena(x, 1500)[0]); ram = len(DV.D); M = []
    dil('Jídelní stůl', {'int_stul': np.concatenate(L)}, [dx(-VYSUN, SX0), 0, 0], faze=[0, .62], sl=['Rozložit', 'Složit'], kresba=1, pec=1)
    d = y1 - TL - 1; L = [kv(SX0 + 1, SX0 + VYSUN, d, y1 - 1, SZ0, SZ1, 2.5), kv(SX0 + 37, SX0 + 41, d - 34, d, SZ0 + 83, SZ1 - 83)] + [kv(SX0 + 83, SX0 + VYSUN - 2, d - 34, d, *z) for z in ((SZ0 + 39, SZ0 + 43), (SZ1 - 43, SZ1 - 39))]      # lišty za rámem zakryjí škvíru pod zvednutou deskou
    M.append(dil('Jídelní stůl', {'int_stul': np.concatenate(L)}, [dx(-VYSUN - 1, SX0), 0, 0], faze=[0, .62], pak=[0, .029, 0, .64, .8], kresba=1, skryt=1, pec=1))
    # židle: dvě řady po třech, u složeného stolu stojí čtyři jako dřív
    A = np.concatenate(ZIDLE[0]); c0 = A.reshape(-1, 3).mean(0)[[0, 2]]; tex, dre = (zjednodus(t, max(120, len(t) * .2)) for t in ZIDLE[0]); SEDI = []
    for t in ZIDLE: q = np.concatenate(t); c = q.reshape(-1, 3).mean(0)[[0, 2]]; SEDI.append([c[0], c[1], uhel_z(A, q)])
    print('židle u stolu', [[round(float(v), 2) for v in q] for q in SEDI])
    sev = sorted([q for q in SEDI if q[1] < 1500], key=lambda q: q[0]); jih = sorted([q for q in SEDI if q[1] > 1500], key=lambda q: q[0]); XS = (6345., 7082., 7820.); odst = c0[1] - 1175. + SZ0      # řada u okna zůstane stejně daleko od desky
    for rada, zz, w0 in ((sev, odst, 0.), (jih, SZ0 + SZ1 - odst, np.pi)):
        for i, x in enumerate(XS):
            w = w0 + np.radians((2.5, -1.5, 3.)[i]); st = {0: rada[0], 2: rada[1]}.get(i) if len(rada) == 2 else None; konec = (x, zz, w); zac = st or (x, zz + (-240 if w0 == 0 else 240), w)
            m = {'int_textil_t': postav(tex, c0, *zac), 'int_drevo': postav(dre, c0, *zac)}; a, b = scena(*zac[:2]), scena(*konec[:2]); u = (konec[2] - zac[2] + np.pi) % (2 * np.pi) - np.pi
            k = dict(faze=[.1, .8], skryt=1); k.update(otoc=[round(float(a[0]), 4), round(float(a[1]), 4), round(float(u), 4), .1, .8]) if abs(u) > 1e-3 else 0
            if st: M.append(dil('Židle', m, [b[0] - a[0], 0, b[1] - a[1]], pec=1, **k))
            else: M.append(dil('Židle', {}, [b[0] - a[0], 0, b[1] - a[1]], obsah=m, **k))
            sm = lambda w: [round(float(np.sin(w)), 3), round(float(np.cos(w)), 3)]; yy = round(vysky.bod(7.3, (N3 + 490) / 1000, 1.2), 3); p = lambda q: [round(float(q[0]), 3), yy, round(float(q[1]), 3)]; SEZ.append([[p(a), sm(zac[2])] if st else None, [p(b), sm(konec[2])]])
    talire(M, ram); DV.D[ram]['par'] = M
def talire(M, ram):
    """prostírání: u složeného stolu čtyři místa, u rozloženého šest"""
    from dekorace import miska
    def sada(x, z): y = VYS; D.soust('int_keramika_p', x, z, [(0, 0), (132, 0), (136, 9), (0, 9)], 32, y); D.soust('int_keramika_p', x, z, [(0, 0), (100, 0), (104, 8), (0, 8)], 30, y + 9); miska('int_keramika_p', x, z, y + 17, 74, 44)
    def vyjmi(f): n = len(D.OUT['int_keramika_p']); f(); t = np.concatenate(D.OUT['int_keramika_p'][n:]); del D.OUT['int_keramika_p'][n:]; return {'int_keramika_p': t}
    for z in (1180., 1845.):
        for x, x1 in ((6700., 6345.), (7700., 7820.)): M.append(dil('Talíř', vyjmi(lambda: sada(x, z)), [float(scena(x1, z)[0] - scena(x, z)[0]), 0, 0], faze=[.8, 1], skryt=1))
        M.append(dil('Talíř', {}, [0, 0, 0], obsah=vyjmi(lambda: sada(7082., z)), skryt=1))
# ---------------------------------------------------------------- ostrůvek
OY = (9482., 9514.)                                                     # pracovní deska
def obrys():
    """deska: přesah k židlím 29 cm a konec s plynulým obloukem přes celou šířku, tečným na boky i na špičku (#377). Ostrůvek je o 20 cm kratší, aby se kolem dalo projít (#380)"""
    x0, x1, xs, zs, r = 3985., 5051., 4490., 2497., 100.; t = np.linspace(0, np.pi / 2, 49); R = [(x0 + r * (1 - np.cos(a)), 50 + r * (1 - np.sin(a))) for a in t[::4]] + [(x1 - r * (1 - np.sin(a)), 50 + r * (1 - np.cos(a))) for a in t[::4]]
    return Polygon(R + [(xs + (x1 - xs) * np.cos(a), 2060 + (zs - 2060) * np.sin(a)) for a in t] + [(xs - (xs - x0) * np.sin(a), 2250 + (zs - 2250) * np.cos(a)) for a in t])
def ostruvek(k):
    """původní skříňky bez zaobleného konce a bez desky: konec s policemi a deska se kreslí znovu"""
    q = D.rez(D.rez(D.rez(k, 2, 2075.), 2, 2250.), 0, 4752.); c = q.mean(1); q = q[(c[:, 2] < 2250) & ~((c[:, 2] > 2075) & (c[:, 0] > 4752)) & (c[:, 1] < 9480)]; P = obrys(); o = [q, kv(4736, 4752, N3, OY[0], 2060, 2268), kv(4001, 4752, N3, OY[0], 2250, 2268)]
    za = obd(3000, 2268, 6000, 3000); kus = lambda f: P.buffer(-f).intersection(za); o.append(kv(4752, max(x for x, _ in kus(30).exterior.coords), 8662, OY[0], 2250, 2268))
    o += [hranol(kus(75), N3, 8662), hranol(kus(30), 8662, 8680, 1.5), hranol(kus(30), 8911, 8951, 3), hranol(kus(30), 9181, 9221, 3), hranol(kus(30), 9452, OY[0], 1.5)]
    return np.concatenate(o), hranol(P, *OY, 3.5)
