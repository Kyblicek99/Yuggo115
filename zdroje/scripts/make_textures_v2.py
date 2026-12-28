"""Photorealistic procedural PBR textures v2: albedo (sRGB jpg), normal (_n.jpg, OpenGL +Y), roughness/metal (_r.jpg: G=rough, B=metal).
All maps tile seamlessly (periodic noise / periodic Voronoi)."""
import numpy as np, json, os, sys
from PIL import Image, ImageDraw
from scipy import ndimage
from scipy.spatial import cKDTree
OUT = "./textures"
tiles = json.load(open(f"{OUT}/tiles.json"))
N = 2048
f32 = np.float32

def fnoise(n, beta, seed, fmin=1.0, fmax=None):
    """periodic power-law noise, std 1"""
    r = np.random.default_rng(seed).standard_normal((n, n)).astype(f32)
    F = np.fft.rfft2(r); ky = np.fft.fftfreq(n)[:, None] * n; kx = np.fft.rfftfreq(n)[None, :] * n
    k = np.sqrt(kx ** 2 + ky ** 2); k[0, 0] = 1
    amp = k ** (-beta / 2); amp[k < fmin] = 0
    if fmax: amp *= np.exp(-(k / fmax) ** 2)
    out = np.fft.irfft2(F * amp, s=(n, n)).astype(f32); out -= out.mean(); return out / (out.std() + 1e-9)
def blur(a, s): return ndimage.gaussian_filter(a, s, mode="wrap")
def warp(a, dx, dy):
    n = a.shape[0]; yy, xx = np.mgrid[0:n, 0:n].astype(f32)
    return ndimage.map_coordinates(a, [(yy + dy) % n, (xx + dx) % n], order=1, mode="grid-wrap")
def voronoi(n, pts, k=2):
    t = cKDTree(pts, boxsize=n); yy, xx = np.mgrid[0:n, 0:n]
    q = np.stack([xx.ravel() + 0.5, yy.ravel() + 0.5], 1)
    d, i = t.query(q, k=k, workers=-1)
    return d[:, 0].reshape(n, n).astype(f32), d[:, 1].reshape(n, n).astype(f32), i[:, 0].reshape(n, n)
def sstep(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def ao_from(h, r, k):
    return np.clip(1 - k * np.maximum(blur(h, r) - h, 0), 0, 1)
def save(name, alb, height, strength, rough, metal=0.0, tile=None, size=N):
    alb = np.clip(alb, 0, 1)
    def rs(img, mode):
        if img.shape[0] == size: return img
        return np.asarray(Image.fromarray(img).resize((size, size), Image.LANCZOS))
    Image.fromarray(rs((alb ** (1 / 2.2) * 255 + 0.5).astype(np.uint8), "RGB")).save(f"{OUT}/{name}.jpg", quality=92)
    gx = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) / 2; gy = (np.roll(height, -1, 0) - np.roll(height, 1, 0)) / 2
    nx, ny, nz = -gx * strength, gy * strength, np.ones_like(height)
    l = np.sqrt(nx ** 2 + ny ** 2 + nz ** 2)
    nm = (np.stack([nx / l, ny / l, nz / l], -1) * 0.5 + 0.5) * 255 + 0.5
    Image.fromarray(rs(nm.astype(np.uint8), "RGB")).save(f"{OUT}/{name}_n.jpg", quality=93)
    r = np.clip(rough, 0.02, 1) * 255 + 0.5; r = np.broadcast_to(r, height.shape).astype(f32)
    mr = np.stack([np.full_like(r, 255), r, np.full_like(r, 255 * metal)], -1).astype(np.uint8)
    Image.fromarray(rs(mr, "RGB")).save(f"{OUT}/{name}_r.jpg", quality=92)
    if tile: tiles[name] = tile
    print("saved", name, alb.reshape(-1, 3).mean(0).round(3))
def lin(c): return (np.asarray(c, f32) / 255) ** 2.2        # sRGB 0..255 -> linear
def mix(a, b, t): return a + (b - a) * t
rng = np.random.default_rng(7)
ONLY = set(sys.argv[1:])
def want(n): return not ONLY or n in ONLY

