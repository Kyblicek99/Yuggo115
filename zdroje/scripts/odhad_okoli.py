"""Odhad vzhledu okolí z 3D záznamu majitele (FBX, v repozitáři není): barvy střech a fasád, okna na fasádách, střešní okna, bazény.
Komíny a vikýře vzdálenějších domů jsou z výškového modelu Brna (DMP 2025). Do repozitáře jde jen výsledek geodata/odhad_okoli.json, žádný obrázek.
Spuštění ve složce zdroje:  DOMY=/tmp/domy.pkl python3 scripts/build_v4.py . ./model_okoli ./viz   a pak   python3 scripts/odhad_okoli.py zaznam.fbx /tmp/domy.pkl"""
import sys, io, json, zlib, struct, pickle, numpy as np
from PIL import Image
from scipy import ndimage as nd
from scipy.optimize import minimize
from scipy.spatial import cKDTree
from skimage import color
import trimesh
def fbx(path):
    d = open(path, "rb").read(); big = struct.unpack_from("<I", d, 23)[0] >= 7500
    def node(o):
        e, n, _ = struct.unpack_from("<QQQ" if big else "<III", d, o); o += 24 if big else 12; nl = d[o]; nm = d[o + 1:o + 1 + nl].decode("latin1"); o += 1 + nl
        if e == 0: return None, o
        P = []; K = []
        for _ in range(n):
            t = chr(d[o]); o += 1
            if t in "YCIFDL": f = "<" + {"Y": "h", "C": "?", "I": "i", "F": "f", "D": "d", "L": "q"}[t]; P.append(struct.unpack_from(f, d, o)[0]); o += struct.calcsize(f)
            elif t in "SR": L = struct.unpack_from("<I", d, o)[0]; P.append(d[o + 4:o + 4 + L]); o += 4 + L
            else:
                _, enc, L = struct.unpack_from("<III", d, o); b = d[o + 12:o + 12 + L]; o += 12 + L; P.append(np.frombuffer(zlib.decompress(b) if enc else b, {"f": "<f4", "d": "<f8", "l": "<i8", "i": "<i4", "b": "u1"}[t]))
        while o < e:
            k, o = node(o)
            if k is None: break
            K.append(k)
        return (nm, P, K), e
    o = 27; R = {}
    while o < len(d) - 200:
        k, o = node(o)
        if k is None: break
        R[k[0]] = k
    return R
ch = lambda n, k: [q for q in n[2] if q[0] == k]
dem = lambda f: np.cumsum(np.load(f)["d"].astype(np.int32), 1) / 100.0 + 200
DSM, DMT = dem("geodata/dmp_025.npz"), dem("geodata/dmt_025.npz"); EX0, NY1, PX, NP = -597230.0, -1158535.0, .25, 2640
d = pickle.load(open(sys.argv[2], "rb")); r = np.random.default_rng(1)
# ---- síť, barvy a usazení na výškový model (měřítko, otočení a posun) ----
O = fbx(sys.argv[1]); ob = O["Objects"][2]; g = [k for k in ob if k[0] == "Geometry"][0]
V = ch(g, "Vertices")[0][1][0].reshape(-1, 3) * .390625; f = ch(g, "PolygonVertexIndex")[0][1][0].copy(); f[f < 0] = -f[f < 0] - 1; f = f.reshape(-1, 3)
u = ch(g, "LayerElementUV")[0]; uv = ch(u, "UV")[0][1][0].reshape(-1, 2)[ch(u, "UVIndex")[0][1][0]].reshape(-1, 3, 2); mt = ch(ch(g, "LayerElementMaterial")[0], "Materials")[0][1][0]
co = [q[1] for q in O["Connections"][2]]; ma = {k[1][0] for k in ob if k[0] == "Material"}; mats = [c[1] for c in co if c[0] == b"OO" and c[1] in ma]; t2m = {c[1]: c[2] for c in co if c[0] == b"OP"}; v2t = {c[1]: c[2] for c in co if c[0] == b"OO"}
obr = {t2m.get(v2t.get(k[1][0])): ch(k, "Content")[0][1][0] for k in ob if k[0] == "Video"}
P = V[f]; ar = np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1); k = r.choice(len(P), 7000000, p=ar / ar.sum()); w = r.dirichlet([1, 1, 1], len(k)); X = (P[k] * w[..., None]).sum(1); T = (uv[k] * w[..., None]).sum(1); C = np.zeros((len(k), 3), "u1")
for i, m in enumerate(mats):
    q = np.where(mt[k] == i)[0]; I = np.asarray(Image.open(io.BytesIO(obr[m])).convert("RGB")); h, wd = I.shape[:2]; C[q] = I[np.clip(((1 - T[q, 1]) * h).astype(int), 0, h - 1), np.clip((T[q, 0] * wd).astype(int), 0, wd - 1)]
