"""Domovní schodiště: polotočité s kosými stupni, tvar podle skutečného stavu. Rozměry v mm, souřadnice původního modelu (z = scéna + 300).

Stupně se dělí po výstupní čáře uprostřed ramene stejně široce, u vnitřní hrany se zužují plynule (tažené stupně).
Mezi podlažími je 18 výšek: rovné rameno k oknu (6), v rohu u okna podesta, od ní kosé stupně v druhém rohu, rovné rameno zpět a čtvrtotáčka na podestu s dveřmi bytu (12).
Do 3. NP je výšek 20, protože podlaha leží nad nosníky, viz scripts/vysky.py. Dva stupně navíc jsou v točení: místo podesty u okna jdou kosé stupně celou půlotáčkou, konec i dveře bytu zůstávají na původním místě.
"""
import numpy as np, shapely, trimesh
from shapely.geometry import Polygon, LineString
from scipy.ndimage import gaussian_filter1d
XL, XR, ZU, ZD = 170., 2166., 0., 3061.                              # stěny šachty: sever, jih, ulice, dvůr
LI, RI = 1165., 1195.                                                 # vnitřní hrany ramen, mezi nimi zrcadlo 30 mm
ZT, ZP = 1025., 2212.                                                 # začátek točení u ulice a hrana podesty
N3, V3 = 8980., 20; Z3, ZK = 2800., 3247.                                # podlaha 3. NP, počet výšek k ní, poslední stupeň a konec podesty před bytem
LM, RM = LI - 450, RI + 450                                           # výstupní čára
PAS = 45.                                                             # bílá stupňovitá hrana
OUT = {}
def add(m, T, uv=None): OUT.setdefault(m, []).append((np.asarray(T, float).reshape(-1, 3, 3), None if uv is None else np.asarray(uv, float).reshape(-1, 3, 2)))
def fan(P):
    P = shapely.geometry.polygon.orient(P, 1)
    v, f = trimesh.creation.triangulate_polygon(P, engine='earcut'); return v[f]
def hor(m, P, y, up=True, uv=None):                                   # vodorovná plocha z půdorysu (x, z)
    if P.is_empty: return
    for p in (P.geoms if hasattr(P, 'geoms') else [P]):
        if p.area < 1: continue
        t = fan(p); a_, b_ = t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]; n = a_[:, 0] * b_[:, 1] - a_[:, 1] * b_[:, 0]; t[n < 0] = t[n < 0][:, ::-1]; q = np.stack([t[..., 0], np.full(t.shape[:2], y), t[..., 1]], -1)
        q = q[:, ::-1] if up else q; add(m, q, None if uv is None else uv(q))
def zed(m, a, b, y0a, y1a, y0b, y1b, ven, uv=None):                   # svislá plocha mezi body a, b; ven = kam míří líc
    A, B, C, D = [a[0], y0a, a[1]], [b[0], y0b, b[1]], [b[0], y1b, b[1]], [a[0], y1a, a[1]]; t = np.array([[A, B, C], [A, C, D]]); n = np.cross(t[0, 1] - t[0, 0], t[0, 2] - t[0, 0])
    if n[0] * ven[0] + n[2] * ven[1] < 0: t = t[:, ::-1]
    add(m, t, None if uv is None else uv(t))
def hranol(m, P, y0, y1, spod=True, uv=None):
    for p in (P.geoms if hasattr(P, 'geoms') else [P]):
        if p.is_empty or p.area < 1: continue
        p = shapely.geometry.polygon.orient(p, 1); hor(m, p, y1, True, uv)
        if spod: hor(m, p, y0, False, uv)
        c = np.array(p.exterior.coords)
        for a, b in zip(c[:-1], c[1:]): d = b - a; zed(m, a, b, y0, y1, y0, y1, (d[1], -d[0]), uv)
def trubka(m, a, b, r, n=10, konce=True):
    a, b = np.asarray(a, float), np.asarray(b, float); s = trimesh.creation.cylinder(radius=r, segment=[a, b], sections=n); add(m, s.triangles)