# ------------------------------------------------------------------ cihla: red facing brick, stretcher bond
if want("cihla"):
    T = 1.82; ppm = N / T; nb, nc = 7, 24
    bw = N / nb; ch = N / nc; mort = 0.0105 * ppm
    yy, xx = np.mgrid[0:N, 0:N].astype(f32)
    row = np.floor(yy / ch).astype(int); off = (row % 2) * bw / 2
    xs = (xx + off) % N; col = np.floor(xs / bw).astype(int); bid = row * nb + col
    dx = np.minimum(xs - col * bw, (col + 1) * bw - xs); dy = np.minimum(yy - row * ch, (row + 1) * ch - yy)
    d = np.minimum(dx, dy) - mort / 2                                  # distance into the brick (px)
    rough_edge = 2.2 * blur(fnoise(N, 0.0, 11), 1.2) + 1.4 * fnoise(N, 2.0, 12, fmin=40)
    inside = sstep(0.0, 2.5, d - 0.8 + rough_edge * 0.8)
    nbk = nb * nc; pr = np.random.default_rng(3)
    hue = pr.normal(0, 1, nbk); val = pr.normal(0, 1, nbk); kind = pr.random(nbk)
    base_lo, base_hi = lin([150, 62, 40]), lin([196, 98, 62])
    t = np.clip(0.5 + 0.22 * val, 0, 1)[bid]
    bcol = mix(base_lo, base_hi, t[..., None])
    bcol *= (1 + 0.05 * hue[bid])[..., None] * np.array([1.0, 0.94, 0.9], f32)
    dark = (kind < 0.13)[bid]                                            # burnt / clinker bricks
    bcol = np.where(dark[..., None], bcol * np.array([0.62, 0.58, 0.6], f32), bcol)
    light = (kind > 0.93)[bid]
    bcol = np.where(light[..., None], bcol * np.array([1.12, 1.18, 1.15], f32), bcol)
    # flash: darker brick ends
    fx = (xs - col * bw) / bw; flash = (pr.random(nbk) < 0.35)[bid] * np.exp(-((np.minimum(fx, 1 - fx)) / 0.12) ** 2) * 0.25
    mott = 0.07 * fnoise(N, 2.2, 13, fmin=6) + 0.05 * fnoise(N, 1.0, 14, fmin=60)
    sand = (fnoise(N, 0.0, 15) > 2.4).astype(f32); sand = blur(sand, 0.6) * 0.35
    spots = (fnoise(N, 0.3, 16) > 2.9).astype(f32); spots = blur(spots, 0.7) * 0.5
    bc = bcol * (1 + mott - flash)[..., None] + sand[..., None] * lin([215, 170, 120]) - spots[..., None] * bcol * 0.6
    mcol = lin([162, 156, 145]) * (1 + 0.08 * fnoise(N, 0.6, 17) + 0.06 * fnoise(N, 2, 18, fmin=8))[..., None]
    alb = mix(mcol, bc, inside[..., None])
    hb = 1.0 + 0.10 * fnoise(N, 2.0, 19, fmin=8) + 0.05 * fnoise(N, 0.5, 20) - 0.4 * spots
    hm = 0.15 + 0.08 * fnoise(N, 0.4, 21)
    hgt = mix(hm, hb, inside) * 6.0
    ao = ao_from(hgt, 6, 0.10)
    alb *= ao[..., None]
    rough = mix(np.full_like(d, 0.95), 0.80 + 0.06 * fnoise(N, 1.5, 22, fmin=10), inside)
    save("cihla", alb, blur(hgt, 0.6), 1.2, rough, tile=T)

# ------------------------------------------------------------------ plasters
def plaster(name, col, T, grain_px, grain_amt, seed, size=N):
    g = (fnoise(N, 0.0, seed) > 1.6).astype(f32)
    grains = blur(g, grain_px * 0.6) * 3.0 + 0.6 * blur(fnoise(N, 0.0, seed + 1), grain_px * 0.5)
    trowel = fnoise(N, 2.6, seed + 2, fmin=3)
    hgt = grains * grain_amt + trowel * 1.2
    mott = 0.025 * fnoise(N, 2.4, seed + 3, fmin=2) + 0.012 * fnoise(N, 1.2, seed + 4, fmin=30)
    alb = lin(col) * (1 + mott)[..., None]
    alb *= (0.94 + 0.06 * ao_from(hgt, 2, 0.25))[..., None]
    rough = 0.88 + 0.04 * fnoise(N, 1.0, seed + 5)
    save(name, alb, hgt, 0.55, rough, tile=T, size=size)
