"""Fotografická kůra stromů (Poly Haven, CC0) v pruzích modely/kura.webp. Barva každého pruhu zůstává podle stromy_textury.py, břízy jsou dál kreslené (volná fotografie bílé kůry není).
Spustit po stromy_textury.py:  python3 zdroje/scripts/foto_kura.py"""
import os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from foto import *
p = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'modely', 'kura.webp'); a = np.asarray(Image.open(p).convert('RGB'), f32) / 255; a = a.copy(); H, W = a.shape[:2]; w = W // 8
for i, (n, v, b, s) in {0: ('bark_brown_02', (.1, 0, .94, 1), .45, .9), 3: ('sakura_bark', (.1, 0, .94, 1), .5, 1.1), 4: ('japanese_zelkova_bark', (.1, 0, .94, 1), .35, .7), 5: ('bark_brown_01', (.1, 0, .94, 1), .35, .9), 6: ('pine_bark', (.1, 0, .94, 1), .6, .9), 7: ('chinese_cedar_bark', (.1, 0, .94, 1), .6, .9)}.items():
    L = lin(a[:, i * w:(i + 1) * w]); pr = L.mean((0, 1)); a[:, i * w:(i + 1) * w] = srgb(obarvi(kresba(obraz(n, r='2k', vel=(H, w), vyrez=v), b, s, .3), pr, pr))
Image.fromarray((a.clip(0, 1) * 255 + .5).astype('uint8')).save(p, 'WEBP', quality=84, method=6); print(os.path.getsize(p))
