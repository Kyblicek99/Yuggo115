"""Terén jako skutečné plochy místo ortofota: síť výšek rozřízne podle ploch z povrchy.py (vozovky, chodníky, trávníky, dvory, hřiště…).
Používá ho build_v4.py. Vozovky jsou o DROP níž než okolí a podél nich vede žulový obrubník."""
import numpy as np, shapely
from shapely.geometry import box
from scipy import ndimage
DROP = 0.10                                                     # výška obrubníku nad vozovkou (odhad, v datech není)
MATS = {  # plocha: (textura, dlaždice m, barva, drsnost, síla proměnlivosti)
    "vozovka": ("asfalt", 4.0, (0.88, 0.87, 0.86), .95, .07), "chodnik": ("dlazba", 1.6, (0.80, 0.79, 0.78), .9, .05), "pas_zelene": ("trava", 2.5, (0.96, 0.92, 0.80), 1, .12),
    "trava": ("trava", 2.5, (0.97, 0.88, 0.80), 1, .17), "zemina": ("zemina", 1.0, (0.95, 0.90, 0.82), 1, .12), "dlazba_dvur": ("dlazba", 1.6, (0.72, 0.69, 0.64), .92, .10),
    "asfalt_dvur": ("asfalt", 4.0, (0.80, 0.79, 0.76), .95, .08), "tartan": ("asfalt", 2.0, (0.95, 0.36, 0.22), .95, .03), "hriste": ("asfalt", 2.0, (0.34, 0.62, 0.50), .95, .03),
    "mulc": ("mulc", 0.8, (1, 1, 1), 1, .08), "t_dlazba": ("dlazba", 1.6, (0.9, 0.88, 0.85), .9, .04), "t_mlat": ("mlat", 1.2, (1, 1, 1), 1, .05), "t_asfalt": ("asfalt", 4.0, (0.9, 0.9, 0.9), .95, .05),
    "sterk": ("mlat", 1.6, (.98, .92, .84), 1, .14), "t_pisek": ("mlat", 1.2, (1.1, 1.02, 0.85), 1, .04), "podklad": ("dlazba", 1.6, (0.66, 0.64, 0.61), .92, .08)}
_rng = np.random.default_rng(115); _n = [ndimage.gaussian_filter(_rng.standard_normal((512, 512)), s, mode="wrap") for s in (1.2, 1.2, 1.2)]; _n = [a / a.std() for a in _n]
def sum_(E, N, k, L): return ndimage.map_coordinates(_n[k], [np.asarray(N) / L, np.asarray(E) / L], order=1, mode="grid-wrap")
def tint(E, N, name):
    _, _, c, _, a = MATS[name]; v = 1 + a * (.6 * sum_(E, N, 0, 5.0) + .4 * sum_(E, N, 1, 1.3)); h = a * .55 * sum_(E, N, 2, 9.0)
    rgb = np.stack([c[0] * (v + h), c[1] * v, c[2] * (v - h * .6)], -1) if name in ("trava", "pas_zelene", "zemina") else np.array(c) * v[..., None]
    return np.column_stack([np.clip(rgb, 0, 1) * 255, np.full(len(rgb), 255.)]).astype(np.uint8)
def split(g, b, L=16):                                          # velké plochy na dílky, ať je řezání rychlé
    x0, y0, x1, y1 = b; X, Y = np.meshgrid(np.arange(x0, x1, L), np.arange(y0, y1, L)); B = shapely.box(X.ravel(), Y.ravel(), X.ravel() + L, Y.ravel() + L)
    shapely.prepare(g); B = B[shapely.intersects(g, B)]; r = shapely.get_parts(shapely.intersection(B, g)); return r[(shapely.get_type_id(r) == 3) & (shapely.area(r) > 1e-6)]
