"""Procedural, tileable PBR textures (albedo jpg + normal jpg) for the house materials.
Tile sizes in metres are written to textures/tiles.json."""
import numpy as np, json, os
from PIL import Image
from scipy import ndimage
OUT = "./textures"; os.makedirs(OUT, exist_ok=True)
N = 2048
HI = {'cihla','omitka','rimsa','plech','dlazba','asfalt','fasada_okna','strecha_tasky'}
rng = np.random.default_rng(42)

def noise(scale_px, n=N, seed=None):
    r = np.random.default_rng(seed).standard_normal((n, n))
    f = ndimage.gaussian_filter(r, scale_px * N / 1024, mode="wrap"); f -= f.mean(); return f / (f.std() + 1e-9)
def fbm(scales, weights, seed=0):
    return sum(w * noise(s, seed=seed + i) for i, (s, w) in enumerate(zip(scales, weights)))
def save(name, alb, height, strength, tile):
    alb = np.clip(alb, 0, 1)
    if name not in HI:
        alb = alb[::2, ::2]
        if height is not None: height = height[::2, ::2]
    Image.fromarray((alb * 255).astype(np.uint8)).save(f"{OUT}/{name}.jpg", quality=88)
    if height is not None:
        gy, gx = np.gradient(height)
        # gradient with wrap
        gx = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) / 2; gy = (np.roll(height, -1, 0) - np.roll(height, 1, 0)) / 2
        nx, ny, nz = -gx * strength, gy * strength, np.ones_like(height)
        l = np.sqrt(nx ** 2 + ny ** 2 + nz ** 2)
        nm = np.stack([nx / l, ny / l, nz / l], -1) * 0.5 + 0.5
        Image.fromarray((nm * 255).astype(np.uint8)).save(f"{OUT}/{name}_n.jpg", quality=92)
    tiles[name] = tile
def hsv2rgb(h, s, v):
    i = np.floor(h * 6) % 6; f = h * 6 - np.floor(h * 6); p = v * (1 - s); q = v * (1 - f * s); t = v * (1 - (1 - f) * s)
    return np.choose(i.astype(int), [np.stack([v, t, p]), np.stack([q, v, p]), np.stack([p, v, t]), np.stack([p, q, v]), np.stack([t, p, v]), np.stack([v, p, q])]).T if np.ndim(h) else None
tiles = {}
yy, xx = np.mgrid[0:N, 0:N]