def koule(m, c, r): s = trimesh.creation.icosphere(1, r); s.apply_translation(c); add(m, s.triangles)
def kv(m, x0, x1, y0, y1, z0, z1): add(m, trimesh.creation.box(bounds=[[x0, y0, z0], [x1, y1, z1]]).triangles)

def cara(casti, plyn=215):                                                      # výstupní čára a k ní příslušná vnitřní hrana, po 2 mm
    S = []; Q = []; W = []
    for c in casti:
        if c[0] == 'P': n = int(abs(c[2] - c[1]) / 2); z = np.linspace(c[1], c[2], n); S += [(RM, v) for v in z]; Q += [(RI, v) for v in z]; W += [1.] * n
        if c[0] == 'L': n = int(abs(c[2] - c[1]) / 2); z = np.linspace(c[1], c[2], n); S += [(LM, v) for v in z]; Q += [(LI, v) for v in z]; W += [1.] * n
        if c[0] == 'pul': r = (RM - LM) / 2; n = int(np.pi * r / 2); f = np.linspace(0, np.pi, n); x = (LI + RI) / 2; S += [(x + r * np.cos(t), ZT - r * np.sin(t)) for t in f]; Q += [(RI + (LI - RI) * i / (n - 1), ZT) for i in range(n)]; W += [30 / (np.pi * r)] * n
        if c[0] == 'okno': r = LI - LM; x = (LI + RI) / 2; n = int(np.pi * r / 4); f = np.linspace(0, np.pi / 2, n); S += [(x - r * np.sin(t), ZT - r * np.cos(t)) for t in f]; Q += [(x + (LI - x) * i / (n - 1), ZT) for i in range(n)]; W += [15 / (np.pi / 2 * r)] * n
        if c[0] == 'ctvrt': r = LI - LM; n = int(np.pi * r / 4); f = np.linspace(0, np.pi / 2, n); S += [(LI - r * np.cos(t), ZP + r * np.sin(t)) for t in f]; Q += [(LI, ZP)] * n; W += [0.] * n
    S, Q, W = np.array(S), np.array(Q), np.array(W); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(S, axis=0), axis=1))]; q = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]
    u = np.r_[0, np.cumsum(gaussian_filter1d(W, plyn, mode='nearest')[1:])]; u *= q[-1] / u[-1]; i = np.arange(len(q)) * 1e-7
    return S, d, np.stack([np.interp(u, q + i, Q[:, 0]), np.interp(u, q + i, Q[:, 1])], 1)

def paprsek(a, b, zd):                                                # kde čára stupně narazí na stěnu šachty
    d = (b - a) / np.linalg.norm(b - a); t = min(v for v in ((XL - a[0]) / d[0] if d[0] < -1e-9 else 1e9, (XR - a[0]) / d[0] if d[0] > 1e-9 else 1e9, (ZU - a[1]) / d[1] if d[1] < -1e-9 else 1e9, (zd - a[1]) / d[1] if d[1] > 1e-9 else 1e9)); return a + d * t
def obvod(p, zd):                                                     # poloha na obvodu šachty po směru výstupu: jih k ulici, ulice, sever ke dvoru, dvůr
    x, z = p; A = zd - ZU; B = XR - XL
    if abs(x - XR) < .5: return zd - z
    if abs(z - ZU) < .5: return A + XR - x
    if abs(x - XL) < .5: return A + B + z - ZU
    return 2 * A + B + x - XL
def rohy(p, q, zd):
    A = zd - ZU; B = XR - XL; a, b = obvod(p, zd), obvod(q, zd); return [np.array(c) for s, c in ((A, (XR, ZU)), (A + B, (XL, ZU)), (2 * A + B, (XL, zd))) if a + 1 < s < b - 1]

