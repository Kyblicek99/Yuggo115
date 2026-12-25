"""v3 refinements: irregular bricks & pavers (per-element insets, rounded/chipped edges, joint dirt), sedum rosettes."""
import sys, numpy as np
sys.argv = [sys.argv[0], "__none__"]
exec(open("./scripts/make_textures_v2.py").read().split("# ------------------------------------------------------------------ cihla")[0])
import json
def layout(T, ew, eh, joint, jit, rmin, rmax, seed, bond=0.5):
    """running-bond layout. returns element id, signed inside distance (px), u,v in [0,1] across the element"""
    ppm = N / T; nx_, ny_ = int(round(T / ew)), int(round(T / eh)); bw, bh = N / nx_, N / ny_
    yy, xx = np.mgrid[0:N, 0:N].astype(f32)
    row = np.floor(yy / bh).astype(int); off = (row % 2) * bw * bond
    xs = (xx + off) % N; col = np.floor(xs / bw).astype(int); bid = row * nx_ + col
    pr = np.random.default_rng(seed); ne = nx_ * ny_
    ins = pr.uniform(0, jit * ppm, (ne, 4)).astype(f32); rad = pr.uniform(rmin * ppm, rmax * ppm, ne).astype(f32)
    tilt = pr.normal(0, 0.004, ne).astype(f32)
    lx = xs - (col + 0.5) * bw; ly = yy - (row + 0.5) * bh
    il, ir, it, ib = ins[bid, 0], ins[bid, 1], ins[bid, 2], ins[bid, 3]
    hx = bw / 2 - joint * ppm / 2 - (il + ir) / 2; hy = bh / 2 - joint * ppm / 2 - (it + ib) / 2
    px = lx - (il - ir) / 2 + ly * tilt[bid]; py = ly - (it - ib) / 2 - lx * tilt[bid]
    r = np.minimum(rad[bid], np.minimum(hx, hy) * 0.5)
    qx = np.abs(px) - (hx - r); qy = np.abs(py) - (hy - r)
    d = np.sqrt(np.maximum(qx, 0) ** 2 + np.maximum(qy, 0) ** 2) + np.minimum(np.maximum(qx, qy), 0) - r
    u = (px + hx) / (2 * hx); v = (py + hy) / (2 * hy)
    return bid, -d, u, v, ne, ppm

def chips(seed, amt):
    c = np.clip(fnoise(N, 1.2, seed, fmin=25) - 1.0, 0, None) * amt + np.clip(fnoise(N, 0.6, seed + 1) - 2.2, 0, None) * amt * 0.6
    return c

# ------------------------------------------------------------------ brick
def brick():
    T = 1.82
    bid, d, u, v, ne, ppm = layout(T, 0.26, 0.0758, 0.0105, 0.0018, 0.0015, 0.004, 3)
    d = d - chips(201, 3.0)
    inside = sstep(0.0, 1.8, d)
    pr = np.random.default_rng(5); val = pr.normal(0, 1, ne); hue = pr.normal(0, 1, ne); kind = pr.random(ne)
    lo, hi = lin([186, 88, 64]), lin([226, 130, 98])
    t = np.clip(0.5 + 0.22 * val, 0, 1)[bid]
    bc = mix(lo, hi, t[..., None]) * (1 + 0.05 * hue[bid])[..., None] * np.array([1, 0.95, 0.9], f32)
    grad = (pr.normal(0, 0.06, ne)[bid] * (u - 0.5) + pr.normal(0, 0.04, ne)[bid] * (v - 0.5))
    burnt = (kind < 0.08)[bid]; bc = np.where(burnt[..., None], bc * np.array([0.74, 0.68, 0.7], f32), bc)
    pale = (kind > 0.80)[bid]; bc = np.where(pale[..., None], mix(bc, lin([234, 182, 156]), 0.55), bc)
    wash = (pr.random(ne) < 0.25)[bid] * np.clip(fnoise(N, 2.0, 215, fmin=12) * 0.5 + 0.3, 0, 1) * 0.22
    bc = mix(bc, lin([236, 222, 208]), wash[..., None])
    endflash = (pr.random(ne) < 0.35)[bid] * np.exp(-(np.minimum(u, 1 - u) / 0.1) ** 2) * 0.28
    kiln = np.clip(fnoise(N, 2.0, 202, fmin=10) - 0.9, 0, None) * 0.25
    mott = 0.06 * fnoise(N, 2.2, 203, fmin=8) + 0.05 * fnoise(N, 1.0, 204, fmin=80)
    specks = blur((fnoise(N, 0.0, 205) > 2.8).astype(f32), 0.6) * 0.55
    sand = blur((fnoise(N, 0.0, 206) > 2.5).astype(f32), 0.6) * 0.30
    bcol = bc * (1 + mott + grad - endflash - kiln)[..., None] + sand[..., None] * lin([220, 175, 125]) - specks[..., None] * bc * 0.7
    # mortar: warm grey, sandy, with lime nodules, dirt near the brick edges
    mcol = lin([214, 208, 196]) * (1 + 0.10 * fnoise(N, 0.5, 207) + 0.07 * fnoise(N, 2, 208, fmin=10))[..., None]
    lime = blur((fnoise(N, 0.3, 209) > 2.6).astype(f32), 0.8)
    mcol = mix(mcol, lin([205, 200, 188]), (lime * 0.6)[..., None])
    mcol *= (1 - 0.18 * np.exp(-np.maximum(-d, 0) / 3.0))[..., None]
    alb = mix(mcol, bcol, inside[..., None])
    # height: slightly domed, pitted brick face; recessed sandy mortar
    dome = 1 - (2 * u - 1) ** 8 * 0.3 - (2 * v - 1) ** 6 * 0.3
    pits = blur((fnoise(N, 0.2, 210) > 2.5).astype(f32), 1.0)
    hb = 1.2 + 0.25 * dome + 0.10 * fnoise(N, 2.0, 211, fmin=10) + 0.05 * fnoise(N, 0.6, 212) - 0.6 * pits - 0.3 * specks
    hb += 0.25 * sstep(0, 6, d)
    hm = 0.15 + 0.10 * fnoise(N, 0.4, 213) + 0.1 * lime
    hgt = mix(hm, hb, inside) * 6
    alb *= ao_from(hgt, 5, 0.09)[..., None]
    alb *= (1 - 0.25 * pits * inside)[..., None]
    rough = mix(np.full_like(d, 0.96), 0.78 + 0.07 * fnoise(N, 1.5, 214, fmin=10) + 0.1 * pits, inside)
    save("cihla", alb, blur(hgt, 0.5), 1.25, rough, tile=T)

