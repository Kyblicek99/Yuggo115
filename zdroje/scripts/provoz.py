"""Kudy jezdí auta a chodí lidé v okolí: síť tras z os ulic a os chodníků (data města Brna) s výškami podle modelu.
Spouští se z adresáře zdroje/ po build_v4.py a povrchy.py, píše ../modely/provoz.json.
Silnice: uzly a úseky, každý bod má levou a pravou polohu jízdního pruhu (vpravo se jezdí, šířka po odečtení zaparkovaných aut).
Chodníky: uzly a úseky podle os chodníků, mezi protějšími chodníky přechody (p = 1) u křižovatek."""
import json, pickle, numpy as np, shapely, trimesh, trimesh.ray.ray_pyembree as rp
from shapely.ops import unary_union, linemerge
from shapely.geometry import LineString, Point, MultiLineString
R = 230.
NE = np.array([-596894.48, -1158860.55]); SE = np.array([-596895.22, -1158868.81]); u = (SE - NE) / np.linalg.norm(SE - NE); v = np.array([u[1], -u[0]]); M = (NE + SE) / 2
def xz(P): d = np.asarray(P, float)[:, :2] - M; return np.c_[4.300 + d @ u, -.300 + d @ v]
D = json.load(open("geodata/vektory.json")); pl = pickle.load(open("viz/povrchy.pkl", "rb"))["plochy"]
T = lambda g: shapely.transform(g, lambda P: xz(P))
voz = T(pl["vozovka"]); cho = T(unary_union([pl["chodnik"]] + [pl[k] for k in ("t_dlazba", "t_mlat", "t_asfalt", "mlat") if k in pl]))
# ---- výšky: jen zem, bez stromů, domů a aut ----
s = trimesh.load("viz/context_v4.glb"); Z = [g for n, g in s.geometry.items() if n.startswith(("teren_near", "teren_far", "ulice", "teren_obr"))]
A = trimesh.util.concatenate([trimesh.Trimesh(g.vertices, g.faces, process=False) for g in Z]); I = rp.RayMeshIntersector(A)
def vys(P):
    P = np.asarray(P, float).reshape(-1, 2); h = np.full(len(P), np.nan); loc, r, _ = I.intersects_location(np.c_[P[:, 0], np.full(len(P), 60.), P[:, 1]], np.tile([0, -1., 0], (len(P), 1)), multiple_hits=False); h[r] = loc[:, 1]; return h
parks = [shapely.box(*(lambda b: (b[0][0], b[0][2], b[1][0], b[1][2]))(c.bounds)) for n, g in s.geometry.items() if "parkauto_lak" in n for c in g.split(only_watertight=False) if np.ptp(c.vertices[:, 0]) > .8]
parks += [shapely.affinity.rotate(shapely.box(q[1] - 2.2, q[3] - .9, q[1] + 2.2, q[3] + .9), -np.degrees(q[6]), origin=(q[1], q[3])) for q in json.load(open("../modely/auta_dal.json"))]
auta = unary_union(parks).buffer(.25); volno = voz.difference(auta); shapely.prepare(volno); print("zaparkovaná auta", len(parks), "vozovka", round(voz.area), "volná", round(volno.area))
# ---- co je v blízkém okolí skutečně na zemi: nejvyšší povrch do 1,5 m nad terénem, krok 10 cm ----
from scipy import ndimage
K0, KR, KN = -84., .1, 1780; gx = K0 + (np.arange(KN) + .5) * KR; XX, ZZ = np.meshgrid(gx, gx, indexing="ij"); XZ = np.c_[XX.ravel(), ZZ.ravel()]
def paprsky(jm, y0):
    G = [(n, g) for n, g in s.geometry.items() if jm(n) and len(g.faces)]; m = trimesh.util.concatenate([trimesh.Trimesh(g.vertices, g.faces, process=False) for _, g in G]); f = np.repeat(np.arange(len(G)), [len(g.faces) for _, g in G]); y0 = np.broadcast_to(y0, len(XZ))
    loc, ray, tri = rp.RayMeshIntersector(m).intersects_location(np.c_[XZ[:, 0], y0, XZ[:, 1]], np.tile([0, -1., 0], (len(XZ), 1)), multiple_hits=False); h = np.full(len(XZ), -99.); k = np.full(len(XZ), -1); h[ray] = loc[:, 1]; k[ray] = f[tri]; return h, k, [n for n, _ in G], m