# ------------------------------------------------------------------ beton_sloup: exposed concrete of the round columns, 1,1 m (one turn) x 2,2 m; spiral seam of the paper formwork, air pores, clouds (#257)
if want("beton_sloup"):
    yy, xx = np.mgrid[0:N, 0:N].astype(f32) / N; r = np.random.default_rng(257)
    obl = .6 * fnoise(N, 3.0, 41, 1) + .4 * fnoise(N, 2.4, 42, 3); jem = fnoise(N, 1.2, 43, 40); svis = blur(fnoise(N, 1.0, 44, 2), (110, 5)); svis /= svis.std()
    f = (yy * 11 + xx) % 1.0; d = np.minimum(f, 1 - f) * .2                                  # distance from the seam in metres, pitch 20 cm
    svar = np.exp(-(d / .0016) ** 2)
    pory = np.zeros((N, N), f32); kraj = np.zeros((N, N), f32)
    for _ in range(1500):
        a, cx, cy = min(.0045, .0007 + r.exponential(.0009)), r.uniform(0, 1), r.uniform(0, 1); sx, sy = a / 1.1 * N, a * r.uniform(.8, 1.2) / 2.2 * N; k = int(max(sx, sy) * 2 + 3); ix, iy = int(cx * N), int(cy * N)
        J, I = np.arange(iy - k, iy + k + 1), np.arange(ix - k, ix + k + 1); q = np.hypot((I[None] - cx * N) / sx, (J[:, None] - cy * N) / sy); sl = np.ix_(J % N, I % N); pory[sl] = np.maximum(pory[sl], np.clip(1.25 - q, 0, 1)); kraj[sl] = np.maximum(kraj[sl], np.clip(1 - np.abs(q - 1.35) * 2.2, 0, 1))
    t = 1 + .055 * obl + .018 * jem + .022 * svis - .10 * svar - .50 * np.clip(pory * 1.6, 0, 1) + .04 * kraj
    alb = lin([186, 181, 173]) * t[..., None] * (1 + np.stack([.012 * obl, 0 * obl, -.018 * obl], -1))
    save("beton_sloup", alb, -2.6 * blur(pory, 1.0) + .9 * blur(svar, 1.2) + .10 * jem + .25 * obl, 1.0, .74 + .05 * obl + .03 * jem + .12 * pory, tile=[1.1, 2.2], size=1024)

if want("omitka_krem"): plaster("omitka_krem", [246, 240, 224], 2.0, 1.4, 1.0, 31)
if want("rimsa"): plaster("rimsa", [226, 224, 218], 2.0, 0.9, 0.45, 41)
if want("fasada_plna"): plaster("fasada_plna", [236, 236, 234], 3.0, 1.7, 1.5, 51)

# ------------------------------------------------------------------ pavers (sandstone-coloured and grey concrete)
def pavers(name, T, pw, ph, joint, palette, joint_col, seed, stain=0.08, rough0=0.86):
    ppm = N / T; nx_, ny_ = int(round(T / pw)), int(round(T / ph))
    bw, bh = N / nx_, N / ny_
    yy, xx = np.mgrid[0:N, 0:N].astype(f32)
    row = np.floor(yy / bh).astype(int); off = (row % 2) * bw / 2
    xs = (xx + off) % N; col = np.floor(xs / bw).astype(int); bid = row * nx_ + col
    dx = np.minimum(xs - col * bw, (col + 1) * bw - xs); dy = np.minimum(yy - row * bh, (row + 1) * bh - yy)
    d = np.minimum(dx, dy) - joint * ppm / 2
    d = d + 1.0 * blur(fnoise(N, 0.0, seed), 1.0)
    bevel = sstep(0, 0.006 * ppm, d)                       # 6 mm chamfer
    pr = np.random.default_rng(seed + 1); nb = nx_ * ny_
    P = np.array([lin(c) for c in palette], f32); pick = pr.integers(0, len(P), nb); tv = pr.normal(0, 1, nb)
    pc = P[pick][bid] * (1 + 0.06 * tv[bid])[..., None]
    # two-tone mix inside the paver (sandstone-like blend)
    other = P[(pick + 1) % len(P)][bid]
    blend = sstep(0.2, 1.4, warp(fnoise(N, 2.8, seed + 2, fmin=4), 30 * fnoise(N, 2, seed + 3, fmin=2), 30 * fnoise(N, 2, seed + 4, fmin=2)))
    pc = mix(pc, other, (blend * 0.45)[..., None])
    grain = 0.07 * blur(fnoise(N, 0.0, seed + 5), 0.7) + 0.04 * fnoise(N, 1.6, seed + 6, fmin=20)
    pores = blur((fnoise(N, 0.0, seed + 7) > 2.7).astype(f32), 0.6) * 0.5
    st = stain * (fnoise(N, 2.6, seed + 8, fmin=1.5) * 0.6 + 0.4 * fnoise(N, 2.0, seed + 9, fmin=6))
    pc = pc * (1 + grain - st - pores * 0.5)[..., None]
    edge = np.exp(-np.maximum(d, 0) / (0.012 * ppm)) * 0.06              # slightly worn, lighter edges
    pc *= (1 + edge)[..., None]
    jc = lin(joint_col) * (1 + 0.15 * fnoise(N, 0.3, seed + 10))[..., None]
    m = sstep(0, 1.5, d)[..., None]
    alb = mix(jc, pc, m)
    hgt = (bevel * 1.0 + 0.04 * fnoise(N, 1.4, seed + 11, fmin=6) + 0.03 * grain - 0.15 * pores) * 5
    alb *= ao_from(hgt, 4, 0.12)[..., None]
    rough = mix(np.full_like(d, 0.97), rough0 + 0.05 * fnoise(N, 1.5, seed + 12, fmin=8) - st * 0.6, m[..., 0])
    save(name, alb, blur(hgt, 0.5), 1.3, rough, tile=T)