# ------------------------------------------------------------------ pavers
def paver(name, palette, joint_col, seed, stain=0.10, rough0=0.86, blend_amt=0.45, layer=0.04):
    T = 1.6
    bid, d, u, v, ne, ppm = layout(T, 0.2, 0.1, 0.0035, 0.0015, 0.002, 0.006, seed)
    d = d - chips(seed + 50, 4.0)
    m = sstep(0.0, 1.5, d)
    bevel = sstep(0, 0.006 * ppm, d)
    pr = np.random.default_rng(seed + 1)
    P = np.array([lin(c) for c in palette], f32); pick = pr.integers(0, len(P), ne); tv = pr.normal(0, 1, ne)
    pc = P[pick][bid] * (1 + 0.05 * tv[bid])[..., None]
    other = P[(pick + 1 + pr.integers(0, len(P) - 1, ne)) % len(P)][bid]
    wx = 40 * fnoise(N, 2, seed + 3, fmin=2); wy = 40 * fnoise(N, 2, seed + 4, fmin=2)
    bl = sstep(0.1, 1.5, warp(fnoise(N, 2.6, seed + 2, fmin=4), wx, wy))
    pc = mix(pc, other, (bl * blend_amt)[..., None])
    # sandstone bedding layers (faint bands across each stone, random direction per stone)
    ang = pr.uniform(0, np.pi, ne)[bid]; yy, xx = np.mgrid[0:N, 0:N].astype(f32)
    bands = np.sin((xx * np.cos(ang) + yy * np.sin(ang)) / 9.0 + 3 * fnoise(N, 2.4, seed + 5, fmin=4)) * layer
    grain = 0.07 * blur(fnoise(N, 0.0, seed + 6), 0.7) + 0.035 * fnoise(N, 1.6, seed + 7, fmin=20)
    pores = blur((fnoise(N, 0.0, seed + 8) > 2.7).astype(f32), 0.6)
    st = stain * (0.6 * np.clip(fnoise(N, 2.4, seed + 9, fmin=1.5), -1, None) + 0.4 * fnoise(N, 2.0, seed + 10, fmin=6))
    lichen = blur((fnoise(N, 1.0, seed + 11, fmin=20) > 2.4).astype(f32), 1.5) * 0.5
    edge_dirt = np.exp(-np.maximum(d, 0) / (0.010 * ppm)) * (0.10 + 0.06 * fnoise(N, 1.2, seed + 12, fmin=30))
    pc = pc * (1 + grain + bands - st - 0.45 * pores - edge_dirt)[..., None]
    pc = mix(pc, pc * np.array([0.55, 0.55, 0.5], f32), (lichen * 0.6)[..., None])
    jc = lin(joint_col) * (1 + 0.20 * fnoise(N, 0.3, seed + 13) + 0.1 * fnoise(N, 2, seed + 14, fmin=10))[..., None]
    moss = blur((fnoise(N, 1.0, seed + 15, fmin=10) > 1.6).astype(f32), 1.0)
    jc = mix(jc, lin([70, 82, 40]), (moss * 0.5)[..., None])
    alb = mix(jc, pc, m[..., None])
    hgt = (bevel * 1.0 + 0.04 * fnoise(N, 1.4, seed + 16, fmin=6) + 0.03 * grain - 0.12 * pores) * 5 + (1 - m) * 0.4 * blur(fnoise(N, 0.2, seed + 17), 0.8)
    alb *= ao_from(hgt, 4, 0.10)[..., None]
    rough = mix(np.full_like(d, 0.97), rough0 + 0.05 * fnoise(N, 1.5, seed + 18, fmin=8) - st * 0.5, m)
    save(name, alb, blur(hgt, 0.5), 1.25, rough, tile=T)