zem, kz, jz, _ = paprsky(lambda n: n.startswith(("teren_near", "ulice", "teren_obr")), 60.)
pr, _, _, mp = paprsky(lambda n: n.startswith(("budovy_near", "veci", "plot", "budovy_okna")) and not any(q in n for q in ("poklop", "asfalt_", "chodnik_det")), zem + 1.5)
prek = (pr > zem + .12).reshape(KN, KN); H = zem.reshape(KN, KN); q = np.asarray(mp.vertices); i = ((q[:, [0, 2]] - K0) / KR).astype(int); m = ((i >= 0) & (i < KN)).all(1); i, y = i[m], q[m, 1]; y = y - H[i[:, 0], i[:, 1]]; m = (y > .15) & (y < 1.6); prek[i[m, 0], i[m, 1]] = 1      # i tenké sloupky a kmeny
for q in json.load(open("../modely/stromy.json")): prek |= np.hypot(XX - q["x"], ZZ - q["z"]) < .28
druh = lambda t: np.isin(kz, [i for i, n in enumerate(jz) if any(q in n for q in t)]).reshape(KN, KN)
mC = druh(("dlazba", "near_chodnik", "t_mlat", "t_asfalt")) & ~druh(("dlazba_dvur",)) & ~prek; mV = druh(("vozovka", "ulice_asfalt")) & ~ndimage.binary_dilation(prek, iterations=2); mC = ndimage.binary_closing(mC, iterations=2) & ~prek; mV = ndimage.binary_closing(mV, iterations=2); volC = ndimage.distance_transform_edt(mC) * KR
def _bunka(x, z): i = ((np.asarray(x) - K0) / KR).astype(int); j = ((np.asarray(z) - K0) / KR).astype(int); return i, j, (i >= 0) & (j >= 0) & (i < KN) & (j < KN)
def je(M, g, x, z): i, j, u_ = _bunka(x, z); r_ = shapely.contains_xy(g, x, z); r_[u_] = M[i[u_], j[u_]]; return r_
def mezera(x, z): i, j, u_ = _bunka(x, z); r_ = np.where(shapely.contains_xy(cho, x, z), .5, 0.); r_[u_] = volC[i[u_], j[u_]]; return r_
def sit(L, tol):
    """čáry rozdělené v místech, kde se potkávají, a spojené do úseků mezi uzly"""
    U = shapely.node(MultiLineString(L)); U = shapely.set_precision(U, tol); g = linemerge(unary_union(U)); g = list(getattr(g, "geoms", [g])); N = {}; E = []
    def uz(p): k = tuple(np.round(p, 1)); return N.setdefault(k, len(N))
    for l in g:
        c = np.array(l.coords); E.append([uz(c[0]), uz(c[-1]), l])
    return N, E
