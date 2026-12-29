"""Toaletní stolek se zrcadlem v rohu ložnice ve 3. NP (#299): deska 100 x 44 cm, dvě zásuvky, obloukové zrcadlo a taburet.
Stojí u stěny ke koupelně, denní světlo z okna jde na obličej z boku. Dvě svítidla vedle zrcadla dává lampy.py.
Rozměry v mm v souřadnicích modelu (z = z scény + 300), čela zásuvek koukají k +x."""
import numpy as np
import detaily as D, dekorace as E, kuchyn as K, vybaveni as V
N3 = 8600.; W = 2320.                                                  # podlaha 3. NP a líc stěny
Z0, Z1 = 8690., 9690.; ZC = (Z0 + Z1) / 2; X0, X1 = W + 30, W + 470; YT = N3 + 760      # půdorys a výška desky
KOV, LAK = 'int_med', 'int_kasmir'
bx = K.bx
def oblouk(s, y0, y1, o=0., n=30):
    """obrys [y, z]: dole rovný, nahoře půlkruh; o = o kolik je větší"""
    r = s / 2 + o; a = np.linspace(0, np.pi, n); return np.array([[y0 - o, ZC + r], *[[y1 - s / 2 + r * np.sin(t), ZC + r * np.cos(t)] for t in a], [y0 - o, ZC - r]])
def zrcadlo():
    s, y0, y1 = 560, YT + 55, YT + 985; P = lambda o, h: (lambda q: np.c_[np.full(len(q), W + h), q])(oblouk(s, y0, y1, o)); T = V.plast(np.array([P(13, 0), P(13, 40), P(9, 44), P(3, 44), P(0, 40), P(0, 33)]))
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); c = T.mean(1); k = np.abs(n[:, 0]) > np.abs(n[:, 1:]).max(1)
    if n[k, 0].sum() < 0: T = T[:, ::-1]
    D.add(KOV, T); q = P(0, 34); c = q.mean(0); T = np.array([[c, q[i], q[(i + 1) % len(q)]] for i in range(len(q))]); T = T if np.cross(T[5, 1] - T[5, 0], T[5, 2] - T[5, 0])[0] > 0 else T[:, ::-1]; D.add('int_zrcadlo', T)
def stul():
    E.hrana('int_dub_m', X0, X1 + 12, YT - 24, YT, Z0, Z1, 5); y0, y1 = YT - 142, YT - 24; a, b = Z0 + 18, Z1 - 18; x0, x1 = X0 + 10, X1 - 8
    for z in (a, b - 18, ZC - 9): bx(LAK, x0, x1 - (0 if z != ZC - 9 else 20), y0, y1, z, z + 18)
    bx(LAK, x0, x0 + 16, y0, y1, a, b); bx(LAK, x0, x1 - 20, y0, y0 + 8, a, b); E.hrana(KOV, x0 + 4, x1 + 1, y0 - 5, y0, a + 4, b - 4, 1)      # korpus a tenká bronzová linka dole
    for x in (x0 + 26, x1 - 26):
        for z in (a + 26, b - 26): D.soust(KOV, x, z, [(0, 0), (9, 0), (10, 8), (8, 20), (15, 540), (19, 560), (19, 574), (14, 578), (14, y0 - N3), (0, y0 - N3)], 16, N3)
    for i, (z0, z1) in enumerate(((a + 20, ZC - 11), (ZC + 11, b - 20))):
        with K.sber() as m:                                            # čelo s vystouplým rámečkem a knoflíkem
            bx(LAK, x1 - 18, x1, y0 + 4, y1 - 4, z0, z1); f, r = 18, 5
            for q in ((y0 + f, y0 + f + r, z0 + f, z1 - f), (y1 - f - r, y1 - f, z0 + f, z1 - f), (y0 + f, y1 - f, z0 + f, z0 + f + r), (y0 + f, y1 - f, z1 - f - r, z1 - f)): bx(LAK, x1, x1 + 4, *q)
            zc, yc = (z0 + z1) / 2, (y0 + y1) / 2; D.tyc(KOV, [x1, yc, zc], [x1 + 18, yc, zc], 5, 12); E.koule(KOV, x1 + 24, yc, zc, 12, sx=.8)
        with K.sber() as o:
            y = y0 + 14; xz = x0 + 24
            for z in (z0 + 8, z1 - 20): bx(LAK, xz, x1 - 18, y, y + 70, z, z + 12)
            bx(LAK, xz, xz + 12, y, y + 70, z0 + 8, z1 - 8); bx('int_textil_k', xz, x1 - 18, y, y + 6, z0 + 8, z1 - 8); (paletky if i else feny)(xz + 20, x1 - 28, y + 6, z0 + 26, z1 - 26)
        K.dil('Zásuvka stolku', m, o, sl=['Vysunout', 'Zasunout'], posun=[.30, 0, 0])
