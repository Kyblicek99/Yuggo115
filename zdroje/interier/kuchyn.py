"""Funkční kuchyň v bytě č. 3 (#287–#295): každé čelo se dá otevřít a něco za ním je. Skříňky v modelu ze SolidWorks jsou plné bloky, proto se v nich vyřízne otvor a doplní vnitřek.
Rozměry v mm v souřadnicích modelu. Linka má čela na x = 2916–2941 a otevírá se k +x, ostrůvek na x = 3991–4016 a otevírá se k −x.
Obsah (díl `obsah`) se v prohlížeči kreslí, jen když je skříňka otevřená; `za` = index dveří, za kterými je zásuvka schovaná."""
import numpy as np, trimesh, contextlib, collections
import detaily as D, dvere as DV
R = np.random.default_rng(66)
BLOK = []                                                              # skříňky bez čel: (materiál, trojúhelníky)
CELA = []                                                              # čela z modelu (díly KUCHY-)
L0, L1, O0, O1 = 2916., 2941., 4016., 3991.                            # líc korpusu a líc čela: linka, ostrůvek
y0_, y1_ = 8722., 9472.                                                # spodní skříňky
@contextlib.contextmanager
def sber():
    """díly nakreslené uvnitř bloku patří jednomu kusu, ne do celku"""
    o, D.OUT = D.OUT, collections.defaultdict(list); r = {}
    try: yield r
    finally: r.update({k: np.concatenate(v) for k, v in D.OUT.items() if len(v)}); D.OUT = o
def bx(m, x0, x1, y0, y1, z0, z1): D.box(m, min(x0, x1), max(x0, x1), y0, y1, z0, z1)
def celo(y, z):
    """vyjme čelo, které začíná v bodě (y, z)"""
    for i, T in enumerate(CELA):
        a = T.reshape(-1, 3).min(0)
        if abs(a[1] - y) < 4 and abs(a[2] - z) < 4 and a[0] < 4500: return CELA.pop(i)
    raise KeyError((y, z))
def natahni(T, y0, y1):
    """čelo jiné výšky: rám zůstane stejně široký, natáhne se jen výplň"""
    T = T.copy(); y = T[..., 1]; a, b = y.min(), y.max(); T[..., 1] = np.where(y < (a + b) / 2, y - a + y0, y - b + y1); return T
