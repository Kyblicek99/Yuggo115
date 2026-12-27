"""Mlat zadní části zahrady (#203): zhutněné drcené kamenivo 0–8 mm s jemnou výplní. Bezešvá textura 1,6 × 1,6 m, 2048 px: barva, normály, drsnost."""
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as gf
N = 2048; MM = 1600 / N; R = np.random.default_rng(203)
def sum_(s, w=1.0): g = gf(R.normal(size=(N, N)), s, mode="wrap"); return (g - g.mean()) / g.std() * w
H = sum_(60, .55) + sum_(18, .30) + sum_(5, .16) + sum_(1.2, .13)                      # zhutněná jemná frakce, mírné zvlnění (mm)
B = np.stack([np.full((N, N), v) for v in (176., 158., 129.)], -1); t = sum_(90)[..., None] * 2.2 + sum_(25)[..., None] * 3.5 + sum_(1.0)[..., None] * 7; B += t * [1, .97, .88]
BARVY = np.array([[196, 184, 160], [168, 146, 112], [205, 196, 178], [150, 138, 120], [182, 160, 126], [128, 116, 100], [214, 204, 184], [158, 126, 92], [140, 136, 130]], float); VAHY = np.array([5, 5, 3, 4, 5, 2.2, 1.6, 2, 1.8]); VAHY /= VAHY.sum()
MASKA = np.zeros((N, N))
def zrna(n, r0, r1, vys):
    """ostrohranná zrna: mnohoúhelník s náhodným sklonem horní plochy, zapuštěný do podkladu"""
    for _ in range(n):
        r = (r0 * (r1 / r0) ** (R.random() ** 1.7)) / MM; cx, cy = R.random(2) * N; k = int(np.ceil(r * 1.5)) + 1; X, Y = np.meshgrid(np.arange(-k, k + 1), np.arange(-k, k + 1)); X = X - cx % 1; Y = Y - cy % 1
        a = np.sort(R.random(R.integers(5, 9)) * 2 * np.pi); d = r * R.uniform(.68, 1.05, len(a)); s = R.uniform(.62, 1); f = R.random() * np.pi; u = X * np.cos(f) + Y * np.sin(f); v = (-X * np.sin(f) + Y * np.cos(f)) / s
        e = np.min([d_ - (u * np.cos(q) + v * np.sin(q)) for q, d_ in zip(a, d)], 0); m = e > 0
        if not m.any(): continue
        g = R.normal(size=2) * .10; h = np.minimum(1, e / (r * .42)) * vys * r * MM * R.uniform(.35, 1) + (X * g[0] + Y * g[1]) * MM; iy, ix = (int(cy) + np.arange(-k, k + 1)) % N, (int(cx) + np.arange(-k, k + 1)) % N; I = np.ix_(iy, ix)
        c = BARVY[R.choice(len(BARVY), p=VAHY)] * R.uniform(.88, 1.08); w = np.clip(e / 1.3, 0, 1) * R.uniform(.72, .97); q = H[I]; nh = np.maximum(q, q * .4 + h); H[I] = np.where(m, nh, q); b = B[I]; B[I] = b * (1 - w[..., None]) + (c + (g[0] * X + g[1] * Y)[..., None] * 1.5) * w[..., None]; MASKA[I] = np.maximum(MASKA[I], w)
zrna(95000, .8, 1.9, .55); zrna(36000, 1.8, 3.4, .50); zrna(5200, 3.2, 6.2, .42)
stin = np.clip(gf(H, 5, mode="wrap") - H, 0, 1.6); B *= (1 - .30 * stin)[..., None]                       # tmavší spáry mezi zrny
B *= (1 + .018 * sum_(140))[..., None] * .97
gx = (np.roll(H, -1, 1) - np.roll(H, 1, 1)) / (2 * MM); gy = (np.roll(H, -1, 0) - np.roll(H, 1, 0)) / (2 * MM); n = np.stack([-gx, gy, np.full_like(gx, 1.15)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)
O = __file__.rsplit("/scripts", 1)[0] + "/textures/"
Image.fromarray(np.clip(B, 0, 255).astype("u1")).save(O + "mlat_zahrada.jpg", quality=90)
Image.fromarray(((n * .5 + .5) * 255).astype("u1")).save(O + "mlat_zahrada_n.jpg", quality=90)
r = np.clip((.93 - .10 * MASKA + .02 * sum_(8)) * 255, 0, 255).astype("u1"); Image.fromarray(np.dstack([np.full_like(r, 255), r, np.zeros_like(r)])).save(O + "mlat_zahrada_r.jpg", quality=85)
