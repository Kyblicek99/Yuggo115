"""Povrchy dnešního předprostoru a staré fasády (predek.js, starafasada.js): modely/textury_pred/*.webp, barva a reliéf z fotografií Poly Haven (CC0), barevnost podle skutečného stavu.
    python3 zdroje/scripts/foto_predek.py"""
import os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from foto import *
K = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'modely', 'textury_pred'); os.makedirs(K, exist_ok=True); b = 0
# jméno: fotografie, cílová barva sRGB, barevnost, síla kresby, potlačení skvrn, rozměr v pixelech
for j, (n, c, ba, s, h, px) in dict(sesti=('hexagonal_concrete_paving', (132, 133, 129), .3, .9, None, 1024), dlazba=('brick_pavement_02', (106, 98, 92), .5, .9, None, 1024), vjezd=('concrete_floor_01', (124, 121, 115), .4, .8, .3, 1024),
        beton=('brushed_concrete_2', (150, 146, 138), .4, .9, None, 1024), stary=('grey_plaster_02', (139, 133, 122), .5, .9, None, 1024), hlina=('brown_mud_dry', (91, 71, 53), .5, 1., None, 1024), sterk=('ganges_river_pebbles', (140, 134, 125), .5, .9, .3, 1024), omitka=('white_stucco', None, 0, 0, None, 1024)).items():
    if c: pr = lin(np.array(c, f32) / 255); m = srgb(obarvi(kresba(obraz(n, r='2k', vel=(px, px)), ba, s, h), pr, pr)); Image.fromarray((m * 255 + .5).astype('uint8')).save(f'{K}/{j}.webp', 'WEBP', quality=80, method=6); b += os.path.getsize(f'{K}/{j}.webp')
    Image.fromarray((obraz(n, 'nor_gl', r='2k', vel=(px, px)) * 255 + .5).astype('uint8')).save(f'{K}/{j}_n.webp', 'WEBP', quality=80, method=6); b += os.path.getsize(f'{K}/{j}_n.webp')
print(round(b / 1e6, 2), 'MB')
