"""Kačírek 16/32 na plochou střechu: překrývající se oblázky, každý jiný, dlaždice 2 × 2 m navazuje. Spouští se ze složky zdroje: python3 scripts/textura_kacirek.py"""
import json
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
R = np.random.default_rng(81); N, L = 2048, 2.0; K = N / L; n = 48000
B = np.array([[150, 142, 130], [168, 160, 147], [128, 122, 114], [182, 175, 163], [146, 131, 112], [112, 109, 105], [160, 140, 118]], float)
BAR = B[R.choice(len(B), n, p=[.24, .22, .17, .12, .12, .06, .07])] * (1 + R.normal(0, .05, (n, 1)))
H = np.zeros((N, N)); C = np.tile(np.array([70., 65, 58]), (N, N, 1)); S = np.zeros((N, N))       # výška, barva, zaoblení
for k in range(n):
    a = R.uniform(.008, .0155) * K; b = a * R.uniform(.62, .95); f = R.uniform(0, np.pi); cx, cy = R.random(2) * N; m = int(a) + 2; e = R.uniform(2, 2.6)
    ix, iy = np.arange(int(cx) - m, int(cx) + m + 1), np.arange(int(cy) - m, int(cy) + m + 1); X, Y = np.meshgrid(ix - cx, iy - cy)
    u, v = (X * np.cos(f) + Y * np.sin(f)) / a, (-X * np.sin(f) + Y * np.cos(f)) / b; r = np.abs(u) ** e + np.abs(v) ** e
    o = np.sqrt(np.clip(1 - r, 0, 1)); z = R.uniform(0, 20) + o * b * .8; J = np.ix_(iy % N, ix % N); w = (r < 1) & (z > H[J])
    for A, q in ((H, z), (S, o)): t = A[J]; t[w] = q[w]; A[J] = t
    t = C[J]; t[w] = BAR[k]; C[J] = t
SUM = gaussian_filter(R.normal(0, 1, (N, N)), 1.3, mode="wrap"); SUM /= SUM.std()
ST = np.clip((H - gaussian_filter(H, 9, mode="wrap")) / 14 + .82, .38, 1.08)                       # hlouběji ležící kameny jsou tmavší
alb = C * (1 + .035 * SUM)[..., None] * (ST * (.72 + .28 * S))[..., None]
h = gaussian_filter(H, .9, mode="wrap"); dx, dy = np.roll(h, -1, 1) - np.roll(h, 1, 1), np.roll(h, -1, 0) - np.roll(h, 1, 0)
nn = np.dstack([-dx, dy, np.ones_like(h) * 2.6]); nn /= np.linalg.norm(nn, axis=2, keepdims=True)
Image.fromarray(alb.clip(0, 255).astype("uint8")).save("textures/kacirek_strecha.jpg", quality=88); Image.fromarray(((nn * .5 + .5) * 255).astype("uint8")).save("textures/kacirek_strecha_n.jpg", quality=88)
t = json.load(open("textures/tiles.json")); t["kacirek_strecha"] = L; json.dump(t, open("textures/tiles.json", "w"))