def rameno(casti, y0, y1, n, zd=ZD, desk=130., plyn=215):
    S, d, Q = cara(casti, plyn); h = (y1 - y0) / n; ks = np.linspace(0, d[-1], n); ii = np.clip(np.searchsorted(d, ks), 0, len(d) - 1); s, q = S[ii], Q[ii]
    o = [paprsek(a, b, zd) for a, b in zip(q, s)]; sirka = d[-1] / (n - 1); noh = []
    e = [(b - a) / np.linalg.norm(b - a) for a, b in zip(q, o)]; vn = []
    for k in range(n):                                                # vnitřní pás: svislá vzdálenost od hrany asi 45 mm
        nx = np.array([1., 0]) if q[k][0] > (LI + RI) / 2 else np.array([-1., 0]); vn.append(q[k] + e[k] * min(PAS / max(abs(e[k] @ nx), .5), 80))
    lad = lambda k: y0 + (k + 1) * h
    for k in range(n - 1):
        y = lad(k); r = rohy(o[k], o[k + 1], zd); P = Polygon([vn[k], o[k], *r, o[k + 1], vn[k + 1]]).buffer(0); PB = Polygon([q[k], vn[k], vn[k + 1], q[k + 1]]).buffer(0)
        f = np.array([-e[k][1], e[k][0]]); f = f if f @ (s[k + 1] - s[k]) > 0 else -f                              # směr výstupu
        pas = lambda a, b: Polygon([vn[k] + f * a - e[k] * 0, o[k] + f * a + e[k] * 300, o[k] + f * b + e[k] * 300, vn[k] + f * b])
        lis = lambda t, c=vn[k], f=f: np.stack([(t[..., [0, 2]] - c) @ np.array([-f[1], f[0]]) / 1000, np.where(np.abs(np.ptp(t[..., 1], axis=1, keepdims=True)) < 1, (t[..., [0, 2]] - c) @ f / 60., .82 + (y - t[..., 1]) / 35 * .16)], -1)
        W = shapely.box(XL, ZU, XR, zd); hor('int_beton', P.difference(pas(-50, 55)), y); hranol('int_lista', pas(-7, 55).intersection(W).difference(PB), y - 35, y + 1.5, True, lis)
        zed('int_beton_s', vn[k], o[k], y - h, y - 34, y - h, y - 34, -f)
        b0, b1 = y0 + k * h - desk, y0 + (k + 1) * h - desk
        # bílá hrana: stoupá se stupni, přesahuje o 12 mm
        PBx = PB.union(Polygon([q[k] - f * 12, vn[k] - f * 12, vn[k], q[k]]).buffer(0)) if PB.area > 1 else PB; PBx = PBx.convex_hull
        if PBx.area > 1:
            hor('int_omitka', PBx, y + 12); zed('int_omitka', q[k] - f * 12, vn[k] - f * 12, y - h - 5, y + 12, y - h - 5, y + 12, -f); m_ = e[k] + e[k + 1]
            zed('int_omitka', q[k] - f * 12, q[k + 1], b0 - 14, y + 12, b1 - 14, y + 12, -m_); zed('int_omitka', vn[k] - f * 12, vn[k + 1], y - 5, y + 12, y - 5, y + 12, m_)
        # podhled: plynulá plocha pod stupni
        ob = [o[k], *r, o[k + 1]]; L = np.r_[0, np.cumsum([np.linalg.norm(b - a) for a, b in zip(ob[:-1], ob[1:])])]; yb = b0 + (b1 - b0) * L / L[-1]; p3 = [np.array([p[0], v, p[1]]) for p, v in zip(ob, yb)]; i0, i1 = np.array([q[k][0], b0, q[k][1]]), np.array([q[k + 1][0], b1, q[k + 1][1]])
        for a, b in zip(p3[:-1], p3[1:]):
            t = np.array([i0, a, b]); nn = np.cross(t[1] - t[0], t[2] - t[0]); add('int_strop', t if nn[1] < 0 else t[::-1])
        t = np.array([i0, p3[-1], i1]); nn = np.cross(t[1] - t[0], t[2] - t[0]); add('int_strop', t if nn[1] < 0 else t[::-1])
        # soklík u stěny, stupňovitý
        for a, b in zip(ob[:-1], ob[1:]):
            L_ = np.linalg.norm(b - a)
            if L_ < 5: continue
            u = (b - a) / L_; nv = np.array([-u[1], u[0]]); c = np.array([(XL + XR) / 2, 1500.]); nv = nv if nv @ (c - a) > 0 else -nv; hranol('int_sokl', Polygon([a, b, b + nv * 9, a + nv * 9]), y, y + 65, False)
        u = ob[-1] - ob[-2]; L_ = np.linalg.norm(u)
        if L_ > 80: u = u / L_; nv = np.array([-u[1], u[0]]); nv = nv if nv @ (np.array([(XL + XR) / 2, 1500.]) - ob[-1]) > 0 else -nv; a = ob[-1] - u * 62; hranol('int_sokl', Polygon([a, ob[-1], ob[-1] + nv * 9, a + nv * 9]), y + 65, y + h + 65, False)
    # hrana podesty nahoře
    k = n - 1; y = y1; f = np.array([-e[k][1], e[k][0]]); f = f if f @ (s[k] - s[k - 1]) > 0 else -f; P = Polygon([q[k] - f * 7, o[k] - f * 7, o[k] + f * 55, q[k] + f * 55])
    lis = lambda t, c=q[k], f=f: np.stack([(t[..., [0, 2]] - c) @ np.array([-f[1], f[0]]) / 1000, np.where(np.abs(np.ptp(t[..., 1], axis=1, keepdims=True)) < 1, (t[..., [0, 2]] - c) @ f / 60., .82 + (y - t[..., 1]) / 35 * .16)], -1)
    hranol('int_lista', P, y - 35, y + 1.5, True, lis); zed('int_beton_s', q[k], o[k], y - h - 5, y - 34, y - h - 5, y - 34, -f)
    print('rameno', y0, y1, 'výška', round(h, 1), 'šířka na výstupní čáře', round(sirka, 1), 'u hrany', [round(float(np.linalg.norm(b - a))) for a, b in zip(q[:-1], q[1:])])
    global OKRAJ; OKRAJ = o; return q, [lad(k) for k in range(n)]

