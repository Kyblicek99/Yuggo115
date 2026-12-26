"""Textury stromů podle druhů: větévky s listy (modely/listi.webp, 4 × 4 pole) a kůra (modely/kura.webp, 8 pruhů).

python3 stromy_textury.py <výstupní složka>
Jedno pole listí = větev širokou asi 1 m ve skutečných poměrech, takže velikost listů odpovídá druhu.
Pořadí polí a pruhů musí souhlasit s LISTI a KURA v index.html.
"""
import sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter, map_coordinates, zoom
OUT = sys.argv[1]; R = np.random.default_rng(115)
CELL = 512; SS = 3; N = CELL * SS                                                 # kreslí se třikrát větší a zmenší
def cr(P, n=10):                                                                  # hladká křivka body
    P = np.array(P, float); Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); o = []
    for i in range(1, len(Q) - 2):
        for t in np.linspace(0, 1, n, endpoint=False):
            a, b, c, d = Q[i - 1:i + 3]; o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(o + [Q[-2]])
# půlobrys čepele: (šířka od střední žilky, výška od řapíku 0 ke špičce 1)
TV = dict(
    lipa=[(0, 0), (.13, -.07), (.33, -.03), (.45, .16), (.44, .38), (.33, .6), (.16, .8), (.045, .92), (0, 1)],
    sakura=[(0, 0), (.1, .03), (.22, .2), (.265, .42), (.22, .64), (.11, .82), (.03, .92), (0, 1)],
    magnolie=[(0, 0), (.05, .08), (.14, .28), (.24, .52), (.29, .72), (.24, .87), (.09, .95), (0, 1)],
    habr=[(0, 0), (.12, .0), (.24, .14), (.275, .36), (.24, .6), (.13, .82), (.04, .93), (0, 1)],
    briza=[(0, 0), (.2, .02), (.36, .15), (.35, .32), (.23, .54), (.11, .76), (.035, .9), (0, 1)],
    svestka=[(0, 0), (.08, .08), (.2, .28), (.265, .52), (.24, .72), (.14, .88), (.04, .96), (0, 1)],
    muchovnik=[(0, 0), (.1, .02), (.24, .18), (.29, .42), (.25, .68), (.13, .88), (.03, .96), (0, 1)],
    tresen=[(0, 0), (.08, .06), (.2, .28), (.255, .52), (.23, .7), (.12, .84), (.035, .92), (0, 1)],
    listek=[(0, 0), (.1, .06), (.2, .3), (.215, .5), (.17, .72), (.07, .9), (0, 1)],
    akatek=[(0, 0), (.15, .04), (.25, .25), (.27, .55), (.2, .85), (.07, .97), (0, 1)],
    jasanek=[(0, 0), (.07, .08), (.15, .3), (.155, .5), (.1, .75), (.03, .92), (0, 1)])
