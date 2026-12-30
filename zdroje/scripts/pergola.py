"""Vybavení pergoly (#343 až #353): stěny, venkovní kuchyň, polínka, stůl s lavicemi, houpačka, pisoár, kůlnička, kompost a výřez ve střeše pro ořech.
Souřadnice jsou ve scéně, build_house_v6.py je převádí. Dřevo je v D (trojúhelníky a UV po prknech), ostatní v M (materiál, síť)."""
import numpy as np, trimesh
from trimesh.transformations import rotation_matrix as rot
M, D = [], []; _r = np.random.default_rng(343); _k = [0]
# terasa je v mírném sklonu, mlat za pergolou je o 5 cm níž
def zem(x, z): return 2.456 - .01067 * (x - .5) + .039 * (z - 43)
def mlat(x, z): return zem(x, z) - .05
def pridej(mat, m): M.append((mat, m)); return m
def kvadr(mat, x0, x1, y0, y1, z0, z1): return pridej(mat, trimesh.creation.box(bounds=[[x0, y0, z0], [x1, y1, z1]]))
def tyc(mat, a, b, r, n=10): return pridej(mat, trimesh.creation.cylinder(radius=r, segment=[a, b], sections=n))
def trubka(mat, P, r, n=8):
    """trubka podél lomené čáry, v kolenou koule"""
    P = [np.asarray(p, float) for p in P]
    for a, b in zip(P[:-1], P[1:]):
        if np.linalg.norm(b - a) > 1e-4: tyc(mat, a, b, r, n)
    for p in P[1:-1]: m = trimesh.creation.icosphere(subdivisions=1, radius=r * 1.02); m.apply_translation(p); pridej(mat, m)
def prkno(delka, sirka, tl, T):
    """prkno se středem v počátku, délka podél x, šířka y, tloušťka z; v textuře je 12 prken vedle sebe a léta běží podél v"""
    b = trimesh.creation.box([delka, sirka, tl]); t = b.vertices[b.faces]; n = np.abs(b.face_normals); _k[0] += 1; k = _k[0]
    nap = np.where(n[:, 2:3] > .5, t[..., 1] / sirka, np.where(n[:, 1:2] > .5, t[..., 2] / max(tl, .001), t[..., 1] / sirka)); po = np.where(n[:, 0:1] > .5, t[..., 2], t[..., 0])
    uv = np.stack([((k * 5) % 12 + .5) / 12 + nap / 12 * .8 * min(1, max(sirka, .05) / .14 + .3), po / 1.5 + k * .37], -1)
    D.append((trimesh.transform_points(t.reshape(-1, 3), T).reshape(-1, 3, 3), uv))
def deska(x0, x1, y0, y1, z0, z1):
    """prkno zadané kvádrem, délka je nejdelší rozměr"""
    a, b = np.array([x0, y0, z0], float), np.array([x1, y1, z1], float); d = b - a; o = np.argsort(-d); T = np.eye(4); T[:3, :3] = 0
    for i, q in enumerate(o): T[q, i] = 1
    if np.linalg.det(T[:3, :3]) < 0: T[:3, 2] *= -1
    T[:3, 3] = (a + b) / 2; prkno(d[o[0]], d[o[1]], d[o[2]], T)
def hranol(a, b, s, t):
    """hranol z bodu a do b, průřez s × t"""
    a, b = np.asarray(a, float), np.asarray(b, float); x = b - a; L = np.linalg.norm(x); x /= L; z = np.array([0, 0, 1.]) if abs(x[2]) < .9 else np.array([1., 0, 0]); y = np.cross(z, x); y /= np.linalg.norm(y); z = np.cross(x, y)
    T = np.eye(4); T[:3, 0], T[:3, 1], T[:3, 2], T[:3, 3] = x, y, z, (a + b) / 2; prkno(L, s, t, T)
def polstar(mat, c, r, e=.5, R=None):
    m = trimesh.creation.icosphere(subdivisions=3); v = m.vertices; v = np.sign(v) * np.abs(v) ** np.array([e, .8, e]) * np.array(r); m.vertices = v
    if R is not None: m.apply_transform(R)
    m.apply_translation(c); return pridej(mat, m)

# ---- výřez ve střeše pro ořech (#351): kmen stojí na x 7,27, z 47,22 a ve výšce střechy je o 7 cm dál ----
VYREZ = (6.85, 7.69, 46.88)                                     # x od, x do, z od (scéna); kolem kmene zbývá 20 cm na růst
def vyrez_drevo(V, F, posun=.30):
    """odřízne latě a konce krokví uvnitř výřezu; V, F v souřadnicích modelu"""
    x0, x1, z0 = VYREZ; z0 += posun; T = V[F]
    if T[..., 2].max() < z0 or T[..., 0].max() < x0 or T[..., 0].min() > x1 or T[..., 1].max() < 4.5: return V, F
    m = trimesh.Trimesh(V, F, process=False)
    if not (m.triangles[..., 1].min(1) > 4.4).all(): return V, F
    ven = []; s = trimesh.intersections.slice_mesh_plane
    zb = s(m, [0, 0, 1], [0, 0, z0])                             # část za hranou výřezu
    if len(m.faces): ven.append(s(m, [0, 0, -1], [0, 0, z0]))
    if zb is not None and len(zb.faces): ven += [s(zb, [-1, 0, 0], [x0, 0, 0]), s(zb, [1, 0, 0], [x1, 0, 0])]
    ven = [q for q in ven if q is not None and len(q.faces)]
    if not ven: return V, F
    q = trimesh.util.concatenate(ven); return np.asarray(q.vertices, float), np.asarray(q.faces)