OCEL = 'int_ocel'
def zabradli(x, noses, z0, z1, konec0, konec1):                       # rovný kus z trubek: madlo, spodní tyč rovnoběžně se stupni, svislé pruty
    N = np.array(noses); lo, hi = min(z0, z1), max(z0, z1); N = N[(N[:, 0] >= lo - 1) & (N[:, 0] <= hi + 1)]; k, c = np.polyfit(N[:, 0], N[:, 1], 1); c += (N[:, 1] - (k * N[:, 0] + c)).max() + 32
    f = lambda z: k * z + c; H = 840; a, b = f(z0), f(z1)
    trubka(OCEL, [x, a + H, z0], [x, b + H, z1], 21, 14); trubka(OCEL, [x, a, z0], [x, b, z1], 13); n = int(abs(z1 - z0) / 118)
    for i in range(1, n): z = z0 + (z1 - z0) * i / n; trubka(OCEL, [x, f(z), z], [x, f(z) + H, z], 9, 8)
    for z, kon in ((z0, konec0), (z1, konec1)):
        koule(OCEL, [x, f(z) + H, z], 21); koule(OCEL, [x, f(z), z], 13); trubka(OCEL, [x, kon, z], [x, f(z) + H, z], 19, 12)
    return a + H, b + H

def dum():
    """Celé domovní schodiště od vchodu po 3. NP."""
    R = []
    q, y = rameno([('L', ZT, ZP), ('ctvrt',)], 1050, 2400, 8); R.append((q, y)); ob = [OKRAJ[0], *OKRAJ[1:]]
    xs = (LI + RI) / 2
    for a in (2400,):
        L6 = a + 6 * 3100 / 18; qa, ya = rameno([('P', ZP, ZT)], a, L6, 6)
        qb, yb = rameno([('okno',), ('L', ZT, ZP), ('ctvrt',)], L6, a + 3100, 12); R.append((np.concatenate([qa, qb]), ya + yb))
        P = shapely.box(xs, ZU, XR, ZT); hor('int_beton', P, L6); hor('int_strop', P, L6 - 302, False); zed('int_omitka', (xs, ZU), (xs, ZT), L6 - 305, L6 - 125, L6 - 305, L6 - 125, (-1, 0))
        hranol('int_sokl', shapely.box(xs, ZU, XR, ZU + 9), L6, L6 + 65, False); hranol('int_sokl', shapely.box(XR - 9, ZU, XR, ZT), L6, L6 + 65, False); hranol('int_omitka', shapely.box(LI - 5, ZT - 45, RI + PAS, ZT + 12), L6 - 302, L6 + 14)
    q, y = rameno([('P', ZP, ZT), ('pul',), ('L', ZT, Z3)], 5500, N3, V3, ZK, plyn=300); R.append((q, y))      # do 3. NP bez podesty, točí se celá půlotáčka
    for v in (7640, 7800, 7960, 8120, 8280): trubka(OCEL, [510, v, 55], [1870, v, 55], 11, 8)                   # tyče před oknem: stupně jsou tu blízko pod parapetem
    for x in (510, 1190, 1870): trubka(OCEL, [x, 7600, 55], [x, 8300, 55], 13, 8)
    for i, y in ((0, 2400), (1, 5500)):                               # podesty u bytů
        P = shapely.box(LI, ZP, XR, ZD); hor('int_beton', P, y); hor('int_strop', P, y - 300, False); zed('int_omitka', (LI, ZP), (LI, ZD), y - 300, y - 35, y - 300, y - 35, (-1, 0)); zed('int_omitka', (LI, ZP), (XR, ZP), y - 300, y, y - 300, y, (0, -1))
        hranol('int_sokl', shapely.box(LI, ZD - 9, XR, ZD), y, y + 65, False); hranol('int_omitka', shapely.box(LI - 5, ZP - 40, RI + PAS, ZP + 45), y - 300, y + 14)
    P = shapely.box(XL, Z3, LI, ZK); hor('int_beton', P, N3); hor('int_strop', P, 8300, False); zed('int_omitka', (XL, Z3), (LI, Z3), 8300, N3 - 170, 8300, N3 - 170, (0, -1)); zed('int_omitka', (LI, Z3), (LI, ZK), 8300, N3 + 12, 8300, N3 + 12, (1, 0)); hranol('int_sokl', shapely.box(XL, Z3, XL + 9, ZK), N3, N3 + 65, False)
    # vstupní podesta s rohoží v rámu a rameno do sklepa (5 výšek, v modelu už je)
    hor('int_beton', shapely.box(XL, ZU, 2240, ZT), 1052.5); hor('int_beton', shapely.box(537, -230, 1837, ZU), 1052.5); hranol('int_ocel', shapely.box(700, 60, 1340, 500).difference(shapely.box(708, 68, 1332, 492)), 1050, 1056, False); hor('int_rohoz', shapely.box(708, 68, 1332, 492), 1055)
    f = np.array([0., 1.]); x0, x1 = 1200., 2240.
    for k in range(5):
        z = ZT + 248.5 * k; y = 1050 - 210 * k; lis = lambda t, z=z, y=y: np.stack([t[..., 0] / 1000, np.where(np.abs(np.ptp(t[..., 1], axis=1, keepdims=True)) < 1, (z - t[..., 2]) / 60., .82 + (y - t[..., 1]) / 35 * .16)], -1)
        hranol('int_lista', shapely.box(x0, z - 55, x1, z + 7), y - 35, y + 4, True, lis); zed('int_beton_s', (x0, z + 2), (x1, z + 2), y - 210, y - 34, y - 210, y - 34, (0, 1))
        if k: hor('int_beton', shapely.box(x0, z - 248.5, x1, z - 55), y + 2.5); hranol('int_sokl', shapely.box(x1 - 9, z - 248.5, x1, z), y, y + 65, False); hranol('int_sokl', shapely.box(x1 - 9, z - 62, x1, z), y - 145, y, False)
    # zábradlí: pro každé rameno rovný kus na bílé hraně
    q, y = R[0]; xl, xr = LI - 22, RI + 22; nl = [(p[1], v) for p, v in zip(q, y)]; a0, a1 = zabradli(xl, nl, ZT + 15, ZP - 10, 1050, 2400)
    for i in (1, 2):
        q, y = R[i]; j = 6 if i == 1 else sum(p[0] > (LI + RI) / 2 for p in q); nr = [(p[1], v) for p, v in zip(q[:j], y[:j])]; nl = [(p[1], v) for p, v in zip(q[j:], y[j:])]
        a, b = zabradli(xr, nr, ZP - 14, ZT + 20, y[0] - (y[1] - y[0]), nr[-1][1] - 60); c, d = zabradli(xl, nl, ZT + 20, (ZP if i == 1 else Z3) - 14, y[j] - 172, y[-1]); trubka(OCEL, [xr, b, ZT + 20], [xl, c, ZT + 20], 17)
        # propojení s koncem spodního ramene na podestě
        trubka(OCEL, [xl, (a1 if i == 1 else dd), ZP - 10], [xr, (a1 if i == 1 else dd), ZP - 14], 17); dd = d
    # stěna mezi rameny ve sklepě, nahoře zakončená podle stupňů
    q, y = R[0]; h = 1350 / 8; Z = [ZT, *[p[1] for p in q[1:]], ZP + 20, 3017.]; V = [1050 - 120, *[1050 + h * k - 120 for k in range(1, 8)], 2105., 2105.]
    for z0, z1, v0, v1 in zip(Z[:-1], Z[1:], V[:-1], V[1:]):
        if z1 - z0 > 1: zed('int_sklep_z', (1200, z0), (1200, z1), 0, v0, 0, v1, (1, 0)); zed('int_sklep_z', (1080, z0), (1080, z1), 0, v0, 0, v1, (-1, 0)); add('int_omitka', [[[1080, v0, z0], [1200, v0, z0], [1200, v1, z1]], [[1080, v0, z0], [1200, v1, z1], [1080, v1, z1]]])
    zed('int_sklep_z', (1080, 3017), (1080, 3221), 0, 2105, 0, 2105, (-1, 0)); zed('int_sklep_z', (1080, 3017), (1200, 3017), 0, 2105, 0, 2105, (0, 1)); zed('int_sklep_z', (337, ZU), (337, ZT), 0, 850, 0, 850, (1, 0)); zed('int_sklep_z', (337, ZD), (337, 4546), 0, 2100, 0, 2100, (1, 0))
    L = [(ZT, 930.)] + [(p[1], 1050 + h * i - 110) for i, p in enumerate(ob) if i and p[0] < XL + 1] + [(ZD, 2100.)]
    for (z0, v0), (z1, v1) in zip(L[:-1], L[1:]): zed('int_sklep_z', (337, z0), (337, z1), 0, v0, 0, v1, (1, 0))
    zed('int_sklep_z', (1080, ZT), (1200, ZT), 0, 930, 0, 930, (0, -1))
    # severní stěna nad vstupem zarovnaná s horní stěnou šachty
    zed('int_omitka', (XL, ZU), (XL, ZD), 1050, 2105, 1050, 2105, (1, 0)); zed('int_omitka', (XL, ZU), (537, ZU), 1050, 2105, 1050, 2105, (0, 1)); zed('int_omitka', (XL, ZD), (LI, ZD), 1700, 2105, 1700, 2105, (0, -1))
    return OUT