if want("dlazba_piskovec"):
    pavers("dlazba_piskovec", 1.6, 0.2, 0.1, 0.004,
           [[214, 196, 160], [200, 176, 136], [222, 208, 178], [190, 168, 128], [208, 190, 150]], [150, 136, 110], 61)
if want("dlazba"):
    pavers("dlazba", 1.6, 0.2, 0.1, 0.004,
           [[150, 148, 144], [136, 134, 131], [162, 160, 155], [128, 127, 125], [145, 141, 135]], [96, 92, 86], 71, stain=0.12, rough0=0.9)

# ------------------------------------------------------------------ asphalt with aggregate
if want("asfalt"):
    n_pts = 160000; pts = np.random.default_rng(81).random((n_pts, 2)) * N
    f1, f2, idx = voronoi(N, pts)
    sz = np.random.default_rng(82).uniform(0.55, 1.0, n_pts)[idx]
    edge = f2 - f1
    stone = sstep(0.6, 2.2, edge * sz * 1.4) * (np.random.default_rng(83).random(n_pts)[idx] < 0.55)
    sc = np.random.default_rng(84).uniform(0.18, 0.55, n_pts)[idx]; white = (np.random.default_rng(85).random(n_pts) < 0.04)[idx]
    sc = np.where(white, 0.75, sc)
    bit = 0.055 * (1 + 0.25 * fnoise(N, 1.0, 86))
    wear = 0.18 * fnoise(N, 2.6, 87, fmin=1.5)
    lum = mix(bit, sc * 0.55, stone) * (1 + wear)
    oil = np.clip(fnoise(N, 2.8, 88, fmin=2) - 1.6, 0, None) * 0.25
    lum *= (1 - oil)
    alb = lum[..., None] * np.array([1.0, 1.0, 1.02], f32)
    hgt = stone * 1.0 + 0.2 * fnoise(N, 1.8, 89, fmin=10)
    alb *= ao_from(hgt, 2, 0.4)[..., None]
    rough = 0.93 - 0.08 * stone + 0.05 * oil * -4
    save("asfalt", alb, hgt * 2.5, 1.0, rough, tile=4.0)

# ------------------------------------------------------------------ granite curbs (zula)
if want("zula"):
    n_pts = 260000; pts = np.random.default_rng(91).random((n_pts, 2)) * N
    f1, f2, idx = voronoi(N, pts)
    r = np.random.default_rng(92).random(n_pts)
    cols = np.where(r[:, None] < 0.05, lin([45, 45, 48]), np.where(r[:, None] < 0.35, lin([120, 120, 122]),
                    np.where(r[:, None] < 0.45, lin([205, 200, 195]), lin([168, 165, 160]))))
    cols = cols * np.random.default_rng(93).uniform(0.9, 1.1, (n_pts, 1))
    alb = blur(cols[idx].astype(f32), (0.5, 0.5, 0))
    b = sstep(0, 1.2, f2 - f1); alb *= (0.85 + 0.15 * b)[..., None]
    alb *= (1 + 0.06 * fnoise(N, 2.4, 94, fmin=2))[..., None]
    hgt = b * 0.6 + 0.4 * fnoise(N, 0.8, 95)
    rough = np.where(r[idx] < 0.05, 0.45, 0.72) + 0.05 * fnoise(N, 0.5, 96)
    save("zula", alb, hgt, 0.8, rough, tile=1.0)