# ---- silnice ----
L = [LineString(xz(p)) for f in D["z_ulice"] if "park" not in (f["nazev"] or "") for p in f["paths"]]
L = [l.intersection(Point(0, 0).buffer(R)) for l in L]; L = [q for l in L for q in getattr(l, "geoms", [l]) if q.geom_type == "LineString" and q.length > 1]
N, E = sit(L, .05); E = [e for e in E if e[2].length > 5]; SI = []
for a, b, l in E:
    n = max(2, int(l.length / 4) + 1); t = np.linspace(0, l.length, n); P = np.array([l.interpolate(q).coords[0] for q in t]); d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); w = np.c_[-d[:, 1], d[:, 0]]      # vpravo ve směru jízdy (x vpřed, z vpravo)
    lo, hi = [], []
    for p, k in zip(P, w):
        g = np.arange(-7, 7.01, .1); ok = je(mV, volno, *(p + g[:, None] * k).T); c = len(g) // 2; j = c if ok[c] else (np.nonzero(ok)[0][np.abs(np.nonzero(ok)[0] - c).argmin()] if ok.any() else c); i0 = i1 = j
        while i0 > 0 and ok[i0 - 1]: i0 -= 1
        while i1 < len(g) - 1 and ok[i1 + 1]: i1 += 1
        lo.append(g[i0]); hi.append(g[i1])
    lo, hi = np.array(lo), np.array(hi); k = 5; f = lambda x, m: np.convolve(np.pad(m(np.lib.stride_tricks.sliding_window_view(np.pad(x, k // 2, "edge"), k), axis=1), k // 2, "edge"), np.ones(k) / k, "valid"); lo = f(lo, np.max); hi = f(hi, np.min); s_ = hi - lo; m = (lo + hi) / 2; o = np.clip(s_ / 4, .9, 1.65)
    SI.append(dict(a=a, b=b, s=round(float(np.percentile(s_, 20)), 1), l=[P + (m - o)[:, None] * w, P + (m + o)[:, None] * w]))
stu = {}
for e in SI: stu[e["a"]] = stu.get(e["a"], 0) + 1; stu[e["b"]] = stu.get(e["b"], 0) + 1
SI = [e for e in SI if e["s"] >= 4.6]; print("úseků silnic", len(SI), "šířky", sorted(e["s"] for e in SI))
# ---- chodníky ----
K = [LineString(xz(p)) for f in D["chodniky"] for p in f.get("paths", []) if len(p) > 1]; K = [l.intersection(Point(0, 0).buffer(R)) for l in K]; K = [q for l in K for q in getattr(l, "geoms", [l]) if q.geom_type == "LineString" and q.length > .3]
K = shapely.snap(MultiLineString(K), MultiLineString(K), .3); CN, CE = sit(list(K.geoms), .1)
while True:                                                       # slepé odbočky k domům pryč
    st = {}
    for a, b, l in CE: st[a] = st.get(a, 0) + 1; st[b] = st.get(b, 0) + 1
    Q = [e for e in CE if not ((st[e[0]] == 1 or st[e[1]] == 1) and e[2].length < 22)]
    if len(Q) == len(CE): break
    CE = Q
q = {}; 
for i, (a, b, l) in enumerate(CE): q.setdefault(a, []).append(i); q.setdefault(b, []).append(i)
# přechody: u každé křižovatky přes každé rameno 7 m od obrubníku
kriz = [k for k, i in N.items() if stu.get(i, 0) >= 3]; PR = []; body = []
sil = {i: k for k, i in N.items()}
for k in kriz:
    for a, b, l in E:
        if N[k] not in (a, b) or l.length < 25: continue
        t = 9.5 if a == N[k] else l.length - 9.5; p = np.array(l.interpolate(t).coords[0]); r = np.array(l.interpolate(t + .5).coords[0]) - p; r /= np.linalg.norm(r); w = np.array([-r[1], r[0]]); kon = []
        for z in (1, -1):
            x = LineString([p + w * z * 1.5, p + w * z * 15]); best = None
            for i, (_, _, c) in enumerate(CE):
                h = x.intersection(c)
                if h.is_empty: continue
                h = np.array(h.centroid.coords[0]); d = np.linalg.norm(h - p)
                if best is None or d < best[0]: best = (d, i, h)
            kon.append(best)
        if all(kon): PR.append((kon[0], kon[1]))
rez = {}
for x in PR:
    for d, i, h in x: rez.setdefault(i, []).append(CE[i][2].project(Point(h)))
CE2 = []
from shapely.ops import substring
for i, (a, b, l) in enumerate(CE):
    t = [0.] + sorted(rez.get(i, [])) + [l.length]; t = [x for j, x in enumerate(t) if j == 0 or x - t[j - 1] > .4]; t[-1] = l.length
    for x, y in zip(t[:-1], t[1:]): CE2.append((substring(l, x, y), 0))
for x in PR:
    P = [CE[i][2].interpolate(CE[i][2].project(Point(h))) for d, i, h in x]; CE2.append((LineString([P[0], P[1]]), 1))
CU = []; CH = []; OS = []
def cu(p):
    if CU:
        d = np.hypot(*(np.array(CU) - p).T); j = d.argmin()
        if d[j] < .7: return int(j)
    CU.append(tuple(p)); return len(CU) - 1
def doBlizka(p): return np.max(np.abs(np.asarray(p) - K0 - KN * KR / 2)) < KN * KR / 2 - 3
for l, p in CE2:
    c = np.array(l.coords); a, b = cu(c[0]), cu(c[-1])
    if a == b and l.length < 8: continue
    OS.append((a, b, l, p))
# uzly a osy doprostřed skutečné dlažby
g = np.array([(x, z) for x in np.arange(-2.6, 2.61, .2) for z in np.arange(-2.6, 2.61, .2)]); posun = []
for i, p in enumerate(CU):
    if doBlizka(p): Q = np.array(p) + g; h = np.minimum(mezera(*Q.T), .9) - .24 * np.hypot(*g.T); CU[i] = tuple(Q[h.argmax()]); posun.append(np.hypot(*g[h.argmax()]))
print("posun uzlů", np.round(np.percentile(posun, [50, 90, 100]), 2)); SPAT = []
for a, b, l, p in OS:
    n = max(2, int(l.length / 2.5) + 1); P = np.array([l.interpolate(t).coords[0] for t in np.linspace(0, l.length, n)])
    if p: CH.append(dict(a=a, b=b, p=p, s=.3, c=np.linspace(CU[a], CU[b], n))); continue
    d = np.gradient(P, axis=0); d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-6); w = np.c_[-d[:, 1], d[:, 0]]; o = np.arange(-3, 3.01, .1)
    if n > 2:
        C = np.array([1.1 - np.minimum(mezera(*(q + o[:, None] * k).T), 1.1) + .08 * np.abs(o) for q, k in zip(P, w)]); C[mezera(*(P[:, None] + o[None, :, None] * w[:, None]).reshape(-1, 2).T).reshape(n, -1) < .12] += 3
        T_ = .9 * np.abs(o[:, None] - o); B = np.zeros((n, len(o)), int); c = C[1].copy()
        for i in range(2, n - 1): m = c[:, None] + T_; B[i] = m.argmin(0); c = m.min(0) + C[i]
        k = c.argmin(); J = np.zeros(n)
        for i in range(n - 2, 0, -1): J[i] = o[k]; k = B[i][k]
        J[1:-1] = ndimage.gaussian_filter1d(J[1:-1], .8, mode="nearest"); P = P + J[:, None] * w
    P[0] = CU[a]; P[-1] = CU[b]; si = mezera(*P.T); near = doBlizka(P[0]) and doBlizka(P[-1])
    SPAT += [tuple(map(float, np.round(q, 1))) for q, x in zip(P, si) if x < .15 and doBlizka(q)]
    if not near:
        sj = si; si = np.full(n, .5)
        for z in np.arange(.2, 1.3, .1):
            ok = shapely.contains_xy(cho, *(P + w * z).T) & shapely.contains_xy(cho, *(P - w * z).T); si = np.where(ok & (si >= z - .11 - .35 * (z < .6)), z, si)
        si = np.where([doBlizka(q) for q in P], sj, si)
    CH.append(dict(a=a, b=b, p=p, s=round(float(np.clip(np.percentile(si, 30) - .3, .1, .9)), 2), c=P))
print("body osy mimo dlažbu", len(SPAT), SPAT[:12])
# jen souvislá síť kolem domu
import collections
ad = collections.defaultdict(list)
for i, e in enumerate(CH): ad[e["a"]].append(i); ad[e["b"]].append(i)
i0 = min(range(len(CH)), key=lambda i: np.hypot(*(CH[i]["c"] - [4.2, -6]).T).min()); vid = {i0}; fr = [i0]
while fr:
    i = fr.pop()
    for k in (CH[i]["a"], CH[i]["b"]):
        for j in ad[k]:
            if j not in vid: vid.add(j); fr.append(j)
print("úseků chodníků", len(CH), "souvislých", len(vid), "přechodů", sum(CH[i]["p"] for i in vid)); CH = [CH[i] for i in sorted(vid)]
def s_vyskou(P):
    h = vys(P)
    for d in ((.3, 0), (-.3, 0), (0, .3), (0, -.3)): h2 = vys(np.asarray(P) + d); h = np.where(np.isnan(h), h2, h)
    ok = ~np.isnan(h); h = np.interp(np.arange(len(h)), np.nonzero(ok)[0], h[ok]) if ok.any() else np.zeros(len(h))
    if len(h) > 4: h[1:-1] = ndimage.gaussian_filter1d(ndimage.median_filter(h, 3, mode="nearest"), .7, mode="nearest")[1:-1]
    return [[round(float(a), 2), round(float(y), 2), round(float(b), 2)] for (a, b), y in zip(P, h)]
O = dict(silnice=[dict(a=e["a"], b=e["b"], s=e["s"], l=s_vyskou(e["l"][0]), r=s_vyskou(e["l"][1])) for e in SI], chodniky=[dict(a=e["a"], b=e["b"], p=e["p"], s=e["s"], c=s_vyskou(e["c"])) for e in CH])
json.dump(O, open("../modely/provoz.json", "w"), separators=(",", ":")); print("provoz.json", len(json.dumps(O, separators=(",", ":"))))
if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        from PIL import Image, ImageDraw
        S = 4; W = Image.new("RGB", (int(2 * R * S),) * 2, (245, 245, 240)); d = ImageDraw.Draw(W); t = lambda P: [((p[0] + R) * S, (p[-1] + R) * S) for p in P]
        for g, c in ((voz, (205, 205, 210)), (cho, (250, 232, 180)), (auta, (240, 150, 150))):
            for q_ in getattr(g, "geoms", [g]):
                if q_.geom_type == "Polygon": d.polygon(t(q_.exterior.coords), fill=c); [d.polygon(t(h.coords), fill=(245, 245, 240)) for h in q_.interiors]
        for e in O["silnice"]: d.line(t(e["l"]), fill=(0, 120, 220), width=2); d.line(t(e["r"]), fill=(200, 0, 160), width=2)
        for e in O["chodniky"]: d.line(t(e["c"]), fill=(0, 140, 0) if not e["p"] else (230, 90, 0), width=3)
        W.save(sys.argv[1])