gx = ((X[:, 1] - X[:, 1].min()) / 1.5).astype(int); gz = ((X[:, 2] - X[:, 2].min()) / 1.5).astype(int); H = np.full((gz.max() + 1, gx.max() + 1), -1e9); np.maximum.at(H, (gz, gx), X[:, 0]); H[H < -1e8] = np.median(X[:, 0]); H = nd.gaussian_filter(H, .8)
J, I = np.mgrid[2:H.shape[0] - 2, 2:H.shape[1] - 2]; y, z, h = X[:, 1].min() + 1.5 * I.ravel() + .75, -(X[:, 2].min() + 1.5 * J.ravel() + .75), H[2:-2, 2:-2].ravel(); G = nd.gaussian_filter(DSM, 2)[::4, ::4]
def mapa(p, y, z): s, a, e, n = p; return s * (np.cos(a) * y - np.sin(a) * z) + e, s * (np.sin(a) * y + np.cos(a) * z) + n
def chyba(p, q=slice(None)):
    E, N = mapa(p, y[q], z[q]); G_ = nd.map_coordinates(G, [N, E], order=1, mode="constant", cval=np.nan); m = np.isfinite(G_); return 9. if m.mean() < .85 else -np.corrcoef(h[q][m], G_[m])[0, 1]
sub = r.choice(len(y), 2500, replace=False); S0 = sorted((chyba((s, a, e, n), sub), s, a, e, n) for s in np.arange(.46, .58, .02) for a in (-.07, 0, .07, .14) for e in range(150, 480, 14) for n in range(150, 520, 14))[:4]
fit = min((minimize(chyba, b[1:], method="Nelder-Mead", options=dict(initial_simplex=np.array(b[1:]) + np.array([[0, 0, 0, 0], [.008, 0, 0, 0], [0, .02, 0, 0], [0, 0, 5, 0], [0, 0, 0, 5]]), xatol=1e-5, fatol=1e-7, maxiter=250)) for b in S0), key=lambda q: q.fun)
E, N = mapa(fit.x, y, z); G_ = nd.map_coordinates(G, [N, E], order=1, mode="nearest"); off = np.median(G_ - h * fit.x[0]); print("usazení", fit.x.round(4), "shoda", round(-fit.fun, 3), "výška", off.round(2))
def model(A):
    E, N = mapa(fit.x, A[..., 1], -A[..., 2]); dE, dN = E + EX0 - d["M"][0], NY1 - N - d["M"][1]; return np.stack([d["X0"] + dE * d["u"][0] + dN * d["u"][1], A[..., 0] * fit.x[0] + off - d["Y0"], d["Z0"] + dE * d["v"][0] + dN * d["v"][1]], -1)