def _strecha(z): return 5.32 - .32 * (z - 45.80)                 # spodní líc tašek na zadní straně
def ramovani():
    x0, x1, z0 = VYREZ; y = _strecha(z0)
    deska(6.49, 8.22, y - .13, y - .035, z0 - .05, z0 - .002)                             # výměna mezi krokvemi
    for x in (x0 - .042, x1 + .002): hranol([x + .02, _strecha(z0 - .05) - .075, z0 - .05], [x + .02, _strecha(47.29) - .075, 47.29], .09, .04)
    for x in (x0 - .012, x1): hranol_plech([x, z0, x + .012, 47.31])
    kvadr("plech", x0 - .012, x1 + .012, y - .03, y + .075, z0 - .012, z0)
def hranol_plech(q):
    x0, z0, x1, z1 = q; a, b = _strecha(z0), _strecha(z1); v = [[x, y + d, z] for z, y in ((z0, a), (z1, b)) for d in (-.04, .075) for x in (x0, x1)]
    pridej("plech", trimesh.convex.convex_hull(np.array(v)))

# ---- dřevěné stěny (#344, #349): svislá prkna na vnější straně sloupků ----
def stena_z(x0, x1, dole, hore, z=45.873, s=.145, tl=.022):
    n = max(1, int(round((x1 - x0) / s))); w = (x1 - x0) / n
    for i in range(n): a = x0 + i * w; deska(a + .0015, a + w - .0015, dole(a, a + w), hore, z, z + tl); kvadr("per_guma", a + w - .005, a + w + .005, max(dole(a, a + w), dole(min(a + w, x1 - w), min(a + 2 * w, x1))), hore, z + tl * .4, z + tl * .55) if i < n - 1 else 0      # pero ve spáře, neprosvítá
def stena_x(z0, z1, dole, x, s=.145, tl=.022, hore=None):
    n = max(1, int(round((z1 - z0) / s))); w = (z1 - z0) / n
    for i in range(n): a = z0 + i * w; deska(x, x + tl, dole, (hore or (lambda q: _strecha(q) - .20))(a + w), a + .0015, a + w - .0015); kvadr("per_guma", x + tl * .4, x + tl * .55, dole, (hore or (lambda q: _strecha(q) - .20))(a + 2 * w), a + w - .005, a + w + .005) if i < n - 1 else 0
def steny():
    patka = lambda a, b: 3.395 if b < 3.10 else 2.645 if (b > 4.79 and a < 5.02) or b > 8.06 else 2.575
    stena_z(2.90, 8.25, patka, 5.09)
    for y in (2.86, 3.62): deska(3.06, 4.825, y, y + .06, 45.832, 45.872); deska(4.975, 8.105, y, y + .06, 45.832, 45.872)
    stena_z(.20, 1.69, lambda a, b: 3.395, 5.09); deska(.345, 1.545, 3.62, 3.68, 45.832, 45.872)
    stena_x(45.873, 46.78, 3.395, 1.692); deska(1.655, 1.691, 3.62, 3.68, 45.875, 46.635)

# ---- polínka před stěnou (#345) ----
def polinka(x0=3.16, x1=8.02, z0=45.33, z1=45.68, h=1.22, n=4):
    y0 = zem(x1, z0) ; dno = zem(x0, z1) + .07; w = (x1 - x0) / n; r = .02; t = lambda *a: kvadr("kov_cerny", *a)
    for i in range(n + 1):
        x = x0 + i * w
        for z in (z0, z1 - .04): t(x - r, x + r, y0 - .05, dno + h + .06, z, z + .04)
        t(x - r, x + r, dno + h + .02, dno + h + .06, z0 + .04, z1 - .04)
    for z in (z0, z1 - .04):
        t(x0, x1, dno - .04, dno, z, z + .04)
        if z > z0: t(x0, x1, dno + h + .02, dno + h + .06, z, z + .04)
    for i in range(n):
        a, b = x0 + i * w + r, x0 + (i + 1) * w - r; y = dno; hrad = h * _r.uniform(.84, .97); rada = 0
        while y < dno + hrad - .05:
            vy = _r.uniform(.078, .096); x = a + .003 + (rada % 2) * .02
            while x < b - .035:
                s = min(_r.uniform(.075, .125), b - x)
                if y > dno + hrad - .20 and _r.random() < .22: x += s; continue                  # vršek hromady není rovný
                poleno(x + s / 2, y + vy / 2, s, vy, z0 + _r.uniform(-.012, .012), z1 + _r.uniform(-.02, .0)); x += s
            y += vy * .95; rada += 1
