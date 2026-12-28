"""Návrh závlahy zahrady (hlášení #132, #152, #154). Výstup modely/zavlaha.json. Spouští se z adresáře zdroje/.
Trávník: Hunter MP Rotator MP1000 (dostřik 2,5-4,5 m, výseč 90-270°) a MP Corner (45-105°) na tělech PRS40 s regulací 2,8 bar.
  Průtoky z tabulky výrobce při 2,8 bar a 4,1 m: 180° 1,59 l/min, 210° 1,86, 360° 3,18; Corner 45° 0,70, 105° 1,70. S dostřikem klesá průtok s druhou mocninou.
  Srážka hlavice klesá od středu k okraji dostřiku (předpoklad SPAD), rozmístění se hledá podle součtu skutečných milimetrů, ne podle počtu výsečí.
Záhony: hadice 16 mm s kapkovačem 1,6 l/h po 33 cm, řady po 50 cm. Každá hadice je jeden kus od napojení po koncovku (jizda).
Tlak: měřený kohout 5,2 bar bez odběru a 0,85 bar při 16,7 l/min, ztráta roste s druhou mocninou průtoku."""
import json, base64, struct, heapq, sys, numpy as np, shapely, shapely.ops as so
from scipy import ndimage
import matplotlib; matplotlib.use("Agg")
from matplotlib import pyplot as plt
KRIZ, ROZ, OKR = 1.6 / .33, .5, .2                               # l/h na metr hadice, rozteč řad, odstup od okraje záhonu
KH, KC = 3.18 * 60 / 4.1 ** 2, 1.70 * 60 / 4.1 ** 2 * 360 / 105   # srážka v mm/h: MP1000 a Corner (l/h = K * r^2 * výseč/360)
SPAD = lambda q: np.where(q <= 1, 1 - .8 * q, 0)                  # podíl srážky podle vzdálenosti (1 = konec dostřiku)
b = base64.b64decode(json.load(open("../modely/oslun_zahrady.json"))["b"]); nx, nz = struct.unpack("<HH", b[:4]); N = nx * nz
Y = np.frombuffer(b[4:4 + 2 * N], "<u2").reshape(nx, nz) / 100. - 5; C = np.frombuffer(b[4 + 2 * N:4 + 3 * N], np.uint8).reshape(nx, nz)
SUN = np.stack([np.frombuffer(b[4 + (3 + k) * N:4 + (4 + k) * N], np.uint8).reshape(nx, nz) for k in range(6)]).mean(0) / 10
X0, Z0, S = .1, 8.75, .2
yat = lambda x, z: round(float(ndimage.map_coordinates(Y, [[(x - X0) / S], [(z - Z0) / S]], order=1, mode="nearest")[0]), 3)
def plochy(kod, amin):                                            # hladké obrysy ploch jednoho druhu
    f = ndimage.gaussian_filter(np.pad((C == kod).astype(float), 1), .7); cs = plt.contour(f.T, [.5]).allsegs[0]; P = None
    for s in cs:
        if len(s) < 5: continue
        g = shapely.Polygon((s - 1) * S + [X0, Z0]).buffer(0); P = g if P is None else P.symmetric_difference(g)
    return sorted([g.simplify(.02) for g in getattr(P, "geoms", [P]) if g.area > amin], key=lambda g: g.centroid.y)
def slunce(g):
    i, j = np.nonzero(shapely.contains_xy(g, *np.meshgrid(X0 + S * np.arange(nx), Z0 + S * np.arange(nz), indexing="ij"))); return round(float(SUN[i, j].mean()), 1)