def sit(E, N, H, plochy, domy, clip):
    """E, N, H = mřížka výšek (řádky k jihu, sloupce na východ), clip = oblast. Vrací {plocha: (n,3,3) S-JTSK trojúhelníky}."""
    nr, nc = E.shape; e0, n0 = E[0, 0], N[0, 0]; s = E[0, 1] - e0
    I, J = np.meshgrid(np.arange(nr - 1), np.arange(nc - 1), indexing="ij"); I = I.ravel(); J = J.ravel()
    C = shapely.box(e0 + J * s, n0 - (I + 1) * s, e0 + (J + 1) * s, n0 - I * s)
    shapely.prepare(clip); full = shapely.contains_properly(clip, C); part = shapely.intersects(clip, C) & ~full
    keep = full | part; I, J, C, full = I[keep], J[keep], C[keep], full[keep]
    tree = shapely.STRtree(C); cls = np.full(len(C), -1); names = list(plochy) + ["podklad"]; out = {k: [] for k in names}
    def z(e, n, i, j, k):
        a = np.clip((e - (e0 + j * s)) / s, 0, 1); b = np.clip((n0 - i * s - n) / s, 0, 1)
        h = H[i, j] * (1 - a) * (1 - b) + H[i, j + 1] * a * (1 - b) + H[i + 1, j] * (1 - a) * b + H[i + 1, j + 1] * a * b
        return h - (DROP if k == "vozovka" else 0)
    PC, PG, PK = [], [], []; cov = np.zeros(len(C)); bb = clip.bounds
    for ki, k in enumerate(plochy):
        g = split(plochy[k], bb)
        if not len(g): continue
        q, c = tree.query(g, predicate="intersects"); r = shapely.intersection(C[c], g[q]); a = shapely.area(r); ok = a > 1e-5; c, r, a = c[ok], r[ok], a[ok]
        cov += np.bincount(c, a, len(C)); whole = full[c] & (a > s * s * .9999); cls[c[whole]] = ki
        c, r = c[~whole], r[~whole]
        PC.append(c); PG.append(r); PK.append(np.full(len(c), ki))
    pc = np.concatenate(PC); pg = np.concatenate(PG); pk = np.concatenate(PK)
    ok = cls[pc] < 0; pc, pg, pk = pc[ok], pg[ok], pk[ok]
    # nepokryté zbytky (rozdíl mezi obrysem domu v mapě a ve 3D modelu) = podklad; vnitřek domů se nekreslí
    core = domy.buffer(-1.2); un = np.nonzero((cls < 0) & (cov < s * s * .999))[0]; shapely.prepare(core); un = un[~shapely.contains(core, C[un])]
    o = np.argsort(pc); sp = pc[o]; lo = np.searchsorted(sp, un); hi = np.searchsorted(sp, un, "right"); rest = []
    for c, a, b in zip(un, lo, hi):
        g = C[c] if a == b else shapely.difference(C[c], shapely.union_all(pg[o[a:b]])); rest.append(g if full[c] else shapely.intersection(g, clip))
    pc = np.concatenate([pc, un]); pg = np.concatenate([pg, np.array(rest, object)]); pk = np.concatenate([pk, np.full(len(un), len(names) - 1)])
    nf = ~full[pc]; pg[nf] = shapely.intersection(pg[nf], clip)
    p, w = shapely.get_parts(pg, return_index=True); ok = (shapely.get_type_id(p) == 3) & (shapely.area(p) > 1e-5); p, w = p[ok], w[ok]
    t, w2 = shapely.get_parts(shapely.constrained_delaunay_triangles(p), return_index=True); w = w[w2]
    xy = shapely.get_coordinates(t).reshape(-1, 4, 2)[:, :3]; tk = pk[w]; tc = pc[w]
    _a, _b = xy[:, 1] - xy[:, 0], xy[:, 2] - xy[:, 0]; ccw = _a[:, 0] * _b[:, 1] - _a[:, 1] * _b[:, 0] > 0; xy[~ccw] = xy[~ccw][:, ::-1]
    for ki, k in enumerate(names):
        m = tk == ki; e, n = xy[m, :, 0], xy[m, :, 1]; i = I[tc[m]][:, None]; j = J[tc[m]][:, None]
        if m.any(): out[k].append(np.stack([e, n, z(e, n, i, j, k)], -1))
        q = cls == ki
        if q.any():
            i, j = I[q], J[q]; d = DROP if k == "vozovka" else 0; P = lambda a, b: np.stack([E[a, b], N[a, b], H[a, b] - d], -1)
            A, B, Cc, D = P(i, j), P(i + 1, j), P(i + 1, j + 1), P(i, j + 1); out[k] += [np.stack([A, B, Cc], 1), np.stack([A, Cc, D], 1)]
    return {k: np.concatenate(v) for k, v in out.items() if v}
def obrubniky(voz, area, hfun, skip, w=.2, L=1.5):
    """Žulový obrubník podél vozovky: horní plocha a svislá hrana. skip(e, n) = tady už je podrobná ulice."""
    T = []
    for p in shapely.get_parts(shapely.normalize(voz)):
        p = shapely.orient_polygons(p) if hasattr(shapely, "orient_polygons") else shapely.geometry.polygon.orient(p)
        for r in [p.exterior, *p.interiors]:
            c = np.array(shapely.segmentize(r, L).coords)[:-1]
            if len(c) < 3: continue
            a, b = np.roll(c, 1, 0), np.roll(c, -1, 0); d1 = c - a; d2 = b - c; d1 /= np.linalg.norm(d1, axis=1)[:, None] + 1e-9; d2 /= np.linalg.norm(d2, axis=1)[:, None] + 1e-9
            n = np.stack([-(d1 + d2)[:, 1], (d1 + d2)[:, 0]], 1); n /= np.maximum(np.linalg.norm(n, axis=1)[:, None], .5); q = c + n * w
            h = hfun(c[:, 0], c[:, 1]) + .012; edge = shapely.distance(shapely.points(c), area.exterior) < .3; bad = skip(c[:, 0], c[:, 1]) | edge; bad = bad | np.roll(bad, -1)
            O, Q, D = np.column_stack([c, h]), np.column_stack([q, h - .006]), np.column_stack([q, h - DROP - .04]); g = ~bad; f = lambda X: (X[g], np.roll(X, -1, 0)[g])
            (o1, o2), (q1, q2), (d1_, d2_) = f(O), f(Q), f(D); T += [np.stack([o1, o2, q2], 1), np.stack([o1, q2, q1], 1), np.stack([q1, q2, d2_], 1), np.stack([q1, d2_, d1_], 1)]
    return np.concatenate(T)