def poleno(x, y, s, v, z0, z1):
    """štípané poleno: trojúhelník, čtvrtka nebo kulatina, na čele světlé dřevo, na oblouku kůra"""
    q = _r.random(); sx, sy = s * .5 * .985, v * .5 * 1.04
    if q < .30: a = np.linspace(0, 2 * np.pi, 9)[:-1] + _r.random(); P = np.c_[np.cos(a) * sx, np.sin(a) * sy]; kura = np.ones(8, bool)
    elif q < .72: o = _r.choice([1, -1]); a = np.linspace(-.1, np.pi + .1, 6); P = np.r_[np.c_[np.cos(a) * sx, np.sin(a) * sy * 1.7 * o - sy * o], [[0, -sy * o]]]; kura = np.r_[np.ones(5, bool), [False, False]]
    else: o = _r.choice([1, -1]); a = np.linspace(0, np.pi / 2, 4); P = np.r_[np.c_[-sx + np.cos(a) * 2 * sx, -sy + np.sin(a) * 2 * sy], [[-sx, -sy]]] * [o, 1]; kura = np.r_[np.ones(3, bool), [False, False]]
    P = P + _r.normal(0, .0025, P.shape) + [x, y]; n = len(P); A, B = np.c_[P, np.full(n, z0)], np.c_[P, np.full(n, z1)]; V = np.r_[A, B]; j = (np.arange(n) + 1) % n; i = np.arange(n); f = np.r_[np.c_[i, j, i + n], np.c_[j, j + n, i + n]]; k = np.r_[kura, kura]
    c = np.array([[*P.mean(0), z0]]); celo = np.c_[i, np.full(n, 2 * n), j]
    if k.any(): pridej("pol_kura", trimesh.Trimesh(V, f[k], process=False))
    pridej("pol_celo" if _r.random() < .6 else "pol_celo2", trimesh.Trimesh(np.r_[V, c], np.r_[f[~k], celo], process=False))

