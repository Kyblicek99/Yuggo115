"""Polohy oken okolních domů ze záznamu majitele. Fasáda se narovná do roviny (0,2 m na bod), najde se výška pater a sloupce oken a jejich šířka.
Volá ho odhad_okoli.py. Obraz je rozmazaný, polohy jsou odhad asi na 0,3 m; kde není vidět nic, zůstane fasáda bez údajů a okna rozmístí veci.okna podle šířky."""
import warnings, pickle, numpy as np, shapely
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from skimage import color
p = .2
def fasady(d, X, n, c, domy):
    m = np.abs(n[:, 1]) < .75; X, n, c = X[m], n[m], c[m]; K = cKDTree(X); lo, hi = X.min(0), X.max(0); out = []; shapely.prepare(domy)
    W = lambda x, z: (d["M"][0] + (x - d["X0"]) * d["u"][0] + (z - d["Z0"]) * d["v"][0], d["M"][1] + (x - d["X0"]) * d["u"][1] + (z - d["Z0"]) * d["v"][1])
    for tag in ("near", "far"):
        for bi, (V, F, _) in enumerate(d[tag]):
            T = V[F]; N = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); a = np.linalg.norm(N, axis=1); N = N / (a[:, None] + 1e-9); g = {}
            for i in np.where((np.abs(N[:, 1]) < .2) & (a > .4))[0]: q = N[i] * (1 if N[i][0] + .01 * N[i][2] > 0 else -1); g.setdefault((round(q[0] * 10), round(q[2] * 10), round(float(q @ T[i, 0]) / .4)), []).append(i)
            for q in g.values():
                n0 = N[q[0]].copy(); n0[1] = 0; n0 /= np.linalg.norm(n0); t = np.array([-n0[2], 0, n0[0]]); s = T[q] @ t; y = T[q][:, :, 1]
                if np.ptp(s) < 3 or np.ptp(y) < 3: continue
                o = T[q[0], 0] * [1, 0, 1]; o = o - t * (o @ t); ce = o + t * (s.min() + s.max()) / 2
                if not (lo[0] < ce[0] < hi[0] and lo[2] < ce[2] < hi[2]): continue
                a_, b_ = [shapely.contains_xy(domy, *W(*(ce + n0 * k)[[0, 2]])) for k in (.9, -.9)]
                if a_ and b_: continue
                if a_: n0 = -n0
                S, Y = np.meshgrid(np.arange(s.min() + p / 2, s.max(), p), np.arange(y.max() - p / 2, y.min(), -p)); Q = o + t * S[..., None] + np.array([0, 1, 0]) * Y[..., None]
                dd, ix = K.query(Q.reshape(-1, 3), k=4, distance_upper_bound=1.1); ok = np.isfinite(dd); ix = np.where(ok, ix, 0); ok &= (n[ix] @ n0) > .4
                out.append(dict(t=tag, bi=bi, n=n0, tt=t, o=o, s0=s.min(), s1=s.max(), y0=y.min(), y1=y.max(), A=a[q].sum() / 2, I=c[ix[np.arange(len(ix)), np.argmax(ok, 1)]].reshape(*S.shape, 3), M=ok.any(1).reshape(S.shape)))
    return out
def energie(q):                                     # jak moc se místo liší od okolní omítky
    L = color.rgb2lab(q["I"] / 255.)[..., 0]; M = q["M"]; w = lambda a, s: nd.gaussian_filter(np.where(M, a, 0.), s) / np.maximum(nd.gaussian_filter(M * 1., s), .05)
    return np.where(M, np.sqrt(np.maximum(w(L * L, 1.6) - w(L, 1.6) ** 2, 0)) + .7 * np.maximum(w(L, (4, 7)) - w(L, 1.4), 0), np.nan)
def patra(E, q, Ps=None):                           # výška patra P a vzdálenost středu horních oken od okapu f
    ny = len(E); r = np.array([np.nanmean(x) if np.isfinite(x).sum() > .35 * len(x) else np.nan for x in E]); Y = q["y1"] - p * (np.arange(ny) + .5); best = (-9, 0, 0); fin = np.isfinite(r); r0 = np.where(fin, r, 0)
    if fin.sum() < 12: return None
    c1, c2 = np.r_[0, np.cumsum(r0)], np.r_[0, np.cumsum(fin)]
    def pas(y, h): a = np.clip(np.round((q["y1"] - y - h) / p).astype(int), 0, ny); b = np.clip(np.round((q["y1"] - y + h) / p).astype(int), 0, ny); return c1[b] - c1[a], c2[b] - c2[a]
    for P in (Ps if Ps is not None else np.arange(2.7, 4.45, .05)):
        for f in np.arange(1.0, 1.0 + P, .1):
            y = q["y1"] - f - P * np.arange(8); y = y[y > q["y0"] + 1.0]
            if not len(y): continue
            a, na = pas(y, .6); (b1, n1), (b2, n2) = pas(y - P / 2, .35), pas(y + P / 2, .35); ok = (na > 0) & (n1 + n2 > 0)
            if not ok.any(): continue
            A, B = a[ok] / na[ok], (b1 + b2)[ok] / (n1 + n2)[ok]; s = np.mean((A - B) / (A + B + 1e-9)) * ok.sum() / (ok.sum() + .35)
            if s > best[0]: best = (s, P, f)
    return best
