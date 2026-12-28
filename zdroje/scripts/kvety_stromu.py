"""Květy stromů na jaro: větévky s květy (modely/kvety.webp, 2 × 2 pole). Pořadí polí: třešeň a švestka, muchovník,
sakura s plnými květy, šácholan. Pole je široké asi metr jako v modely/listi.webp. Vše je nakreslené, žádné fotky."""
import math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
OUT = os.environ.get('OUT', '/home/user/yuggo115/modely'); N = 512; Z = 3
def petal(d, x, y, a, l, w, c):
    p = [];ca, sa = math.cos(a), math.sin(a)
    for i in range(13):
        t = i / 12 * math.pi; u = (1 - math.cos(t)) / 2 * l; v = math.sin(t) ** .8 * w * (.55 + .45 * u / l); p.append((u, v))
    p += [(u, -v) for u, v in p[::-1]]; d.polygon([(x + u * ca - v * sa, y + u * sa + v * ca) for u, v in p], fill=c)
def pole(k):
    R = np.random.default_rng(40 + k); im = Image.new('RGBA', (N * Z, N * Z), (0, 0, 0, 0)); d = ImageDraw.Draw(im); C = N * Z / 2
    j = lambda c, s=8, q=1.: tuple(int(np.clip(v * q + R.normal() * s, 0, 255)) for v in c) + (255,)
    vetve = []
    for i in range(15):                                                            # kostra větviček od stopky
        a = -math.pi / 2 + R.uniform(-1.1, 1.1); l = N * Z * R.uniform(.35, .78); x, y = C, N * Z * .86; pts = [(x, y)]
        for s in range(9): a += R.normal() * .13; x += math.cos(a) * l / 9; y += math.sin(a) * l / 9; pts.append((x, y))
        d.line(pts, fill=j((84, 62, 52)), width=int(R.uniform(4, 8))); vetve += pts[3:]
    d.line([(C, N * Z * .86), (C, N * Z * .98)], fill=(84, 62, 52, 255), width=11)
    pocet = (460, 420, 290, 60)[k]; body = []
    for _ in range(pocet):
        px, py = vetve[R.integers(len(vetve))]; rr = N * Z * (.060, .070, .062, .05)[k]; body.append((px + R.normal() * rr, py + R.normal() * rr))
    for _ in range((26, 40, 60, 12)[k]):                                           # první lístky: u sakury a muchovníku načervenalé
        px, py = vetve[R.integers(len(vetve))]; petal(d, px, py, R.uniform(0, 6.28), Z * R.uniform(16, 30), Z * R.uniform(5, 8), j(((126, 160, 62), (150, 112, 74), (140, 88, 60), (128, 160, 70))[k]))
    for n, (x, y) in enumerate(sorted(body, key=lambda b: R.random())):
        q = .72 + .30 * n / pocet; a0 = R.uniform(0, 6.28); sq = R.uniform(.55, 1.)   # spodní květy ve stínu
        if k == 3:                                                                  # šácholan: vzpřímené kalichy, u stopky růžové
            l = Z * R.uniform(34, 48)
            for a in np.linspace(-.85, .85, 6) + R.normal(size=6) * .08: petal(d, x, y, -math.pi / 2 + a, l, l * .24, j((250, 236, 236), 5, q)); petal(d, x, y, -math.pi / 2 + a, l * .42, l * .13, j((232, 164, 184), 7, q))
            continue
        r = Z * ((10, 13), (9, 14), (15, 21))[k][0] + R.random() * Z * (3, 5, 6)[k]
        vrst = 3 if k == 2 else 1
        for v in range(vrst):
            m = (5, 5, 9 - v * 2)[k]; rv = r * (1 - .27 * v)
            for i in range(m):
                a = a0 + v * .4 + i * 2 * math.pi / m; b = math.atan2(math.sin(a) * sq, math.cos(a)); L = rv * math.hypot(math.cos(a), math.sin(a) * sq)
                petal(d, x, y, b, L, rv * (.40, .22, .34)[k], j(((250, 246, 244), (250, 250, 244), ((236, 158, 184), (243, 180, 200), (248, 204, 216))[v])[k], 5, q * (1 if i % 2 else .95)))
        if k != 2:
            e = r * .22; d.ellipse([x - e, y - e, x + e, y + e], fill=j(((206, 170, 120), (190, 196, 110))[k], 8, q))
    a = np.asarray(im.resize((N, N), Image.LANCZOS)).copy().astype(float)
    # barva pod průhledností doplněná okolím, aby okraje v dálce netmavly
    m = a[..., 3:] / 255; f = Image.fromarray((a[..., :3] * m).astype('uint8')).filter(ImageFilter.GaussianBlur(9)); g = Image.fromarray((m[..., 0] * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(9))
    okoli = np.asarray(f, float) / np.maximum(np.asarray(g, float)[..., None] / 255, .03); prum = (a[..., :3] * m).sum((0, 1)) / m.sum(); vaha = np.clip(np.asarray(g, float)[..., None] / 40, 0, 1)
    okoli = np.clip(okoli, 0, 255) * vaha + prum * (1 - vaha); a[..., :3] = a[..., :3] * m + okoli * (1 - m)
    a[:3] = a[-3:] = a[:, :3] = a[:, -3:] = np.array([*prum, 0]); return a.clip(0, 255).astype('uint8')
if __name__ == '__main__':
    P = [pole(k) for k in range(4)]; Image.fromarray(np.concatenate([np.concatenate(P[:2], 1), np.concatenate(P[2:], 1)]), 'RGBA').save(f'{OUT}/kvety.webp', quality=84, alpha_quality=80, method=6, exact=True)