# ---- venkovní kuchyň podél plné zídky (#343): od zahrady udírna, gril, zásuvky, dřez a lednička ----
def kuchyn():
    X0, X1, top = .325, .955, 3.43; z0, z1 = 42.20, 45.67
    N = lambda *a: kvadr("nerez", *a); C = lambda *a: kvadr("kov_cerny", *a)
    # pracovní deska s otvorem pro dřez (44,02 až 44,48) a pro gril (42,24 až 43,00)
    dz, gz = (44.02, 44.48), (42.24, 43.00); dx, gx = (.42, .80), (.38, .90)
    for a, b in ((z0, gz[0]), (gz[1], dz[0]), (dz[1], z1)): N(X0, X1, top - .04, top, a, b)
    for q, o in ((gz, gx), (dz, dx)): N(X0, o[0], top - .04, top, *q); N(o[1], X1, top - .04, top, *q)
    N(X0, X0 + .012, top, top + .07, z0, z1)
    # dřez
    d = .19; N(dx[0], dx[1], top - d - .004, top - d, *dz)
    for a in (dx[0] - .004, dx[1]): N(a, a + .004, top - d, top - .002, *dz)
    for a in (dz[0] - .004, dz[1]): N(dx[0], dx[1], top - d, top - .002, a, a + .004)
    tyc("kov_cerny", [.61, top - d + .001, 44.25], [.61, top - d + .004, 44.25], .035, 20)
    x, z = .375, 44.25; tyc("nerez", [x, top, z], [x, top + .03, z], .026, 18); a = np.linspace(np.pi, .0, 10); trubka("nerez", [[x, top + .02, z]] + [[x + .10 + .10 * np.cos(q), top + .30 + .10 * np.sin(q), z] for q in a] + [[x + .20, top + .24, z]], .012, 10); trubka("nerez", [[x, top + .06, z], [x, top + .075, z + .085]], .007)
    # korpus a čela, spodek zapuštěný; skříňky mají ocelový rám a dřevěná čela
    C(X0, X1 - .06, 2.36, 2.60, z0 + .02, z1 - .02); C(X0, X1 - .03, 2.60, top - .235, z0, z1); C(X0, X0 + .03, 2.60, top - .04, z0, z1)
    for a in (z0, 43.09, 43.66, 44.80, z1 - .012): C(X0, X1 - .03, top - .235, top - .04, a, a + .012)
    C(X1 - .05, X1 - .03, top - .24, top - .04, z0, z1)
    F0, F1 = X1 - .03, X1 - .008; yd, yh = 2.62, top - .05
    def celo(a, b, y0=yd, y1=yh, madlo="v"):
        a += .003; b -= .003; n = max(1, int(round((b - a) / .13))) if madlo == "v" else 1; w = (b - a) / n
        for i in range(n):
            if madlo == "v": deska(F0, F1, y0, y1, a + i * w + .001, a + (i + 1) * w - .001)
            else: deska(F0, F1, y0 + .002, y1 - .002, a, b)
    def madlo(z, y0, y1): trubka("kov_cerny", [[F1, y0, z], [F1 + .03, y0, z], [F1 + .03, y1, z], [F1, y1, z]], .006)
    def madlo_h(y, a, b): trubka("kov_cerny", [[F1, y, a], [F1 + .03, y, a], [F1 + .03, y, b], [F1, y, b]], .006)
    celo(z0, 42.645, y1=3.10); celo(42.645, 43.09, y1=3.10); madlo(42.60, 2.92, 3.05); madlo(42.69, 2.92, 3.05); C(F0 - .01, F1, 3.105, yh, z0, 43.09)       # pod grilem zásoba štěpky
    for i, (a, b) in enumerate(((2.62, 2.90), (2.90, 3.17), (3.17, yh))): celo(43.09, 43.66, a, b, "h"); madlo_h(b - .06, 43.29, 43.46)
    celo(43.66, 44.23); celo(44.23, 44.80); madlo(44.18, 3.12, 3.27); madlo(44.28, 3.12, 3.27)
    # lednička: nerezová dvířka, dole mřížka
    N(F0, F1 + .012, 2.72, yh, 44.815, 45.40); C(F0, F1, 2.62, 2.715, 44.815, 45.40); trubka("kov_cerny", [[F1 + .012, 2.85, 44.87], [F1 + .045, 2.85, 44.87], [F1 + .045, 3.28, 44.87], [F1 + .012, 3.28, 44.87]], .008)
    for i in range(5): N(F1, F1 + .003, 2.635 + i * .015, 2.640 + i * .015, 44.86, 45.36)
    celo(45.40, 45.67); madlo(45.44, 3.12, 3.27)
    # gril na štěpku: vana v desce, rošt, víko, teploměr, zásobník a kouřovod střechou
    gy = top; zs, zl = 42.62, .37; r = .25; xs = .64; a = np.linspace(0, np.pi, 17); P = np.c_[np.cos(a) * r, np.sin(a) * r * .92]
    vik = trimesh.creation.extrude_polygon(__import__("shapely.geometry", fromlist=["Polygon"]).Polygon(P), 2 * zl); v = vik.vertices; vik = trimesh.Trimesh(np.c_[xs + v[:, 0], gy + .035 + v[:, 1], zs - zl + v[:, 2]], vik.faces, process=False); pridej("per_smalt", vik)
    C(gx[0], gx[1], gy - .05, gy + .035, zs - zl, zs + zl); N(gx[1] - .008, gx[1] + .006, gy - .015, gy + .03, zs - zl, zs + zl)
    trubka("nerez", [[xs + .20, gy + .19, zs - .27], [xs + .255, gy + .215, zs - .27], [xs + .255, gy + .215, zs + .27], [xs + .20, gy + .19, zs + .27]], .010, 10)
    tyc("nerez", [xs + .17, gy + .195, zs], [xs + .19, gy + .215, zs], .032, 20); tyc("per_bila", [xs + .19, gy + .215, zs], [xs + .1925, gy + .2175, zs], .027, 20)
    C(.40, .60, gy, gy + .24, 43.02, 43.22); N(.395, .605, gy + .24, gy + .25, 43.015, 43.225)                                                       # zásobník štěpky
    kour(.44, zs, gy + .15)
    # udírna na štěpku: samostatná skříň, dvířka s teploměrem, dole topeniště, nahoře kouřovod
    a, b = 41.60, 42.14; y0 = zem(.6, 41.85); xa, xb = .34, .86
    for x in (xa + .03, xb - .05):
        for z in (a + .03, b - .05): C(x, x + .02, y0 - .06, y0 + .10, z, z + .02)
    kvadr("per_smalt", xa, xb, y0 + .10, y0 + 1.38, a, b); kvadr("per_smalt", xb, xb + .018, y0 + .40, y0 + 1.34, a + .02, b - .02); kvadr("per_smalt", xb, xb + .018, y0 + .13, y0 + .37, a + .02, b - .02)
    for y in (.52, 1.22): N(xb + .016, xb + .024, y0 + y - .03, y0 + y + .03, a + .025, a + .10)
    trubka("nerez", [[xb + .018, y0 + .78, b - .07], [xb + .055, y0 + .78, b - .07], [xb + .055, y0 + .98, b - .07], [xb + .018, y0 + .98, b - .07]], .009, 10); trubka("nerez", [[xb + .018, y0 + .25, b - .16], [xb + .05, y0 + .25, b - .16], [xb + .05, y0 + .25, a + .16], [xb + .018, y0 + .25, a + .16]], .008, 10)
    tyc("nerez", [xb + .018, y0 + 1.10, (a + b) / 2], [xb + .030, y0 + 1.10, (a + b) / 2], .040, 22); tyc("per_bila", [xb + .030, y0 + 1.10, (a + b) / 2], [xb + .032, y0 + 1.10, (a + b) / 2], .034, 22)
    for i in range(6): C(xb + .018, xb + .020, y0 + .165 + i * .022, y0 + .173 + i * .022, a + .20, b - .20)
    kour(.44, 41.77, y0 + 1.38)
    # na desce: prkénko s nožem a miska
    deska(.50, .80, top, top + .028, 43.42, 43.86); kvadr("nerez", .57, .60, top + .028, top + .030, 43.50, 43.70); C(.572, .598, top + .028, top + .044, 43.70, 43.82)
    m = trimesh.creation.revolve([[0, .0], [.055, 0], [.115, .07], [.108, .07], [.05, .012], [0, .012]], sections=28); m.apply_transform(rot(-np.pi / 2, [1, 0, 0])); m.apply_translation([.66, top, 45.25]); pridej("keramika", m)