# ------------------------------------------------------------------ sedum rosettes
def sedum():
    n_pts = 26000; pts = np.random.default_rng(131).random((n_pts, 2)) * N
    t = cKDTree(pts, boxsize=N); yy, xx = np.mgrid[0:N, 0:N]
    q = np.stack([xx.ravel() + 0.5, yy.ravel() + 0.5], 1); dd, ii = t.query(q, k=1, workers=-1)
    dd = dd.reshape(N, N).astype(f32); ii = ii.reshape(N, N)
    dx = (q[:, 0] - pts[ii.ravel(), 0]).reshape(N, N); dy = (q[:, 1] - pts[ii.ravel(), 1]).reshape(N, N)
    dx = (dx + N / 2) % N - N / 2; dy = (dy + N / 2) % N - N / 2
    pr = np.random.default_rng(132)
    R = pr.uniform(9, 15, n_pts)[ii]; ph = pr.uniform(0, 6.3, n_pts)[ii]; nl = pr.choice([5, 6, 8], n_pts)[ii]
    th = np.arctan2(dy, dx); rr = dd / R
    petal = 0.55 + 0.45 * np.abs(np.cos(nl * th / 2 + ph))
    shape = np.clip(1 - rr / petal, 0, 1)
    P = np.array([lin(c) for c in ([92, 128, 50], [116, 146, 58], [136, 140, 64], [150, 92, 60], [84, 112, 44], [168, 150, 78])], f32)
    pick = pr.choice(len(P), n_pts, p=[0.3, 0.24, 0.14, 0.08, 0.16, 0.08])
    c = P[pick][ii]
    tip = lin([170, 80, 60]); c = mix(c, tip, (np.clip(rr / petal - 0.6, 0, 1) * 0.6 * (pr.random(n_pts)[ii] < 0.4))[..., None])
    alb = c * (0.55 + 0.6 * shape ** 0.6)[..., None] * (1 + 0.12 * fnoise(N, 1.2, 133))[..., None]
    ground = lin([52, 46, 34]) * (1 + 0.3 * fnoise(N, 0.6, 134))[..., None]
    cov = sstep(0.0, 0.08, shape)
    alb = mix(ground, alb, cov[..., None])
    hgt = shape ** 0.7 * 3 + 0.3 * fnoise(N, 0.8, 135)
    alb *= ao_from(hgt, 3, 0.25)[..., None]
    save("sedum", alb, hgt, 1.1, 0.8 + 0.15 * (1 - cov), tile=2.0)

want_ = set(sys_args := __import__("os").environ.get("TEX", "cihla dlazba_piskovec dlazba sedum").split())
if "cihla" in want_: brick()
if "dlazba_piskovec" in want_:
    paver("dlazba_piskovec", [[214, 196, 160], [200, 176, 136], [224, 210, 180], [188, 164, 124], [206, 186, 146], [196, 182, 156]], [138, 124, 100], 61)
if "dlazba" in want_:
    paver("dlazba", [[178, 176, 172], [170, 168, 164], [186, 184, 179], [164, 163, 160], [174, 171, 165]], [122, 118, 112], 71, stain=0.08, rough0=0.9, blend_amt=0.15, layer=0.0)
if "sedum" in want_: sedum()

