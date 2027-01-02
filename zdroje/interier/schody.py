"""Domovní schodiště: polotočité s kosými stupni, tvar podle skutečného stavu. Rozměry v mm, souřadnice původního modelu (z = scéna + 300).

Stupně se dělí po výstupní čáře uprostřed ramene stejně široce, u vnitřní hrany se zužují plynule (tažené stupně).
Mezi podlažími je 18 výšek: rovné rameno k oknu (6), v rohu u okna podesta, od ní kosé stupně v druhém rohu, rovné rameno zpět a čtvrtotáčka na podestu s dveřmi bytu (12).
Stupně, podstupnice, podesty a soklíky mají vlastní materiál int_schod, jehož povrch jde v aplikaci přepínat (schodiste.js). Základ je stejná dlažba jako ve sklepě: dekor dubu 15 x 60 cm podél hrany stupně, hrana spojená na pokos bez lišt. Schodnice u zrcadla je štuková.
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
PAS = 45.                                                             # stupňovitá schodnice u zrcadla
NOS, RN = 14., 6.                                                     # dlaždice na stupni: přesah před podstupnici a poloměr hrany spojené na pokos
SH, ST = 75., 10.                                                     # soklík ze stejné dlažby: výška a tloušťka
TER = POD = SOK = 'int_schod'; SCHN = 'int_sklep_z'; DM = 1200.; SK_DV = 3017.; SK_X = 1164.4             # DM = velikost textury dlažby v mm (osm řad po 150 mm, dvě dlaždice 600 mm)
OUT = {}; RAMENA = []                                                  # RAMENA = hrany stupňů u stěny pro obložení (oblozeni.py)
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
def klad(o, e, f, y, k):                                              # kladení dlažby: řady podél směru e, první spára v bodě o, řady běží ve směru f; svisle od výšky y dolů; k = číslo stupně posouvá vzor
    o = np.asarray(o, float); du, dv = (k * 7 % 12) / 12 + .11, (k * 3 % 8) / 8
    def uv(T):
        T = np.asarray(T, float); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); r = np.abs(n[:, 1]) > .7 * np.linalg.norm(n, axis=1); p = T[..., [0, 2]] - o; return np.stack([(p @ e) / DM + du, np.where(r[:, None], p @ f, y - T[..., 1]) / DM + dv], -1)
    return uv
def sokl(a, b, nv, y0, y1, k=0):                                      # soklík u stěny mezi body a, b, dlaždice na délku
    a, b = np.asarray(a, float), np.asarray(b, float); u = (b - a) / max(np.linalg.norm(b - a), 1); P = Polygon([a, b, b + nv * ST, a + nv * ST]); hranol(SOK, P, y0, y1, False, klad(a - nv * 40, u, nv, y0 + 145, k))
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

def nos(c, e, f, y, zd, konec=None, uv=None):                                  # oblá hrana stupně od vnitřní hrany c ke stěně, f = směr výstupu
    t = np.linspace(0, np.pi, 9); A = np.r_[RN - NOS - RN * np.sin(t), 0]; Y = np.r_[y - RN + RN * np.cos(t), y - 2 * RN]; p = [c + f * a for a in A]; o = [paprsek(v, v + e, zd) if konec is None else v + e * konec for v in p]
    P3 = lambda v, w: np.array([v[0], w, v[1]]); T = []
    for i in range(len(A) - 1):
        q = [P3(p[i], Y[i]), P3(o[i], Y[i]), P3(o[i + 1], Y[i + 1]), P3(p[i + 1], Y[i + 1])]; n = np.cross(q[1] - q[0], q[2] - q[0]); m = (t[i] + t[min(i + 1, 8)]) / 2; v = np.array([-f[0] * np.sin(m), np.cos(m), -f[1] * np.sin(m)]) if i < 8 else np.array([0, -1., 0]); T += [[q[0], q[1], q[2]], [q[0], q[2], q[3]]] if n @ v > 0 else [[q[0], q[2], q[1]], [q[0], q[3], q[2]]]
    for s, w in ((p, -e), (o, e)):                                    # čela
        m = P3(c + f * (RN - NOS), y - RN) + (P3(s[0], y) - P3(p[0], y)) * 1.
        for i in range(8): q = [m, P3(s[i], Y[i]), P3(s[i + 1], Y[i + 1])]; n = np.cross(q[1] - q[0], q[2] - q[0]); T.append(q if n @ P3(w, 0) > 0 else q[::-1])
    T = np.array(T); add(TER, T, None if uv is None else uv(T))
def podesta(P, y, vyrez=None): hor(TER, P, y)                          # dlažba podesty navazuje na síť dlažby ve sklepě

def rameno(casti, y0, y1, n, zd=ZD, desk=130., plyn=215, podhled=True):
    S, d, Q = cara(casti, plyn); h = (y1 - y0) / n; ks = np.linspace(0, d[-1], n); ii = np.clip(np.searchsorted(d, ks), 0, len(d) - 1); s, q = S[ii], Q[ii]
    o = [paprsek(a, b, zd) for a, b in zip(q, s)]; sirka = d[-1] / (n - 1); noh = []
    e = [(b - a) / np.linalg.norm(b - a) for a, b in zip(q, o)]; vn = []
    for k in range(n):                                                # vnitřní pás: svislá vzdálenost od hrany asi 45 mm
        nx = np.array([1., 0]) if q[k][0] > (LI + RI) / 2 else np.array([-1., 0]); vn.append(q[k] + e[k] * min(PAS / max(abs(e[k] @ nx), .5), 80))
    lad = lambda k: y0 + (k + 1) * h
    for k in range(n - 1):
        y = lad(k); r = rohy(o[k], o[k + 1], zd); P = Polygon([vn[k], o[k], *r, o[k + 1], vn[k + 1]]).buffer(0); PB = Polygon([q[k], vn[k], vn[k + 1], q[k + 1]]).buffer(0)
        f = np.array([-e[k][1], e[k][0]]); f = f if f @ (s[k + 1] - s[k]) > 0 else -f                              # směr výstupu
        pas = lambda a, b: Polygon([vn[k] + f * a, o[k] + f * a + e[k] * 300, o[k] + f * b + e[k] * 300, vn[k] + f * b])
        W = shapely.box(XL, ZU, XR, zd); kl = klad(q[k] - f * (NOS + 2), e[k], f, y, k); hor(TER, P.buffer(4, join_style=2).union(pas(RN - NOS, 1).intersection(W)).difference(PB), y, True, kl); nos(vn[k], e[k], f, y, zd, None, kl); zed(POD, vn[k], o[k], y - h - 5, y - 2 * RN, y - h - 5, y - 2 * RN, -f, kl)
        b0, b1 = y0 + k * h - desk, y0 + (k + 1) * h - desk
        # schodnice: stoupá se stupni, přesahuje o 12 mm
        ui = q[k + 1] - q[k]; ui = ui / np.linalg.norm(ui) if np.linalg.norm(ui) > 1 else f; qp = q[k] - ui * (NOS + 4)      # přední roh leží v přímce vnitřní hrany, u kosých stupňů jinak mezi čelem a soklíkem zbyla mezera
        PBx = PB.union(Polygon([qp, vn[k] - f * (NOS + 4), vn[k], q[k]]).buffer(0)) if PB.area > 1 else PB; PBx = PBx.convex_hull
        if PBx.area > 1:
            hor(TER, PBx, y + 14, True, kl); zed(TER, qp, vn[k] - f * (NOS + 4), y - h - 5, y + 14, y - h - 5, y + 14, -f, kl); m_ = e[k] + e[k + 1]
            zed(SCHN, qp, q[k + 1], b0 - 14, y + 14, b1 - 14, y + 14, -m_); zed(TER, vn[k] - f * (NOS + 4), vn[k + 1], y - 5, y + 14, y - 5, y + 14, m_, kl); zed(TER, vn[k] - f * (NOS + 4), vn[k], y - h - 5, y - 5, y - h - 5, y - 5, m_, kl)      # bok okrajové plošky před podstupnicí
        # podhled: plynulá plocha pod stupni
        ob = [o[k], *r, o[k + 1]]; L = np.r_[0, np.cumsum([np.linalg.norm(b - a) for a, b in zip(ob[:-1], ob[1:])])]; yb = b0 + (b1 - b0) * L / L[-1]; p3 = [np.array([p[0], v, p[1]]) for p, v in zip(ob, yb)]; i0, i1 = np.array([q[k][0], b0, q[k][1]]), np.array([q[k + 1][0], b1, q[k + 1][1]])
        for a, b in zip(p3[:-1], p3[1:]) if podhled else ():
            t = np.array([i0, a, b]); nn = np.cross(t[1] - t[0], t[2] - t[0]); add('int_strop', t if nn[1] < 0 else t[::-1])
        if podhled: t = np.array([i0, p3[-1], i1]); nn = np.cross(t[1] - t[0], t[2] - t[0]); add('int_strop', t if nn[1] < 0 else t[::-1])
        # soklík u stěny, stupňovitý
        for a, b in zip(ob[:-1], ob[1:]):
            L_ = np.linalg.norm(b - a)
            if L_ < 5: continue
            u = (b - a) / L_; nv = np.array([-u[1], u[0]]); c = np.array([(XL + XR) / 2, 1500.]); nv = nv if nv @ (c - a) > 0 else -nv; sokl(a, b, nv, y, y + SH, k)
        u = ob[-1] - ob[-2]; L_ = np.linalg.norm(u)
        if L_ > 80: u = u / L_; nv = np.array([-u[1], u[0]]); nv = nv if nv @ (np.array([(XL + XR) / 2, 1500.]) - ob[-1]) > 0 else -nv; a = ob[-1] - u * SH; sokl(a, ob[-1], nv, y + SH, y + h + SH, k)
    soklik_zrcadlo(q, [lad(k) + 14 for k in range(n)], h, lambda k: -e[k], [y0 + k * h - desk for k in range(n)])
    # hrana podesty nahoře
    k = n - 1; y = y1; f = np.array([-e[k][1], e[k][0]]); f = f if f @ (s[k] - s[k - 1]) > 0 else -f; P = Polygon([q[k] + f * (RN - NOS), o[k] + f * (RN - NOS), o[k] + f * 1, q[k] + f * 1])
    kl = klad(q[k] - f * (NOS + 2), e[k], f, y, k); hor(TER, P.intersection(shapely.box(XL, ZU, XR, zd)), y, True, kl); nos(q[k], e[k], f, y, zd, None, kl); zed(POD, q[k], o[k], y - h - 5, y - 2 * RN, y - h - 5, y - 2 * RN, -f, kl)
    print('rameno', y0, y1, 'výška', round(h, 1), 'šířka na výstupní čáře', round(sirka, 1), 'u hrany', [round(float(np.linalg.norm(b - a))) for a, b in zip(q[:-1], q[1:])])
    global OKRAJ; OKRAJ = o; RAMENA.append([(p, lad(k)) for k, p in enumerate(o)]); return q, [lad(k) for k in range(n)]

def soklik_zrcadlo(q, Y, h, ven, dno):
    """stupňovitý soklík na boku schodnice do zrcadla (#407): kopíruje stupně, výška i šířka SH, před líc vystupuje o ST"""
    s = np.r_[0, np.cumsum([np.linalg.norm(b - a) for a, b in zip(q[:-1], q[1:])])]; d0 = NOS + 4; n = len(q) - 1
    prof = [(s[0] - d0, Y[0] - h)]                                    # obrys stupňů v rozvinuté vnitřní hraně
    for k in range(n): prof += [(s[k] - d0, Y[k]), (s[k + 1] - d0, Y[k])]
    hl = Polygon([*prof, (s[n] - d0, Y[0] - 3000), (s[0] - d0, Y[0] - 3000)]); pas = hl.difference(shapely.affinity.translate(hl, SH, -SH)).intersection(Polygon([(s[0] - d0, dno[0] - 14), *[(s[k] - d0, dno[k] - 14) for k in range(1, n + 1)], (s[n] - d0, 1e5), (s[0] - d0, 1e5)]))
    pas = pas.intersection(shapely.box(s[0] - d0, Y[0] - h, s[n] - d0, 1e5))
    for k in range(n):
        a, b = q[k], q[k + 1]; L = np.linalg.norm(b - a)
        if L < 1: continue
        u = (b - a) / L; N = np.array([-u[1], u[0]]); N = N if N @ (ven(k) + ven(k + 1)) > 0 else -N; x0 = s[k] - (d0 if k == 0 else 0); K = pas.intersection(shapely.box(x0, -1e5, s[k + 1] - (d0 if k == n - 1 else 0), 1e5)); kl = klad(a, u, N, Y[k], k)
        pt = lambda v, w, o: np.array([*(a + u * (v - s[k]) + N * o), w])[[0, 2, 1]]
        for p in getattr(K, 'geoms', [K]):
            if p.area < 1: continue
            f = fan(p); T = np.array([[pt(v, w, ST) for v, w in t] for t in f]); m = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); g = m[:, 0] * N[0] + m[:, 2] * N[1] < 0; T[g] = T[g][:, ::-1]; add(TER, T, kl(T)); c = np.array(shapely.geometry.polygon.orient(p, 1).exterior.coords)
            for (v0, w0), (v1, w1) in zip(c[:-1], c[1:]):             # hrany soklíku
                if abs(v0 - v1) < .01 and (abs(v0 - x0) < .01 or abs(v0 - s[k + 1]) < .01) and 0 < k < n - 1: continue
                A, B, C, D = pt(v0, w0, 0), pt(v1, w1, 0), pt(v1, w1, ST), pt(v0, w0, ST); T = np.array([[A, B, C], [A, C, D]]); o = np.array([u[0] * (w1 - w0), v0 - v1, u[1] * (w1 - w0)]); m = np.cross(T[0, 1] - T[0, 0], T[0, 2] - T[0, 0]); T = T if m @ o > 0 else T[:, ::-1]; add(TER, T, kl(T))