# ------------------------------------------------------------------ metal roof (anthracite, matte coated)
if want("plech"):
    base = lin([96, 99, 104]) * (1 + 0.025 * fnoise(N, 2.5, 101, fmin=1) + 0.015 * fnoise(N, 0.8, 102))[..., None]
    hgt = 0.6 * fnoise(N, 3.0, 103, fmin=1, fmax=12) + 0.05 * fnoise(N, 0.5, 104)
    rough = 0.50 + 0.06 * fnoise(N, 2.0, 105, fmin=2) + 0.03 * fnoise(N, 0.5, 106)
    save("plech", base, hgt * 4, 1.0, rough, metal=0.35, tile=2.0)

# ------------------------------------------------------------------ grass: blade strokes
def grass_img(n, seed, density, cols, soil):
    rr = np.random.default_rng(seed)
    im = Image.new("RGB", (n, n), tuple(int(c) for c in soil)); dr = ImageDraw.Draw(im)
    for layer in range(3):
        k = density // 3
        x = rr.random(k) * n; y = rr.random(k) * n; L = rr.uniform(5, 16, k) * (0.7 + 0.3 * layer); a = rr.normal(-1.57, 0.6, k)
        ci = rr.integers(0, len(cols), k); sh = rr.uniform(0.65, 1.15, k) * (0.75 + 0.15 * layer)
        for xi, yi, li, ai, c, s in zip(x, y, L, a, ci, sh):
            col = tuple(int(min(255, v * s)) for v in cols[c]); x2, y2 = xi + np.cos(ai) * li, yi + np.sin(ai) * li
            for ox in (0, -n, n):
                for oy in (0, -n, n):
                    if (0 <= xi + ox <= n or 0 <= x2 + ox <= n) and (0 <= yi + oy <= n or 0 <= y2 + oy <= n):
                        dr.line([(xi + ox, yi + oy), (x2 + ox, y2 + oy)], fill=col, width=2)
    return np.asarray(im).astype(f32) / 255
if want("trava"):
    img = grass_img(N, 111, 900000, [(78, 112, 42), (96, 130, 50), (64, 96, 36), (120, 140, 60), (140, 146, 72), (58, 84, 34)], (52, 58, 30))
    alb = img ** 2.2 * np.array([0.92, 1.18, 1.25], f32)
    alb *= (1 + 0.15 * fnoise(N, 2.5, 112, fmin=2))[..., None] * np.array([1, 1.0, 0.95], f32)
    hgt = blur(img.mean(-1), 0.6) * 6
    save("trava", alb, hgt, 1.2, 0.95 + 0 * hgt, tile=2.5)

# ------------------------------------------------------------------ soil with pebbles
if want("zemina"):
    n_pts = 9000; pts = np.random.default_rng(121).random((n_pts, 2)) * N
    f1, f2, idx = voronoi(N, pts); peb = (np.random.default_rng(122).random(n_pts) < 0.12)[idx] * sstep(1, 6, f2 - f1)
    clod = fnoise(N, 2.2, 123, fmin=3); fine = fnoise(N, 0.6, 124)
    soil = lin([92, 70, 50]) * (1 + 0.18 * clod + 0.1 * fine)[..., None]
    pc = lin([150, 140, 125]) * np.random.default_rng(125).uniform(0.6, 1.2, n_pts)[idx][..., None]
    alb = mix(soil, pc, peb[..., None])
    hgt = clod * 0.8 + fine * 0.3 + peb * 2.5
    alb *= ao_from(hgt, 3, 0.25)[..., None]
    save("zemina", alb, hgt * 3, 1.0, 0.97 - 0.15 * peb, tile=1.0)

