"""Návrh závlahy zahrady (hlášení #132): postřikovače na trávníky, kapkové hadice do záhonů. Výstup modely/zavlaha.json.
Trávník: rotační trysky s dostřikem 2,5-4,5 m a srážkou asi 10 mm/h (průtok 10*r^2*výseč/360 l/h), hlavice na okraji, každé místo má zasáhnout víc hlavic.
Záhony: hadice 16 mm s kapkovačem 1,6 l/h po 33 cm, řady po 40 cm rovnoběžně s okrajem. Spouští se z adresáře zdroje/."""
import json, base64, struct, numpy as np, shapely, shapely.ops as so
from scipy import ndimage
from matplotlib import pyplot as plt
KRIZ = 1.6 / .33                                                  # l/h na metr hadice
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
Z = dict(v=1, travniky=[], zahony=[])
for g in plochy(0, 5):
    xa, za, xb, zb = g.bounds; q = np.stack(np.meshgrid(np.arange(xa - 3, xb + 3, .15), np.arange(za - 3, zb + 3, .15), indexing="ij"), -1).reshape(-1, 2); uv = shapely.contains_xy(g, q[:, 0], q[:, 1])
    ob = g.buffer(-.08); ob = max(getattr(ob, "geoms", [ob]), key=lambda k: k.area).exterior; K = []
    for s in np.arange(0, ob.length, .3):
        p = np.array(ob.interpolate(s).coords[0]); d = q - p; r = np.hypot(*d.T); a = np.degrees(np.arctan2(d[:, 1], d[:, 0])) % 360
        n0 = np.histogram(a[uv & (r < 1.2) & (r > .2)], 72, (0, 360))[0] > 0                       # směry, kterými od hlavice leží trávník
        if n0.sum() < 8: continue
        D = np.concatenate([n0, n0]); best = (0, 0); st = None
        for k, v in enumerate(D):
            if v and st is None: st = k
            if (not v or k == 143) and st is not None: best = max(best, (k - st, st)); st = None
        w, st = min(best[0], 72) * 5, best[1] * 5 % 360
        if w < 45: continue
        for R in (2.5, 3., 3.5, 4., 4.5): K.append((p, R, st, w, (r <= R) & ((a - st) % 360 <= w)))
    cov = np.zeros(len(q)); sel = []; M = np.array([k[4] for k in K]); cil = 2.6
    def cena(c): return float((np.clip(cil - c[uv], 0, None) ** 2).sum() + .25 * (np.clip(c[uv] - 4, 0, None) ** 2).sum() + .9 * c[~uv].sum())
    akt = cena(cov); pen = 55
    for _ in range(60):                                           # přidávání, ubírání a výměna, dokud se rozmístění zlepšuje
        mv = []
        for k in range(len(K)):
            if any(np.hypot(*(K[k][0] - K[j][0])) < 1.2 for j in sel): continue
            mv.append((cena(cov + M[k]) + pen * (len(sel) + 1), sel + [k]))
        for j in sel:
            zb_ = [i for i in sel if i != j]; c1 = cov - M[j]; mv.append((cena(c1) + pen * len(zb_), zb_))
            for k in range(0, len(K)):
                if np.hypot(*(K[k][0] - K[j][0])) < 1. and k != j and not any(np.hypot(*(K[k][0] - K[i][0])) < 1.2 for i in zb_): mv.append((cena(c1 + M[k]) + pen * len(zb_), zb_ + [k]))
        c, ns = min(mv, key=lambda t: t[0])
        if c >= akt + pen * len(sel) - .5: break
        sel = ns; cov = M[sel].sum(0).astype(float); akt = cena(cov)
    H = [dict(x=round(float(K[k][0][0]), 2), y=yat(*K[k][0]), z=round(float(K[k][0][1]), 2), r=K[k][1], a=int(K[k][2]), w=int(K[k][3])) for k in sel]
    Q = sum(10 * h["r"] ** 2 * h["w"] / 360 for h in H); sr = Q * M[sel][:, uv].sum() / M[sel].sum() / g.area
    Z["travniky"].append(dict(plocha=round(g.area, 1), slunce=slunce(g), l_min=round(Q / 60, 1), mm_h=round(sr, 1), hlavice=H, okraj=[[round(c, 2) for c in p] for p in g.simplify(.03).exterior.coords]))
    print("trávník", round(g.area, 1), "m2, hlavic", len(H), [h["r"] for h in H], "l/min", round(Q / 60, 1), "mm/h", round(sr, 1), "bez vody", round(float((cov[uv] < 1).mean() * 100), 1), "%, jen jedna", round(float((cov[uv] == 1).mean() * 100), 1), "%, mimo", round(float(M[sel][:, ~uv].sum() / M[sel].sum() * 100)), "%")
for g in plochy(2, 1.5):
    L = []; r = .2
    while True:
        k = g.buffer(-r)
        if k.is_empty: break
        for p in getattr(k, "geoms", [k]):
            for l in [p.exterior, *p.interiors]:
                if l.length < 1.2: continue
                l = l.simplify(.03); L.append(l)
        r += .4
    delka = sum(l.length for l in L); Z["zahony"].append(dict(plocha=round(g.area, 1), slunce=slunce(g), delka=round(delka), l_min=round(delka * KRIZ / 60, 1), mm_h=round(delka * KRIZ / g.area, 1), hadice=[[[round(x, 2), yat(x, z), round(z, 2)] for x, z in shapely.segmentize(l, .5).coords] for l in L]))
    print("záhon", round(g.area, 1), "m2 z", [round(v, 1) for v in g.bounds], "hadice", round(delka), "m", Z["zahony"][-1]["l_min"], "l/min", Z["zahony"][-1]["mm_h"], "mm/h")
# hlavní trasa: výkop podél severní hrany chodníku od domu
T = []
for j in range(int((10.6 - Z0) / S), int((41.4 - Z0) / S)):
    i = np.nonzero(C[:, j] == 1)[0]; T.append((X0 + S * i.min() - .15, Z0 + S * j))
T = np.array(T); T[:, 0] = ndimage.gaussian_filter1d(ndimage.median_filter(T[:, 0], 7), 2); T = np.vstack([T, [T[-1, 0], 45.6]])
Z["trasa"] = [[round(x, 2), yat(x, z), round(z, 2)] for x, z in shapely.LineString(T).simplify(.04).segmentize(.6).coords]
json.dump(Z, open("../modely/zavlaha.json", "w"), ensure_ascii=False, separators=(",", ":"))