OCEL = 'int_ocel'
def zabradli(x, noses, z0, z1, konec0, konec1):                       # rovný kus z trubek: madlo, spodní tyč rovnoběžně se stupni, svislé pruty
    N = np.array(noses); lo, hi = min(z0, z1), max(z0, z1); N = N[(N[:, 0] >= lo - 1) & (N[:, 0] <= hi + 1)]; k, c = np.polyfit(N[:, 0], N[:, 1], 1); c += (N[:, 1] - (k * N[:, 0] + c)).max() + 32
    f = lambda z: k * z + c; H = 840; a, b = f(z0), f(z1)
    trubka(OCEL, [x, a + H, z0], [x, b + H, z1], 21, 14); trubka(OCEL, [x, a, z0], [x, b, z1], 13); n = int(abs(z1 - z0) / 118)
    for i in range(1, n): z = z0 + (z1 - z0) * i / n; trubka(OCEL, [x, f(z), z], [x, f(z) + H, z], 9, 8)
    for z, kon in ((z0, konec0), (z1, konec1)):
        koule(OCEL, [x, f(z) + H, z], 21); koule(OCEL, [x, f(z), z], 13); trubka(OCEL, [x, kon, z], [x, f(z) + H, z], 19, 12)
    return a + H, b + H

def blok(P, y0, y1):
    """zakončení schodnice u podesty: nahoře a v pásu soklíku materiál schodů, pod ním omítka"""
    k = klad((LI, ZT), np.array([1., 0]), np.array([0, 1.]), y1, 3); hranol('int_omitka', P, y0, y1 - SH - 14); hranol(TER, P, y1 - SH - 14, y1, True, k)
