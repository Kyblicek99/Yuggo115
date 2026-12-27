"""Zeleň a drobné stavby v okolí z výškového modelu: stromy 150-300 m od domu, keře v zahradách, kůlny. Spouští se po povrchy.py.
Poloha, výška a šířka jsou z rozdílu DMP - DMT (Brno, 0,25 m). Druh jen u stromů z městského pasportu, jinak listnatý/jehličnatý podle tvaru (odhad).
výstup: ../modely/zelen_dal.json (stromy, kere v souřadnicích scény), viz/kulny.pkl (obdélníky pro build_v4.py)"""
import json, pickle, numpy as np, shapely
from PIL import Image, ImageDraw
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from skimage.feature import peak_local_max
from skimage.segmentation import watershed
import dvory
LIS = cKDTree(np.array(json.load(open("geodata/odhad_okoli.json"))["listnate"]))
X0, Y1, PS, N = -597230.0, -1158535.0, .25, 2640; R = 299
g = lambda n: np.cumsum(np.load(f"geodata/{n}_025.npz")["d"].astype(np.int32), 1) / 100. + 200
DMT, DMP = g("dmt"), g("dmp"); H = nd.median_filter(DMP - DMT, 3); T = nd.gaussian_filter(DMT, 4)
NE = np.array([-596894.48, -1158860.55]); SE = np.array([-596895.22, -1158868.81]); u = (SE - NE) / np.linalg.norm(SE - NE); v = np.array([u[1], -u[0]]); M = (NE + SE) / 2; SX, SZ, SY = 4.3, -.3, 239.83
def sc(E, N_): d = np.column_stack([np.ravel(E) - M[0], np.ravel(N_) - M[1]]); return SX + d @ u, SZ + d @ v
wx = lambda c: X0 + (np.asarray(c) + .5) * PS
wy = lambda r: Y1 - (np.asarray(r) + .5) * PS
def ras(G):
    im = Image.new("L", (N, N)); d = ImageDraw.Draw(im); px = lambda r: [((x - X0) / PS, (Y1 - y) / PS) for x, y in r.coords]
    for p in shapely.get_parts(G):
        if p.geom_type != "Polygon" or p.is_empty: continue
        d.polygon(px(p.exterior), fill=1); [d.polygon(px(h), fill=0) for h in p.interiors]
    return np.array(im) > 0
P = pickle.load(open("viz/povrchy.pkl", "rb")); F = P["plochy"]; haly = shapely.union_all([h[0] for h in P["haly"]]) if P["haly"] else shapely.Polygon()
dom = ras(shapely.union_all([P["domy"], haly]).buffer(.9)); jj, ii = np.meshgrid(wx(np.arange(N)), wy(np.arange(N))); x, z = sc(jj, ii); x = x.reshape(N, N); z = z.reshape(N, N); dist = np.hypot(x - 4, z)
ground = lambda r, c: T[np.clip(r, 0, N - 1), np.clip(c, 0, N - 1)] - SY
# --- stromy
C = np.where(dom, 0, H); C[C < 2.6] = 0; Cs = nd.gaussian_filter(C, 3.2); pk = peak_local_max(Cs, min_distance=9, threshold_abs=2.6)
mk = np.zeros((N, N), int); mk[tuple(pk.T)] = np.arange(1, len(pk) + 1); L = watershed(-Cs, mk, mask=(C > 0) & (Cs > 1.6)); A = np.bincount(L.ravel(), minlength=len(pk) + 1)[1:] * PS * PS
hm = nd.maximum(C, L, np.arange(1, len(pk) + 1)); D = json.load(open("geodata/vektory.json")); reg = [f for f in D["stromy_kere"] if "Strom" in f["druh_bio_kod"] or "strom" in f["druh_bio_kod"]]; RP = np.array([f["pt"][:2] for f in reg]); kt = cKDTree(RP)
def druh(f):
    n = (f["nazev"] or "").lower()
    for k, s in (("tilia", "lipa"), ("prunus", "tresen"), ("magnolia", "magnolie"), ("betula", "briza"), ("carpinus", "habr"), ("juglans", "orech")):
        if n.startswith(k): return s
    return "jehlican" if "jehli" in f["druh_bio_kod"] else "listnac"
stromy = []; used = set(); E, Nn = wx(pk[:, 1]), wy(pk[:, 0]); sx, sz = sc(E, Nn); q, w = kt.query(np.column_stack([E, Nn]))
old = np.array([[t["x"], t["z"]] for t in json.load(open("../modely/stromy.json"))]); od = cKDTree(old).query(np.column_stack([sx, sz]))[0]
for i in range(len(pk)):
    r = float(np.sqrt(A[i] / np.pi)); h = float(hm[i]); near = q[i] < max(2.5, r)
    if near: used.add(int(w[i]))
    if not 148 < np.hypot(sx[i] - 4, sz[i]) < R or od[i] < 3.5 or h < 3 or r < .7 or h > 30: continue
    f = reg[w[i]] if near else None; sp = druh(f) if near else ("jehlican" if h > 8 and h / r > 5 and LIS.query([sx[i], sz[i]])[0] > .6 else "listnac")
    stromy.append([round(float(sx[i]), 1), round(float(ground(*pk[i])), 2), round(float(sz[i]), 1), round(h, 1), round(min(max(r, h * .13), 6.5), 1), sp, f["nazev_cz"] if near else ""])