# ---------- 1. brick wall, running bond (Terca red), tile 1.8 m ----------
T = 1.8; ppm = N / T
course = 0.075 * ppm; blen = 0.225 * ppm; mort = 0.010 * ppm
row = (yy // course).astype(int); off = (row % 2) * blen / 2
col = ((xx + off) // blen).astype(int) % int(round(T / 0.225))
inx = ((xx + off) % blen); iny = (yy % course)
edge = np.minimum(np.minimum(inx, blen - inx), np.minimum(iny, course - iny))
brick_id = row * 100 + col
ids, inv = np.unique(brick_id, return_inverse=True); inv = inv.reshape(N, N)
nb = len(ids)
h = rng.uniform(0.022, 0.042, nb); s = rng.uniform(0.56, 0.66, nb); v = rng.uniform(0.62, 0.74, nb)
burnt = rng.random(nb) < 0.035; v[burnt] *= 0.72; s[burnt] *= 0.8
light = rng.random(nb) < 0.07; v[light] = np.minimum(v[light] * 1.18, 0.82); s[light] *= 0.85
def hsv(h, s, v):
    c = v * s; hp = (h * 6) % 6; x = c * (1 - abs(hp % 2 - 1)); m = v - c
    z = np.zeros_like(c); r = np.select([hp < 1, hp < 2, hp < 3, hp < 4, hp < 5, hp >= 5], [c, x, z, z, x, c])
    g = np.select([hp < 1, hp < 2, hp < 3, hp < 4, hp < 5, hp >= 5], [x, c, c, x, z, z])
    b = np.select([hp < 1, hp < 2, hp < 3, hp < 4, hp < 5, hp >= 5], [z, z, x, c, c, x]); return np.stack([r + m, g + m, b + m], -1)
bc = hsv(h, s, v)[inv]
grain = fbm([0.7, 2, 6], [0.5, 0.35, 0.25], 1)
speck = (noise(0.6, seed=9) > 2.2) * -0.18
bc = bc * (1 + 0.07 * grain[..., None] + speck[..., None])
bc *= (0.86 + 0.14 * np.clip(edge / (0.012 * ppm), 0, 1))[..., None]          # darker arrises
mo = np.array([0.70, 0.67, 0.61]) * (1 + 0.06 * fbm([1, 4], [0.6, 0.4], 3))[..., None]
ism = edge < mort / 2
alb = np.where(ism[..., None], mo, bc)
hgt = np.clip(edge / (0.006 * ppm), 0, 1) * 1.0 + 0.08 * grain; hgt[ism] = -0.3 + 0.05 * grain[ism]
save("cihla", alb, ndimage.gaussian_filter(hgt, 0.8, mode="wrap"), 2.2, T)

# ---------- 2. solid brick surface (individually modelled bricks), tile 0.5 m ----------
g = fbm([0.8, 3, 10], [0.5, 0.35, 0.3], 11)
alb = np.array([0.66, 0.33, 0.22])[None, None] * (1 + 0.08 * g[..., None] + ((noise(0.6, seed=12) > 2.1) * -0.2)[..., None])
save("cihla_kus", alb, g, 1.2, 0.5)

# ---------- 3. plaster (cream), tile 2 m ----------
g = fbm([0.6, 1.5], [0.6, 0.4], 21); blot = fbm([40, 120], [0.6, 0.4], 22)
alb = np.array([0.915, 0.89, 0.835])[None, None] * (1 + 0.010 * g[..., None] + 0.008 * blot[..., None])
save("omitka", alb, g, 0.5, 2.0)
# cornices / window surrounds: smoother light grey
g = fbm([0.8, 2], [0.6, 0.4], 31); blot = fbm([60], [1], 32)
alb = np.array([0.835, 0.825, 0.800])[None, None] * (1 + 0.008 * g[..., None] + 0.012 * blot[..., None])
save("rimsa", alb, g, 0.5, 2.0)

# ---------- 4. standing-seam metal roof (titanium zinc, dark grey), tile 2 m, seams every 0.5 m along v ----------
T = 2.0; ppm = N / T; pitch = 0.5 * ppm
d = np.abs(((xx + pitch / 2) % pitch) - pitch / 2)
seam = np.exp(-(d / (0.012 * ppm)) ** 2)
panel = ((xx + pitch / 2) // pitch).astype(int) % 4
pv = np.array([1.0, 0.97, 1.025, 0.985])[panel]
streak = ndimage.gaussian_filter(rng.standard_normal((N, N)), (80, 2.4), mode="wrap"); streak /= streak.std()
base = np.array([0.36, 0.375, 0.39])
alb = base[None, None] * (pv * (1 + 0.025 * streak + 0.02 * fbm([2], [1], 41)) + 0.10 * seam)[..., None]
hgt = seam * 3.0 + 0.04 * ndimage.gaussian_filter(rng.standard_normal((N, N)), (60, 12), mode="wrap") * 10
save("plech", alb, hgt, 3.0, T)

# ---------- 5. concrete pavers 200x100, tile 1.6 m ----------
T = 1.6; ppm = N / T; pl, pw, j = 0.2 * ppm, 0.1 * ppm, 0.004 * ppm
row = (yy // pw).astype(int); off = (row % 2) * pl / 2
col = ((xx + off) // pl).astype(int)
inx = (xx + off) % pl; iny = yy % pw
edge = np.minimum(np.minimum(inx, pl - inx), np.minimum(iny, pw - iny))
pid = (row * 1000 + col) % 99991; rv = np.random.default_rng(5).uniform(0.9, 1.08, 99991)[pid]
g = fbm([0.7, 2.5, 30], [0.5, 0.3, 0.3], 51)
alb = np.array([0.58, 0.57, 0.545])[None, None] * (rv * (1 + 0.05 * g))[..., None]
alb *= (0.8 + 0.2 * np.clip(edge / (0.008 * ppm), 0, 1))[..., None]
alb[edge < j] = [0.30, 0.29, 0.27]
hgt = np.clip(edge / (0.008 * ppm), 0, 1) + 0.05 * g
save("dlazba", alb, ndimage.gaussian_filter(hgt, 0.7, mode="wrap"), 2.0, T)

# ---------- 6. lawn, tile 2.5 m ----------
img = np.zeros((N, N, 3)); r2 = np.random.default_rng(61)
base = np.array([0.30, 0.42, 0.17]); img[:] = base * 0.8
patch = fbm([25, 80], [0.6, 0.4], 62)
for k in range(360000):
    x, y = r2.integers(0, N, 2); L = r2.integers(8, 24); a = r2.uniform(0, np.pi)
    dx, dy = np.cos(a), np.sin(a); col = base * r2.uniform(0.75, 1.35) * np.array([r2.uniform(0.9, 1.15), 1, r2.uniform(0.8, 1.1)])
    for t in range(L):
        img[(y + int(dy * t)) % N, (x + int(dx * t)) % N] = col
img *= (1 + 0.10 * patch)[..., None]; img = ndimage.gaussian_filter(img, (0.5, 0.5, 0))
save("trava", img, img.mean(-1) * 4, 1.5, 2.5)

# ---------- 7. extensive green roof (sedum), tile 2 m ----------
g1 = fbm([3, 8], [0.6, 0.4], 71); g2 = fbm([2, 12], [0.5, 0.5], 72)
c1 = np.array([0.42, 0.52, 0.22]); c2 = np.array([0.60, 0.58, 0.28]); c3 = np.array([0.55, 0.32, 0.24])
w2 = np.clip(g1 * 0.6, 0, 1)[..., None]; w3 = np.clip(g2 - 1.0, 0, 1)[..., None]
alb = c1 * (1 - w2) + c2 * w2; alb = alb * (1 - w3) + c3 * w3
alb *= (1 + 0.15 * fbm([0.7, 1.5], [0.6, 0.4], 73))[..., None]
save("sedum", alb, fbm([1, 3], [0.6, 0.4], 74), 2.0, 2.0)

# ---------- 8. sectional garage door (anthracite), tile 2.5 m, panels every 0.5 m ----------
T = 2.5; ppm = N / T; d = np.abs(((yy + 0.25 * ppm) % (0.5 * ppm)) - 0.25 * ppm)
groove = np.exp(-(d / (0.006 * ppm)) ** 2); rib = 0.5 + 0.5 * np.sin(yy / (0.025 * ppm) * 2 * np.pi)
alb = np.array([0.23, 0.245, 0.26])[None, None] * (1 - 0.35 * groove + 0.02 * rib + 0.015 * fbm([1], [1], 81))[..., None]
save("vrata", alb, -groove * 3 + 0.2 * rib, 2.0, T)

# ---------- 9. timber (pergola), tile 1.5 m, grain along u ----------
g = ndimage.gaussian_filter(rng.standard_normal((N, N)), (1.6, 80), mode="wrap"); g /= g.std()
k = ndimage.gaussian_filter(rng.standard_normal((N, N)), (12, 120), mode="wrap"); k /= k.std()
alb = np.array([0.62, 0.47, 0.32])[None, None] * (1 + 0.07 * g + 0.06 * k)[..., None]
save("drevo", alb, g, 1.0, 1.5)

# ---------- 10. soil (lawn sides), tile 1 m ----------
g = fbm([0.7, 3, 12], [0.5, 0.3, 0.3], 101)
alb = np.array([0.36, 0.28, 0.21])[None, None] * (1 + 0.12 * g)[..., None]
save("zemina", alb, g, 1.5, 1.0)

# ---------- 11. solar panel (cells 156 mm), tile 1.248 m ----------
T = 1.248; ppm = N / T; c = 0.156 * ppm
d = np.minimum(np.minimum(xx % c, c - xx % c), np.minimum(yy % c, c - yy % c))
alb = np.where(d < 0.003 * ppm, 0.75, 0.0)[..., None] * np.array([0.8, 0.82, 0.85]) + np.where(d >= 0.003 * ppm, 1, 0)[..., None] * np.array([0.07, 0.09, 0.16])
bus = (np.abs((xx % c) - c / 3) < 2.4) | (np.abs((xx % c) - 2 * c / 3) < 2.4)
alb[bus] = [0.55, 0.57, 0.6]
save("solar", alb, None, 0, T)


# ---------- 12. asphalt, tile 4 m ----------
g = fbm([0.5, 1.2, 40, 160], [0.5, 0.3, 0.25, 0.2], 121)
agg = (noise(0.5, seed=122) > 1.9) * 0.12 - (noise(0.5, seed=123) > 2.2) * 0.08
alb = np.array([0.24, 0.24, 0.245])[None, None] * (1 + 0.06 * g + agg)[..., None]
crack = np.abs(fbm([6], [1], 124)) < 0.012
alb[crack] *= 0.6
save("asfalt", alb, g * 0.5 + agg * 3, 1.5, 4.0)
# ---------- 13. granite curb, tile 1 m ----------
g = fbm([0.4, 1.0, 4], [0.5, 0.3, 0.2], 131); sp = (noise(0.6, seed=132) > 1.6) * -0.25 + (noise(0.6, seed=133) > 1.8) * 0.2
alb = np.array([0.62, 0.61, 0.60])[None, None] * (1 + 0.05 * g + sp)[..., None]
save("zula", alb, g, 1.0, 1.0)
# ---------- 14. building facade with windows (neutral, tinted by building colour), tile 3 x 3 m ----------
T = 3.0; ppm = N / T
g = fbm([0.8, 2, 60], [0.5, 0.3, 0.3], 141)
alb = np.ones((N, N, 3)) * 0.92 * (1 + 0.025 * g)[..., None]
hgt = 0.1 * g
wx0, wx1, wy0, wy1 = 0.9, 2.1, 0.75, 2.35          # window opening in tile (m), v measured from tile bottom
X = xx / ppm; Y = yy / ppm   # v (=height) grows with image row in glTF
win = (X > wx0) & (X < wx1) & (Y > wy0) & (Y < wy1)
fr = win & ((X < wx0 + 0.07) | (X > wx1 - 0.07) | (Y < wy0 + 0.07) | (Y > wy1 - 0.07) | (np.abs(X - 1.5) < 0.035) | (np.abs(Y - 1.85) < 0.03))
surround = ~win & (X > wx0 - 0.14) & (X < wx1 + 0.14) & (Y > wy0 - 0.12) & (Y < wy1 + 0.16)
sill = (X > wx0 - 0.08) & (X < wx1 + 0.08) & (Y > wy0 - 0.08) & (Y < wy0)
glass_sh = 0.10 + 0.08 * np.clip((Y - wy0) / (wy1 - wy0), 0, 1) + 0.02 * fbm([30], [1], 142)
alb[surround] *= 1.04
alb[win] = np.stack([glass_sh * 0.9, glass_sh, glass_sh * 1.15], -1)[win]
alb[fr] = [0.88, 0.88, 0.86]
alb[sill] = [0.70, 0.70, 0.68]
band = (Y > 2.88) & (Y < 3.0); alb[band] *= 0.93
hgt[surround] += 0.6; hgt[sill] += 1.2; hgt[win] -= 1.5; hgt[fr] += 0.3
save("fasada_okna", np.clip(alb, 0, 1), ndimage.gaussian_filter(hgt, 1.0, mode="wrap"), 3.0, T)
# plain facade (neutral), tile 3 m
save("fasada_plna", np.ones((N, N, 3)) * 0.92 * (1 + 0.03 * fbm([0.8, 2, 60], [0.5, 0.3, 0.3], 143))[..., None], fbm([0.8, 2], [0.6, 0.4], 144) * 0.3, 1.0, 3.0)
# ---------- 15. clay roof tiles (neutral, tinted), tile 2 m: rows 0.33 m, tiles 0.2 m wide ----------
T = 2.0; ppm = N / T; rh = 0.33 * ppm; tw = 0.2 * ppm
row = (yy // rh).astype(int); off = (row % 2) * tw / 2
cx = ((xx + off) % tw) / tw; cy = (yy % rh) / rh
tid = ((row * 97 + ((xx + off) // tw).astype(int)) % 4999)
tv = np.random.default_rng(151).uniform(0.85, 1.12, 4999)[tid]
prof = np.sin(cx * np.pi) ** 0.6                     # rounded tile cross-section
shadow = np.clip(cy * 6, 0, 1)                       # overlap shadow at top of each row (upper tile casts on lower)
alb = np.ones((N, N, 3)) * (0.78 * tv * (0.75 + 0.25 * prof) * (0.7 + 0.3 * shadow))[..., None]
alb *= (1 + 0.05 * fbm([1, 30], [0.6, 0.4], 152))[..., None]
save("strecha_tasky", np.clip(alb, 0, 1), prof * 2 + shadow, 2.5, T)
# ---------- 16. flat roof membrane / gravel, tile 3 m ----------
g = fbm([0.6, 2, 50], [0.5, 0.3, 0.3], 161)
save("strecha_plocha", np.ones((N, N, 3)) * 0.8 * (1 + 0.08 * g)[..., None], g, 1.0, 3.0)
# ---------- 17. licence plate (blank, EU band), 520x110 mm ----------
pl = np.ones((110 * 4, 520 * 4, 3)) * 0.95
pl[:, :40 * 4] = [0.0, 0.2, 0.6]
pl[:6, :] = 0.1; pl[-6:, :] = 0.1; pl[:, :6] = 0.1; pl[:, -6:] = 0.1
Image.fromarray((pl * 255).astype(np.uint8)).save(f"{OUT}/spz.jpg", quality=90)
json.dump(tiles, open(f"{OUT}/tiles.json", "w"))
print(tiles)