def cepel(tv, L, col, zuby=0, amp=0, zil=8, uhel=.75, lesk=.5, kont=1., rub=False, lal=None):
    """jeden list špičkou nahoru; vrací obrázek RGBA a kotvu (řapík)"""
    S = int(L * 1.25); im = Image.new('L', (S, S), 0); cx, y0 = S / 2, S * .92
    if lal == 'javor':
        o = []
        for a in np.linspace(-2.45, 2.45, 240):
            r = 0
            for c, l, w in ((0, 1, .5), (.95, .88, .48), (-.95, .88, .48), (1.9, .56, .5), (-1.9, .56, .5)): r = max(r, l * math.exp(-abs((a - c) / w) ** 1.25) * (1 + .13 * abs(math.sin((a - c) * 8))))
            r = max(r, .5); o.append((math.sin(a) * r * .56, .36 + math.cos(a) * r * .62))
        E = np.array([(0, .06)] + o + [(0, .06)]); H = E
    else:
        h = cr(TV[tv]); 
        if lal == 'dub':
            h = cr([(0, 0), (.05, .06), (.12, .2), (.27, .4), (.36, .62), (.28, .85), (.1, .97), (0, 1)]); s = h[:, 1]; h[:, 0] *= 1 - .42 * (.5 + .5 * np.cos(s * 2 * math.pi * 4.5 + .6)) * (s > .06) * (s < .97)
        if zuby:
            q = np.linspace(0, len(h) - 1, zuby * 6); h = np.stack([np.interp(q, np.arange(len(h)), h[:, k]) for k in (0, 1)], 1); f = (q * zuby / len(h)) % 1; k = 1 + amp * (f - .3) * (h[:, 1] > .05) * (h[:, 1] < .97); h[:, 0] *= k
        H = np.vstack([h, (h * [-1, 1])[::-1]])
    ImageDraw.Draw(im).polygon([(cx + x * L, y0 - y * L) for x, y in H], fill=255)
    A = np.asarray(im, float) / 255; yy, xx = np.mgrid[0:S, 0:S]; X = (xx - cx) / L; Yq = (y0 - yy) / L; ax = np.abs(X)
    if lal == 'javor':
        v = np.zeros((S, S))
        for a, l in ((0, 1), (.92, .85), (-.92, .85), (1.85, .5), (-1.85, .5)):
            dx, dy = math.sin(a), math.cos(a); t = X * dx + (Yq - .2) * dy; d = np.abs(X * dy - (Yq - .2) * dx); v = np.maximum(v, np.exp(-(d / .012) ** 2) * (t > 0)); v = np.maximum(v, .45 * np.exp(-(((t - d * .9) * 9 % 1 - .5) / .09) ** 2) * (t > .05) * (d < .22))
        q = v * 0
    else:
        s = (Yq - ax * uhel); ph = s * zil; v = .62 * np.exp(-(((ph % 1) - .5) / .085) ** 2) * (Yq > 0); q = np.cos((ph % 1) * 2 * math.pi) * .5; v = np.maximum(v, np.exp(-(ax / .011) ** 2))
    c = np.array(col, float); n = gaussian_filter(R.normal(size=(S, S)), max(1, L * .04)); n /= n.std() + 1e-6
    lum = 1 + .10 * np.sign(X) * np.minimum(1, ax * 14) + .05 * n * kont + .09 * q * kont + .10 * (Yq - .5)
    if not rub: lum += lesk * .22 * np.exp(-((X - .13 - .1 * q) / .07) ** 2) * (.5 + .5 * np.sin(Yq * 5 + 1))
    C = c * lum[..., None]; vk = np.minimum(255, c * 1.35 + 18); C = C * (1 - v[..., None] * .55) + vk * v[..., None] * .55
    if rub: C = C * .45 + (c * 1.22 + 34) * .55
    return Image.fromarray(np.dstack([np.clip(C, 0, 255), A * 255]).astype(np.uint8), 'RGBA'), (cx, y0)