ROH = 3221.                                                            # roh zdi pod schody v kotelně, za ním hned začíná zkosení
def sikmo(z): return 850 + (2100 - 850) * (z - ZT) / (ROH - ZT)
def dum():
    """Celé domovní schodiště od vchodu po 3. NP."""
    R = []
    q, y = rameno([('L', ZT, ZP), ('ctvrt',)], 1050, 2400, 8, podhled=False); R.append((q, y)); ob = [OKRAJ[0], *OKRAJ[1:]]
    # zkosený strop kotelny pod ramenem: jedna hladká rovina od rohu zdi ke spodku vstupní podesty
    a, b, c, d = [[x, sikmo(z), z] for x, z in ((300, ZT), (1130, ZT), (1130, ROH), (300, ROH))]; add('int_strop', [[a, b, c], [a, c, d]])
    xs = (LI + RI) / 2
    for a in (2400,):
        L6 = a + 6 * 3100 / 18; qa, ya = rameno([('P', ZP, ZT)], a, L6, 6)
        qb, yb = rameno([('okno',), ('L', ZT, ZP), ('ctvrt',)], L6, a + 3100, 12); R.append((np.concatenate([qa, qb]), ya + yb))
        P = shapely.box(xs, ZU, XR, ZT); podesta(P, L6); hor('int_strop', P, L6 - 302, False); zed('int_omitka', (xs, ZU), (xs, ZT), L6 - 305, L6 - 125, L6 - 305, L6 - 125, (-1, 0))
        sokl((xs, ZU), (XR, ZU), np.array([0, 1.]), L6, L6 + SH); sokl((XR, ZU), (XR, ZT), np.array([-1., 0]), L6, L6 + SH); blok(shapely.box(LI - 5, ZT - 45, RI + PAS, ZT + 12), L6 - 302, L6 + 14)
    q, y = rameno([('P', ZP, ZT), ('pul',), ('L', ZT, Z3)], 5500, N3, V3, ZK, plyn=300); R.append((q, y))      # do 3. NP bez podesty, točí se celá půlotáčka
    for i, y in ((0, 2400), (1, 5500)):                               # podesty u bytů
        P = shapely.box(LI, ZP, XR, ZD); podesta(P, y); hor('int_strop', P, y - 300, False); zed('int_omitka', (LI, ZP), (LI, ZD), y - 300, y - 35, y - 300, y - 35, (-1, 0)); zed('int_omitka', (LI, ZP), (XR, ZP), y - 300, y, y - 300, y, (0, -1))
        sokl((LI, ZD), (XR, ZD), np.array([0, -1.]), y, y + SH); blok(shapely.box(LI - 5, ZP - 40, RI + PAS, ZP + 45), y - 300, y + 14)
    P = shapely.box(XL, Z3, LI, ZK); podesta(P, N3); hor('int_strop', P, 8300, False); zed('int_omitka', (XL, Z3), (LI, Z3), 8300, N3 - 180, 8300, N3 - 180, (0, -1)); zed('int_omitka', (LI, Z3), (LI, ZK), 8300, N3 + 12, 8300, N3 + 12, (1, 0)); sokl((XL, Z3), (XL, ZK), np.array([1., 0]), N3, N3 + SH)
    hranol('int_omitka', shapely.box(LI + 2, 3063, XR, 3213), 8295, 8640)      # stěna u bytu č. 2 dotažená až pod schody do 3. NP (#279)
    for x, v in ((537, 1), (1842, -1)): zed('int_omitka', (x, -215), (x, ZU), 1050, 3152, 1050, 3152, (v, 0))      # ostění vchodu mezi rámem dveří a zdí (#221)
    hor('int_omitka', shapely.box(537, -215, 1842, ZU), 3152, False)
    # vstupní podesta s rohoží v rámu a rameno do sklepa (5 výšek, v modelu už je)
    podesta(shapely.box(XL, ZU, 2240, ZT), 1052.5, shapely.box(655, 15, 1385, 545)); hor(TER, shapely.box(537, -230, 1837, ZU), 1052.5); hranol('int_ocel', shapely.box(700, 60, 1340, 500).difference(shapely.box(708, 68, 1332, 492)), 1050, 1056, False); hor('int_rohoz', shapely.box(708, 68, 1332, 492), 1055)
    f = np.array([0., 1.]); x0, x1 = 1200., 2240.
    for k in range(5):
        z = ZT + 248.5 * k; y = 1050 - 210 * k; kl = klad((x0, z + 2 + NOS), np.array([1., 0]), -f, y + 2.5, k + 2); nos(np.array([x0, z + 2]), np.array([1., 0]), -f, y + 2.5, 0, x1 - x0, kl); zed(POD, (x0, z + 2), (x1, z + 2), y - 210, y + 2.5 - 2 * RN, y - 210, y + 2.5 - 2 * RN, (0, 1), kl)
        hor(TER, shapely.box(x0, z - (248.5 if k else 1), x1, z + 2 + NOS - RN), y + 2.5, True, kl)
        if k: sokl((XR, z - 248.5), (XR, z), np.array([-1., 0]), y, y + SH, k); sokl((XR, z - SH), (XR, z), np.array([-1., 0]), y - 210 + SH, y, k)
    # podlaha u paty schodů do sklepa až ke dveřím (#405): navazuje na poslední stupeň
    z = ZT + 248.5 * 4; hor(TER, shapely.box(SK_X, z, XR, SK_DV).union(shapely.box(XR - 1, 2200, 2300, 2930)), 3.5, True, klad((x0, z + 2 + NOS), np.array([1., 0]), -f, 3.5, 6))
    for a, b, nv in (((SK_X, z), (SK_X, SK_DV), (1., 0)), ((SK_X, SK_DV), (XR, SK_DV), (0, -1.)), ((XR, z), (XR, 2200), (-1., 0)), ((XR, 2930), (XR, SK_DV), (-1., 0))): sokl(a, b, np.array(nv), 3.5, 3.5 + SH)
    # zábradlí: pro každé rameno rovný kus na hraně stupňů
    q, y = R[0]; xl, xr = LI - 22, RI + 22; nl = [(p[1], v) for p, v in zip(q, y)]; a0, a1 = zabradli(xl, nl, ZT + 15, ZP - 10, 1050, 2400)
    for i in (1, 2):
        q, y = R[i]; j = 6 if i == 1 else sum(p[0] > (LI + RI) / 2 for p in q); nr = [(p[1], v) for p, v in zip(q[:j], y[:j])]; nl = [(p[1], v) for p, v in zip(q[j:], y[j:])]
        a, b = zabradli(xr, nr, ZP - 14, ZT + 20, y[0] - (y[1] - y[0]), nr[-1][1] - 60); c, d = zabradli(xl, nl, ZT + 20, (ZP if i == 1 else Z3) - 14, y[j] - 172, y[-1]); trubka(OCEL, [xr, b, ZT + 20], [xl, c, ZT + 20], 17)
        # propojení s koncem spodního ramene na podestě
        trubka(OCEL, [xl, (a1 if i == 1 else dd), ZP - 10], [xr, (a1 if i == 1 else dd), ZP - 14], 17); dd = d
    # stěna mezi rameny ve sklepě, nahoře zakončená podle stupňů
    q, y = R[0]; h = 1350 / 8; Z = [ZT, *[p[1] for p in q[1:]], ZP + 20, 3017.]; V = [1050 - 120, *[1050 + h * k - 120 for k in range(1, 8)], 2105., 2105.]
    # na levé straně leží kosé stupně níž než u zrcadla, koruna zdi proto klesá pod ně a nečouhá skrz
    ZL = [float(a[1] + (a[0] - 1045) / max(a[0] - c[0], 1) * (c[1] - a[1])) for a, (c, _) in zip(q, RAMENA[0])]; ZL = list(np.maximum.accumulate(ZL)); VL = [1050 + h * k - 130 for k in range(len(ZL))]
    vp = lambda z: float(np.interp(z, Z, V)); vl = lambda z: min(vp(z), float(np.interp(z, ZL, VL)))
    ZZ = sorted({*Z, *[z for z in ZL if Z[0] < z < Z[-1]]})
    for z0, z1 in zip(ZZ[:-1], ZZ[1:]):
        if z1 - z0 > 1: v0, v1, w0, w1 = vp(z0), vp(z1), vl(z0), vl(z1); zed('int_sklep_z', (1200, z0), (1200, z1), 0, v0, 0, v1, (1, 0)); zed('int_sklep_z', (1080, z0), (1080, z1), 0, w0, 0, w1, (-1, 0)); add('int_omitka', [[[1080, w0, z0], [1200, v1, z1], [1200, v0, z0]], [[1080, w0, z0], [1080, w1, z1], [1200, v1, z1]]])
    zed('int_sklep_z', (1080, 3017), (1080, 3221), 0, 2105, 0, 2105, (-1, 0)); zed('int_sklep_z', (1080, 3017), (1200, 3017), 0, 2105, 0, 2105, (0, 1)); zed('int_sklep_z', (337, ZU), (337, ZT), 0, 850, 0, 850, (1, 0)); zed('int_sklep_z', (337, ZD), (337, 4546), 0, 2100, 0, 2100, (1, 0))
    add('int_dlazba', [[[346, -3, 0], [950, -3, 1025], [1290, -3, 1025]]])      # úzká mezera v podlaze kotelny pod podestou
    L = [(ZT, sikmo(ZT)), (ROH, sikmo(ROH))]
    for (z0, v0), (z1, v1) in zip(L[:-1], L[1:]): zed('int_sklep_z', (337, z0), (337, z1), 0, v0, 0, v1, (1, 0))
    zed('int_sklep_z', (1080, ZT), (1200, ZT), 0, 930, 0, 930, (0, -1))
    # severní stěna nad vstupem zarovnaná s horní stěnou šachty
    zed('int_omitka', (XL, ZU), (XL, ZD), 1050, 2105, 1050, 2105, (1, 0)); zed('int_omitka', (XL, ZU), (537, ZU), 1050, 2105, 1050, 2105, (0, 1)); zed('int_omitka', (XL, ZD), (LI, ZD), sikmo(ZD), 2105, sikmo(ZD), 2105, (0, -1))
    import oblozeni; oblozeni.vse()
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
    zs = [927 + 290 * k for k in range(9)]; sloupek(x, 10076, 850); zr = 3250; zo = 927 + (11400 + 960 - 900 - 10240) / 164 * 290; sloupek(x, 11400, zr); H = 900; yl = lambda z: 10240 + (z - 927) / 290 * 164
    madlo([x, yl(912) + H, 912], [x, yl(zo) + H, zo])
    for k in range(7):
        for j in (.28, .78): z = 927 + 290 * (k + j); prut(x, 10240 + 164 * k, yl(z) + H - 16, z)
    # roh zábradlí je v jediném sloupku, prkno i madlo v něm končí (#387)
    kv(D, x + 60, XR, 11395, 11424, zr - 50, zr + 50); madlo([x + 60, 11400 + 960, zr], [XR, 11400 + 960, zr]); madlo([x, 11400 + 960, zo], [x, 11400 + 960, zr - 60])
    for z in (3032, 3122): prut(x, 11400, 11400 + 944, z)
    for i in range(6): prut(1316 + 142 * i, 11424, 11400 + 944, zr)
    # madla na stěnách
    for a, b in (([XR - 62, 8600 + 1064, 3150], [XR - 62, 9912 + 1064, 900]), ([XL + 62, 10076 + 1064, 990], [XL + 62, 11400 + 960, 3100])):
        madlo(a, b); a, b = np.array(a, float), np.array(b, float); sx = 1 if a[0] > 1000 else -1
        for t in (.06, .36, .66, .95): p = a + (b - a) * t; trubka(M, p - [0, 14, 0], p - [0, 60, 0], 7, 8); trubka(M, p - [0, 60, 0], p - [-62 * sx, 60, 0], 7, 8); trubka(M, p - [-55 * sx, 60, 0], p - [-62 * sx, 60, 0], 28, 14)
    return OUT
if __name__ == '__main__': dum(); horni(); print({k: sum(len(t) for t, _ in v) for k, v in OUT.items()})