def asphalt():
    n_pts = 160000; pts = np.random.default_rng(81).random((n_pts, 2)) * N
    f1, f2, idx = voronoi(N, pts)
    sz = np.random.default_rng(82).uniform(0.55, 1.0, n_pts)[idx]
    stone = sstep(0.6, 2.2, (f2 - f1) * sz * 1.4) * (np.random.default_rng(83).random(n_pts)[idx] < 0.6)
    sc = np.random.default_rng(84).uniform(0.22, 0.50, n_pts)[idx]
    bit = 0.11 * (1 + 0.2 * fnoise(N, 1.0, 86))
    wear = 0.12 * fnoise(N, 2.6, 87, fmin=1.5)
    lum = mix(bit, sc, stone * 0.7) * (1 + wear)
    # cracks: thin meandering lines
    cn = warp(fnoise(N, 2.2, 301, fmin=2), 40 * fnoise(N, 2, 302, fmin=2), 40 * fnoise(N, 2, 303, fmin=2))
    crack = np.exp(-np.abs(cn) / 0.035) * (fnoise(N, 2.5, 304, fmin=1.5) > 0.6)
    lum *= (1 - 0.55 * crack)
    tar = np.exp(-np.abs(fnoise(N, 2.2, 305, fmin=2)) / 0.06) * (fnoise(N, 2.5, 306, fmin=1.5) > 1.0)   # sealed (tar) cracks
    lum = mix(lum, 0.03, tar * 0.8)
    oil = np.clip(fnoise(N, 2.8, 88, fmin=2) - 1.7, 0, None) * 0.25
    lum *= (1 - oil)
    alb = lum[..., None] * np.array([1.0, 1.0, 1.02], f32)
    hgt = stone * 1.0 + 0.2 * fnoise(N, 1.8, 89, fmin=10) - crack * 1.5 + tar * 0.3
    alb *= ao_from(hgt, 2, 0.35)[..., None]
    rough = 0.92 - 0.06 * stone - 0.35 * tar
    save("asfalt", alb, hgt * 2.5, 1.0, rough, tile=4.0)
def curb():
    base = lin([166, 164, 158]) * (1 + 0.05 * fnoise(N, 2.4, 311, fmin=2) + 0.04 * fnoise(N, 0.8, 312))[..., None]
    pores = blur((fnoise(N, 0.0, 313) > 2.5).astype(f32), 0.7)
    agg = np.clip(fnoise(N, 0.3, 314) - 1.6, 0, None)
    alb = base * (1 - 0.35 * pores - 0.10 * agg)[..., None]
    dirt = np.clip(fnoise(N, 2.6, 315, fmin=1.5) - 0.5, 0, None) * 0.12; alb *= (1 - dirt)[..., None]
    hgt = 0.3 * fnoise(N, 1.0, 316) - pores * 1.2
    save("zula", alb, hgt, 0.9, 0.85 + 0.05 * pores, tile=1.0)
want2 = set(__import__("os").environ.get("TEX2", "").split())
if "asfalt" in want2: asphalt()
if "zula" in want2: curb()
json.dump(tiles, open(f"{OUT}/tiles.json", "w"))

def brick_face():
    """surface of individual modelled bricks (mortar is geometry): tile 0.5 m"""
    pr = np.random.default_rng(401)
    base = mix(lin([190, 92, 66]), lin([226, 134, 102]), np.clip(0.5 + 0.35 * fnoise(N, 2.8, 402, fmin=2), 0, 1)[..., None])
    pale = np.clip(fnoise(N, 2.6, 403, fmin=2) - 0.6, 0, 1); base = mix(base, lin([234, 182, 156]), (pale * 0.6)[..., None])
    wash = np.clip(fnoise(N, 2.2, 404, fmin=4) - 0.8, 0, 1) * 0.25; base = mix(base, lin([236, 222, 208]), wash[..., None])
    mott = 0.06 * fnoise(N, 2.0, 405, fmin=10) + 0.04 * fnoise(N, 1.0, 406, fmin=60)
    specks = blur((fnoise(N, 0.0, 407) > 2.8).astype(f32), 0.7) * 0.6
    sand = blur((fnoise(N, 0.0, 408) > 2.5).astype(f32), 0.7) * 0.3
    pits = blur((fnoise(N, 0.2, 409) > 2.5).astype(f32), 1.2)
    alb = base * (1 + mott)[..., None] + sand[..., None] * lin([225, 180, 130]) - specks[..., None] * base * 0.7
    alb *= (1 - 0.3 * pits)[..., None]
    hgt = 0.12 * fnoise(N, 2.0, 410, fmin=10) + 0.05 * fnoise(N, 0.6, 411) - 0.6 * pits - 0.3 * specks
    save("cihla_kus", alb, hgt * 6, 1.1, 0.8 + 0.1 * pits, tile=0.5)
if "cihla_kus" in set(__import__("os").environ.get("TEX3", "").split()): brick_face()
json.dump(tiles, open(f"{OUT}/tiles.json", "w"))