def horni():
    """Dubové schodiště ve 3. a 4. NP: sloupky, madlo a kovové pruty (stupně jsou v modelu)."""
    D, K, M = 'int_dub', 'int_bronz', 'int_mosaz'; x = 1172.
    def sloupek(x, y, z, h=1130, s=62):
        kv(D, x - s, x + s, y, y + h, z - s, z + s); kv(D, x - s - 14, x + s + 14, y, y + 150, z - s - 14, z + s + 14); kv(D, x - s - 16, x + s + 16, y + h, y + h + 26, z - s - 16, z + s + 16)
        p = np.array([[x - s - 8, y + h + 26, z - s - 8], [x + s + 8, y + h + 26, z - s - 8], [x + s + 8, y + h + 26, z + s + 8], [x - s - 8, y + h + 26, z + s + 8]]); v = np.array([x, y + h + 74, z]); add(D, [[p[(i + 1) % 4], p[i], v] for i in range(4)])
    def prut(x, y0, y1, z):
        trubka(K, [x, y0, z], [x, y1, z], 8, 8); kv(K, x - 17, x + 17, y0, y0 + 42, z - 17, z + 17); kv(K, x - 14, x + 14, y1 - 34, y1, z - 14, z + 14); koule(M, [x, y0 + (y1 - y0) * .46, z], 21)
    def madlo(a, b):
        a, b = np.array(a, float), np.array(b, float); d = b - a; u = d / np.linalg.norm(d); s = np.cross(u, [0, 1, 0]); s /= np.linalg.norm(s); w = np.cross(s, u); pr = [(-33, -14), (33, -14), (36, 8), (24, 24), (-24, 24), (-36, 8)]; A = [a + s * p + w * q for p, q in pr]; B_ = [b + s * p + w * q for p, q in pr]; n = len(pr)
        for i in range(n): j = (i + 1) % n; add(D, [[A[i], A[j], B_[j]], [A[i], B_[j], B_[i]]])
        T = np.concatenate([t for t, _ in OUT[D][-n:]]); c = (a + b) / 2; nn = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); g = ((T.mean(1) - c) * nn).sum(1) < 0; T[g] = T[g][:, ::-1]; del OUT[D][-n:]; add(D, T)
    zs = [927 + 290 * k for k in range(9)]; sloupek(x, 10076, 850); sloupek(x, 11400, 3040); H = 900; yl = lambda z: 10240 + (z - 927) / 290 * 164
    madlo([x, yl(912) + H, 912], [x, yl(2978) + H, 2978])
    for k in range(7):
        for j in (.28, .78): z = 927 + 290 * (k + j); prut(x, 10240 + 164 * k, yl(z) + H - 16, z)
    kv(D, 1221, XR, 11395, 11424, 3010 - 40 + 230, 3300); madlo([x, 11400 + 960, 3230], [XR, 11400 + 960, 3230]); sloupek(x, 11400, 3230) if 0 else None; madlo([x, 11400 + 960, 3095], [x, 11400 + 960, 3230])
    for i in range(6): prut(1290 + 150 * i, 11424, 11400 + 944, 3230)
    # madla na stěnách
    for a, b in (([XR - 62, 8600 + 1064, 3150], [XR - 62, 9912 + 1064, 900]), ([XL + 62, 10076 + 1064, 990], [XL + 62, 11400 + 960, 3100])):
        madlo(a, b); a, b = np.array(a, float), np.array(b, float); sx = 1 if a[0] > 1000 else -1
        for t in (.06, .36, .66, .95): p = a + (b - a) * t; trubka(M, p - [0, 14, 0], p - [0, 60, 0], 7, 8); trubka(M, p - [0, 60, 0], p - [-62 * sx, 60, 0], 7, 8); trubka(M, p - [-55 * sx, 60, 0], p - [-62 * sx, 60, 0], 28, 14)
    return OUT
if __name__ == '__main__': dum(); horni(); print({k: sum(len(t) for t, _ in v) for k, v in OUT.items()})