Q = model(P); n = np.cross(Q[:, 1] - Q[:, 0], Q[:, 2] - Q[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12
if np.median(n[ar > np.percentile(ar, 90), 1]) < 0: n = -n
n = n[k]; X = model(X).astype("f4"); KT = cKDTree(X); X0_, X1_ = X.min(0), X.max(0)
def svet(x, z): return d["M"][0] + (x - d["X0"]) * d["u"][0] + (z - d["Z0"]) * d["v"][0], d["M"][1] + (x - d["X0"]) * d["u"][1] + (z - d["Z0"]) * d["v"][1]
def rast(x, z): e, n_ = svet(x, z); return np.clip(((NY1 - n_) / PX).astype(int), 0, NP - 1), np.clip(((e - EX0) / PX).astype(int), 0, NP - 1)
# ---- barvy ploch domů, bez vlivu slunce a stínu ----
lin = lambda c: np.where(c / 255. <= .04045, c / 255. / 12.92, ((c / 255. + .055) / 1.055) ** 2.4); srgb = lambda l: 255 * np.where(l <= .0031308, l * 12.92, 1.055 * np.clip(l, 1e-6, 1) ** (1 / 2.4) - .055); LW = np.array([.2126, .7152, .0722])
az, el = np.radians(340), np.radians(37); SL = np.array([np.cos(el) * np.cos(az), np.sin(el), np.cos(el) * np.sin(az)]); F = []; KOM = []; VIK = []
def vzorek(P, n0, dist=1.3):
    dd, ix = KT.query(P, k=6, distance_upper_bound=dist); ok = np.isfinite(dd); ix = np.where(ok, ix, 0); ok &= (n[ix] @ n0) > .55; return ix[np.arange(len(P)), np.argmax(ok, 1)], ok.any(1)
for t in ("near", "far"):
    for bi, (V_, F_, _) in enumerate(d[t]):
        if (V_.max(0) < X0_)[[0, 2]].any() or (V_.min(0) > X1_)[[0, 2]].any(): continue
        M = trimesh.Trimesh(V_, F_, process=True, merge_tex=True, merge_norm=True); fac = list(M.facets); hot = set(np.concatenate(fac).tolist()) if len(fac) else set(); fac += [np.array([i]) for i in range(len(M.faces)) if i not in hot]
        for fc in fac:
            A = M.area_faces[fc].sum()
            if A < .6: continue
            n0 = M.face_normals[fc[0]]; kk = int(np.clip(A / .12, 30, 1500)); q = r.choice(fc, kk, p=M.area_faces[fc] / A); w = r.dirichlet([1, 1, 1], kk); ix, ok = vzorek((M.triangles[q] * w[..., None]).sum(1), n0); c = C[ix[ok]]
            if ok.mean() < .4 or len(c) < 15: continue
            lab = color.rgb2lab(c / 255.); L = lin(c.astype(float)); Y = L @ LW; dt = max(float(n0 @ SL), 0); sv = ~((lab[:, 2] < -4) & (Y < .3)) if dt > .12 else np.zeros(len(c), bool); lit = sv.mean() > .25; use = sv if lit else np.ones(len(c), bool)
            lo, hi = np.percentile(Y[use], [45, 85] if abs(n0[1]) < .3 else [30, 80]); m = (Y[use] >= lo) & (Y[use] <= hi); F.append(dict(t=t, bi=bi, n=n0, A=A, c=M.triangles[fc].reshape(-1, 3).mean(0), med=np.median(L[use][m], 0), lit=lit, d=dt if lit else 0, fc=M.triangles[fc]))
je_t = lambda q: color.rgb2lab(np.clip(srgb(q), 0, 255) / 255.)[1] > 9
T = [q for q in F if .3 < q["n"][1] < .97 and q["A"] > 5 and je_t(q["med"])]; w = np.sqrt([min(q["A"], 60) for q in T])[:, None]
K = np.linalg.lstsq(np.array([[1 - q["lit"], q["lit"], q["d"]] for q in T], float) * w, np.array([q["med"] for q in T]) * w, rcond=None)[0]; kb, ks = K[1] @ LW, K[2] @ LW; g0 = lin(np.array([188., 88, 70])) @ LW
ref = np.median([q["med"] / (kb + ks * q["d"]) for q in T if q["lit"]], 0); ref *= g0 / (ref @ LW); st = K[0] / ref; st = st ** .7 * (st @ LW) ** .3; TREF = lin(np.array([192., 92, 66]))
for q in F:
    a = q["med"] / ((kb + ks * q["d"]) / g0 if q["lit"] else st); q["tas"] = q["n"][1] > .3 and je_t(a) and a @ LW < .35
    q["rgb"] = np.clip(srgb(np.clip(a * (TREF / ref) if q["tas"] else a, .012, .80)), 0, 255)
print("ploch", len(F), "tašek", sum(q["tas"] for q in F))
plochy = {"near": {}, "far": {}}; fasady = {"near": {}, "far": {}}
for t in plochy:
    for bi in {q["bi"] for q in F if q["t"] == t}:
        B = [q for q in F if q["t"] == t and q["bi"] == bi]; R_ = [q for q in B if q["n"][1] > .3]
        if R_: plochy[t][bi] = [[*[round(float(v), 2) for v in q["c"]], *[round(float(v), 3) for v in q["n"]], *[int(v) for v in q["rgb"]], int(q["tas"])] for q in R_]
        W_ = [q for q in B if abs(q["n"][1]) < .25 and q["A"] > 8 and color.rgb2lab(q["rgb"] / 255.)[1] > -5 and q["rgb"].mean() > 90]
        if sum(q["A"] for q in W_) > 25: a = np.array([q["A"] * (2 if q["lit"] else 1) for q in W_]); s_ = np.argsort([q["rgb"].mean() for q in W_]); m = s_[np.searchsorted(np.cumsum(a[s_]), a.sum() / 2)]; fasady[t][bi] = [int(v) for v in W_[m]["rgb"]]
# ---- střešní okna: malé namodralé obdélníky na taškách, které nevystupují ze střechy ----
okna = []; RH = np.full((NP, NP), -1e9)
for t in ("near", "far"):
    for V_, F_, _ in d[t]:
        P_ = V_[F_]; nn = np.cross(P_[:, 1] - P_[:, 0], P_[:, 2] - P_[:, 0]); aa = np.linalg.norm(nn, axis=1); up = np.abs(nn[:, 1]) / (aa + 1e-9) > .25
        if not up.any(): continue
        P_, aa = P_[up], aa[up]; kk = int(aa.sum() / 2 / PX ** 2 * 14) + 10; q = r.choice(len(P_), kk, p=aa / aa.sum()); w = r.dirichlet([1, 1, 1], kk); Y = (P_[q] * w[..., None]).sum(1); i, j = rast(Y[:, 0], Y[:, 2]); np.maximum.at(RH, (i, j), Y[:, 1])
RES = np.where(RH > -1e8, nd.median_filter(DSM, 3) - d["Y0"] - RH, 0.)
for q in F:
    if not q["tas"] or q["A"] < 8: continue
    n0 = q["n"]; tt = np.array([-n0[2], 0, n0[0]]); tt /= np.linalg.norm(tt) + 1e-9; dn = np.cross(tt, n0); o = q["c"]; U = (q["fc"].reshape(-1, 3) - o) @ np.stack([tt, dn], 1); u0, u1 = U.min(0), U.max(0); p = .15; nu, nv = ((u1 - u0) / p).astype(int) + 1
    if nu < 8 or nv < 8 or nu * nv > 90000: continue
    a, b = np.meshgrid(u0[0] + (np.arange(nu) + .5) * p, u0[1] + (np.arange(nv) + .5) * p); PP = o + a[..., None] * tt + b[..., None] * dn; tri = [(t_ - o) @ np.stack([tt, dn], 1) for t_ in q["fc"]]; ins = np.zeros(a.shape, bool)
    for t_ in tri:
        s = [(t_[(i + 1) % 3, 0] - t_[i, 0]) * (b - t_[i, 1]) - (t_[(i + 1) % 3, 1] - t_[i, 1]) * (a - t_[i, 0]) for i in range(3)]; ins |= (s[0] >= 0) & (s[1] >= 0) & (s[2] >= 0) | (s[0] <= 0) & (s[1] <= 0) & (s[2] <= 0)
    ix, ok = vzorek(PP.reshape(-1, 3), n0); lab = color.rgb2lab(C[ix].reshape(nv, nu, 3) / 255.); lab = nd.median_filter(lab, (3, 3, 1)); ok = ok.reshape(nv, nu) & nd.binary_erosion(ins, iterations=2)
    if ok.sum() < 60: continue
    me = np.median(lab[ok], 0); i, j = rast(PP[..., 0], PP[..., 2]); m = ok & (lab[..., 1] < me[1] - 8) & (lab[..., 2] < me[2] - 5) & (lab[..., 0] > me[0] - 14) & (np.abs(RES[i, j]) < .45); L_, c_ = nd.label(nd.binary_closing(m) & ok)
    for s, sl in enumerate(nd.find_objects(L_), 1):
        g_ = L_[sl] == s; A = g_.sum() * p * p; hh, ww = np.array(g_.shape) * p
        if not (.35 <= A <= 2.4 and .45 <= ww <= 2.2 and .5 <= hh <= 2.0 and g_.mean() > .5): continue
        cy, cx = nd.center_of_mass(g_); e_ = o + tt * (u0[0] + (sl[1].start + cx + .5) * p) + dn * (u0[1] + (sl[0].start + cy + .5) * p); ww = .78 if ww < 1.15 else (1.14 if ww < 1.6 else 1.6); okna.append([*[round(float(v), 2) for v in e_], *[round(float(v), 3) for v in n0], ww, 1.18])
# ---- komíny a vikýře vzdálenějších domů z výškového modelu ----
dom = lambda A: [round(float(v), 2) for v in A]
L_, c_ = nd.label(nd.binary_opening(RES > .55, iterations=1) & nd.binary_erosion(RH > -1e8, iterations=2)); II, JJ = np.mgrid[:NP, :NP]
for s, sl in enumerate(nd.find_objects(L_), 1):
    g_ = L_[sl] == s; cnt = g_.sum(); A = cnt * PX * PX
    if A > 26: continue
    i, j = II[sl][g_], JJ[sl][g_]; e, n_ = EX0 + (j + .5) * PX - d["M"][0], NY1 - (i + .5) * PX - d["M"][1]; x = d["X0"] + e * d["u"][0] + n_ * d["u"][1]; zz = d["Z0"] + e * d["v"][0] + n_ * d["v"][1]; Xc = np.stack([x, zz], 1); c0 = Xc.mean(0); best = None
    for a in np.arange(0, 90, 5): R2 = np.array([[np.cos(np.radians(a)), np.sin(np.radians(a))], [-np.sin(np.radians(a)), np.cos(np.radians(a))]]); B = (Xc - c0) @ R2.T; lo, hi = B.min(0) - .12, B.max(0) + .12; S_ = np.prod(hi - lo); best = min(best or (9e9,), (S_, a, *(hi - lo), *(c0 + ((lo + hi) / 2) @ R2)))
    S_, a, l, b, cx, cz = best; rr = RES[sl][g_]; top = np.percentile(DSM[sl][g_], 80) - d["Y0"]; hr = np.median(rr)
    if A <= 3.2 and max(l, b) <= 2.8 and min(l, b) >= .3 and hr > .5: KOM.append(dom([cx, cz, a, l, b, top, hr]))
    elif A >= 3 and 1.2 <= min(l, b) and max(l, b) < 9 and A / S_ > .62 and .6 < hr < 3.2 and np.std(DSM[sl][g_]) < .55: VIK.append(dom([cx, cz, a, l, b, top, hr]))
# ---- požární zídky mezi řadovými domy: DMP nad střechou podél společné zdi ----
ZDI = []; hot = set(); RHm = nd.maximum_filter(RH, 3); DM5 = nd.maximum_filter(DSM, 3) - d["Y0"]
for t in ("near", "far"):
    for V_, F_, _ in d[t]:
        P_ = V_[F_]; nn = np.cross(P_[:, 1] - P_[:, 0], P_[:, 2] - P_[:, 0]); aa = np.linalg.norm(nn, axis=1); nn /= aa[:, None] + 1e-9; sel = np.where((np.abs(nn[:, 1]) < .1) & (aa > .5))[0]; grp = {}
        for q in sel: g_ = nn[q] * (1 if nn[q][0] + .01 * nn[q][2] > 0 else -1); grp.setdefault((round(g_[0] * 8), round(g_[2] * 8), round(float(g_ @ P_[q, 0]) / .4)), []).append(q)
        for q in grp.values():
            n0 = nn[q[0]]; tt = np.array([-n0[2], 0, n0[0]]); tt /= np.linalg.norm(tt); s_ = P_[q].reshape(-1, 3) @ tt; L = s_.max() - s_.min()
            if L < 6: continue
            o = P_[q[0], 0] - tt * (P_[q[0], 0] @ tt); k = int(L / .5) + 1; ss = np.linspace(s_.min() + .3, s_.max() - .3, k); c = o + tt * ss[:, None]; w = np.arange(-.5, .51, .25)
            X_ = c[:, 0:1] + w * n0[0]; Z_ = c[:, 2:3] + w * n0[2]; i, j = rast(X_, Z_); h_ = DM5[i, j].max(1); a_, b_ = [RHm[rast(c[:, 0] + sg * .8 * n0[0], c[:, 2] + sg * .8 * n0[2])] for sg in (1, -1)]; ok = (a_ > -1e8) & (b_ > -1e8) & (np.abs(a_ - b_) < 1.6)
            if ok.mean() < .6: continue
            r_ = np.maximum(a_, b_); hh = float(np.median((h_ - r_)[ok])); key = (round(c[:, 0].mean() / 1.2), round(c[:, 2].mean() / 1.2))
            if not .16 < hh < 1.2 or any((key[0] + a, key[1] + b) in hot for a in (-1, 0, 1) for b in (-1, 0, 1)): continue
            hot.add(key); ZDI.append([dom(c[0][[0, 2]]), dom(c[-1][[0, 2]]), [round(float(v), 2) if o_ else None for v, o_ in zip(nd.median_filter(r_, 3), ok)], round(min(max(hh, .25), .55), 2)])
# ---- bazény: modrozelené plochy na zahradách v úrovni terénu ----
i, j = rast(X[:, 0], X[:, 2]); m = X[:, 1] + d["Y0"] - DMT[i, j] < 1.3; lab = color.rgb2lab(C[m] / 255.); G3 = lambda v: nd.gaussian_filter(np.bincount(i[m] * NP + j[m], v, NP * NP).reshape(NP, NP), 1.1); cn = G3(np.ones(m.sum())); sm = np.stack([G3(lab[:, q]) for q in range(3)], -1) / np.maximum(cn, 1e-6)[..., None]
bz = nd.binary_opening((cn > .12) & (sm[..., 1] < -2.5) & (sm[..., 2] < -8) & (sm[..., 0] > 38) & (RH < -1e8) & (nd.median_filter(DSM, 5) - DMT < 1.5), iterations=2); L_, c_ = nd.label(bz); BAZ = []
for s, sl in enumerate(nd.find_objects(L_), 1):
    g_ = L_[sl] == s; A = g_.sum() * PX * PX
    if 3 <= A <= 70: ii, jj = II[sl][g_], JJ[sl][g_]; e, n_ = EX0 + (jj + .5) * PX - d["M"][0], NY1 - (ii + .5) * PX - d["M"][1]; BAZ.append(dom([(d["X0"] + e * d["u"][0] + n_ * d["u"][1]).mean(), (d["Z0"] + e * d["v"][0] + n_ * d["v"][1]).mean(), A, g_.mean(), *(np.array(g_.shape) * PX), np.median(DMT[ii, jj]) - d["Y0"]]))
# ---- okna na fasádách ----
import okna_domu
OKN = okna_domu.cti(d, X, n, C, pickle.load(open("viz/povrchy.pkl", "rb"))["domy"])
# ---- listnaté stromy: záznam je z podzimu, žlutá a hnědá koruna není jehličnan ----
ST = [(t["x"], t["y"], t["z"], t["h"], t["r"]) for t in json.load(open("../modely/stromy.json"))] + [tuple(t[:5]) for t in json.load(open("../modely/zelen_dal.json"))["stromy"]]; K2 = cKDTree(X[:, [0, 2]]); LIS = []
for x, y, z, h, r_ in ST:
    q = np.array(K2.query_ball_point([x, z], min(r_, 5) * .8), int); q = q[X[q, 1] > y + .35 * h] if len(q) else q
    if len(q) < 60: continue
    lab = color.rgb2lab(C[q] / 255.); sl = (lab[:, 2] > 2) & (lab[:, 0] > 22)
    if sl.sum() > 40 and (lab[sl, 1] > -2.5).mean() > .5: LIS.append([round(float(x), 1), round(float(z), 1)])
json.dump(dict(plochy=plochy, fasady=fasady, okna=okna, kominy=KOM, vikyre=VIK, zdi=ZDI, listnate=LIS, okna_domu=OKN, bazeny=BAZ), open("geodata/odhad_okoli.json", "w"), separators=(",", ":"))
print("střech", {t: len(v) for t, v in plochy.items()}, "fasád", {t: len(v) for t, v in fasady.items()}, "střešních oken", len(okna), "komínů", len(KOM), "vikýřů", len(VIK), "zídek", len(ZDI), "bazénů", BAZ, "listnatých stromů", len(LIS), "z", len(ST))