# ------------------------------------------------------------------ sedum green roof: rosettes
if want("sedum"):
    n_pts = 22000; pts = np.random.default_rng(131).random((n_pts, 2)) * N
    f1, f2, idx = voronoi(N, pts)
    rr_ = np.random.default_rng(132)
    P = np.array([lin(c) for c in ([96, 132, 52], [120, 150, 60], [150, 120, 60], [140, 70, 50], [80, 116, 46], [170, 160, 80])], f32)
    pick = rr_.choice(len(P), n_pts, p=[0.3, 0.25, 0.12, 0.08, 0.15, 0.1])
    c = P[pick][idx]
    rad = np.clip(f1 / (0.5 * (f1 + f2) + 1e-6), 0, 1)
    leaf = 0.5 + 0.5 * np.cos(np.arctan2(*np.gradient(f1)) * 5)
    sh = (1 - rad ** 2) * (0.75 + 0.25 * leaf)
    c = blur(c, (1.2, 1.2, 0)); alb = c * (0.45 + 0.65 * sh)[..., None] * (1 + 0.15 * fnoise(N, 0.8, 133))[..., None]
    gap = sstep(0, 2, f2 - f1); alb = mix(lin([40, 36, 26]), alb, gap[..., None])
    hgt = sh * gap * 3
    save("sedum", alb, hgt, 1.2, 0.85 + 0 * hgt, tile=2.0)

# ------------------------------------------------------------------ clay roof tiles (neutral luminance, tinted by building colour)
if want("strecha_tasky"):
    yy, xx = np.mgrid[0:N, 0:N].astype(f32)
    ncol, nrow = 10, 6; tw, th = N / ncol, N / nrow
    row = np.floor(yy / th).astype(int); off = (row % 2) * tw / 2; xs = (xx + off) % N
    col = np.floor(xs / tw).astype(int); tid = row * ncol + col
    u = (xs - col * tw) / tw; v = (yy - row * th) / th
    prof = 0.5 + 0.5 * np.cos(2 * np.pi * u)                    # one roll per tile
    lip = sstep(0.82, 1.0, v)                                    # overlap: lower edge of the tile above casts a shadow
    tv = np.random.default_rng(141).normal(0, 1, ncol * nrow)[tid]
    lum = 0.70 * (1 + 0.07 * tv) * (1 + 0.06 * fnoise(N, 2.0, 142, fmin=6)) * (0.78 + 0.22 * prof) * (1 - 0.35 * sstep(0.0, 0.08, 1 - v) * 0 - 0.32 * sstep(0.0, 0.06, v))
    moss = np.clip(fnoise(N, 2.4, 143, fmin=3) - 1.2, 0, None) * 0.3
    alb = lum[..., None] * np.array([1, 1, 1], f32); alb = mix(alb, alb * np.array([0.7, 0.75, 0.6], f32), moss[..., None])
    hgt = prof * 2 + (1 - v) * 1.5 - lip * 0 + 0.1 * fnoise(N, 1, 144)
    save("strecha_tasky", alb, blur(hgt, 1.0) * 3, 1.0, 0.8 + 0.1 * moss, tile=2.0)

# ------------------------------------------------------------------ wood boards
if want("drevo"):
    yy, xx = np.mgrid[0:N, 0:N].astype(f32)
    nb = 12; bw = N / nb; b = np.floor(xx / bw).astype(int); u = (xx - b * bw) / bw
    ph = np.random.default_rng(151).random(nb)[b] * 50
    def streak(seed, sy):
        n0 = fnoise(N, 2.0, seed, fmin=2); return ndimage.map_coordinates(n0, [(yy / sy + b * 97) % N, xx], order=1, mode="grid-wrap")
    w1 = streak(152, 14); w2 = streak(153, 30)
    rings = 0.5 + 0.5 * np.sin(2 * np.pi * (u * 7 + 0.9 * w1) + ph)
    fine = 0.5 + 0.5 * np.sin(2 * np.pi * (u * 40 + 1.5 * w2))
    alb = mix(lin([118, 80, 48]), lin([170, 124, 80]), (0.65 * rings + 0.35 * fine)[..., None])
    alb *= (1 + 0.08 * np.random.default_rng(154).normal(0, 1, nb)[b])[..., None] * (1 + 0.06 * fnoise(N, 2.2, 155, fmin=3))[..., None]
    gap = sstep(0, 0.02, np.minimum(u, 1 - u)); alb *= (0.25 + 0.75 * gap)[..., None]
    save("drevo", alb, gap * 3 + rings * 0.3, 1.0, 0.8 + 0 * u, tile=1.5)

json.dump(tiles, open(f"{OUT}/tiles.json", "w"))