def kour(x, z, y0):
    ys = 4.73 + .12 * (z - 40.90)                                # spodní líc tašek nad kouřovodem
    tyc("kov_cerny", [x, y0, z], [x, ys + .62, z], .055, 20); tyc("plech", [x, ys + .005, z], [x, ys + .10, z], .085, 20); tyc("kov_cerny", [x, ys + .68, z], [x, ys + .69, z], .095, 20)
    for q in (0, 2.09, 4.19): tyc("kov_cerny", [x + .045 * np.cos(q), ys + .60, z + .045 * np.sin(q)], [x + .045 * np.cos(q), ys + .685, z + .045 * np.sin(q)], .005, 6)

# ---- masivní stůl 3,0 × 1,0 m se dvěma lavicemi (#347) ----
STUL = (3.75, 6.75, 43.60)
def stul():
    x0, x1, zs = STUL; top = zem((x0 + x1) / 2, zs) + .76
    for i in range(5): deska(x0, x1, top - .07, top, zs - .5 + i * .2 + .0015, zs - .3 + i * .2 - .0015)
    for x in (x0 + .42, x1 - .42):
        y = zem(x, zs); deska(x - .06, x + .06, top - .15, top - .07, zs - .44, zs + .44); deska(x - .07, x + .07, y - .03, y + .08, zs - .42, zs + .42)
        for z in (zs - .23, zs + .23): hranol([x, y + .08, z], [x, top - .15, z], .16, .12)
    hranol([x0 + .42, top - .42, zs], [x1 - .42, top - .42, zs], .12, .08)
    for z in (zs - .82, zs + .82):
        s = zem((x0 + x1) / 2, z) + .46
        for i in range(2): deska(x0 + .08, x1 - .08, s - .055, s, z - .19 + i * .19 + .0015, z + i * .19 - .0015)
        for x in (x0 + .45, x1 - .45): deska(x - .05, x + .05, zem(x, z) - .03, s - .055, z - .15, z + .15)
        hranol([x0 + .45, s - .16, z], [x1 - .45, s - .16, z], .09, .05)
    for x in (4.75, 5.75):                                       # dvě lucerny
        for a in (-.055, .055):
            for b in (-.055, .055): kvadr("kov_cerny", x + a - .004, x + a + .004, top, top + .24, zs + b - .004, zs + b + .004)
        for y in (top, top + .235): kvadr("kov_cerny", x - .065, x + .065, y, y + .01, zs - .065, zs + .065)
        tyc("per_bila", [x, top + .01, zs], [x, top + .11, zs], .032, 16); trubka("kov_cerny", [[x - .03, top + .245, zs], [x - .03, top + .30, zs], [x + .03, top + .30, zs], [x + .03, top + .245, zs]], .004, 6)

# ---- visící křeslo na krokvi, natočené do zahrady i ke grilu (#348) ----
HOUP = (7.355, 42.15); HOUP_SMER = np.array([-.70, 0, -.71])
def houpacka():
    x, z = HOUP; y0 = zem(x, z) + .27; H, R = 1.20, .50; yk = 4.63 + (z - 41.11) * .119; uhel = np.arctan2(HOUP_SMER[2], HOUP_SMER[0])
    pol = lambda v: R * np.sin(np.pi * v ** .86) ** .62                                      # poloměr vejce po výšce
    bod = lambda a, v: np.array([x + pol(v) * np.cos(a + uhel), y0 + H * v, z + pol(v) * np.sin(a + uhel) * .92])
    otvor = lambda v: 1.02 * np.sqrt(max(0, 1 - ((v - .56) / .36) ** 2))                      # půlka úhlu otvoru
    V = np.linspace(.015, .985, 30)
    for a in np.linspace(-np.pi, np.pi, 45)[:-1]:
        P = [bod(a, v) for v in V if abs(a) > otvor(v)]; W = [v for v in V if abs(a) > otvor(v)]; c = []
        for p, v in zip(P, W):
            if c and v - c[-1][1] > .05: trubka_h(c); c = []
            c.append((p, v))
        trubka_h(c)
    for v in np.linspace(.06, .95, 24):
        o = otvor(v); A = np.linspace(o, 2 * np.pi - o, 34); c = [(bod(a, v), 0) for a in A]; trubka_h(c, .0055)
    t = np.linspace(0, 2 * np.pi, 49); u = .56 + .36 * np.cos(t); trubka_h([(bod(np.sign(np.sin(q)) * otvor(w), w), 0) for q, w in zip(t, u)], .016, 7)
    trubka("kov_cerny", [[x, y0 + H - .02, z], [x, yk - .02, z]], .007); m = trimesh.creation.torus(.028, .006, major_sections=16, minor_sections=6); m.apply_translation([x, y0 + H + .02, z]); pridej("kov_cerny", m)
    kvadr("kov_cerny", x - .05, x + .05, yk - .02, yk, z - .04, z + .04)
    s = HOUP_SMER / np.linalg.norm(HOUP_SMER); Rm = rot(-uhel, [0, 1, 0])
    polstar("latka_per", [x, y0 + .20, z], [.42, .085, .40], .6, Rm); polstar("latka_per", np.array([x, y0 + .53, z]) - s * .27, [.075, .30, .34], .6, Rm @ rot(.16, [0, 0, 1]))