Z = dict(v=2, travniky=[], zahony=[], okruhy=[])
# ---------- postřikovače ----------
KROK = .15
RYCHLE = "hadice" in sys.argv                                  # jen přepočet hadic a potrubí, trysky zůstanou z minula
if RYCHLE: Z["travniky"] = json.load(open("../modely/zavlaha.json"))["travniky"]
for g in [] if RYCHLE else plochy(0, 5):
    xa, za, xb, zb = g.bounds; ax, az = np.arange(xa - 3, xb + 3, KROK), np.arange(za - 3, zb + 3, KROK); q = np.stack(np.meshgrid(ax, az, indexing="ij"), -1).reshape(-1, 2); uv = shapely.contains_xy(g, q[:, 0], q[:, 1])
    ii, jj = np.round((q[:, 0] - X0) / S).astype(int), np.round((q[:, 1] - Z0) / S).astype(int); ven = (ii < 0) | (ii >= nx) | (jj >= nz) | (jj < 0)
    kod = np.where(ven, 9, C[np.clip(ii, 0, nx - 1), np.clip(jj, 0, nz - 1)]); W = np.select([uv, kod == 2, kod == 1, kod == 3], [0, .5, 1.1, 3.], .9)   # kam voda nemá: záhonu trocha nevadí, ohniště má zůstat suché
    ob = g.buffer(-.08); ob = max(getattr(ob, "geoms", [ob]), key=lambda k: k.area).exterior; K, M, V2 = [], [], []
    for s in np.arange(0, ob.length, .25):
        p = np.array(ob.interpolate(s).coords[0]); d = q - p; r = np.maximum(np.hypot(*d.T), .05); a = np.degrees(np.arctan2(d[:, 1], d[:, 0])) % 360
        n0 = np.histogram(a[uv & (r < 1.3) & (r > .2)], 72, (0, 360))[0] > 0                       # směry, kterými od hlavice leží trávník
        D = np.concatenate([n0, n0]); best = (0, 0); st = None
        for k, v in enumerate(D):
            if v and st is None: st = k
            if (not v or k == 143) and st is not None: best = max(best, (k - st, st)); st = None
        w0, s0 = min(best[0], 72) * 5, best[1] * 5
        for ub in (0, 15, 30, 45, 60):
            for vl in ((0,) if ub == 0 else (0, ub // 2 // 5 * 5, ub)):                            # výseč se dá zúžit z obou stran
                w, st = w0 - ub, (s0 + vl) % 360
                if w < 45 or w > 270: continue
                KK = KH if w >= 90 else KC
                for R in (2.5, 3., 3.5, 4., 4.5):
                    m = SPAD(r / R) * ((a - st) % 360 <= w); m[r < .3] = m[(r >= .3) & (r < .5)].max(initial=0); K.append((p, R, st, w)); V2.append(((r <= R) & ((a - st) % 360 <= w))[uv]); M.append(m * (KK * R * R * w / 360 / max(m.sum() * KROK ** 2, 1e-6)))
    M = np.array(M, np.float32); V2 = np.array(V2, np.float32); Mu, Mv = M[:, uv], M[:, ~uv] @ W[~uv]; Q = np.array([(KH if k[3] >= 90 else KC) * k[1] ** 2 * k[3] / 360 for k in K]); P = np.array([k[0] for k in K]); sel = []; CIL = 11.; nu = uv.sum()
    def cena(cu, mv, qs, n, cv): return ((np.clip(2 - cv, 0, None) ** 2).sum(-1) * 14) / nu + ((np.clip(CIL - cu, 0, None) ** 2).sum(-1) * 3.4 + (np.clip(cu - CIL * 1.25, 0, None) ** 2).sum(-1) * .5) / nu + mv * 1.5 / nu + .35 * n + 3 * np.clip(qs / 60 - 10.5, 0, None)
    akt = 1e9
    for _ in range(120):                                          # přidávání, ubírání a výměna hlavic, dokud se rozmístění zlepšuje
        mv = []; cu = Mu[sel].sum(0) if sel else np.zeros(nu, np.float32); cv = V2[sel].sum(0) if sel else np.zeros(nu, np.float32)
        def volne(z): return np.ones(len(K), bool) if not z else (np.hypot(*(P[:, None] - P[z][None]).transpose(2, 0, 1)) > 1.3).all(1)
        c = cena(cu + Mu, Mv[sel].sum() + Mv, Q[sel].sum() + Q, len(sel) + 1, cv + V2); c[~volne(sel)] = 1e9; k = int(c.argmin()); mv.append((c[k], sel + [k]))
        for j in sel:
            zb_ = [i for i in sel if i != j]; c1 = cu - Mu[j]; v1 = cv - V2[j]; mv.append((cena(c1, Mv[zb_].sum(), Q[zb_].sum(), len(zb_), v1), zb_))
            c = cena(c1 + Mu, Mv[zb_].sum() + Mv, Q[zb_].sum() + Q, len(sel), v1 + V2); c[~volne(zb_)] = 1e9; k = int(c.argmin()); mv.append((c[k], zb_ + [k]))
        c, ns = min(mv, key=lambda t: t[0])
        if c >= akt - 1e-4: break
        sel, akt = ns, c
    cu = Mu[sel].sum(0); cv = V2[sel].sum(0); ing = g.buffer(-.35); yh = lambda p: yat(*so.nearest_points(ing, shapely.Point(p))[0].coords[0]); lq = np.sort(cu)[:nu // 4].mean(); H = sorted([dict(x=round(float(P[k][0]), 2), y=yh(P[k]), z=round(float(P[k][1]), 2), r=K[k][1], a=int(K[k][2]), w=int(K[k][3]), l=round(float(Q[k]) / 60, 2), t="MP1000-90" if 90 <= K[k][3] <= 210 else "MP1000-210" if K[k][3] > 210 else "MP Corner") for k in sel], key=lambda h: h["z"])
    # pole srážky po 0,3 m pro obarvení trávníku (setiny průměru)
    kx, kz = np.arange(xa, xb + .3, .3), np.arange(za, zb + .3, .3); pole = M[sel].sum(0).reshape(len(ax), len(az)); mp = ndimage.map_coordinates(pole, np.stack(np.meshgrid((kx - ax[0]) / KROK, (kz - az[0]) / KROK, indexing="ij")), order=1, mode="nearest")
    Z["travniky"].append(dict(plocha=round(g.area, 1), slunce=slunce(g), l_min=round(Q[sel].sum() / 60, 1), mm_h=round(float(cu.mean()), 1), min_mm=round(float(cu.min()), 1), rovn=round(float(lq / cu.mean() * 100)), hlavice=H,
        okraj=[[round(c, 2) for c in p] for p in g.simplify(.03).exterior.coords], mapa=dict(x=round(float(kx[0]), 2), z=round(float(kz[0]), 2), k=.3, n=len(kz), h=[int(v) for v in np.round(mp / cu.mean() * 100).ravel()])))
    t = Z["travniky"][-1]; print("trávník", t["plocha"], "m2, hlavic", len(H), "l/min", t["l_min"], "mm/h", t["mm_h"], "nejméně", t["min_mm"], "rovnoměrnost", t["rovn"], "%, pod polovinou průměru", round(float((cu < cu.mean() / 2).mean() * 100), 1), "%, jen jedna hlavice", round(float((cv < 2).mean() * 100)), "%, mimo", round(float(M[sel][:, ~uv].sum() / M[sel].sum() * 100)), "%")
    for h in H: print("   ", h)
# ---------- kapkové hadice ----------
def cesta(g, A, B):                                               # nejkratší cesta uvnitř plochy: mřížka 10 cm, potom napnutí
    G = g.buffer(.03); ok = lambda a, b: G.covers(shapely.LineString([a, b]))
    if np.hypot(A[0] - B[0], A[1] - B[1]) < .02: return [A, B]
    if ok(A, B): return [A, B]
    xa, za, xb, zb = G.bounds; h = .1; gx, gz = np.arange(xa, xb + h, h), np.arange(za, zb + h, h); M_ = shapely.contains_xy(G, *np.meshgrid(gx, gz, indexing="ij"))
    uz = lambda p: min(((gx[i] - p[0]) ** 2 + (gz[j] - p[1]) ** 2, i, j) for i in range(max(0, int((p[0] - xa) / h) - 4), min(len(gx), int((p[0] - xa) / h) + 5)) for j in range(max(0, int((p[1] - za) / h) - 4), min(len(gz), int((p[1] - za) / h) + 5)) if M_[i, j])[1:]
    a, c = uz(A), uz(B); D, F, H_ = {a: 0}, {}, [(0, a)]
    while H_:
        d, u = heapq.heappop(H_)
        if u == c: break
        if d > D[u]: continue
        for di in (-1, 0, 1):
            for dj in (-1, 0, 1):
                v = (u[0] + di, u[1] + dj)
                if (di or dj) and 0 <= v[0] < len(gx) and 0 <= v[1] < len(gz) and M_[v] and d + np.hypot(di, dj) < D.get(v, 1e9): D[v] = d + np.hypot(di, dj); F[v] = u; heapq.heappush(H_, (D[v], v))
    P_ = [c]
    while P_[-1] != a: P_.append(F[P_[-1]])
    P_ = [A] + [(gx[i], gz[j]) for i, j in P_[::-1]] + [B]; O = [A]; i = 0
    while i < len(P_) - 1:
        k = next(k for k in range(len(P_) - 1, i, -1) if k == i + 1 or ok(P_[i], P_[k])); O.append(P_[k]); i = k
    return O
def podel(g, A, B):                                               # spojka podél okraje plochy, aby voda došla i do zubů mezi řadami
    r = g.exterior; a, b_ = r.project(shapely.Point(A)), r.project(shapely.Point(B)); L_ = r.length; f = (b_ - a) % L_
    def usek(s0, d): return [tuple(r.interpolate((s0 + d * k / 12) % L_).coords[0]) for k in range(13)]
    return [A] + (usek(a, f) if f < L_ - f else usek(a, f - L_)) + [B] if min(f, L_ - f) < 2.2 * np.hypot(A[0] - B[0], A[1] - B[1]) + 1.2 else None
def rady(g, smer):                                                # rovnoběžné řady přes jednu zónu
    x0, z0, x1, z1 = g.bounds; a, b_ = (x0, x1) if smer == "z" else (z0, z1); n = max(int(np.ceil((b_ - a) / ROZ - .15)), 1); R_ = []
    for k in range(n + 1):
        t = a + .01 + (b_ - a - .02) * k / n; l = g.intersection(shapely.LineString([(t, z0 - 1), (t, z1 + 1)] if smer == "z" else [(x0 - 1, t), (x1 + 1, t)])); l = [q for q in getattr(l, "geoms", [l]) if q.geom_type == "LineString" and q.length > .25]
        if l: q = max(l, key=lambda q: q.length); c = sorted(q.coords, key=lambda p: p[1] if smer == "z" else p[0]); R_.append((c[0], c[-1]))
    return R_
def jizda(g, zony, start):                                        # jeden kus hadice přes zóny v daném pořadí; v každé zóně nejkratší navázání
    start = so.nearest_points(g, shapely.Point(start))[0].coords[0]; st = [([start], 0.)]
    for (box, smer) in zony:
        zg = g.intersection(shapely.box(*box)); zg = max(getattr(zg, "geoms", [zg]), key=lambda k: k.area); R_ = rady(zg, smer); no = []
        for body, L_ in st:
            for ob in (0, 1):
                for sm in (0, 1):
                    T, d = list(body), L_
                    for k, r in enumerate(R_[::-1] if ob else R_):
                        r = r if (k + sm) % 2 == 0 else r[::-1]; p = (podel(zg, T[-1], r[0]) if k else None) or cesta(g, T[-1], r[0]); T += p[1:] + [r[1]]
                    no.append((T, shapely.LineString(T).length))
        st = sorted(no, key=lambda t: t[1])[:3]
    return shapely.LineString(st[0][0]).simplify(.02)
def zaobli(P_, r=.22):                                              # ohyby hadice poloměrem asi 20 cm
    P_ = [np.array(p) for p in P_]; O = [P_[0]]
    for a, b_, c in zip(P_, P_[1:], P_[2:]):
        u, v = a - b_, c - b_; lu, lv = np.hypot(*u), np.hypot(*v)
        if lu < .03 or lv < .03 or np.dot(u, v) / lu / lv < -.985: O.append(b_); continue
        p, q = b_ + u / lu * min(r, lu / 2), b_ + v / lv * min(r, lv / 2); O += [p * (1 - t) ** 2 + 2 * b_ * t * (1 - t) + q * t * t for t in (0, .33, .67, 1)]
    return shapely.LineString(O + [P_[-1]])
GH = np.load("garden_H.npy"); GH = np.where(np.isfinite(GH), GH, -9); GH = ndimage.maximum_filter(GH, 3)   # skutečný povrch modelu po 8 cm (z modelu = z + 0,30)
def ypo(x, z):
    j, i = int(round((x - .1) / .08)), int(round((z + .3 - 9.05) / .08)); y = yat(x, z)
    if 0 <= i < GH.shape[0] and 0 <= j < GH.shape[1] and abs(GH[i, j] - y) < .35: y = max(y, float(GH[i, j]))
    return round(y, 3)
def bod3(l, dz=.25): return [[round(x, 2), ypo(x, z), round(z, 2)] for x, z in shapely.segmentize(l.simplify(.004), dz).coords]
ZDROJ, SACHTA = (5.9, 9.72), (4.95, 10.30)                         # přívod podle předávacího dokumentu: nad horní hranou zpevněné plochy u domu; šachta s ventily stranou od kanalizační šachty (5,60; 10,23), kterou zaměřil majitel (#254)
ZAH = plochy(2, 1.5); JZ = [g.buffer(-OKR) for g in ZAH]; JZ = [max(getattr(g, "geoms", [g]), key=lambda k: k.area) for g in JZ]
# okruh, hadice, záhon, místo napojení, zóny v pořadí, jak se hadice pokládá: ((x0, z0, x1, z1), směr řad)
HADICE = [("K1", "1", 0, (5.4, 10.9), [((0, 8, 9, 14.6), "z")]),
          ("K1", "2", 0, (2.9, 22.2), [((0, 14.6, 1.9, 19.6), "z"), ((0, 19.6, 4, 24.6), "z")]),
          ("K2", "3", 0, (2.0, 25.0), [((0, 24.6, 4, 41.5), "z")]),
          ("K3", "4", 1, (5.4, 21.0), [((4, 15.4, 9, 25.0), "z"), ((7, 9, 9, 15.4), "z")]),
          ("K3", "5", 1, (5.7, 21.6), [((7, 25.0, 9, 31.0), "z"), ((3, 31.0, 9, 35.2), "x"), ((7, 35.2, 9, 38.9), "z"), ((2, 38.9, 9, 41.5), "x")])]
HL = {}
for ok_, jm, zi, start, zony in HADICE:
    l = zaobli(jizda(JZ[zi], zony, start).coords); HL.setdefault(ok_, []).append(dict(j=jm, zahon=zi, l=l)); print("hadice", jm, round(l.length, 1), "m", round(l.length * KRIZ / 60, 1), "l/min")
for i, g in enumerate(ZAH):
    U = so.unary_union([h["l"] for o in HL.values() for h in o if h["zahon"] == i]); print("záhon", i, round(g.area, 1), "m2, dál než 38 cm od hadice", round(g.difference(U.buffer(.38)).area, 1), "m2")
# ---------- výkop a potrubí ----------
T = []
for j in range(int((10.6 - Z0) / S), int((41.4 - Z0) / S)):        # hlavní výkop podél severní hrany chodníku od domu
    i = np.nonzero(C[:, j] == 1)[0]; T.append((X0 + S * i.min() - .15, Z0 + S * j))
T = np.array(T); T[:, 0] = ndimage.gaussian_filter1d(ndimage.median_filter(T[:, 0], 7), 2); T = shapely.LineString(np.vstack([[SACHTA], T])).simplify(.04)
PRECH = (3.45, 21.75), (5.35, 22.05)                               # chránička pod dřevěným přechodem mezi trávníky
def po_vykopu(cil, pres=False):                                    # od šachty výkopem k cíli, případně chráničkou na druhou stranu chodníku
    s = T.project(shapely.Point(PRECH[0] if pres else cil)); L_ = [p for p in T.coords if T.project(shapely.Point(p)) < s - .05] + [T.interpolate(s).coords[0]]; return L_ + ([PRECH[1]] if pres else []) + [cil]
def trysky_trubka(t, od):                                          # odbočka podél okraje trávníku přes všechny hlavice, bez nejdelší mezery
    r = shapely.LineString(t["okraj"]); L_ = r.length; q = np.sort([r.project(shapely.Point(h["x"], h["z"])) for h in t["hlavice"]]); m = np.append(np.diff(q), q[0] + L_ - q[-1]); k = int(m.argmax()); q = np.concatenate([q[k + 1:], q[:k + 1] + L_]); B = [r.interpolate(s % L_).coords[0] for s in np.unique(np.concatenate([np.arange(q[0], q[-1], .3), q]))]
    e = shapely.LineString(B); s = e.project(shapely.Point(od)); return e, e.interpolate(s).coords[0]
tlak = lambda q: 5.2 - (5.2 - .85) * (q / 16.7) ** 2                # bar v místě kohoutu při odběru q l/min (měření majitele)
def ztrata(q, m, d):                                               # bar v hladké trubce o světlosti d mm
    v = q / 6e4 / (np.pi * (d / 1000) ** 2 / 4); Re = v * d / 1000 / 1.1e-6; return .316 / Re ** .25 * m / (d / 1000) * 998 * v * v / 2e5
def okruh(jm, druh, q, vetve, yk, potreba, **k):
    m = max(shapely.LineString(v).length for v in vetve); h = (yk - yat(*SACHTA)) * .098; o = dict(j=jm, druh=druh, l_min=round(q, 1), trubky=[bod3(shapely.LineString(v)) for v in vetve], m=round(float(so.unary_union([shapely.LineString(v) for v in vetve]).length)), tlak=round(tlak(q), 1),
        zbyde=round(tlak(q) - .3 - h - 1.15 * ztrata(q, m, 20.4), 1), zbyde20=round(tlak(q) - .3 - h - 1.15 * ztrata(q, m, 13.2), 1), potreba=potreba, **k)   # 0,3 bar ventil, 15 % tvarovky
    Z["okruhy"].append(o); print("okruh", jm, {a: b_ for a, b_ in o.items() if a not in ("trubky", "hadice")})
for i, t in enumerate(Z["travniky"]):
    V = []; e, p = trysky_trubka(t, (5.6, 11.6) if i == 0 else PRECH[1] if i == 1 else T.coords[-1]); V = [po_vykopu(p, i == 1), list(e.coords)]
    okruh(f"T{i + 1}", "travnik", sum(h["l"] for h in t["hlavice"]), V, max(h["y"] for h in t["hlavice"]), 2.8, i=i)
for i, t in enumerate(Z["travniky"]):
    for k, h in enumerate(t["hlavice"]): h["id"] = "ABC"[i] + str(k + 1)
for ok_, H_ in HL.items():
    zi = H_[0]["zahon"]; q = sum(h["l"].length for h in H_) * KRIZ / 60; V = [po_vykopu(h["l"].coords[0], zi == 1) for h in H_]
    okruh(ok_, "zahon", q, V, 2.3, 1.5, hadice=[dict(j=h["j"], m=round(h["l"].length), l=[[.37, *p[1:]] if p[0] < .37 and 9.25 < p[-1] < 9.95 else p for p in bod3(h["l"])]) for h in H_])     # u č. 117 obejde betonový sloup (#224)
for i, g in enumerate(ZAH):
    d = sum(h["l"].length for o in HL.values() for h in o if h["zahon"] == i); Z["zahony"].append(dict(plocha=round(g.area, 1), slunce=slunce(g), delka=round(d), l_min=round(d * KRIZ / 60, 1), mm_h=round(d * KRIZ / g.area, 1), okruhy=[k for k, o in HL.items() if o[0]["zahon"] == i]))
Z["trasa"] = bod3(T, .6); Z["prechod"] = [[round(x, 2), yat(x, z), round(z, 2)] for x, z in PRECH]; Z["zdroj"] = [ZDROJ[0], yat(*SACHTA), ZDROJ[1]]; Z["sachta"] = [SACHTA[0], yat(*SACHTA), SACHTA[1]]
Z.pop("obr", 0); Z["seznam"] = dict(hlavice={k: sum(h["t"] == k for t in Z["travniky"] for h in t["hlavice"]) for k in sorted({h["t"] for t in Z["travniky"] for h in t["hlavice"]})}, hadice=sum(h["m"] for o in Z["okruhy"] for h in o.get("hadice", [])), trubka=sum(o["m"] for o in Z["okruhy"]), ventily=len(Z["okruhy"]), vykop=round(T.length + shapely.LineString(PRECH).length))
print(Z["seznam"]); json.dump(Z, open("../modely/zavlaha.json", "w"), ensure_ascii=False, separators=(",", ":"))
# ---------- plán a tabulky do dokumentace ----------
VX, VY = (lambda z: 41.1 - z), (lambda x: 8.4 - x)                # souřadnice půdorysu: počátek vlevo dole, x doprava k domu, y nahoru k severnímu plotu
from matplotlib.patches import Wedge, Polygon as MP
PL = {k: plochy(k, .5) for k in (2, 1, 3, 0)}; plt.close("all"); plt.rcParams["svg.fonttype"] = "none"; plt.rcParams["font.family"] = "sans-serif"; f, ax_ = plt.subplots(2, 1, figsize=(23.4, 12.6)); FT = ["#0a84ff", "#00a3a3", "#5e5ce6"]; FK = dict(K1="#d77a00", K2="#1f9d3a", K3="#c2185b"); FO = dict(zip(["T1", "T2", "T3"], FT)) | FK   # barvy jako v prohlížeči, tmavší kvůli papíru
barva = {0: "#dcefd2", 1: "#e6e6e6", 2: "#efe3d3", 3: "#f3e9c8"}
for k, a in enumerate(ax_):
    for kod in PL:
        for g in PL[kod]: a.add_patch(MP([(VX(z), VY(x)) for x, z in g.exterior.coords], fc=barva[kod], ec="#8a8a8a", lw=.6))
    a.set_aspect("equal"); a.set_xlim(-9.2, 32.6); a.set_ylim(-.6, 9.4); a.set_xticks(range(-9, 33)); a.set_yticks(range(0, 10)); a.grid(alpha=.25, lw=.5); a.tick_params(labelsize=8)
    a.plot(VX(ZDROJ[1]), VY(ZDROJ[0]), "s", color="#d00", ms=9); a.text(VX(ZDROJ[1]) + .25, VY(ZDROJ[0]) - .1, "přívod", fontsize=9, color="#d00"); a.plot(VX(SACHTA[1]), VY(SACHTA[0]), "s", color="#d00", mfc="w", ms=11); a.text(VX(SACHTA[1]) - .1, VY(SACHTA[0]) + .3, "ventily", fontsize=9, color="#d00")
A, B = ax_; A.set_title("Trávníky: postřikovače, dostřik a potrubí", loc="left", fontsize=15); B.set_title("Záhony: kapkové hadice, každá je jeden kus od tečky po křížek", loc="left", fontsize=15)
for o in Z["okruhy"]:
    a = A if o["druh"] == "travnik" else B; c = FO[o["j"]]; po = (list(FO).index(o["j"]) - 1) * .05
    for t in o["trubky"]: a.plot([VX(p[2]) for p in t], [VY(p[0]) + po for p in t], color=c, lw=1.6, ls="--")
    for h in Z["travniky"][o["i"]]["hlavice"] if o["druh"] == "travnik" else []:
        x, y = VX(h["z"]), VY(h["x"]); a.add_patch(Wedge((x, y), h["r"], 270 - h["a"] - h["w"], 270 - h["a"], fc=c, alpha=.07)); a.add_patch(Wedge((x, y), h["r"], 270 - h["a"] - h["w"], 270 - h["a"], fill=False, ec=c, lw=.8)); a.plot(x, y, "o", color=c, ms=6); a.text(x + .1, y + .12, h["id"], fontsize=10, weight="bold", color=c)
    for h in o.get("hadice", []):
        p = np.array([(VX(q[2]), VY(q[0])) for q in h["l"]]); a.plot(*p.T, color=c, lw=2); a.plot(*p[0], "o", color=c, ms=9); a.plot(*p[-1], "x", color=c, ms=10, mew=3); a.text(p[0][0] + .15, p[0][1] + (.55 if h["j"] == "4" else .2), "hadice " + h["j"], fontsize=11, weight="bold", color=c, bbox=dict(fc="w", ec="none", alpha=.8, pad=1))
        l = shapely.LineString(p)
        for s_ in np.arange(3, l.length, 6): u, v = l.interpolate(s_).coords[0], l.interpolate(s_ + .25).coords[0]; a.annotate("", v, u, arrowprops=dict(arrowstyle="-|>", color=c, lw=0, mutation_scale=16))
plt.tight_layout(); plt.savefig("../dokumentace/zavlaha-plan.pdf"); cz = lambda v, n=1: f"{v:.{n}f}".replace(".", ",")
D = ["# Závlaha: tabulky k plánu", "", "Generuje `zdroje/scripts/zavlaha.py`, ručně neupravovat. Plán na tisk: [zavlaha-plan.pdf](zavlaha-plan.pdf).", "Je to návrh. Před nákupem ho nech zkontrolovat a změř tlak při průtoku asi 10 l/min.", "", "Souřadnice jsou v metrech jako v půdorysu: počátek vlevo dole, x doprava k domu, y nahoru k severnímu plotu. Přesnost je asi 0,2 m, záporné x leží za pergolou.", "",
     "## Okruhy", "", "| Okruh | Co zalévá | Průtok l/min | Tlak na kohoutu | Zbyde na konci, trubka 25 mm | Zbyde, PPR 20 | Potřeba |", "|---|---|---|---|---|---|---|"]
D += [f"| {o['j']} | {'trávník ' + str(o['i'] + 1) if o['druh'] == 'travnik' else 'hadice ' + ' a '.join(h['j'] for h in o['hadice'])} | {cz(o['l_min'])} | {cz(o['tlak'])} bar | {cz(o['zbyde'])} bar | {cz(o['zbyde20'])} bar | {cz(o['potreba'])} bar |" for o in Z["okruhy"]]
D += ["", "## Postřikovače", "", "Tělo Hunter PRS40 (regulace 2,8 bar). Směr je střed výseče: 0° doprava k domu, 90° nahoru.", "", "| Označení | x | y | Tryska | Dostřik m | Výseč | Směr | Průtok l/min |", "|---|---|---|---|---|---|---|---|"]
D += [f"| {h['id']} | {cz(VX(h['z']))} | {cz(VY(h['x']))} | {h['t']} | {cz(h['r'])} | {h['w']}° | {round(270 - h['a'] - h['w'] / 2) % 360}° | {cz(h['l'])} |" for t in Z["travniky"] for h in t["hlavice"]]
D += ["", "## Kapkové hadice", "", f"Hadice 16 mm s vyrovnáním tlaku, kapkovač 1,6 l/h po 33 cm, řady po 50 cm, {int(OKR * 100)} cm od okraje. Za ventil patří filtr a regulátor tlaku, na konec proplachovací zátka.", "", "| Hadice | Okruh | Délka m | Začátek x; y | Konec x; y |", "|---|---|---|---|---|"]
D += [f"| {h['j']} | {o['j']} | {h['m']} | {cz(VX(h['l'][0][2]))}; {cz(VY(h['l'][0][0]))} | {cz(VX(h['l'][-1][2]))}; {cz(VY(h['l'][-1][0]))} |" for o in Z["okruhy"] for h in o.get("hadice", [])]
q = Z["seznam"]; D += ["", "## Materiál", "", "Čisté délky podle plánu, k nim připočti asi 10 %.", "", f"- {sum(q['hlavice'].values())} těl PRS40 a trysky " + ", ".join(f"{v}× {k}" for k, v in q["hlavice"].items()), f"- {q['hadice']} m kapkové hadice a {len(HADICE)} koncovek", f"- {q['trubka']} m trubky 25 mm k okruhům, {q['vykop']} m hlavního výkopu", f"- {q['ventily']} ventilů, z toho 3 s filtrem a regulátorem tlaku", "- chránička DN 63 pod chodníkem v místě dřevěného přechodu", "- ochrana pitné vody proti zpětnému průtoku, typ určí instalatér nebo vodárna", "",
      "## Z čeho se počítalo", "", "- Přívod: 5,2 bar bez odběru, asi 0,85 bar při 16,7 l/min (měření majitele). Tlak mezi tím je odhad.", "- Trysky při 2,8 bar: MP1000 180° 1,59 l/min, 210° 1,86 l/min, dostřik 4,1 m (tabulky Hunter).", "- Úbytek vody k okraji dostřiku, ztráta ventilu 0,3 bar a 15 % na tvarovky jsou předpoklady.", ""]
open("../dokumentace/ZAVLAHA.md", "w").write("\n".join(D))