def paletky(x0, x1, y, z0, z1):
    """líčení: přihrádky, paletka stínů, pudřenky a rtěnky"""
    zp = z0 + (z1 - z0) * .52; bx('int_kasmir', x0, x1, y, y + 42, zp - 3, zp + 3); bx('int_kniha4', x0 + 20, x0 + 110, y, y + 9, z0 + 6, zp - 16)
    for i in range(2):
        for j in range(5): bx(('int_ruzova', 'int_textil_t', 'int_hneda', 'int_prehoz_r', 'int_vosk')[(i * 2 + j) % 5], x0 + 28 + i * 40, x0 + 60 + i * 40, y + 9, y + 10.5, z0 + 14 + j * 35, z0 + 42 + j * 35)
    for k, (dx, dz) in enumerate(((170, 45), (170, 125), (255, 50), (255, 130))): D.soust(('int_cerna', KOV, 'int_kniha4', 'int_ruzova')[k], x0 + dx, z0 + dz, [(0, 0), (32, 0), (34, 4), (34, 15), (30, 18), (0, 18)], 24, y)
    for k in range(8): z = zp + 22 + k * 21; D.tyc('int_cerna' if k % 3 else KOV, [x0 + 24, y + 10, z], [x0 + 96, y + 10, z], 9, 14)
    for k in range(6): z = zp + 24 + k * 27; D.tyc('int_dub_m', [x0 + 130, y + 7, z], [x0 + 265, y + 7, z], 4, 8); D.tyc(KOV, [x0 + 265, y + 7, z], [x0 + 290, y + 7, z], 6, 10); D.polstar('int_plys_h', x0 + 308, y + 10, z, 42, 15, 18, e=.8)
def feny(x0, x1, y, z0, z1):
    """fén a kartáč"""
    xc = x0 + 95; D.tyc('int_cerna', [xc, y + 34, z0 + 30], [xc, y + 34, z0 + 200], 33, 26); D.tyc(KOV, [xc, y + 34, z0 + 200], [xc, y + 34, z0 + 206], 34, 26); D.tyc('int_antracit', [xc, y + 34, z0 + 22], [xc, y + 34, z0 + 30], 29, 26); D.tyc('int_cerna', [xc + 20, y + 24, z0 + 80], [xc + 175, y + 24, z0 + 100], 17, 18)
    D.tyc('int_dub_m', [xc + 10, y + 14, z1 - 60], [xc + 120, y + 14, z1 - 60], 9, 12); D.polstar('int_dub_m', xc + 185, y + 14, z1 - 60, 140, 20, 66, e=.7); [D.tyc('int_cerna', [xc + 135 + i * 17, y + 22, z1 - 84 + j * 12], [xc + 135 + i * 17, y + 38, z1 - 84 + j * 12], 1.6, 5) for i in range(7) for j in range(5)]
def nadeska():
    y = YT; x = W + 150
    a, b = ZC - 330, ZC + 335                                          # vpravo parfémy na tácku, vlevo štětce a miska na šperky
    E.valec(KOV, x, y, a, 105, 5, 40); D.soust(KOV, x, a, [(103, 5), (105, 13), (101, 13), (100, 5)], 40, y)
    for dx, dz, w, h, m in ((-30, -38, 46, 74, 'int_sklo_h'), (38, 8, 40, 58, 'int_sklo_n'), (-34, 40, 34, 92, 'int_sklo_t2')): E.hrana(m, x + dx - w / 2, x + dx + w / 2, y + 5, y + 5 + h, a + dz - w * .4, a + dz + w * .4, 5); E.valec(KOV, x + dx, y + 5 + h, a + dz, 9, 8, 14); E.valec('int_cerna' if w < 40 else KOV, x + dx, y + 13 + h, a + dz, 13, 22, 16)
    E.valec('int_keramika_p', x - 20, y, b, 38, 96, 24, 41); R = np.random.default_rng(9)
    for k in range(7): t = k * .9; p = np.array([x - 20 + 17 * np.cos(t), y + 60, b + 17 * np.sin(t)]); q = p + [22 * np.cos(t), R.uniform(95, 135), 22 * np.sin(t)]; D.tyc('int_dub_m' if k % 2 else 'int_cerna', p, q, 3.2, 7); D.tyc(KOV, q, q + (q - p) * .16, 5, 9); E.koule('int_plys_h' if k % 2 else 'int_ruzova', *(q + (q - p) * .28), 12, sy=1.5)
    E.miska('int_keramika_b', x + 95, b - 60, y, 52, 24); [D.tyc(KOV, [x + 95 + 14 * i, y + 9, b - 74 + 16 * i], [x + 95 + 14 * i, y + 11, b - 74 + 16 * i], 11, 18) for i in range(-1, 2)]
def taburet(x=W + 700, z=ZC):
    """kulatý čalouněný taburet na bronzových nohách"""
    D.soust('int_textil_w', x, z, [(0, 345), (178, 345), (192, 356), (196, 385), (196, 420), (188, 443), (165, 455), (90, 461), (0, 462)], 44, N3); D.soust(KOV, x, z, [(180, 326), (189, 326), (189, 346), (180, 346)], 44, N3); D.soust(KOV, x, z, [(0, 332), (180, 332)], 44, N3)
    for k in range(4): t = np.pi / 4 + k * np.pi / 2; c, s = np.cos(t), np.sin(t); D.tyc(KOV, [x + 172 * c, N3, z + 172 * s], [x + 150 * c, N3 + 334, z + 150 * s], 9, 12)
def vse(): stul(); zrcadlo(); nadeska(); taburet()