def trubka_h(c, r=.0062, n=5):
    """hladká trubka bez kloubů podél bodů c"""
    P = np.array([q[0] for q in c])
    if len(P) < 2: return
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9; u = np.cross(T, [0.31, .9, .3]); u /= np.linalg.norm(u, axis=1)[:, None]; w = np.cross(T, u); a = np.arange(n) * 2 * np.pi / n
    V = (P[:, None] + r * (np.cos(a)[None, :, None] * u[:, None] + np.sin(a)[None, :, None] * w[:, None])).reshape(-1, 3); i, j = np.meshgrid(np.arange(len(P) - 1), np.arange(n), indexing="ij"); i, j = i.ravel(), j.ravel(); k = (j + 1) % n
    pridej("ratan", trimesh.Trimesh(V, np.r_[np.c_[i * n + j, i * n + k, (i + 1) * n + j], np.c_[i * n + k, (i + 1) * n + k, (i + 1) * n + j]], process=False))

# ---- pisoár za zídkou (#350) ----
def pisoar(x=.95, z=45.862):
    y = mlat(x, z) + .52; h, w = .64, .37; n = 44; a = np.linspace(0, 2 * np.pi, n, endpoint=False); ox, oy = np.sign(np.cos(a)) * np.abs(np.cos(a)) ** .8 * w / 2, np.sin(a) * h / 2
    hl = lambda q: .13 + .17 * np.clip((.08 - q / h) / .58, 0, 1) ** .8                     # hloubka: nahoře 13 cm, dole vystupuje hrana
    K = []
    for s, f, c in ((1, 0, 0), (1.0, .82, 0), (.985, .95, 0), (.95, 1, 0), (.88, 1, 0), (.84, .96, 0), (.78, .70, 0), (.66, 0, .055), (.35, 0, .040), (0, 0, .038)): yy = oy * s; K.append(np.c_[x + ox * s, y + h / 2 + yy, z + hl(yy) * f + c])
    V = np.concatenate(K); F = []
    for r in range(len(K) - 1):
        for i in range(n): j = (i + 1) % n; p, q = r * n, (r + 1) * n; F += [[p + i, p + j, q + i], [p + j, q + j, q + i]]
    pridej("keramika", trimesh.Trimesh(V, np.array(F), process=False)); tyc("nerez", [x, y + .115, z + .05], [x, y + .118, z + .075], .022, 16)
    tyc("nerez", [x, y + h + .02, z + .06], [x, y + h - .02, z + .06], .014, 14); trubka("nerez", [[x, y + h + .02, z + .06], [x, y + h + .16, z + .06], [x, y + h + .16, z + .014]], .011, 12); tyc("nerez", [x, y + h + .16, z + .05], [x, y + h + .16, z + .088], .026, 18)
    trubka("nerez", [[x, y + .04, z + .12], [x, y - .10, z + .12], [x, y - .10, z]], .020, 12)

# ---- kůlnička pod zadní částí střechy (#352): posuvná vrata kreslí a otevírá kulna.js ----
KULNA = dict(x0=4.806, x1=8.274, z=46.785, y0=2.50, y1=4.66)
def kulna():
    stena_x(45.92, 46.78, 2.645, 4.806); stena_x(45.897, 46.78, 2.645, 8.252)
    for x in (4.829, 8.212): deska(x, x + .04, 3.55, 3.61, 45.90, 46.64)
    kvadr("kov_cerny", 4.70, 8.30, 4.665, 4.70, 46.80, 46.82); kvadr("kov_cerny", 4.70, 8.30, 4.665, 4.70, 46.842, 46.862)                                      # kolejnice vrat
    g = lambda x: mlat(x, 46.35); kolecko(5.02, 46.33); sekacka(7.62, 46.34)
    # nářadí na stěně: rýč, lopata, vidle, hrábě, motyka
    z = 45.93; deska(5.05, 6.62, 4.02, 4.10, 45.897, 45.915)
    for i, (x, d) in enumerate(((5.20, "ryc"), (5.48, "lopata"), (5.76, "vidle"), (6.08, "hrabe"), (6.40, "motyka"))):
        y0 = g(x) + .30; tyc("drevo_nas", [x, y0 + .28, z + .012], [x, y0 + 1.42, z + .012], .015, 10)
        for q in (-.03, .03): tyc("kov_cerny", [x + q, 4.06, 45.915], [x + q, 4.075, 45.985], .004, 6)
        if d in ("ryc", "vidle"): trubka("drevo_nas", [[x - .055, y0 + 1.42, z + .012], [x + .055, y0 + 1.42, z + .012]], .014, 10)
        if d == "ryc": kvadr("kov_pozink", x - .09, x + .09, y0, y0 + .29, z + .008, z + .012)
        elif d == "lopata": m = trimesh.creation.icosphere(subdivisions=2); v = m.vertices * [.125, .16, .03]; m = trimesh.Trimesh(v, m.faces); m = trimesh.intersections.slice_mesh_plane(m, [0, 0, -1], [0, 0, 0]); m.apply_translation([x, y0 + .15, z + .038]); pridej("kov_pozink", m)
        elif d == "vidle":
            for q in (-.075, -.025, .025, .075): tyc("kov_pozink", [x + q, y0, z + .015], [x + q, y0 + .27, z + .012], .005, 6)
            trubka("kov_pozink", [[x - .075, y0 + .27, z + .012], [x + .075, y0 + .27, z + .012]], .006, 6)
        elif d == "hrabe":
            trubka("kov_pozink", [[x - .17, y0 + .28, z + .012], [x + .17, y0 + .28, z + .012]], .007, 6)
            for q in np.linspace(-.165, .165, 12): tyc("kov_pozink", [x + q, y0 + .28, z + .012], [x + q, y0 + .21, z + .022], .004, 5)
        else: kvadr("kov_pozink", x - .08, x + .08, y0 + .20, y0 + .28, z + .008, z + .013)
    # police: konev a bedýnky
    deska(6.72, 8.21, 3.94, 3.965, 45.90, 46.20); [trubka("kov_cerny", [[x, 3.76, 45.905], [x, 3.93, 45.905], [x, 3.93, 46.13], [x, 3.77, 45.905]], .007, 6) for x in (6.80, 7.45, 8.12)]
    for x, w, h in ((6.80, .34, .18), (7.20, .30, .22)): [deska(x, x + w, 3.967 + j * h / 3, 3.967 + (j + .88) * h / 3, q, q + .012) for j in range(3) for q in (45.93, 46.158)]; [deska(q, q + .012, 3.967, 3.967 + h, 45.942, 46.158) for q in (x, x + w - .012)]
    m = trimesh.creation.cylinder(radius=.085, height=.19, sections=24); m.apply_transform(rot(np.pi / 2, [1, 0, 0])); m.apply_translation([7.78, 4.062, 46.05]); pridej("kov_pozink", m); trubka("kov_pozink", [[7.85, 4.00, 46.05], [8.02, 4.17, 46.05]], .012); trubka("kov_pozink", [[7.72, 4.15, 46.05], [7.71, 4.23, 46.05], [7.83, 4.23, 46.05], [7.84, 4.15, 46.05]], .007)
