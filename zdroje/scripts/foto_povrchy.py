"""Drobný povrch materiálů bez vlastní textury (grafika.js, vytvorPovrch): z fotografií Poly Haven (CC0) udělá pás modely/povrchy.webp.
Sloupec = druh povrchu v pořadí DRUHY, nahoře RGB = sklon x, sklon y, odchylka drsnosti, dole kresba barvy (šedě), všechno kolem 128.
    python3 zdroje/scripts/foto_povrchy.py"""
import os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from foto import *
K = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'modely'); N = 512
# druh: fotografie, otočit, výřez, síla reliéfu, drsnosti a kresby; None = zůstane výpočet v grafika.js (kov, pletenina)
DRUHY = [('drevo', 'oak_veneer_01', '2k', False, (.05, .05, .60, .60), 1.3, 2.0, 2.0), ('kov', None), ('beton', 'granular_concrete', '2k', False, (.1, .1, .45, .45), 1.1, 1.5, 1.2), ('latka', 'rough_linen', '1k', False, None, .9, 1.5, 1.6),
    ('omitka', 'white_stucco', '1k', False, (.1, .1, .45, .45), 1.5, 2., 1.5), ('malba', 'white_stucco', '1k', False, (.5, .5, .85, .85), .6, 1., .6), ('pletenina', None), ('vafle', 'waffle_pique_cotton', '1k', False, None, .9, 1.5, 1.6), ('plys', 'curly_teddy_natural', '1k', False, None, .8, 1.5, 1.4),
    ('rez', 'rust_coarse_01', '1k', False, None, 1.1, 1.6, 1.8), ('kuze', 'leather_white', '1k', False, (.1, .1, .6, .6), 1.1, 1.4, 1.), ('kura', 'bark_brown_01', '1k', False, None, 1.5, 1.4, 1.8)]   # dál jsou v grafika.js jen počítané druhy
P = np.full((2 * N, N * len(DRUHY), 3), .5, f32)
for i, d in enumerate(DRUHY):
    if not d[1]: continue
    _, n, r, ot, v, kr, kd, kb = d; o = dict(r=r, vel=(N, N), otoc=ot, vyrez=v); nn = obraz(n, 'nor_gl', **o) - .5; nn -= nn.mean((0, 1)); ro = obraz(n, 'Rough', **o)[..., 0]; c = kresba(obraz(n, **o), 0., 1., .15)[..., 0]
    vz = np.abs(nn[..., :2]).mean(); print(d[0], 'sklon', round(float(vz), 4), 'drsnost', round(float(ro.std()), 4), 'kresba', round(float(c.std()), 4))
    k = min(3.5, .055 / max(vz, 1e-4)) * kr; P[:N, i * N:(i + 1) * N] = np.stack([-nn[..., 0] * k, nn[..., 1] * k, (ro - ro.mean()) * min(4, .08 / max(ro.std(), 1e-4)) * kd / 2], -1) + .5
    P[N:, i * N:(i + 1) * N] = ((c - 1) * min(8, .09 / max(c.std(), 1e-4)) * kb / 2)[..., None] + .5
Image.fromarray((P.clip(0, 1) * 255 + .5).astype('uint8')).save(f'{K}/povrchy.webp', 'WEBP', quality=86, method=6); print(os.path.getsize(f'{K}/povrchy.webp'))