def slozeny(tv, L, n, lf, col, **k):                                              # zpeřený list
    S = int(L * 1.3); I = Image.new('RGBA', (S, S)); d = ImageDraw.Draw(I); cx, y0 = S / 2, S * .95; d.line([(cx, y0), (cx, y0 - L * .8)], fill=(120, 130, 70, 255), width=max(2, int(L * .012)))
    P = [(None, .74, 0, 1.12)] + [(sd, .74 - (j + .6) * (.62 / (n // 2)), sd * k.get('odkl', 1.05), 1 - .1 * j * k.get('zm', 1)) for j in range(n // 2) for sd in (-1, 1)]; kk = {a: b for a, b in k.items() if a not in ('odkl', 'zm')}
    for sd, t, an, m in P[::-1]: vloz(I, *cepel(tv, L * lf * max(.5, m) * R.uniform(.92, 1.06), np.array(col) * R.uniform(.92, 1.08), **kk), cx, y0 - L * t, an)
    return I, (cx, y0)
def vloz(I, st, kot, x, y, an, jas=1., stin=None):
    """vloží list otočený o úhel an (0 = nahoru) řapíkem do bodu x, y"""
    S = st.size[0]; D = int(S * 1.45); T = Image.new('RGBA', (D, D)); T.paste(st, (int(D / 2 - kot[0]), int(D / 2 - kot[1])) if False else (int((D - S) / 2), int((D - S) / 2))); T = T.rotate(-math.degrees(an), Image.BILINEAR)
    kx, ky = kot[0] - S / 2, kot[1] - S / 2; rx = kx * math.cos(an) - ky * math.sin(an); ry = kx * math.sin(an) + ky * math.cos(an); px, py = int(x - D / 2 - rx), int(y - D / 2 - ry)
    if jas != 1: a = np.asarray(T, float).copy(); a[..., :3] = np.clip(a[..., :3] * jas, 0, 255); T = Image.fromarray(a.astype(np.uint8), 'RGBA')
    if stin:
        al = T.getchannel('A').filter(ImageFilter.GaussianBlur(stin)).point(lambda v: int(v * .5)); base = I.crop((px + stin, py + stin, px + stin + D, py + stin + D)); dark = Image.new('RGBA', (D, D), (14, 20, 8, 255)); b = np.asarray(base, float).copy(); k = np.asarray(al, float)[..., None] / 255; b[..., :3] = b[..., :3] * (1 - k) + np.array([14, 20, 8.]) * k; I.paste(Image.fromarray(b.astype(np.uint8), 'RGBA'), (px + stin, py + stin))
    I.alpha_composite(T, (max(0, px), max(0, py)), (max(0, -px), max(0, -py))) if px < N and py < N else None
def vetev(fn, n_tw, na_tw, dr, plno=60, rozptyl=.9, previs=0):
    """větévka: hlavní osa zdola nahoru, postranní větévky, na nich listy; vzadu tmavší, vpředu světlejší"""
    I = Image.new('RGBA', (N, N)); d = ImageDraw.Draw(I); c = N / 2; W = []
    osa = cr([(c, N * .97), (c + N * .02, N * .7), (c - N * .02, N * .42), (c + N * .01, N * .16)], 12); d.line([tuple(p) for p in osa], fill=dr + (255,), width=int(N * .008))
    L = []
    for i in range(n_tw):
        t = (i + .4) / n_tw; p = osa[int(t * .86 * (len(osa) - 1))]; sd = 1 if i % 2 else -1; an = sd * (R.uniform(.75, 1.25) - .3 * t); ln = N * (.44 - .16 * abs(t - .45)) * R.uniform(.88, 1.05)
        q = [p + ln * s * np.array([math.sin(an + sd * s * .15), -math.cos(an + sd * s * .15)]) + np.array([0, previs * ln * s * s]) for s in np.linspace(0, 1, 9)]; d.line([tuple(x) for x in q], fill=dr + (255,), width=max(3, int(N * .004))); W.append((q, an))
    W.append((list(osa[int(len(osa) * .5):]), 0))
    for q, an in W:
        for j in range(na_tw):
            s = (j + .5) / na_tw; x = s * (len(q) - 1); a, b = q[int(x)], q[min(len(q) - 1, int(x) + 1)]; p = a + (b - a) * (x - int(x)); dirr = math.atan2(b[0] - a[0], a[1] - b[1]); sd = 1 if j % 2 else -1; L.append((p[0], p[1], dirr + sd * R.uniform(.45, 1.15) * (1 - .55 * (j == na_tw - 1))))
    for i in range(plno): r = N * .42 * math.sqrt((i + .5) / plno); a = i * 2.39996; L.append((c + math.cos(a) * r, c + math.sin(a) * r * .95, R.uniform(-math.pi, math.pi) * rozptyl))
    o = R.permutation(len(L))
    for m, i in enumerate(o):
        x, y, an = L[i]; f = m / len(o); st, k = fn(); g = st.size[0]
        x = min(max(x, g * .42), N - g * .42); y = min(max(y, g * .42), N - g * .3); 
        ex = x + math.sin(an) * g * .7; ey = y - math.cos(an) * g * .7
        m0 = g * (.24 if g > N * .2 else .06)
        if not (m0 < ex < N - m0 and m0 < ey < N - m0): an = math.atan2(c - x, y - c) + R.uniform(-.5, .5)
        vloz(I, st, k, x, y, an, jas=.62 + .46 * f, stin=max(2, int(N * .005)))
    return I
def jehlice(L0, hust, tw, barvy, plocha=False, delka=(.34, .18), sirka=3):
    I = Image.new('RGBA', (N, N)); d = ImageDraw.Draw(I); c = N / 2; V = [((c, N * .97), (c, N * .06), 1.)]
    for i in range(tw):
        t = (i + .3) / tw; y = N * (.93 - .84 * t); sd = 1 if i % 2 else -1; ln = N * (delka[0] * (1 - t) + delka[1]) * R.uniform(.9, 1.1); an = sd * R.uniform(.85, 1.1); p2 = (c + math.sin(an) * ln, y - math.cos(an) * ln); V.append(((c, y), p2, .9))
        for k in range(5):
            s = .25 + .17 * k; b = (c + (p2[0] - c) * s, y + (p2[1] - y) * s); a2 = an + (1 if k % 2 else -1) * R.uniform(.5, .85); l2 = ln * .36 * (1 - .5 * s); V.append((b, (b[0] + math.sin(a2) * l2, b[1] - math.cos(a2) * l2), .8))
    for vrst in (0, 1):
        for (a, b, m) in V:
            a, b = np.array(a), np.array(b); l = np.linalg.norm(b - a); u = (b - a) / l; p = np.array([-u[1], u[0]]); d.line([tuple(a), tuple(b)], fill=(96, 74, 50, 255), width=int(N * .005 * m) + 1); n = int(l / hust)
            for i in range(n):
                t = i / n; q = a + (b - a) * t
                for sd in (-1, 1):
                    L = L0 * R.uniform(.8, 1.08) * (1 - .35 * t); w = u * R.uniform(.35, .75) + p * sd * (R.uniform(.75, 1) if plocha else R.uniform(.35, 1)); w /= np.linalg.norm(w); col = np.array(barvy[0], float) * (.62 + .36 * vrst + R.uniform(-.1, .16)); tip = np.array(barvy[1], float); f = max(0, t - .72) / .28 * .8; col = col * (1 - f) + tip * f
                    d.line([tuple(q), tuple(q + w * L)], fill=tuple(int(min(255, x)) for x in col) + (255,), width=sirka)
    return I
def supiny():                                                                      # zerav, cypřiš: ploché vějíře ze šupin
    I = Image.new('RGBA', (N, N)); d = ImageDraw.Draw(I)
    def roz(p, an, L, h, jas):
        k = max(5, int(L / (N * .018)));
        for i in range(k):
            q = (p[0] + math.sin(an) * L / k, p[1] - math.cos(an) * L / k); w = max(4, N * .0105 * (.75 + .1 * h)); col = np.array([74, 104, 52]) * jas * R.uniform(.88, 1.12) * (1 + .25 * (i / k) * (h == 0)); d.line([p, q], fill=tuple(int(min(255, x)) for x in col) + (255,), width=int(w)); d.ellipse([q[0] - w * .62, q[1] - w * .62, q[0] + w * .62, q[1] + w * .62], fill=tuple(int(min(255, x * 1.1)) for x in col) + (255,))
            if h > 0 and i > 0: roz(q, an + (1 if i % 2 else -1) * R.uniform(.5, .75), L * (.52 if h > 1 else .4) * (1 - .6 * i / k) + N * .012, h - 1, jas) if R.random() < (.62 if h > 1 else .8) else None
            p = q; an += R.uniform(-.05, .05)
    for v, js in ((0, .5), (1, .8), (2, 1.05)):
        for i in range(4): roz((N * .5 + R.uniform(-.05, .05) * N, N * .96), (i - 1.5) * .4 + R.uniform(-.12, .12), N * (.8 - .08 * abs(i - 1.5)), 2, js)
    return I
def L(tv, cm, col, u=.12, bronz=None, **k):                                        # výrobce listů: délka v cm, pole = 100 cm
    B = [cepel(tv, N * cm / 100 * m, np.array(col) * j, **k) for m in (.82, 1, 1.16) for j in (.92, 1.06)] + [cepel(tv, N * cm / 100, col, rub=True, **k)]
    if bronz is not None: B.append(cepel(tv, N * cm / 100 * .7, bronz, **k))
    return lambda: B[int(R.choice(len(B), p=np.array([1] * 6 + [u * 6] + ([.5] if bronz is not None else [])) / (6 + u * 6 + (.5 if bronz is not None else 0))))]
def Z(*a, **k): B = [slozeny(*a, **k) for _ in range(5)]; return lambda: B[R.integers(5)]
dr = (92, 74, 56); cm = N / 100
POLE = [
    ('lipa', lambda: vetev(L('lipa', 9.5, (66, 100, 42), zuby=26, amp=.16, zil=6, uhel=.55, lesk=1.), 9, 9, (110, 88, 60), 135)),
    ('sakura', lambda: vetev(L('sakura', 12, (82, 112, 50), bronz=(128, 100, 58), zuby=30, amp=.2, zil=9, uhel=.6, lesk=.7), 9, 9, (98, 66, 50), 140)),
    ('magnolie', lambda: vetev(L('magnolie', 13, (88, 120, 52), zil=8, uhel=.7, lesk=.5), 8, 8, (120, 112, 98), 130)),
    ('habr', lambda: vetev(L('habr', 9, (76, 114, 46), zuby=26, amp=.2, zil=13, uhel=.8, lesk=.25, kont=1.9), 10, 10, (104, 96, 84), 230)),
    ('briza', lambda: vetev(L('briza', 6.5, (98, 132, 56), zuby=13, amp=.3, zil=7, uhel=.8, lesk=.5), 11, 13, (84, 58, 46), 330)),
    ('orech', lambda: vetev(Z('listek', cm * 34, 7, .42, (96, 126, 58), zil=9, uhel=.6, lesk=.5), 6, 4, (128, 118, 98), 20)),
    ('svestka', lambda: vetev(L('svestka', 8, (78, 102, 50), zuby=20, amp=.12, zil=7, uhel=.6, lesk=.2, kont=1.3), 10, 10, (76, 60, 52), 300)),
    ('muchovnik', lambda: vetev(L('muchovnik', 6.5, (90, 120, 66), zuby=22, amp=.1, zil=8, uhel=.7, lesk=.15), 10, 12, (100, 84, 76), 400)),
    ('javor', lambda: vetev(L('lipa', 15, (72, 106, 44), lal='javor', lesk=.6), 8, 7, (112, 98, 74), 95)),
    ('akat', lambda: vetev(Z('akatek', cm * 25, 15, .17, (104, 140, 76), zil=6, uhel=.5, lesk=.1, odkl=1.35, zm=.3), 8, 6, (108, 92, 66), 44)),
    ('jasan', lambda: vetev(Z('jasanek', cm * 30, 11, .32, (78, 110, 50), zuby=18, amp=.16, zil=8, uhel=.6, lesk=.3, odkl=.95, zm=.4), 7, 5, (124, 120, 100), 30)),
    ('dub', lambda: vetev(L('lipa', 11, (78, 104, 42), lal='dub', zil=5, uhel=.7, lesk=.5), 9, 9, (104, 90, 72), 170)),
    ('smrk', lambda: jehlice(cm * 3.2, cm * .32, 17, ((58, 84, 50), (104, 128, 66)), sirka=5)),
    ('tis', lambda: jehlice(cm * 3.6, cm * .42, 16, ((40, 62, 32), (104, 126, 58)), plocha=True, sirka=8)),
    ('zerav', supiny),
    ('tresen', lambda: vetev(L('tresen', 12, (76, 110, 46), zuby=22, amp=.2, zil=9, uhel=.6, lesk=.5, kont=1.4), 9, 9, (108, 70, 54), 150)),
]
def pole(i):
    global R
    R = np.random.default_rng(1150 + i); a = np.asarray(POLE[i][1](), float) / 255; al = a[..., 3:]; pm = np.dstack([a[..., :3] * al, al]); q = pm.reshape(CELL, SS, CELL, SS, 4).mean((1, 3)); al = q[..., 3:]; c = q[..., :3] / np.maximum(al, 1e-4)
    avg = c[al[..., 0] > .5].mean(0); c = np.where(al > .02, c, avg); al[:3] = al[-3:] = 0; al[:, :3] = al[:, -3:] = 0; print(i, POLE[i][0], 'pokrytí', round(float((al > .5).mean()), 2), (avg * 255).astype(int), flush=True)
    return np.clip(np.dstack([c, al]) * 255, 0, 255).astype(np.uint8)
def kura(i):
    global R
    R = np.random.default_rng(2150 + i); return np.clip(KU[i][1](), 0, 255).astype(np.uint8)
# ---------------- kůra ----------------
W, Hk = 512, 1024
def lat(gx, gy, okt=1):
    o = np.zeros((Hk, W)); amp = 1; s = 0
    for k in range(okt):
        T = R.random((gy << k, gx << k)); y = np.arange(Hk) / Hk * (gy << k); x = np.arange(W) / W * (gx << k); o += amp * map_coordinates(T, np.meshgrid(y, x, indexing='ij'), order=3, mode='grid-wrap'); s += amp; amp *= .5
    return o / s
YY, XX = np.mgrid[0:Hk, 0:W].astype(float); u, v = XX / W, YY / Hk * 2                 # v jednotkách šířky pásu
def bunky(n, prot, warp=.05, w2=0):
    """protáhlé buňky: vrací vzdálenost od okraje buňky (rýhy = 0), číslo buňky a polohu v ní"""
    gx = n; gy = max(2, int(round(2 * n / prot))); P = np.array([((i + R.random() * .9 + (.5 if j % 2 else 0)) / gx % 1, (j + R.random() * .9) / gy * 2) for j in range(gy) for i in range(gx)]); wu = u + warp * (lat(4, 6, 2) - .5) + w2 * 2 * (lat(14, 34, 3) - .5); wv = v + warp * 2 * (lat(5, 5, 2) - .5)
    T = np.concatenate([P + [a, b] for a in (-1, 0, 1) for b in (-2, 0, 2)]); S = np.array([1, 1 / prot]); d, ix = cKDTree(T * S).query(np.stack([wu, wv], -1) * S, k=2); return (d[..., 1] - d[..., 0]) * n, ix[..., 0] % len(P), d[..., 0] * n
mix = lambda a, b, t: np.array(a, float) * (1 - t[..., None]) + np.array(b, float) * t[..., None]
sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def lisejnik(c, h, sila, barva=(134, 142, 112)): t = sm(.62, .8, lat(6, 12, 3)) * sm(.35, .8, h) * sila; return c * (1 - t[..., None]) + np.array(barva, float) * t[..., None]
def k_ryhy(n, prot, tma, svetla, ostr=.42, lis=.5, warp=.09):                     # hřebeny a rýhy: nestejně hluboké, okraje rozdrolené
    e, i, _ = bunky(n, prot, warp, .055); f, i2, _ = bunky(n * 3, prot * .7, .05, .05); hl = .35 + .65 * sm(.3, .7, lat(5, 9, 2)); vl = lat(80, 26, 3); dr = lat(60, 120, 2)
    h = 1 - hl * (1 - sm(0, ostr * (.6 + .9 * lat(7, 9, 2)), e + .16 * (dr - .5))); h *= 1 - .22 * (1 - sm(0, .3, f + .2 * (dr - .5))); ton = R.random(4096)[i % 4096] * .6 + R.random(4096)[i2 % 4096] * .4
    return lisejnik(mix(tma, svetla, np.clip(h * (.62 + .3 * ton) * (.72 + .56 * vl) * (.86 + .28 * dr), 0, 1.15)), h, lis)
def k_briza(himal):
    zak = (226, 220, 208) if himal else (208, 205, 196); c = np.ones((Hk, W, 3)) * np.array(zak, float); c *= (.93 + .1 * lat(10, 40, 3))[..., None]; sk = sm(.5, .8, lat(3, 7, 3)); c = c * (1 - .35 * sk[..., None]) + np.array((222, 186, 160) if himal else (186, 180, 170), float) * .35 * sk[..., None]
    im = Image.new('L', (W * 3, Hk), 0); d = ImageDraw.Draw(im)
    for _ in range(170 if himal else 240): x, y, l = R.random() * W + W, R.random() * Hk, R.lognormal(2.6 if himal else 2.8, .55); q = R.uniform(.8, 1.8); [d.ellipse([x - l, y - q + o, x + l, y + q + o], fill=int(R.uniform(110, 230))) for o in (0, Hk, -Hk)]
    a = np.asarray(im, float); a = np.maximum(np.maximum(a[:, W:2 * W], a[:, :W]), a[:, 2 * W:]) / 255; c = c * (1 - a[..., None] * .75) + np.array([112, 86, 68.]) * a[..., None] * .75
    pr = sm(.88, .97, np.sin((v + .06 * lat(4, 4, 2)) * math.pi * (5 if himal else 6)) * .5 + .5) * sm(.45, .62, lat(3, 24, 2)); c = c * (1 - .28 * pr[..., None]) + np.array([170, 130, 104.]) * .28 * pr[..., None]            # odlupující se okraje
    if not himal:                                                                   # černé rozpraskané jizvy
        jz = lat(18, 60, 3)
        for _ in range(13):
            x, y, s = R.random(), R.random() * 2, R.uniform(.05, .13); dx = np.abs((u - x + .5) % 1 - .5); dy = np.abs((v - y + 1) % 2 - 1); t = sm(1.05, .75, dx / s + dy / (s * .75) + 1.1 * (jz - .5)); c = c * (1 - t[..., None]) + mix((34, 30, 28), (86, 80, 74), lat(40, 40, 2)) * t[..., None]
    return c
def k_tresen():
    c = mix((86, 64, 56), (142, 116, 104), np.clip(lat(5, 26, 3) * 1.1, 0, 1)); c *= (.9 + .2 * lat(6, 90, 2))[..., None]; im = Image.new('L', (W * 3, Hk), 0); d = ImageDraw.Draw(im)
    for _ in range(230):
        x, y, l = R.random() * W + W, round(R.random() * 38) / 38 * Hk + R.normal() * 9, R.lognormal(2.9, .5); q = R.uniform(2, 4.6)
        for o in (0, Hk, -Hk): d.ellipse([x - l, y - q + o, x + l, y + q + o], fill=int(R.uniform(120, 255)))
    a = np.asarray(im.filter(ImageFilter.GaussianBlur(1)), float); a = np.maximum(np.maximum(a[:, W:2 * W], a[:, :W]), a[:, 2 * W:]) / 255; jadro = gaussian_filter(a, (3, 0), mode='wrap') ; c = c * (1 - a[..., None] * .8) + mix((168, 124, 92), (196, 158, 122), lat(60, 60)) * a[..., None] * .8; c *= (1 - .5 * np.clip(np.roll(a, -5, 0) - a, 0, 1))[..., None]
    return c * (.82 + .36 * lat(4, 7, 3))[..., None]
def k_hladka():                                                                    # habr, šácholan, muchovník: hladká šedá s podélnými svalci
    m = lat(5, 2, 2); c = mix((104, 104, 98), (164, 163, 154), np.clip(m * .7 + lat(12, 6, 3) * .35, 0, 1)); st = sm(.62, .78, lat(26, 5, 2)); c = c * (1 - .3 * st[..., None]) + np.array([92, 88, 80.]) * .3 * st[..., None]; c *= (.9 + .2 * lat(70, 110, 2))[..., None]; return lisejnik(c, np.ones((Hk, W)), .55, (150, 160, 132))
def k_smrk():                                                                      # smrk: tenké šupiny, spodní okraj odstává
    c = np.ones((Hk, W, 3)) * np.array([112, 84, 68.]); H = np.zeros((Hk, W))
    for n, pr in ((7, 1.1), (12, .9)):
        e, i, _ = bunky(n, pr, .07, .07); ton = R.random(4096)[i % 4096]; h = sm(0, .22, e + .12 * (lat(50, 90, 2) - .5)); hr = np.roll(h, -7, 0) - h; c *= (1 + (.34 * (ton - .5) - .30 * (1 - h) * (.3 + lat(6, 9)) + .28 * np.clip(-hr, 0, 1) - .2 * np.clip(hr, 0, 1)))[..., None]; H = np.maximum(H, h)
    c *= (.78 + .44 * lat(60, 90, 3))[..., None]; return lisejnik(c, H, .35)
def k_vlakna():
    n = lat(34, 3, 3); e, i, _ = bunky(11, 10, .07, .03); ton = R.random(4096)[i % 4096]; h = sm(0, .35, e); c = mix((72, 42, 34), (156, 104, 80), np.clip(h * (.45 + .5 * ton) * (.6 + .7 * n), 0, 1.1)); s = sm(.7, .9, ton) * h; return c * (1 - .35 * s[..., None]) + np.array([172, 142, 122.]) * .35 * s[..., None]
KU = [('ryhy', lambda: k_ryhy(9, 5.5, (52, 46, 40), (150, 140, 124))), ('briza_him', lambda: k_briza(True)), ('briza', lambda: k_briza(False)), ('tresen', k_tresen), ('hladka', k_hladka), ('orech', lambda: k_ryhy(6, 3.2, (44, 40, 36), (170, 163, 150), .5, .4, .14)), ('smrk', k_smrk), ('vlakna', k_vlakna)]
if __name__ == '__main__':
    from multiprocessing import Pool
    with Pool() as p: lk = p.map_async(kura, range(8), 1); A = p.map(pole, range(16), 1); B = lk.get()
    Image.fromarray(np.concatenate([np.concatenate(A[k:k + 4], 1) for k in range(0, 16, 4)]), 'RGBA').save(f"{OUT}/listi.webp", quality=84, alpha_quality=80, method=6, exact=True)
    Image.fromarray(np.concatenate(B, 1)).save(f"{OUT}/kura.webp", quality=80, method=6)