def kolecko(x, z):
    """zahradní kolečko podél x, kolo vpravo"""
    y = mlat(x + .7, z); L = lambda a, b, h: [x + a, y + h, z + b]
    d = [L(.38, -.17, .30), L(1.00, -.15, .30), L(1.00, .15, .30), L(.38, .17, .30)]; h = [L(.24, -.30, .58), L(1.22, -.27, .60), L(1.22, .27, .60), L(.24, .30, .58)]
    pridej("per_zelena", trimesh.Trimesh(np.array(d + h), np.array([[0, 1, 2], [0, 2, 3]] + [q for i in range(4) for j in [(i + 1) % 4] for q in ([i, j, i + 4], [j, j + 4, i + 4])]), process=False)); trubka("kov_pozink", h + [h[0]], .010)
    for s in (-1, 1):
        trubka("kov_cerny", [L(-.12, s * .27, .52), L(.30, s * .20, .29), L(1.02, s * .13, .27), L(1.26, s * .06, .20)], .015, 8); trubka("per_guma", [L(-.16, s * .275, .535), L(-.03, s * .262, .485)], .019, 10); trubka("kov_cerny", [L(.42, s * .19, .28), L(.36, s * .20, .01), L(.52, s * .19, .01), L(.60, s * .17, .28)], .012, 8)
    kolo(x + 1.26, y + .20, z, .20, .045)
def kolo(x, y, z, r, w):
    m = trimesh.creation.torus(r - w * .5, w * .5, major_sections=28, minor_sections=10); m.apply_translation([x, y, z]); pridej("per_guma", m); tyc("per_seda", [x, y, z - w * .28], [x, y, z + w * .28], r - w * .8, 24); tyc("kov_cerny", [x, y, z - w * .9], [x, y, z + w * .9], .012, 10)
def sekacka(x, z):
    """akumulátorová rotační sekačka, držadlo doleva"""
    y = mlat(x, z); t = np.linspace(0, 2 * np.pi, 33)[:-1]; V = []
    for s, h in ((1, .06), (1.0, .15), (.93, .19), (.62, .23)): V.append(np.c_[x + np.sign(np.cos(t)) * np.abs(np.cos(t)) ** .55 * .33 * s, np.full(32, y + h), z + np.sign(np.sin(t)) * np.abs(np.sin(t)) ** .55 * .22 * s])
    V.append(np.array([[x, y + .235, z]])); V = np.concatenate(V); F = [[r * 32 + i, (r + 1) * 32 + i, r * 32 + (i + 1) % 32] for r in range(3) for i in range(32)] + [[r * 32 + (i + 1) % 32, (r + 1) * 32 + i, (r + 1) * 32 + (i + 1) % 32] for r in range(3) for i in range(32)] + [[96 + i, 128, 96 + (i + 1) % 32] for i in range(32)]
    pridej("per_zelena", trimesh.Trimesh(V, np.array(F), process=False)); m = trimesh.creation.capsule(height=.12, radius=.085, count=[12, 18]); m.apply_transform(rot(np.pi / 2, [0, 1, 0])); m.apply_translation([x - .03, y + .235, z]); pridej("per_guma", m)
    for a in (-.24, .24):
        for b in (-.235, .235): kolo(x + a, y + .085, z + b, .085, .04)
    for s in (-1, 1): trubka("kov_cerny", [[x - .27, y + .16, z + s * .19], [x - .72, y + .92, z + s * .19]], .011, 8)
    trubka("per_guma", [[x - .72, y + .92, z - .19], [x - .72, y + .92, z + .19]], .014, 10); kvadr("per_guma", x - .69, x - .60, y + .78, y + .86, z - .07, z + .07)