def sloupce(E, q, P, f):
    Y = q["y1"] - p * (np.arange(len(E)) + .5); y = q["y1"] - f - P * np.arange(9); y = y[y > q["y0"] + 1.0]; base = np.nanpercentile(E, 30); L = q["s1"] - q["s0"]
    if not len(y): return [], y
    prof = lambda v: np.nanmean(E[np.abs(Y - v) < .55], 0) if (np.abs(Y - v) < .55).any() else np.full(E.shape[1], np.nan)
    A = np.array([prof(v) for v in y])[:3]; H = np.array([prof(v - P / 2) for v in y[:-1]])[:3]; med = lambda Z: nd.gaussian_filter1d(np.nan_to_num(np.nanmedian(Z, 0) if len(Z) > 2 else np.nanmean(Z, 0), nan=base), .8)
    c = med(A); h = med(H) if len(H) else np.zeros_like(c); lo, hi = np.percentile(c, 20), np.percentile(c, 92)
    def useky(m): l, k = nd.label(m); return [(j[0] * p, (j[-1] + 1) * p) for j in (np.where(l == i)[0] for i in range(1, k + 1))]
    S = [(a, b, 0) for a, b in useky(c > lo + .47 * (hi - lo))]
    if len(H) >= 2:                                 # schodiště: okna o půl patra níž
        for a, b in useky((h > lo + .42 * (hi - lo)) & (h - c > .05 * (hi - lo))):
            if .8 <= b - a <= 3.2: S = [s for s in S if s[1] < a + .2 or s[0] > b - .2] + [(a, b, 1)]
    out = []
    for a, b, k in sorted(S):
        w = b - a - .35                             # rozmazání obrazu
        if w > 3.3: m = max(2, round((b - a) / 2.4)); u = (b - a) / m; out += [(a + u * (i + .5), min(u - .7, 1.9), k) for i in range(m)]
        elif w > .35: out.append(((a + b) / 2, float(np.clip(w, .8, 2.6)), k))
    out = [(c_, min(w, 2 * min(c_, L - c_) - .5), k) for c_, w, k in out]; return [o for o in out if o[1] >= .75], y
def cti(d, X, n, c, domy):
    warnings.simplefilter("ignore"); O = fasady(d, X, n, c, domy); R = {"near": {}, "far": {}}; pocet = [0, 0, 0]; zak = [0]
    for q in O: ok = q["M"].mean() > .45 and len(q["M"]) > 14; q["E"] = energie(q) if ok else None; q["pat"] = patra(q["E"], q) if ok else None
    for q in O:
        D = [o for o in O if (o["t"], o["bi"]) == (q["t"], q["bi"]) and o["pat"]]                        # výšku pater určí nejlépe čitelná fasáda domu
        if not D: continue
        b = max(D, key=lambda o: o["pat"][0] * min(o["A"], 150) ** .5); s, P, f = b["pat"]
        cte = s > .21; P = P if cte else 3.1; yb = b["y1"] - f; f2 = (q["y1"] - yb) % P; f2 += P * (f2 < .95); r = R[q["t"]].setdefault(str(q["bi"]), dict(P=round(float(P), 2), y=round(float(yb), 2) if cte else None, steny=[])); W = None
        if q["E"] is not None:
            sw = patra(q["E"], q, [P]) if cte else None; W = []
            if sw and sw[0] > .10:
                S, y = sloupce(q["E"], q, P, f2)
                hr = np.nanpercentile(q["E"], 30); L = q["s1"] - q["s0"]; ks = sorted(S); body = [0] + [k[0] for k in ks] + [L]; w_ = float(np.median([k[1] for k in ks])) if ks else 1.4      # mezery zakryté stromy: okna doplnit
                for g0, g1 in zip(body[:-1], body[1:]):
                    if g1 - g0 < 5.5: continue
                    j = slice(int((g0 + 1.3) / p), max(int((g1 - 1.3) / p), int((g0 + 1.3) / p) + 1)); G, Mg = q["E"][:, j], q["M"][:, j]
                    if Mg.mean() < .75 or np.nanmedian(G) > 1.7 * hr: m = max(1, round((g1 - g0) / 3.2) - (1 if g0 > 0 and g1 < L else 0)); u = (g1 - g0) / (m + (1 if g0 > 0 and g1 < L else .5)); S += [((g0 + u * (i + 1)) if g0 > 0 else g1 - u * (i + 1), min(w_, 1.5), 0) for i in range(m)]; zak[0] += m
                for cc, w, k in S:
                    for v in y:
                        v = v - k * P / 2
                        if v > q["y0"] + .9: pt = q["o"] + q["tt"] * (q["s0"] + cc); W.append([round(float(pt[0]), 2), round(float(v), 2), round(float(pt[2]), 2), round(float(w), 2), 1.3 if k else 1.55])
            elif q["M"].mean() < .7 or np.nanmedian(q["E"]) > 4.5: W = None      # zakrytá nebo příliš rozmazaná; hladká zeď zůstane bez oken
        pocet[0 if W else 1 if W is not None else 2] += 1; m = q["o"] + q["tt"] * (q["s0"] + q["s1"]) / 2; r["steny"].append([round(float(q["n"][0]), 3), round(float(q["n"][2]), 3), round(float(m[0]), 2), round(float(m[2]), 2), W])
    print("doplněné sloupce", zak[0], "fasády s okny", pocet[0], "bez oken", pocet[1], "nečitelné", pocet[2], "oken", sum(len(s[4] or []) for t in R.values() for r in t.values() for s in r["steny"])); return R