def otvor(x, sm, y0, y1, z0, z1, hl, m, police=(), mp=None):
    """vnitřek skříňky: pět stěn otočených dovnitř a police"""
    x1 = x - sm * hl; V = lambda *q: np.array(q, float); Q = [[V(x1, y0, z0), V(x1, y0, z1), V(x1, y1, z1), V(x1, y1, z0)]]
    for y, o in ((y0, 1), (y1, -1)): Q.append([V(x, y, z0), V(x, y, z1), V(x1, y, z1), V(x1, y, z0)])
    for z in (z0, z1): Q.append([V(x, y0, z), V(x1, y0, z), V(x1, y1, z), V(x, y1, z)])
    s = V((x + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2); T = []
    for a, b, c, d in Q:
        n = np.cross(b - a, c - a); T += [[a, b, c], [a, c, d]] if n @ (s - a) > 0 else [[a, c, b], [a, d, c]]
    D.add(m, np.array(T)); OTVORY.append((x, y0, y1, z0, z1))
    for p in police: bx(mp or m, x - sm * 24, x1, p - 16, p, z0, z1)
OTVORY = []
def vyrez(T):
    """z plného bloku skříněk odstraní čelní plochu tam, kde je otvor"""
    for x, y0, y1, z0, z1 in OTVORY:
        k = (np.abs(T[:, :, 0] - x) < 1.5).all(1) & (T[:, :, 1].max(1) > y0) & (T[:, :, 1].min(1) < y1) & (T[:, :, 2].max(1) > z0) & (T[:, :, 2].min(1) < z1)
        if not k.any(): continue
        q = T[k]
        for osa, h in ((1, y0), (1, y1), (2, z0), (2, z1)): q = D.rez(q, osa, h)
        c = q.mean(1); q = q[~((c[:, 1] > y0) & (c[:, 1] < y1) & (c[:, 2] > z0) & (c[:, 2] < z1))]; T = np.concatenate([T[~k], q])
    return T
# ---------------------------------------------------------------- otevírání
def dil(n, m, obsah=None, uvnitr=None, sl=None, za=None, cas=None, **k):
    d = DV.pridej(n, None, None, None, 0, m, posun=k.pop('posun', [0, 0, 0])); d.update(maly=1, **k)
    if obsah: d['obsah'] = obsah
    if uvnitr: d['pevne'] = uvnitr; d['jen'] = 1                       # pevný obsah skříňky, vidět je jen při otevření
    if sl: d['sl'] = sl
    if za is not None: d['za'] = za
    if cas: d['cas'] = cas
    return len(DV.D) - 1
def dvirka(n, T, m, sm, y0, y1, z0, z1, pant, obsah=None, uvnitr=None, x=None, uhel=1.66):
    """křídlo na svislém pantu; pant = z hrany, na které visí"""
    l = (L1 if sm > 0 else O1) if x is None else x; c = (0, 1) if pant < (z0 + z1) / 2 else (0, -1)
    d = DV.pridej(n, (float(l), float(pant)), c, (np.cos(uhel - np.pi / 2) * sm, -c[1] * np.sin(uhel - np.pi / 2)), 0, {m: T} if not isinstance(T, dict) else T); d['maly'] = 1
    if obsah: d['obsah'] = obsah
    if uvnitr: d['pevne'] = uvnitr; d['jen'] = 1
    return len(DV.D) - 1
def suplik(n, T, m, sm, y0, y1, z0, z1, napln, hl=490, vys=None, vyjezd=.43, **k):
    """zásuvka: čelo z modelu, kovové bočnice, dno a obsah od funkce napln(x od čela dozadu, y dna, z0, z1, výška)"""
    x = L0 if sm > 0 else O0; v = vys or min(y1 - y0 - 40, 190); a, b, d = z0 + 24, z1 - 24, y0 + 16; X = lambda t: x - sm * t
    with sber() as o:
        for z in (a, b - 11): bx('int_antracit', X(0), X(hl), d, d + v, z, z + 11)
        bx('int_antracit', X(hl), X(hl - 11), d, d + v, a, b); bx('int_kuchyn_v', X(0), X(hl), d, d + 12, a + 11, b - 11); napln(X, d + 12, a + 14, b - 14, y1 - d - 26)
    return dil(n, {m: T}, o, posun=[.001 * 1000 * vyjezd * sm, 0, 0], **k)
# ---------------------------------------------------------------- obsah
S = lambda m, x, z, P, n=18, y=0: D.soust(m, x, z, P, n, y)
def hrnec(x, z, y, r, v, poklice=True):
    S('int_nerez', x, z, [(0, 0), (r - 6, 0), (r, 6), (r, v), (r + 4, v + 2), (r - 3, v + 2), (r - 3, 8), (0, 6)], 30, y)
    for s in (-1, 1): D.tyc('int_cerna', [x, y + v * .8, z + s * r], [x, y + v * .8, z + s * (r + 30)], 7, 8); D.tyc('int_cerna', [x - 28, y + v * .8, z + s * (r + 30)], [x + 28, y + v * .8, z + s * (r + 30)], 7, 8)
    if poklice: S('int_sklo_t', x, z, [(0, v + 26), (r * .6, v + 18), (r + 2, v + 3), (r + 2, v + 1), (0, v + 1)], 30, y); S('int_cerna', x, z, [(0, v + 24), (8, v + 24), (10, v + 38), (22, v + 42), (22, v + 50), (0, v + 52)], 14, y)
def panev(x, z, y, r, v=48, uhel=0.):
    S('int_cerna', x, z, [(0, 0), (r * .78, 0), (r, v), (r + 3, v), (r - 2, v), (r * .77, 5), (0, 5)], 30, y); a, b = np.cos(uhel), np.sin(uhel); D.tyc('int_cerna', [x + a * r, y + v - 6, z + b * r], [x + a * (r + 185), y + v + 26, z + b * (r + 185)], 11, 10)
def talire(x, z, y, r, n, m='int_keramika_b'):
    for i in range(n): S(m, x, z, [(0, 0), (r * .55, 0), (r * .66, 4), (r, 15), (r, 18), (r * .64, 7), (0, 5)], 28, y + i * 9)
def misky(x, z, y, r, n, m='int_keramika_b'):
    for i in range(n): S(m, x, z, [(0, 0), (r * .5, 0), (r * .8, 22), (r, 58), (r - 4, 58), (r * .76, 26), (0, 6)], 24, y + i * 17)
def hrnek(x, z, y, m='int_keramika_b', r=39, v=92):
    S(m, x, z, [(0, 0), (r - 4, 0), (r, 6), (r, v), (r - 3, v), (r - 4, 8), (0, 6)], 18, y); q = [[x, y + v * .78, z + r - 2], [x, y + v * .74, z + r + 22], [x, y + v * .4, z + r + 24], [x, y + v * .24, z + r - 2]]
    for a, b in zip(q[:-1], q[1:]): D.tyc(m, a, b, 5, 7)
def sklenice(x, z, y, r=34, v=120): S('int_sklo_n', x, z, [(0, 0), (r - 5, 0), (r, v), (r - 2, v), (r - 7, 8), (0, 8)], 16, y)
def vino(x, z, y): S('int_sklo_n', x, z, [(0, 0), (34, 0), (34, 3), (5, 8), (4, 88), (18, 98), (37, 135), (30, 200), (28, 200), (35, 135), (16, 101), (0, 96)], 18, y)
def lahev(x, z, y, m='int_sklo_z', r=34, v=290, vic='int_cerna'): S(m, x, z, [(0, 0), (r, 0), (r, v * .62), (r * .42, v * .78), (r * .36, v * .95), (0, v * .95)], 16, y); S(vic, x, z, [(0, v * .94), (r * .44, v * .94), (r * .44, v), (0, v)], 12, y); S('int_papir', x, z, [(r + .6, v * .2), (r + .6, v * .5)], 16, y)
def doza(x, z, y, r=45, v=150, m='int_drevo', plna=.75):
    """sklenice se sypkou potravinou a víčkem"""
    S(m, x, z, [(0, 4), (r - 4, 4), (r - 4, v * plna), (0, v * plna + 6)], 18, y); S('int_sklo_n', x, z, [(0, 0), (r, 0), (r, v), (0, v)], 18, y); S('int_dub_m', x, z, [(0, v), (r + 1, v), (r + 1, v + 14), (0, v + 14)], 18, y)
def plechovka(x, z, y, m, r=37, v=108): S(m, x, z, [(r, 6), (r, v - 6)], 18, y); S('int_nerez', x, z, [(0, 0), (r, 0), (r + 1, 6), (r, 6)], 18, y); S('int_nerez', x, z, [(r, v - 6), (r + 1, v), (r - 4, v), (r - 5, v - 4), (0, v - 4)], 18, y)
def krabice(x, z, y, a, b, v, m): bx(m, x - a / 2, x + a / 2, y, y + v, z - b / 2, z + b / 2); bx('int_papir', x - a / 2 - .6, x + a / 2 + .6, y + v * .45, y + v * .8, z - b / 2 + 6, z + b / 2 - 6)
def box(x, z, y, a, b, v, viko='int_kniha1', dno='int_oliva'): bx('int_box_p', x - a / 2, x + a / 2, y, y + v, z - b / 2, z + b / 2); bx(dno, x - a / 2 + 5, x + a / 2 - 5, y + 4, y + v * .6, z - b / 2 + 5, z + b / 2 - 5); bx(viko, x - a / 2 - 3, x + a / 2 + 3, y + v, y + v + 11, z - b / 2 - 3, z + b / 2 + 3)
def koule(m, x, y, z, r, s=1.): w = np.linspace(-np.pi / 2, np.pi / 2, 9); S(m, x, z, [(max(.01, r * np.cos(q)), r * s * np.sin(q)) for q in w], 14, y)
BARVY = ['int_kniha0', 'int_kniha1', 'int_kniha2', 'int_kniha5', 'int_oliva', 'int_zluta', 'int_ruzova', 'int_textil_d', 'int_textil_v']
bar = lambda: BARVY[R.integers(0, len(BARVY))]
def mrizka(x0, x1, y, z0, z1, m='int_nerez', vys=60, krok=42):
    """drátěný koš"""
    for z in np.arange(z0, z1 + 1, (z1 - z0) / max(1, round((z1 - z0) / krok))): D.tyc(m, [x0, y, z], [x1, y, z], 2, 5)
    for h in (0, vys):
        for a, b in (([x0, z0], [x1, z0]), ([x1, z0], [x1, z1]), ([x1, z1], [x0, z1]), ([x0, z1], [x0, z0])): D.tyc(m, [a[0], y + h, a[1]], [b[0], y + h, b[1]], 3, 6)
    for x, z in ((x0, z0), (x1, z0), (x1, z1), (x0, z1)): D.tyc(m, [x, y, z], [x, y + vys, z], 3, 6)
# ---------------------------------------------------------------- linka
def lednice():
    z0, z1, a, b = 2650., 3249., y0_, 10699.; T = natahni(celo(8722, 2650), a, b); celo(9711, 2650); m = 'int_lednice'; hl = 545
    otvor(L0, 1, a + 4, b - 4, z0 + 12, z1 - 12, hl, m); u, w, x0 = z0 + 34, z1 - 34, L0 - hl + 20; pol = [9012, 9300, 9590, 9880, 10170, 10420]
    with sber() as o:                                                  # vnitřek: police ze skla, dvě zásuvky na zeleninu a potraviny
        for y in pol: bx('int_sklo_n', x0, L0 - 110, y - 6, y, u - 12, w + 12); bx('int_nerez', L0 - 112, L0 - 106, y - 9, y + 5, u - 12, w + 12)
        bx('int_displej', x0 + 120, L0 - 130, b - 11, b - 7, u + 60, w - 60); bx('int_displej', L0 - 60, L0 - 54, a + 60, b - 60, z0 + 13, z0 + 16)
        c = (u + w) / 2
        for p, q in ((u - 8, c - 4), (c + 4, w + 8)): bx('int_box_p', x0, L0 - 95, a + 30, a + 235, p, q); bx('int_nerez', L0 - 95, L0 - 88, a + 200, a + 235, p, q)
        for i in range(9): koule(('int_kniha5', 'int_hruska', 'int_oliva')[i % 3], x0 + 60 + (i % 3) * 110, a + 70 + 30 * (i // 6), u + 40 + (i // 3 % 2) * 80, 36, .92)
        for i in range(6): D.tyc('int_zluta' if i < 3 else 'int_oliva', [x0 + 60, a + 56 + 8 * (i % 2), c + 40 + i * 32], [x0 + 260, a + 60, c + 44 + i * 32], 15 if i < 3 else 22, 9)
        y = pol[0]; hrnec(x0 + 160, u + 130, y, 105, 120); box(x0 + 150, w - 90, y, 250, 170, 90, 'int_kniha1', 'int_kniha5'); box(x0 + 150, w - 90, y + 103, 250, 170, 80, 'int_kniha1', 'int_zluta')
        y = pol[1]; [S('int_keramika_b', x0 + 90 + (i % 3) * 82, u + 40 + (i // 3) * 82, [(0, 0), (30, 0), (36, 62), (0, 62)], 14, y) for i in range(6)]; krabice(x0 + 200, w - 100, y, 220, 150, 62, 'int_zluta'); krabice(x0 + 200, w - 100, y + 63, 200, 140, 40, 'int_papir'); krabice(x0 + 90, c + 10, y, 80, 60, 150, 'int_textil_d')
        y = pol[2]; [doza(x0 + 80 + i * 105, u + 60, y, 42, 130, mm) for i, mm in enumerate(('int_kniha5', 'int_oliva', 'int_hruska'))]; talire(x0 + 200, w - 130, y, 115, 1); S('int_zluta', x0 + 200, w - 130, [(0, 10), (62, 10), (62, 52), (0, 52)], 22, y)
        y = pol[3]; [box(x0 + 130, u + 75 + i * 150, y, 210, 130, 85, ('int_kniha1', 'int_kniha3', 'int_kniha1')[i], ('int_kniha2', 'int_oliva', 'int_ruzova')[i]) for i in range(3)]
        y = pol[4]; [plechovka(x0 + 70 + (i % 4) * 78, u + 40 + (i // 4) * 80, y, ('int_textil_v', 'int_textil_d')[i // 4], 33, 116) for i in range(8)]; misky(x0 + 180, w - 110, y, 95, 2)
        y = pol[5]; krabice(x0 + 170, c - 90, y, 240, 160, 70, 'int_kniha4'); krabice(x0 + 170, w - 90, y, 200, 130, 95, 'int_kniha1')
    with sber() as d:                                                  # vnitřní strana dveří s přihrádkami
        bx(m, L0 - 34, L0 - 1, a + 12, b - 12, z0 + 24, z1 - 24)
        for y, v in ((8790, 95), (9190, 80), (9560, 75), (9930, 70), (10270, 60)):
            bx('int_sklo_n', L0 - 128, L0 - 122, y, y + v, u + 4, w - 4); bx(m, L0 - 128, L0 - 34, y - 6, y, u + 4, w - 4)
            for z in (u + 4, w - 9): bx(m, L0 - 128, L0 - 34, y - 6, y + v * .7, z, z + 5)
        x = L0 - 80
        for i, (mm, r, v) in enumerate((('int_sklo_z', 37, 310), ('int_sklo_h', 36, 300), ('int_papir', 0, 235), ('int_papir', 0, 235), ('int_sklo_o', 38, 290), ('int_sklo_n', 38, 280))):
            z = u + 52 + i * 82
            if r: lahev(x, z, 8790, mm, r, v)
            else: krabice(x, z, 8790, 68, 68, v, 'int_papir'); bx('int_textil_d', x - 35, x + 35, 8790 + 40, 8790 + 120, z - 34.6, z + 34.6)
        for i in range(6): plechovka(x, u + 45 + i * 82, 9190, bar(), 33, 116)
        for i in range(7): S(('int_kniha5', 'int_zluta', 'int_oliva')[i % 3], x, u + 40 + i * 72, [(0, 0), (28, 0), (28, 76), (0, 76)], 14, 9560); S('int_bila', x, u + 40 + i * 72, [(0, 76), (29, 76), (29, 92), (0, 92)], 14, 9560)
        for i in range(8): koule('int_kniha4', x, 9930 + 28, u + 40 + i * 62, 22, 1.25)
        krabice(x, u + 100, 10270, 60, 120, 48, 'int_zluta'); krabice(x, u + 250, 10270, 60, 100, 60, 'int_kniha1'); krabice(x, u + 390, 10270, 55, 110, 40, 'int_textil_v')
    dvirka('Lednice', T, 'int_kuchyn_h', 1, a, b, z0, z1, z1, d, o)
def mrazak():
    z0, z1, a, b = 2050., 2649., y0_, y1_ - 1; T = natahni(celo(8722, 2050), a, b); celo(9122, 2050); m = 'int_lednice'; hl = 545
    otvor(L0, 1, a + 4, b - 6, z0 + 12, z1 - 12, hl, m); u, w = z0 + 34, z1 - 34
    with sber() as d: bx(m, L0 - 34, L0 - 1, a + 12, b - 12, z0 + 24, z1 - 24)
    j = dvirka('Mrazák', T, 'int_kuchyn_d', 1, a, b, z0, z1, z1, d)
    for i, (p, v, n) in enumerate(((a + 16, 250, 'Spodní šuplík mrazáku'), (a + 276, 215, 'Prostřední šuplík mrazáku'), (a + 501, 205, 'Horní šuplík mrazáku'))):
        with sber() as c: bx('int_box_p', L0 - 62, L0 - 52, p, p + v, u, w); bx('int_bila', L0 - 52, L0 - 44, p + v - 46, p + v - 16, u + 130, w - 130)
        with sber() as o:
            x0 = L0 - 470
            for z in (u, w - 5): bx('int_box_p', x0, L0 - 62, p, p + v * .8, z, z + 5)
            bx('int_box_p', x0, x0 + 5, p, p + v * .8, u, w); bx('int_bila', x0, L0 - 62, p, p + 5, u, w)
            for k in range(8):
                x, z = x0 + 60 + (k % 4) * 95, u + 125 + (k // 4) * 250; krabice(x, z, p + 6 + R.uniform(0, 10), 78, 205, v * R.uniform(.42, .7), (['int_textil_d', 'int_kniha1', 'int_bila'], ['int_textil_v', 'int_zluta', 'int_kniha4'], ['int_textil_n', 'int_ruzova', 'int_bila'])[i][k % 3])
        dil(n, c, o, posun=[.36, 0, 0], sl=['Vysunout', 'Zasunout'], za=j)
def mycka():
    z0, z1, a, b = 1251., 1850., y0_, y1_; T = celo(8722, 1251); n = 'int_nerez'; hl = 560
    otvor(L0, 1, a + 4, b - 6, z0 + 14, z1 - 14, hl, n); u, w = z0 + 40, z1 - 40
    with sber() as d: bx(n, L0 - 48, L0 - 1, a + 30, b - 10, z0 + 16, z1 - 16); bx('int_cerna', L0 - 46, L0 - 2, b - 10, b - 7, z0 + 16, z1 - 16); bx('int_displej', L0 - 30, L0 - 18, b - 7, b - 6.4, 1520, 1580); bx('int_antracit', L0 - 53, L0 - 48, a + 300, a + 420, 1330, 1500)
    j = dil('Myčka', {'int_kuchyn_d': T}, d, preklop=[L0 / 1000, (a + 6) / 1000, -np.pi / 2, 0, 1])
    x0, x1 = L0 - 530, L0 - 62
    with sber() as r1: mrizka(x0, x1, a + 95, u, w, vys=110)
    with sber() as o1:
        for i in range(9): D.OUT['int_keramika_b'].append(talir_stojici(x0 + 50 + i * 36, a + 205, u + 130, 118))
        for i in range(6): D.OUT['int_keramika_b'].append(talir_stojici(x0 + 50 + i * 36, a + 178, u + 340, 88))
        hrnec_dnem(x0 + 370, w - 110, a + 100, 90, 110); bx('int_antracit', x1 - 90, x1 - 8, a + 100, a + 215, u + 20, u + 230)
        for i in range(14): D.tyc(n, [x1 - 75 + (i % 3) * 26, a + 110, u + 36 + i * 13.5], [x1 - 80 + (i % 3) * 28, a + 280 + (i % 4) * 9, u + 34 + i * 14], 3.2, 5)
    with sber() as r2: mrizka(x0, x1, a + 400, u, w, vys=80)
    with sber() as o2:
        for i in range(5): hrnek_dnem(x0 + 50 + i * 92, u + 45, a + 404)
        for i in range(5): S('int_sklo_n', x0 + 50 + i * 80, u + 140, [(0, 118), (29, 118), (34, 0), (32, 0), (27, 110), (0, 110)], 14, a + 404)
        for i in range(4): S('int_sklo_n', x0 + 60 + i * 85, u + 215, [(0, 118), (29, 118), (34, 0), (32, 0), (27, 110), (0, 110)], 14, a + 404)
        for i in range(5): S('int_keramika_b', x0 + 60 + i * 82, w - 75, [(0, 52), (26, 52), (40, 30), (62, 0), (59, 0), (36, 28), (0, 46)], 20, a + 408)
    for q, o, t in ((r1, o1, 'Spodní koš myčky'), (r2, o2, 'Horní koš myčky')): dil(t, q, o, posun=[.47, 0, 0], sl=['Vysunout', 'Zasunout'], za=j)
def talir_stojici(x, y, z, r):
    """talíř opřený na hraně, osa podél x"""
    a = np.linspace(0, 2 * np.pi, 27)[:-1]; P = [np.stack([np.full(26, x + d), y + k * r * np.cos(a), z + k * r * np.sin(a)], 1) for k, d in ((.02, 0), (.6, 0), (1, 11), (1, 14), (.6, 5), (.02, 5))]; T = []
    for p, q in zip(P[:-1], P[1:]): T += [np.stack([p, q, np.roll(q, -1, 0)], 1), np.stack([p, np.roll(q, -1, 0), np.roll(p, -1, 0)], 1)]
    return np.concatenate(T)
def hrnec_dnem(x, z, y, r, v): S('int_nerez', x, z, [(0, v), (r - 6, v), (r, v - 6), (r, 0), (r - 3, 0), (r - 4, v - 8), (0, v - 8)], 28, y)
def hrnek_dnem(x, z, y): S('int_keramika_b', x, z, [(0, 92), (34, 92), (38, 86), (38, 0), (35, 0), (34, 84), (0, 84)], 16, y)
def spiz():
    z0, z1, a, b = -49., 350., y0_, 11015.; T = np.concatenate([celo(8722, -49), celo(10123, -49)]); otvor(L0, 1, a + 4, b - 6, z0 + 14, z1 - 14, 560, 'int_kuchyn_v'); u, w, x0, x1 = z0 + 42, z1 - 42, L0 - 540, L0 - 14
    with sber() as o:
        for z in (u, w): D.tyc('int_antracit', [x0, a + 30, (u + w) / 2], [x0, b - 60, (u + w) / 2], 12, 8); D.tyc('int_antracit', [x1 - 6, a + 30, (u + w) / 2], [x1 - 6, b - 60, (u + w) / 2], 12, 8)
        for i, y in enumerate((8752, 9112, 9462, 9812, 10162, 10512)):
            bx('int_kuchyn_v', x0, x1, y, y + 12, u, w); [D.tyc('int_nerez', [x0, y + h, z], [x1, y + h, z], 3, 6) for z in (u, w) for h in (45, 78)]; [D.tyc('int_nerez', [x, y + h, u], [x, y + h, w], 3, 6) for x in (x0, x1) for h in (45, 78)]; y += 12; X = np.linspace(x0 + 62, x1 - 62, 5); ZZ = (u + 60, (u + w) / 2, w - 60)
            for k, x in enumerate(X):
                for z in ZZ:
                    if i == 0: lahev(x, z, y, ('int_sklo_z', 'int_sklo_o', 'int_sklo_h', 'int_sklo_n')[(k + int(z)) % 4], 38, 305)
                    elif i == 1: plechovka(x, z, y, bar()); plechovka(x, z, y + 109, bar()) if R.random() < .7 else None
                    elif i in (2, 4): doza(x, z, y, 42, (165, 225)[k % 2], ('int_kniha4', 'int_papir', 'int_kniha2', 'int_drevo_t', 'int_kniha5', 'int_zluta')[R.integers(0, 6)], R.uniform(.5, .9))
                    else: krabice(x, z, y, 82, 78, R.uniform(170, 260), bar())
    dil('Spíž', {'int_kuchyn_h': T}, o, posun=[.50, 0, 0], sl=['Vysunout', 'Zasunout'], cas=1.3)
def linka():
    # úzký výsuv s oleji a plechy vedle trouby (#291)
    z0, z1 = 1851., 2050.; otvor(L0, 1, y0_ + 4, y1_ - 6, z0 + 10, z1 - 10, 540, 'int_kuchyn_v')
    def n1(X, y, a, b, v):
        for i in range(6): lahev(X(50 + i * 72), (a + b) / 2 + (-1) ** i * 28, y, ('int_sklo_o', 'int_sklo_z', 'int_sklo_h')[i % 3], 31, 270)
        bx('int_kuchyn_v', X(0), X(490), y + 350, y + 360, a - 14, b + 14); [D.tyc('int_nerez', [X(8), y + h, z], [X(480), y + h, z], 3, 6) for z in (a, b) for h in (60, 410)]
        for i in range(12): S(bar(), X(32 + (i // 2) * 74), a + 32 + (i % 2) * 58, [(0, 0), (22, 0), (22, 82), (0, 82)], 12, y + 360); S('int_cerna', X(32 + (i // 2) * 74), a + 32 + (i % 2) * 58, [(0, 82), (23, 82), (23, 100), (0, 100)], 12, y + 360)
    suplik('Výsuv na oleje a koření', celo(8722, 1851), 'int_kuchyn_d', 1, y0_, y1_, z0, z1, n1, 505, 60, .45, sl=['Vysunout', 'Zasunout'])
    # skříňka 30 cm u spíže (#292): plechy, prkénka, utěrky
    z0, z1 = 351., 650.; otvor(L0, 1, y0_ + 4, y1_ - 6, z0 + 10, z1 - 10, 540, 'int_kuchyn_v')
    def n2(X, y, a, b, v):
        for i in range(6): h = (380, 330, 300, 360, 280, 340)[i]; bx(('int_dub_m', 'int_nerez', 'int_cerna', 'int_stul_m', 'int_nerez', 'int_cerna')[i], X(30), X(30 + h), y, y + (300, 330, 360, 280, 320, 300)[i], a + 12 + i * 21, a + 12 + i * 21 + (18 if i in (0, 3) else 7))
        for i in range(4): D.tyc(('int_papir', 'int_nerez', 'int_box_p', 'int_papir')[i], [X(40), y + 32 + 62 * (i % 2), b - 44 - 62 * (i // 2)], [X(350), y + 32 + 62 * (i % 2), b - 44 - 62 * (i // 2)], 27, 14)
        bx('int_kuchyn_v', X(0), X(490), y + 440, y + 450, a - 14, b + 14); [D.tyc('int_nerez', [X(8), y + h, z], [X(480), y + h, z], 3, 6) for z in (a, b) for h in (60, 500)]
        import vybaveni as V; M = V.Mist(0, X(0), -1)
        for i in range(3):
            for k in range(4): V.slozene(M, 20 + i * 155, 160 + i * 155, a + 8, b - 8, y + 451 + k * 26, 27, ('int_textil_b', 'int_textil_n', 'int_oliva', 'int_textil_g', 'int_ruzova')[(i + k) % 5])
    suplik('Výsuv na plechy a utěrky', celo(8722, 351), 'int_kuchyn_d', 1, y0_, y1_, z0, z1, n2, 505, 60, .45, sl=['Vysunout', 'Zasunout'])
    # koše na odpad pod dřezem (#293): dvě spodní čela jsou spojená, horní je pevné, protože je za ním dřez
    z0, z1 = 651., 1250.; T = np.concatenate([celo(8722, 651), celo(9123, 651)]); otvor(L0, 1, y0_ + 4, 9294., z0 + 10, z1 - 10, 540, 'int_kuchyn_v')
    def n3(X, y, a, b, v):
        for i, (p, q, vic) in enumerate(((0, 235, 'int_zluta'), (240, 475, 'int_textil_d'))):
            for k, (s, e) in enumerate(((a + 4, a + 258), (a + 268, b - 4))):
                mm = (vic, ('int_kniha1', 'int_cerna')[i])[k]; bx('int_antracit', X(p + 14), X(p + 20), y, y + 420, s, e); bx('int_antracit', X(q - 6), X(q), y, y + 420, s, e); [bx('int_antracit', X(p + 14), X(q), y, y + 420, z, z + 6) for z in (s, e - 6)]; bx('int_antracit', X(p + 14), X(q), y, y + 8, s, e); bx(mm, X(p + 10), X(q + 3), y + 420, y + 432, s - 3, s + 60)
                for g in range(7): koule((['int_papir', 'int_zluta', 'int_box_p'], ['int_oliva', 'int_kniha2', 'int_hruska'], ['int_papir', 'int_kniha4', 'int_kniha0'], ['int_textil_g', 'int_cerna', 'int_kniha3'])[i * 2 + k][g % 3], X(p + 60 + 60 * (g % 3)), y + 250 + 20 * (g % 2), s + 60 + 48 * (g // 2), 38, .7)
    suplik('Koše na tříděný odpad', T, 'int_kuchyn_d', 1, y0_, 9296., z0, z1, n3, 500, 110, .46, sl=['Vysunout', 'Zasunout'])
def nahore():
    """horní skříňky s nádobím a skříňka nad troubou"""
    for (z0, z1), pant, n, druh in (((350., 649.), 350., 'Horní skříňka se sklenicemi', 0), ((650., 1049.), 650., 'Horní skříňka s talíři', 1), ((1050., 1449.), 1449., 'Horní skříňka s hrnky', 2), ((1448., 2047.), 2047., 'Horní skříňka s miskami', 3)):
        a, b, x = 10280., 11015., 2716.; T = celo(a, z0); P = (10525., 10770.); z = max(z0, 1450.) if druh == 3 else z0; otvor(x, 1, a + 18, b - 6, z + 14, z1 - 14, 330, 'int_kuchyn_v', P); X = (x - 90, x - 215); Y = (a + 18, *P); u, w = z + 30, z1 - 30
        with sber() as o:
            for i, y in enumerate(Y):
                if druh == 0: [(vino if i == 1 else sklenice)(xx, zz, y) for xx in X for zz in np.linspace(u + 40, w - 40, 3)]
                elif druh == 1: talire(x - 160, u + 170, y, (138, 105, 138)[i], (8, 9, 5)[i])
                elif druh == 2: [hrnek(xx, zz, y, ('int_keramika_b', 'int_keramika_p', 'int_oliva')[(i + int(zz)) % 3]) for xx in X for zz in np.linspace(u + 40, w - 70, 3)]
                else: [misky(x - 150, zz, y, r, q, mm) for zz, r, q, mm in ((u + 90, 82, 5, 'int_keramika_b'), (u + 270, 90, 4 - i, 'int_keramika_p'), (u + 440, 72, 6 - i, 'int_keramika_b'))]
        dvirka(n, T, 'int_kuchyn_h', 1, a, b, z0, z1, pant, None, o, 2741.)
    z0, z1, a, b = 2050., 2649., 10456., 11015.; T = natahni(celo(10280, 2050), a, b); otvor(L0, 1, a + 16, b - 6, z0 + 14, z1 - 14, 520, 'int_kuchyn_v', (10740.,))
    with sber() as o:
        x = L0 - 220; hrnec(x, z0 + 160, a + 16, 125, 190); bx('int_nerez', x - 150, x + 150, a + 16, a + 90, z0 + 320, z1 - 40); bx('int_cerna', x - 140, x + 140, a + 92, a + 150, z0 + 330, z1 - 50)
        krabice(x, z0 + 170, 10740, 260, 230, 170, 'int_kniha0'); krabice(x, z0 + 430, 10740, 260, 230, 130, 'int_kniha2')
    dvirka('Skříňka nad troubou', T, 'int_kuchyn_h', 1, a, b, z0, z1, z1, None, o)
def trouba():
    """trouba 60 cm a nad ní mikrovlnná trouba; obě se posunuly o 17,6 cm nahoru, aby se pod ně vešel mrazák (#290). Ovládání mikrovlnky je vpravo."""
    c = L1 + 1; q = 176.; Z = lambda z: 4699. - z                      # převrácení zleva doprava
    b = lambda m, d0, d1, y0, y1, z0, z1: bx(m, c + d0, c + d1, y0 + q, y1 + q, Z(z1), Z(z0))
    # rám kolem spotřebičů a pevný ovládací panel
    b('int_cerna', -24, 0, 9298, 9306, 2052, 2648); b('int_cerna', -24, 0, 9884, 9894, 2052, 2648); b('int_cerna', -24, 0, 10274, 10280, 2052, 2648); b('int_sklo_c', -24, 12, 9776, 9884, 2055, 2645)
    b('int_displej', 12, 12.8, 9812, 9846, 2305, 2395)
    for z in (2150, 2550): D.tyc('int_kov', [c + 12, 9830 + q, z], [c + 34, 9830 + q, z], 21, 24); D.tyc('int_cerna', [c + 34, 9832 + q, z], [c + 35, 9846 + q, z], 2, 5)
    # trouba: dutina s rošty, plech a dvířka, která se sklopí dolů
    a, e = 9306 + q, 9770 + q; otvor(L0, 1, a, e, 2056, 2644, 470, 'int_antracit')
    with sber() as o:
        for y in (a + 95, a + 185, a + 275, a + 365): [bx('int_nerez', L0 - 440, L0 - 10, y, y + 5, z, z + 14) for z in (2070, 2616)]
        [D.tyc('int_nerez', [L0 - 430, a + 194, z], [L0 - 20, a + 194, z], 3, 6) for z in np.arange(2084, 2620, 44)]; bx('int_cerna', L0 - 430, L0 - 25, a + 281, a + 287, 2078, 2622); bx('int_displej', L0 - 300, L0 - 200, e - 5, e - 1, 2100, 2160); S('int_kniha2', L0 - 220, 2350, [(0, 0), (120, 0), (135, 40), (125, 62), (0, 72)], 26, a + 197)
    with sber() as d: b('int_sklo_c', -24, 14, 9306, 9770, 2055, 2645); b('int_sklo_t', 14, 14.8, 9375, 9660, 2130, 2570); b('int_kov', 14, 40, 9716, 9726, 2125, 2137); b('int_kov', 14, 40, 9716, 9726, 2563, 2575); D.tyc('int_kov', [c + 44, 9721 + q, 2100], [c + 44, 9721 + q, 2600], 8, 14)
    dil('Trouba', d, None, o, preklop=[(c - 20) / 1000, (a + 2) / 1000, -np.pi / 2, 0, 1])
    # mikrovlnná trouba: dvířka mají panty vlevo
    a, e = 9894 + q, 10274 + q; z0, z1 = Z(2500), Z(2055); b('int_sklo_c', -24, 13, 9894, 10274, 2504, 2645); b('int_displej', 13, 13.8, 10190, 10222, 2535, 2615)
    for i in range(4):
        for j in range(3): b('int_kov', 13, 13.6, 9960 + i * 46, 9982 + i * 46, 2532 + j * 32, 2554 + j * 32)
    otvor(L0, 1, a, e, z0 + 4, z1, 400, 'int_nerez')
    with sber() as o: S('int_sklo_n', L0 - 190, (z0 + z1) / 2, [(0, 0), (150, 0), (156, 8), (0, 8)], 30, a + 14); S('int_antracit', L0 - 190, (z0 + z1) / 2, [(0, 0), (30, 0), (30, 14), (0, 14)], 16, a); misky(L0 - 190, (z0 + z1) / 2, a + 22, 80, 1); bx('int_displej', L0 - 260, L0 - 160, e - 5, e - 1, z0 + 30, z0 + 80)
    with sber() as d: b('int_sklo_c', -20, 14, 9894, 10274, 2055, 2500); b('int_sklo_t', 14, 14.8, 9950, 10215, 2100, 2440); b('int_kov', 14, 34, 9925, 10243, 2468, 2478)
    dvirka('Mikrovlnná trouba', d, None, 1, a, e, z0, z1, z1, None, o, c - 20)
# ---------------------------------------------------------------- ostrůvek
KR_P, KR_Z, KR_T = 30., 662., (34, 292)                                # kráječ: podložka na dně, levý okraj, hloubka ramen
def vyklop(i, y):
    """vestavný kráječ ritter AES 62 SL podle kót výrobce: složený 342 x 365 x 75 mm, vyklopený sahá 161 mm nade dno a 165 mm nad stolek (#298).
    u = zleva doprava, t = od čela dozadu, h = nade dnem. Kreslí se složený, zvedá se: nejdřív část s nožem o 90°, pak celý stroj na ramenech."""
    X = lambda t: O0 + 12 + t; Z = lambda u: KR_Z + u; r = lambda m, u0, u1, h0, h1, t0, t1: bx(m, X(t0), X(t1), y + h0, y + h1, Z(u0), Z(u1)); K = 'int_kov_b'
    RAM = 70.; uh = np.radians(144); zz, yy = RAM * np.cos(np.radians(-22)), RAM * np.sin(np.radians(-22)); rameno = [zz / 1000, yy / 1000, -float(uh), .5, 1]
    def bok(P, t0, t1, m=K):
        """deska z obrysu P [u, h] kolmá na hloubku"""
        a = np.array([[X(t0), y + h, Z(u)] for u, h in P]); b = a + [t1 - t0, 0, 0]; n = len(P); c, e = a.mean(0), b.mean(0); T = []
        for j in range(n): k = (j + 1) % n; T += [[c, a[j], a[k]], [e, b[k], b[j]], [a[j], b[j], b[k]], [a[j], b[k], a[k]]]
        T = np.array(T); s = trimesh.Trimesh(T.reshape(-1, 3), np.arange(len(T) * 3).reshape(-1, 3), process=False); D.add(m, T if s.volume > 0 else T[:, ::-1])
    with sber() as A:                                                  # spodek: dvě bočnice, stolek a vozík
        g = [(26 - 26 * np.sin(q), 41 - 26 * np.cos(q)) for q in np.linspace(0, np.pi / 2, 7)]
        for t in (0, 361): bok([*g, (0, 72), (216, 72), (216, 15)], t, t + 4)
        r(K, 0, 158, 67, 71, 4, 361); r(K, 150, 214, 15, 18, 4, 361); r('int_cerna', 3, 156, 71, 75, 30, 330); [r('int_antracit', 10, 150, 75, 76.2, t, t + 5) for t in range(46, 320, 22)]; r('int_antracit', 60, 98, 75, 76.5, 34, 42)
        for u in (22, 88, 122): D.tyc('int_nerez', [X(-1.5), y + 60, Z(u)], [X(0), y + 60, Z(u)], 3.5, 10)
        D.tyc('int_cerna', [X(-16), y + 60, Z(188)], [X(0), y + 60, Z(188)], 9, 16); D.tyc('int_nerez', [X(-17), y + 60, Z(188)], [X(-16), y + 60, Z(188)], 3, 10)
    with sber() as B:                                                  # nůž, opěrná deska, motor, kolečko tloušťky, spínač
        un, tn, rn = 256., 246., 85.
        for u in np.arange(172, 342, 5.): w = max(0., 88 ** 2 - (u + 2.5 - un) ** 2) ** .5; o = 10 * max(0, (u + 5 - 332) / 10) ** 2; r(K, u, u + 5, 68, 73, 8 + o, tn - w); r(K, u + 1.6, u + 3.4, 73, 73.7, 12 + o, tn - w - 3)
        bok([(172, 66), (340, 66), (342, 73), (172, 73)], 3, 8, 'int_cerna')
        q = np.linspace(0, 2 * np.pi, 73)[:-1]; e = lambda s, h: np.stack([X(tn) + s * np.cos(q), np.full(72, y + h), Z(un) + s * np.sin(q)], 1); import vybaveni as VY
        D.add('int_nerez', VY.plast(np.array([e(rn - 3 + 2 * (np.arange(72) % 2), 69.4), e(rn - 12, 71.2), e(30, 71.4), e(28, 73), e(9, 73), e(8, 71.6)]), (True, True)))
        k = [(176, 30), (184, 25), (330, 25), (342, 34), (342, 68), (172, 68), (172, 40)]; bok(k, 150, 357); bok([(336, 73), (342, 67), (172, 67), (172, 73)], 334, 357); bok([(196, 34), (262, 34), (274, 50), (274, 66), (186, 66), (186, 50)], 34, 74)
        D.tyc('int_cerna', [X(54), y + 21, Z(242)], [X(54), y + 40, Z(242)], 23, 28); D.tyc('int_antracit', [X(54), y + 20, Z(242)], [X(54), y + 21, Z(242)], 19, 24)
        r('int_cerna', 342, 344.5, 42, 58, 318, 346); r('int_antracit', 344.5, 346, 45, 55, 324, 340)
    with sber() as C:                                                  # nerezová miska na nakrájené
        r('int_nerez', 187, 340, 19, 20.2, 24, 341); [r('int_nerez', *q, 19, 24, *w) for q, w in (((185, 188), (22, 343)), ((339, 342), (22, 343)), ((185, 342), (21, 24)), ((185, 342), (341, 344)))]
    L = lambda u: [D.tyc(K, [X(t + 5 + 4 * j), y + 56, Z(u)], [X(t + 5 + 4 * j), y + 56 + yy, Z(u) + zz], 7, 8) for t in KR_T for j in (0,)]
    with sber() as E: L(28.)
    with sber() as F: L(78.)
    P = lambda u, h, w, a, b: [(Z(u) - 300) / 1000, (y + h) / 1000, float(w), a, b, 'x']; n0 = len(DV.D)
    for ob, k in ((A, dict(rameno=rameno)), (B, dict(rameno=rameno, preklop=P(162.5, 60.5, -np.pi / 2, 0, .5))), (C, dict(rameno=rameno, posun=[0, .041, .031], faze=[.45, .75])), (E, dict(preklop=P(28, 56, -uh, .5, 1))), (F, dict(preklop=P(78, 56, -uh, .5, 1)))):
        j = dil('Kráječ', {}, ob, sl=['Vyklopit', 'Složit'], za=i, cas=2.6, **k); DV.D[j].update(na=i, par=[q for q in range(n0, n0 + 5) if q != j])
def ostruvek():
    """zásuvky ostrůvku (#294). Horní čelo pod varnou deskou zůstává pevné: je za ním deska a odsávání."""
    K = lambda n, y, y1, z0, z1, f, **k: (otvor(O0, -1, y + 6, y1 - 6, z0 + 10, z1 - 10, 540, 'int_kuchyn_v'), suplik(n, celo(y, z0), 'int_kuchyn_o', -1, y, y1, z0, z1, f, 480, **k))[1]
    def pribory(X, y, a, b, v):
        s = (b - a) / 6
        for i in range(7): bx('int_dub_m', X(12), X(440), y, y + 52, a + i * s - 4, a + i * s + 4)
        for i in range(6):
            for k in range(6): z = a + (i + .5) * s + (k - 2.5) * 10; m = 'int_nerez' if i < 5 else 'int_dub_m'; D.tyc(m, [X(40 + 6 * (k % 2)), y + 9 + 3 * (k % 3), z], [X(230), y + 9 + 3 * (k % 3), z], 3.4, 5); koule(m, X(255), y + 12 + 3 * (k % 3), z, 11 if i % 2 else 8, .45)
        bx('int_dub_m', X(290), X(298), y, y + 52, a, b); [D.tyc('int_cerna', [X(320 + i * 36), y + 14, a + 30], [X(320 + i * 36), y + 14, a + 160], 11, 8) for i in range(4)]; [bx('int_nerez', X(312 + i * 36), X(330 + i * 36), y + 12, y + 16, a + 160, a + 380) for i in range(4)]
    def naradi(X, y, a, b, v):
        for i in range(9): z = a + 30 + i * (b - a - 60) / 8; m = ('int_dub_m', 'int_cerna', 'int_nerez')[i % 3]; D.tyc(m, [X(40), y + 14, z], [X(270), y + 14, z], 6, 7); bx(m, X(270), X(350), y + 8, y + 16, z - 24, z + 24)
        D.tyc('int_stul_m', [X(410), y + 32, a + 40], [X(410), y + 32, b - 40], 26, 14); [koule('int_nerez', X(380), y + 30, z, 20) for z in (a + 60,)]
    def roboti(X, y, a, b, v):
        # tyčový mixér, food processor, kuchyňská váha, ruční šlehač
        S('int_sklo_n', X(130), a + 130, [(0, 0), (88, 0), (98, 150), (95, 150), (85, 6), (0, 6)], 26, y + 60); S('int_bila', X(130), a + 130, [(0, 0), (102, 0), (102, 44), (90, 58), (0, 60)], 26, y); S('int_nerez', X(130), a + 130, [(0, 62), (14, 62), (12, 150), (0, 150)], 12, y); S('int_bila', X(130), a + 130, [(0, 210), (100, 210), (100, 226), (36, 232), (36, 262), (0, 262)], 26, y)
        bx('int_sklo_c', X(280), X(460), y, y + 22, a + 20, a + 240); bx('int_displej', X(262 + 24), X(262 + 40), y + 22, y + 22.6, a + 90, a + 160)
        D.tyc('int_bila', [X(60), y + 40, b - 60], [X(240), y + 40, b - 60], 32, 16); D.tyc('int_nerez', [X(240), y + 40, b - 60], [X(400), y + 40, b - 60], 17, 12); S('int_nerez', X(425), b - 60, [(0, 0), (34, 0), (30, 50), (0, 56)], 16, y + 10)
        bx('int_bila', X(60), X(250), y + 2, y + 90, b - 215, b - 125); bx('int_antracit', X(80), X(230), y + 90, y + 130, b - 190, b - 150)
        for s in (-1, 1):
            for k in range(6): t = k * np.pi / 6; q = [[X(270 + w), y + 46 + 24 * np.sin(p) * np.cos(t), b - 170 + s * 26 + 24 * np.sin(p) * np.sin(t)] for w, p in ((0, 0), (40, .9), (90, 1.57), (130, 1.3), (150, 0))]; [D.tyc('int_nerez', p, r, 1.4, 4) for p, r in zip(q[:-1], q[1:])]
    def panve(X, y, a, b, v): panev(X(150), a + 150, y, 138, 45, 1.2); panev(X(150), a + 150, y + 34, 118, 42, 1.75); panev(X(300), b - 170, y, 120, 45, -1.9); S('int_sklo_t', X(170), b - 330, [(0, 24), (70, 16), (118, 2), (118, 0), (0, 0)], 26, y)
    def hrnce(X, y, a, b, v):
        hrnec(X(140), a + 150, y, 115, 180); hrnec(X(140), a + 420, y, 98, 140); hrnec(X(140), b - 110, y, 82, 110); hrnec(X(350), a + 130, y, 88, 120); hrnec(X(350), a + 350, y, 80, 95); S('int_nerez', X(345), b - 140, [(0, 0), (55, 0), (115, 100), (120, 100), (112, 98), (52, 5), (0, 5)], 28, y); S('int_nerez', X(345), b - 140, [(0, 0), (50, 0), (100, 86), (105, 86), (97, 84), (47, 5), (0, 5)], 28, y + 26)
    def folie(X, y, a, b, v): [D.tyc(m, [X(40 + i * 66), y + 30, a + 20], [X(40 + i * 66), y + 30, b - 20], 25, 14) for i, m in enumerate(('int_papir', 'int_nerez', 'int_kniha1', 'int_textil_d', 'int_papir', 'int_zluta'))]
    def dozy(X, y, a, b, v): [box(X(75 + i * 115), a + 82 + k * 165, y, 105, 150, 62 + 16 * (i % 2), ('int_kniha1', 'int_kniha3', 'int_textil_n')[(i + k) % 3], 'int_papir') for i in range(4) for k in range(2)]
    def mlynek(X, y, a, b, v):
        # mlýnek na maso, struhadlo a kotouče k robotu
        bx('int_nerez', X(60), X(170), y, y + 210, a + 30, a + 130); D.tyc('int_nerez', [X(115), y + 90, a + 130], [X(115), y + 90, b - 60], 42, 18); S('int_nerez', X(115), b - 110, [(0, 130), (30, 130), (30, 200), (85, 225), (88, 240), (0, 240)], 22, y)
        for i in range(5): D.OUT['int_nerez'].append(talir_stojici(X(300 + i * 18), y + 92, a + 120, 85))
        S('int_nerez', X(330), b - 100, [(0, 0), (70, 0), (76, 130), (73, 130), (67, 6), (0, 6)], 24, y)
    def lahve(X, y, a, b, v):
        for i in range(6):
            for k in range(2): lahev(X(50 + i * 74), a + 58 + k * 116, y, ('int_sklo_h', 'int_sklo_z', 'int_sklo_o')[(i + k) % 3], 35, 285)
        bx('int_kuchyn_v', X(0), X(470), y + 370, y + 380, a - 14, b + 14); [D.tyc('int_nerez', [X(8), y + h, z], [X(460), y + h, z], 3, 6) for z in (a, b) for h in (70, 440)]
        [doza(X(58 + i * 92), a + 62 + k * 112, y + 380, 42, 110, ('int_kniha2', 'int_kniha4', 'int_zluta')[(i + k) % 3]) for i in range(5) for k in range(2)]
    def krajec(X, y, a, b, v):
        # příbory v úzké přihrádce vlevo, vpravo zvednuté dno a patka kráječe (#298)
        c = a + 162; s = (c - a) / 3
        for i in range(4): bx('int_dub_m', X(12), X(440), y, y + 52, a + i * s - 3, a + i * s + 3)
        for i in range(3):
            for k in range(6): z = a + (i + .5) * s + (k - 2.5) * 7; D.tyc('int_nerez', [X(40 + 6 * (k % 2)), y + 9 + 3 * (k % 3), z], [X(225), y + 9 + 3 * (k % 3), z], 3.2, 5); koule('int_nerez', X(248), y + 12 + 3 * (k % 3), z, 10 if i % 2 else 8, .45)
        bx('int_kuchyn_v', X(2), X(470), y, y + KR_P, c + 4, b); h = y + KR_P; z = KR_Z
        bx('int_kov', X(30), X(300), h, h + 3, z + 8, z + 93)
        for t in KR_T: bx('int_kov_b', X(t), X(t + 3), h, h + 62, z + 8, z + 93)
    V = ['Vysunout', 'Zasunout']
    K('Výsuv na lahve a dózy', 8722., 9472., 150., 449., lahve, vys=60, sl=V)
    vyklop(K('Šuplík s kráječem a příbory', 9298., 9472., 450., 1049., krajec, vys=74, sl=V), 9326. + KR_P); K('Šuplík s náčiním', 9123., 9297., 450., 1049., naradi, vys=90, sl=V); K('Šuplík s kuchyňskými spotřebiči', 8723., 9122., 450., 1049., roboti, vys=170, sl=V)
    K('Šuplík s pánvemi', 9123., 9297., 1050., 1849., panve, vys=90, sl=V); K('Šuplík s hrnci', 8723., 9123., 1050., 1849., hrnce, vys=170, sl=V)
    K('Šuplík s fóliemi', 9298., 9472., 1850., 2248., folie, vys=74, sl=V); K('Šuplík s dózami na jídlo', 9123., 9297., 1850., 2248., dozy, vys=90, sl=V); K('Šuplík s nástavci k robotu', 8724., 9124., 1849., 2248., mlynek, vys=170, sl=V)
# ---------------------------------------------------------------- na lince
def mixer(x, z, y):
    """stolní mixér se skleněnou nádobou, jaké dělá Tefal: 18 x 18,5 cm, výška 37 cm (#295)"""
    c = lambda P, m, n=30: S(m, x, z, P, n, y); q = np.linspace(0, 2 * np.pi, 41)[:-1]; e = lambda a, b, h: np.stack([x + a * np.sign(np.cos(q)) * np.abs(np.cos(q)) ** .62, np.full(40, y + h), z + b * np.sign(np.sin(q)) * np.abs(np.sin(q)) ** .62], 1)
    import vybaveni as V; T = V.plast(np.array([e(82, 80, 0), e(90, 88, 5), e(90, 88, 24), e(80, 78, 84), e(66, 65, 116), e(62, 61, 121)]), (True, True)); D.add('int_antracit', T); c([(62, 120), (64, 121), (64, 128), (0, 128)], 'int_nerez')
    D.tyc('int_nerez', [x + 78, y + 58, z], [x + 97, y + 54, z], 22, 26); D.tyc('int_cerna', [x + 97, y + 54, z], [x + 98, y + 68, z], 2, 5)
    for i in (-1, 1): D.tyc('int_popis', [x + 84, y + 40, z + i * 44], [x + 88, y + 39, z + i * 44], 8, 14)
    c([(0, 128), (52, 128), (52, 146), (0, 146)], 'int_cerna'); c([(0, 146), (50, 146), (54, 158), (71, 325), (73, 330), (69, 330), (50, 160), (0, 156)], 'int_sklo_n', 34)
    c([(0, 158), (4, 158), (5, 172), (0, 172)], 'int_nerez', 10); [D.tyc('int_nerez', [x, y + 166, z], [x + 30 * np.cos(t), y + 172 + 8 * (i % 2), z + 30 * np.sin(t)], 3, 4) for i, t in enumerate(np.arange(4) * np.pi / 2 + .4)]
    c([(0, 328), (74, 328), (74, 344), (64, 348), (26, 349), (26, 368), (0, 369)], 'int_cerna'); H = [[x, y + 312, z + 66], [x, y + 306, z + 112], [x, y + 270, z + 118], [x, y + 190, z + 104], [x, y + 176, z + 56]]; [D.tyc('int_sklo_n', a, b, 9, 10) for a, b in zip(H[:-1], H[1:])]
    for i in range(6): D.tyc('int_popis', [x + 58 + i * 2.2, y + 190 + i * 21, z - 14], [x + 58 + i * 2.2, y + 190 + i * 21, z + 6 - 8 * (i % 2)], .8, 3)
def robot(x, z, y, m='int_robot'):
    """planetární robot s nerezovou mísou 5 l: ETA Gratus Storio II podle popisu výrobce, tvar těla je zjednodušený (#295). Hlava míří k +x."""
    import vybaveni as V; q = np.linspace(0, 2 * np.pi, 33)[:-1]; el = lambda cx, a, b, h, p=.7: np.stack([x + cx + a * np.sign(np.cos(q)) * np.abs(np.cos(q)) ** p, np.full(32, y + h), z + b * np.sign(np.sin(q)) * np.abs(np.sin(q)) ** p], 1)
    D.add(m, V.plast(np.array([el(0, 176, 98, 6), el(0, 182, 104, 14), el(0, 182, 104, 30), el(0, 174, 97, 42)]), (True, True))); [S('int_cerna', x + a, z + b, [(0, 0), (14, 0), (14, 8), (0, 8)], 10, y) for a in (-130, 130) for b in (-66, 66)]
    D.add(m, V.plast(np.array([el(-112, 66, 70, 38), el(-116, 58, 58, 90), el(-118, 55, 54, 170), el(-116, 60, 60, 232)]), (False, False)))      # stojan
    P = lambda t, r, h: np.stack([np.full(32, x + t), y + h + r * 1.02 * np.cos(q), z + r * .94 * np.sin(q)], 1); D.add(m, V.plast(np.array([P(-186, 8, 286), P(-182, 38, 286), P(-164, 60, 285), P(-110, 72, 284), P(0, 74, 284), P(90, 71, 284), P(140, 62, 284), P(164, 44, 284), P(170, 18, 284)]), (True, True)))      # hlava
    D.add('int_nerez', V.plast(np.array([P(-60, 75.5, 284), P(-46, 75.7, 284)]), (False, False))); S('int_nerez', x + 168, 0, [(0, 0)], 3, 0) if 0 else None; D.tyc('int_nerez', [x + 160, y + 284, z], [x + 176, y + 284, z], 27, 22); D.tyc('int_cerna', [x + 176, y + 284, z], [x + 178, y + 284, z], 20, 18)
    S('int_nerez', x + 74, z, [(0, 214), (32, 214), (36, 196), (0, 196)], 20, y); D.tyc('int_nerez', [x + 88, y + 196, z], [x + 88, y + 150, z], 6, 8)
    for k in range(6): t = k * np.pi / 6; L = [[x + 88 + r * np.cos(t), y + h, z + r * np.sin(t)] for h, r in ((152, 4), (120, 30), (88, 40), (66, 26), (60, 0))]; L += [[2 * (x + 88) - a, b, 2 * z - c] for a, b, c in L[::-1][1:]]; [D.tyc('int_nerez', a, b, 1.3, 4) for a, b in zip(L[:-1], L[1:])]
    S('int_nerez', x + 74, z, [(0, 44), (48, 44), (50, 52), (78, 74), (100, 120), (106, 186), (109, 190), (104, 190), (98, 120), (76, 78), (0, 58)], 36, y); H = [[x + 74, y + 176, z + 104], [x + 74, y + 172, z + 138], [x + 74, y + 128, z + 136], [x + 74, y + 112, z + 98]]; [D.tyc('int_nerez', a, b, 6, 8) for a, b in zip(H[:-1], H[1:])]
    D.tyc('int_nerez', [x - 20, y + 236, z + 62], [x - 20, y + 236, z + 82], 20, 24); D.tyc('int_cerna', [x - 20, y + 236, z + 82], [x - 20, y + 252, z + 83], 2, 5); D.tyc('int_displej', [x + 28, y + 236, z + 66], [x + 28, y + 236, z + 70], 4, 10)
def vse():
    lednice(); mrazak(); mycka(); spiz(); linka(); nahore(); trouba(); ostruvek()
    for T in CELA: D.add('int_kuchyn_o' if T[..., 0].min() > 3500 else D.kde_kuchyn(T.reshape(-1, 3).mean(0)), T)      # čela, která se neotevírají
    for m, T in BLOK:
        if len(T): D.add(m, vyrez(T))
    y = 9517.; robot(2560, 1870, y); mixer(2520, 1560, y); print('kuchyň: otevírá se', sum(1 for d in DV.D if d.get('maly')), 'pevná čela', len(CELA))