# ---- kompost v rohu u zadního plotu (#353): dvě komory z latí, rovnoběžně s plotem ----
def kompost():
    c = np.array([1.28, 0, 48.82]); T = trimesh.transformations.translation_matrix(c) @ rot(.163, [0, 1, 0]); w, h, d = 2.0, .95, .92; n0, m0 = len(D), len(M)
    for x in (-w / 2, -.035, w / 2 - .07):
        for z in (-d / 2, d / 2 - .07): deska(x, x + .07, -.10, h + .02, z, z + .07)
    for i in range(7):
        y = .03 + i * .135; q = y + .105
        deska(-w / 2, w / 2, y, q, d / 2, d / 2 + .022)
        for x in (-w / 2 - .022, w / 2, -.011): deska(x, x + .022, y, q, -d / 2, d / 2)
        for a, b, n in ((-w / 2, -.005, 6), (.005, w / 2, 4)):
            if i < n: deska(a, b, y, q, -d / 2 - .022, -d / 2)
    for a, b, v in ((-w / 2 + .03, -.04, .74), (.04, w / 2 - .03, .46)):
        n = 13; X, Z = np.meshgrid(np.linspace(a, b, n), np.linspace(-d / 2 + .02, d / 2 - .02, n)); u, s = (X - a) / (b - a) * 2 - 1, Z / (d / 2)
        Y = v + .10 * (1 - u ** 2) * (1 - s ** 2) + _r.normal(0, .018, X.shape); V = np.c_[X.ravel(), Y.ravel(), Z.ravel()]; i = np.arange(n * n).reshape(n, n); f = np.r_[np.c_[i[:-1, :-1].ravel(), i[1:, :-1].ravel(), i[:-1, 1:].ravel()], np.c_[i[1:, :-1].ravel(), i[1:, 1:].ravel(), i[:-1, 1:].ravel()]]; pridej("zemina", trimesh.Trimesh(V, f, process=False))
        for _ in range(26):                                      # listí, tráva a slupky navrchu
            k = _r.integers(0, n * n); m = trimesh.Trimesh([[-.03, 0, -.018], [.03, .004, -.012], [.024, .012, .02], [-.02, .006, .022]], [[0, 2, 1], [0, 3, 2]], process=False); m.apply_transform(rot(_r.uniform(0, 6.28), [0, 1, 0]) @ rot(_r.uniform(-.5, .5), [1, 0, 0])); m.apply_translation(V[k] + [0, .012, 0]); pridej(["pol_celo", "per_zelena", "pol_kura"][_r.integers(3)], m)
    # posun na místo; svislice ze sklonu mlatu
    y = mlat(c[0], c[2])
    for i in range(n0, len(D)): t, uv = D[i]; D[i] = (trimesh.transform_points(t.reshape(-1, 3), T).reshape(-1, 3, 3) + [0, y, 0], uv)
    for i in range(m0, len(M)): M[i][1].apply_transform(T); M[i][1].apply_translation([0, y, 0])

MAT = {"drevo_per": ("drevo", [1, 1, 1], 0, .85), "nerez": (None, [.66, .67, .68], .92, .30), "keramika": (None, [.90, .90, .88], 0, .12), "per_smalt": (None, [.030, .031, .034], .35, .38), "per_bila": (None, [.88, .86, .80], 0, .6),
       "pol_celo": (None, [.66, .47, .27], 0, .9), "pol_celo2": (None, [.53, .35, .19], 0, .92), "pol_kura": (None, [.17, .115, .075], 0, .95), "ratan": (None, [.36, .25, .15], 0, .8), "latka_per": (None, [.80, .75, .65], 0, .95),
       "drevo_nas": (None, [.50, .34, .19], 0, .7), "per_zelena": (None, [.07, .19, .10], .1, .5), "per_guma": (None, [.022, .022, .024], 0, .85), "per_seda": (None, [.42, .43, .44], .2, .5)}
def vse():
    ramovani(); steny(); polinka(); kuchyn(); stul(); houpacka(); pisoar(); kulna(); kompost()
    G = {}
    for k, m in M: G.setdefault(k, []).append((np.asarray(m.vertices, float), np.asarray(m.faces)))
    out = []
    for k, L in G.items():
        n = 0; F = []
        for v, f in L: F.append(f + n); n += len(v)
        out.append((k, trimesh.Trimesh(np.concatenate([v for v, _ in L]), np.concatenate(F), process=False)))
    return out, np.concatenate([t for t, _ in D]), np.concatenate([u for _, u in D])
if __name__ == "__main__":
    o, t, u = vse(); print({k: len(m.faces) for k, m in o}, "dřevo", len(t))