rx, rz = sc(RP[:, 0], RP[:, 1]); od = cKDTree(old).query(np.column_stack([rx, rz]))[0]
for i, f in enumerate(reg):                                     # mladé stromy z pasportu, které výškový model ještě nevidí
    if i in used or not 148 < np.hypot(rx[i] - 4, rz[i]) < R or od[i] < 3: continue
    c, r = int((RP[i, 0] - X0) / PS), int((Y1 - RP[i, 1]) / PS); stromy.append([round(float(rx[i]), 1), round(float(ground(r, c)), 2), round(float(rz[i]), 1), 4.0, 1.3, druh(f), f["nazev_cz"]])
# --- kůlny a altány: rovná střecha, pravoúhlý půdorys
green = ras(shapely.union_all([F[k] for k in ("trava", "zemina", "mulc", "pas_zelene", "dlazba_dvur") if k in F]).buffer(.5)); own = (x > -1) & (x < 9.6) & (z > -6) & (z < 52); lane = (x > -78) & (x < 99) & (z > -31) & (z < 1)
gm = np.hypot(nd.sobel(H, 0), nd.sobel(H, 1)) / 8 / PS; flat = (H > 1.7) & (H < 4.2) & ~dom & (nd.gaussian_filter(gm, 1.2) < .42) & ~own & ~lane & (dist < R); flat = nd.binary_opening(flat, iterations=3); lb, n = nd.label(flat); kul = []
for k, sl in enumerate(nd.find_objects(lb), 1):
    m = lb[sl] == k; a = m.sum() * PS * PS
    if not 3 < a < 90: continue
    rr, cc = np.nonzero(m); hh = H[sl][m]; X = np.column_stack([rr, cc, np.ones(len(rr))]); s = np.linalg.lstsq(X, hh, rcond=None)[0]; res = np.std(hh - X @ s)
    G = shapely.MultiPoint(np.column_stack([wx(cc + sl[1].start), wy(rr + sl[0].start)])).minimum_rotated_rectangle.buffer(PS * 2.2, join_style=2)
    if G.geom_type == "Polygon" and res < .13 and a / G.area > .5: kul.append((G, float(np.median(hh)), float(np.median(DMT[sl][m]))))
pickle.dump(kul, open("viz/kulny.pkl", "wb")); km = ras(shapely.union_all([k[0].buffer(.6) for k in kul])) if kul else np.zeros((N, N), bool)
# --- keře: nízká zeleň v zahradách a parcích, po jednom keři na metr
sh = (H > .7) & (H < 3.2) & ~dom & ~km & green & ~own & ~lane & (dist < R) & ~dvory.obsazeno(x, z) & ~nd.binary_dilation(L > 0, iterations=2); sh = nd.binary_opening(sh, iterations=1); lb, n = nd.label(sh); sz = np.bincount(lb.ravel()) * PS * PS; sh &= (sz[lb] > .9) & (sz[lb] < 400)
dt = nd.distance_transform_edt(sh) * PS; hs = nd.gaussian_filter(np.where(sh, H, 0), 1.5) / np.maximum(nd.gaussian_filter(sh * 1., 1.5), .2); rng = np.random.default_rng(3); rr, cc = np.nonzero(sh); o = np.argsort(-(dt[rr, cc] + rng.uniform(0, .25, len(rr)))); free = np.ones((N, N), bool); kere = []
for a, b in zip(rr[o], cc[o]):
    if not free[a, b]: continue
    h = float(hs[a, b]); r = float(np.clip(max(dt[a, b], .35), .4, 1.1)); s = int(round(max(r, .55) * 1.35 / PS)); free[max(0, a - s):a + s + 1, max(0, b - s):b + s + 1] = False; X_, Z_ = x[a, b], z[a, b]
    kere.append([round(float(X_), 1), round(float(ground(a, b)), 2), round(float(Z_), 1), round(h, 1), round(r, 2)])
json.dump(dict(stromy=stromy, kere=kere), open("../modely/zelen_dal.json", "w"), ensure_ascii=False, separators=(",", ":"))
import collections; print("stromy", len(stromy), collections.Counter(t[5] for t in stromy), "s druhem", sum(1 for t in stromy if t[6]), "kere", len(kere), "kulny", len(kul), [round(k[0].area) for k in kul][:20], "m2 keru", round(sh.sum() * PS * PS))
im = np.array(Image.open("viz/povrchy.png").convert("RGB")); im[L > 0] = im[L > 0] // 2 + np.array([0, 60, 0], np.uint8); im[sh] = (20, 90, 20); im[km] = (255, 0, 255); Image.fromarray(im).save("viz/zelen.png")
