"""Hlavní rozvaděč u vchodu (#383), zrcadlo v hale 3. NP s bytovým rozvaděčem a rozdělovačem podlahového topení (#391), světlo nad ním (#390) a iPad mini ve zdi (#384).
Skříně jsou zapuštěné: stav.py podle OTVORY vyřízne zeď. Hloubka 120 mm ve štítové zdi je předpoklad, musí ji potvrdit statik. Rozměry v mm v souřadnicích modelu."""
import numpy as np, shapely.geometry as sg
import detaily as D, dvere as DV, kuchyn as K
from vybaveni import Mist
from skrinky import kus, mk, kridlo, vytah
N3 = 8600.; HL = 120.
ZED = set()                                                            # čísla dvířek se skříní ve zdi: stav.py ji posune celou, přepočet šířky domu by díly za lícem zdi promíchal
DUM = (170., 230., 880., 2100., 2900.)                                 # hlavní rozvaděč: líc zdi, kraje podél zdi, výšky (podesta 1050)
ZRC = (166., 3500., 4300., N3 + 350, N3 + 2050)                        # zrcadlo v hale: líc zdi, kraje, výšky
OTVORY = [(DUM[0], DUM[1] + 20, DUM[2] - 20, DUM[3] + 20, DUM[4] - 20), (ZRC[0], ZRC[1] + 32, ZRC[2] - 32, ZRC[3] + 32, ZRC[4] - 32)]
def skrin(M, u0, u1, y0, y1, m='int_bila', dno=None):
    """plechová skříň ve zdi, vidět je jen zevnitř"""
    mk(M, dno or m, -HL, -HL + 2, y0, y1, u0, u1)
    for q in ((y0, y0 + 2, u0, u1), (y1 - 2, y1, u0, u1), (y0, y1, u0, u0 + 2), (y0, y1, u1 - 2, u1)): mk(M, m, -HL, 2, *q)
def rada(M, y, u0, moduly, hl=-62.):
    """lišta s přístroji; moduly = [(počet modulů 18 mm, barva páčky nebo None)]"""
    n = sum(a for a, _ in moduly); mk(M, 'int_kov', hl - 12, hl - 6, y + 27, y + 62, u0 - 12, u0 + 18 * n + 12); u = u0
    for a, p in moduly:
        b = u + 18. * a
        if p != 'volno':
            mk(M, 'int_bila', hl - 6, hl + 32, y, y + 90, u + .4, b - .4); mk(M, 'int_bila', hl + 32, hl + 50, y + 22, y + 68, u + .4, b - .4); mk(M, 'int_popis', hl + 32, hl + 32.4, y + 72, y + 82, u + 3, b - 3)
            if p: mk(M, p, hl + 50, hl + 60, y + 40, y + 50, u + 4, min(b - 4, u + 14)); mk(M, 'int_cerna', hl + 50, hl + 50.5, y + 34, y + 58, u + 3, min(b - 3, u + 15))
            if a > 2: mk(M, 'int_zluta', hl + 50, hl + 52, y + 54, y + 62, b - 14, b - 5)
            for c in (u + 9 + 18 * i for i in range(a)): D.tyc('int_cerna', M.f(hl + 31.5, y + 8, c), M.f(hl + 32.3, y + 8, c), 3, 8)
        u = b
def vodice(M, L, m, hl=-92., r=2.4):
    for P in L:
        for a, b in zip(P[:-1], P[1:]): D.tyc(m, M.f(hl, a[1], a[0]), M.f(hl, b[1], b[0]), r, 6)
def elektromer(M, u, y, s=150., v=215.):
    d = -28.; mk(M, 'int_popis', -HL + 2, -78, y - 6, y + v + 6, u - s / 2 - 6, u + s / 2 + 6); mk(M, 'int_bila', -78, d, y, y + v, u - s / 2, u + s / 2); mk(M, 'int_cerna', d, d + 2, y + v - 88, y + v - 22, u - 52, u + 52); mk(M, 'int_displej', d + 2, d + 2.6, y + v - 74, y + v - 42, u - 40, u + 40)
    for i in range(6): mk(M, 'int_cerna', d + 2.6, d + 2.9, y + v - 70, y + v - 46, u - 33 + 11.5 * i, u - 26 + 11.5 * i)
    mk(M, 'int_popis', d, d + .5, y + v - 130, y + v - 100, u - 50, u + 50); mk(M, 'int_popis', d, d + 6, y, y + 52, u - s / 2 + 3, u + s / 2 - 3); D.tyc('int_kov', M.f(d + 6, y + 26, u), M.f(d + 8, y + 26, u), 5, 12); D.tyc('int_textil_v', M.f(d, y + 75, u + 42), M.f(d + 2, y + 75, u + 42), 3.5, 10)
def hlavni():
    x, a, b, y0, y1 = DUM; M = Mist(0, x, 1); r = 20.
    for q in ((y0 - 12, y0 + r, a - 12, b + 12), (y1 - r, y1 + 12, a - 12, b + 12), (y0 + r, y1 - r, a - 12, a + r), (y0 + r, y1 - r, b - r, b + 12)): mk(M, 'int_bila', 0, 12, *q)
    a, b, y0, y1 = a + r, b - r, y0 + r, y1 - r; c = (a + b) / 2
    with K.sber() as o:
        skrin(M, a, b, y0, y1); [elektromer(M, a + 102 + 203 * i, y1 - 245) for i in range(3)]; elektromer(M, a + 102, y1 - 480)      # tři byty a společné prostory
        rada(M, y1 - 420, a + 222, [(3, 'int_cerna'), (1, None), (4, 'int_joy_m'), (4, 'int_textil_v'), (4, None)]); rada(M, y1 - 600, a + 30, [(3, 'int_cerna'), (3, 'int_cerna'), (3, 'int_cerna'), *[(1, 'int_joy_m')] * 7, (2, 'int_joy_m'), *[(1, 'int_textil_v')] * 4, (4, 'volno')])
        mk(M, 'int_mosaz', -84, -76, y0 + 42, y0 + 52, a + 40, c - 20); mk(M, 'int_joy_m', -90, -84, y0 + 36, y0 + 58, a + 34, c - 14); mk(M, 'int_mosaz', -84, -76, y0 + 42, y0 + 52, c + 20, b - 40); mk(M, 'int_zluta', -90, -84, y0 + 36, y0 + 58, c + 14, b - 34)
        vodice(M, [[(a + 60 + 26 * i, y0 + 47), (a + 60 + 26 * i, y0 + 120 + 4 * i), (a + 40 + 24 * i, y0 + 170)] for i in range(9)], 'int_joy_m'); vodice(M, [[(c + 40 + 26 * i, y0 + 47), (c + 40 + 26 * i, y0 + 110 + 5 * i), (c - 20 + 30 * i, y0 + 170)] for i in range(8)], 'int_zluta')
        vodice(M, [[(a + 102 + 203 * i + d, y1 - 245), (a + 102 + 203 * i + d, y1 - 330)] for i in range(3) for d in (-20, 0, 20)], 'int_cerna', -84.); mk(M, 'int_papir', -HL + 2, -HL + 3, y0 + 75, y0 + 165, b - 120, b - 20)
    s = 2.5; p = kus(M, 2, 12, y0 + s, y1 - s, a + s, b - s); l = [kus(M, 12, 14, *q) for q in ((y0 + 26, y0 + 30, a + 26, b - 26), (y1 - 30, y1 - 26, a + 26, b - 26), (y0 + 30, y1 - 30, a + 26, a + 30), (y0 + 30, y1 - 30, b - 30, b - 26))]
    with K.sber() as t:
        for v in (y0 + 190, y1 - 190): D.tyc('int_kov', M.f(12, v, b - 50), M.f(16, v, b - 50), 13, 20); mk(M, 'int_cerna', 16, 16.5, v - 1.5, v + 1.5, b - 57, b - 43)
        tr = lambda e: sg.Polygon([(c - e, y1 - 175 - e * .58), (c + e, y1 - 175 - e * .58), (c, y1 - 175 + e * 1.155)]); D.OUT['int_cerna'].append(vytah(M, tr(38.), 12, 12.5)); D.OUT['int_zluta'].append(vytah(M, tr(31.), 12.5, 12.9))
        D.OUT['int_cerna'].append(vytah(M, sg.Polygon([(c + 5, y1 - 150), (c - 9, y1 - 176), (c - 1, y1 - 176), (c - 5, y1 - 192), (c + 9, y1 - 168), (c + 1, y1 - 168)]), 12.9, 13.2))
    i = kridlo('Hlavní rozvaděč', M, dict({'int_bila': np.concatenate([p, *l])}, **t), 12, y0, y1, a + s, b - s, a + s, o); v = next(j for j, d in enumerate(DV.D) if d['n'] == 'Vchodové dveře'); DV.D[i]['nebo'] = [v]; DV.D[v]['nebo'] = [i]; ZED.add(i)      # otevřené vchodové dveře stojí před rozvaděčem
def rozdelovac(M, a, b, y0, y1):
    """podlahové topení 3. NP: sedm smyček, nahoře přívod s průtokoměry, dole zpátečka s pohony ventilů"""
    c = (a + b) / 2; u0, u1 = a + 110, b - 60; n = 7; U = np.linspace(u0 + 50, u1 - 40, n); Y = (y1 - 190, y1 - 420); d = (-50., -78.)
    for u in (u0 - 5, u1 + 15): mk(M, 'int_kov', -HL + 2, -40, y1 - 470, y1 - 130, u - 9, u + 9)
    for y, h, m in zip(Y, d, ('int_textil_v', 'int_joy_m')):
        D.tyc('int_mosaz', M.f(h, y, a + 62), M.f(h, y, u1 + 26), 17, 20); D.tyc('int_kov', M.f(h, y, a + 30), M.f(h, y, a + 66), 22, 20); mk(M, m, h + 22, h + 30, y - 7, y + 7, a + 20, a + 84); D.tyc('int_kov', M.f(h, y, u1 + 26), M.f(h, y, u1 + 36), 12, 14); D.tyc('int_kov', M.f(h, y + 15, u1 + 12), M.f(h, y + 42, u1 + 12), 7, 12)
        D.tyc('int_med', M.f(h, y, a + 34), M.f(h, y0 + 2, a + 34 + (0 if h == d[0] else 0)), 11, 14)
    for u in U:
        D.tyc('int_sklo_n', M.f(d[0], Y[0] + 15, u), M.f(d[0], Y[0] + 58, u), 9, 14); D.tyc('int_textil_v', M.f(d[0], Y[0] + 58, u), M.f(d[0], Y[0] + 66, u), 10, 14); D.tyc('int_textil_v', M.f(d[0], Y[0] + 16, u), M.f(d[0], Y[0] + 34, u), 3, 8)
        D.tyc('int_bila', M.f(d[1], Y[1] + 15, u), M.f(d[1], Y[1] + 74, u), 21, 18); D.tyc('int_popis', M.f(d[1], Y[1] + 74, u), M.f(d[1], Y[1] + 78, u), 15, 16)
        for y, h, q, m in ((Y[0], d[0], -14, 'int_kov'), (Y[1], d[1], 14, 'int_kov')): D.tyc(m, M.f(h, y - 14, u + q), M.f(h, y - 44, u + q), 11, 6); D.tyc('int_textil_w', M.f(h, y - 40, u + q), M.f(h, y0 + 2, u + q), 8, 12)
    mk(M, 'int_bila', -70, -30, y1 - 82, y1 - 24, c - 190, c + 190); [mk(M, 'int_zelen', -30, -29, y1 - 50, y1 - 46, c - 165 + 40 * i, c - 158 + 40 * i) for i in range(7)]; mk(M, 'int_popis', -30, -29.5, y1 - 74, y1 - 62, c - 170, c + 170)
def bytovy(M, a, b, y0, y1):
    """bytový rozvaděč: hlavní vypínač, přepěťová ochrana, chrániče a jističe"""
    z = (b - a - 34 * 18) / 2 + a; Q = [(1, 'int_joy_m')]; C = [(1, 'int_textil_v')]; rada(M, y1 - 150, z, [(3, 'int_cerna'), (4, None), (4, 'int_joy_m'), *C * 3, *Q * 8, (4, 'int_joy_m'), *Q * 8]); rada(M, y1 - 330, z, [(4, 'int_joy_m'), *Q * 10, (2, None), (2, None), *C * 4, (4, 'int_joy_m'), *Q * 4, (4, 'volno')]); rada(M, y1 - 510, z, [(4, None), (4, None), (6, None), *Q * 4, (16, 'volno')])
    mk(M, 'int_mosaz', -84, -76, y0 + 34, y0 + 44, z, z + 280); mk(M, 'int_joy_m', -90, -84, y0 + 28, y0 + 50, z - 6, z + 286); mk(M, 'int_mosaz', -84, -76, y0 + 34, y0 + 44, z + 320, z + 600); mk(M, 'int_zluta', -90, -84, y0 + 28, y0 + 50, z + 314, z + 606)
    for m, u in (('int_joy_m', z + 10), ('int_zluta', z + 330)): vodice(M, [[(u + 21 * i, y0 + 39), (u + 21 * i, y0 + 62 + 3 * (i % 5)), (u + 21 * i + (6 if i % 2 else -6), y0 + 95)] for i in range(13)], m)
def zrcadlo():
    x, a, b, y0, y1 = ZRC; M = Mist(0, x, 1); g = 24.; p0, p1, q0, q1 = a + 32, b - 32, y0 + 32, y1 - 32; ys = q0 + 900
    with K.sber() as o: skrin(M, p0, p1, q0, ys - 6); skrin(M, p0, p1, ys + 6, q1); mk(M, 'int_bila', -HL, 2, ys - 6, ys + 6, p0, p1); rozdelovac(M, p0, p1, q0, ys - 6); bytovy(M, p0, p1, ys + 6, q1)
    R = sg.box(a, y0, b, y1); S = R.buffer(-26, join_style=2); rm = R.difference(S); T = {'int_bila': kus(M, 3, 15, y0 + 2, y1 - 2, a + 2, b - 2), 'int_mosaz': np.concatenate([vytah(M, rm, 3, g - 4), vytah(M, R.buffer(-5, join_style=2).difference(R.buffer(-20, join_style=2)), g - 4, g)]), 'int_zrcadlo': kus(M, 15, 18, y0 + 24, y1 - 24, a + 24, b - 24)}
    i = kridlo('Zrcadlo s rozvaděčem a topením', M, T, g, y0, y1, a, b, b, o); v = next(j for j, d in enumerate(DV.D) if d.get('mi') == 0); DV.D[i]['nebo'] = [v]; DV.D[v]['nebo'] = [i]; ZED.add(i)      # dveře bytu se otevírají k téhle stěně
    q = DV.D[v]; w = np.radians(84.); s = np.sign(q['a']) or 1; q['a'] = float(s * w); co, si = np.cos(s * w), np.sin(s * w); cx, cz = q['c']; q['o'] = (float(cx * co - cz * si), float(cx * si + cz * co))      # doraz: otevřené křídlo ani klika nesmí do zrcadla
def svetlo_zrcadla():
    """vodorovné svítidlo nad zrcadlem i nad otevřenými dveřmi; vrací bod světla"""
    x, a, b, _, y1 = ZRC; M = Mist(0, x, 1); c = (a + b) / 2; y = N3 + 2200; L = 210.; d = 105.
    D.tyc('int_mosaz', M.f(0, y + 26, c), M.f(9, y + 26, c), 34, 24); D.tyc('int_mosaz', M.f(6, y + 26, c), M.f(d, y + 26, c), 6, 12); D.tyc('int_mosaz', M.f(d, y + 30, c), M.f(d, y, c), 6, 12); D.tyc('int_mosaz', M.f(d, y, c - L), M.f(d, y, c + L), 15, 20)
    for s in (-1, 1): D.tyc('int_mosaz', M.f(d, y, c + s * L), M.f(d, y, c + s * (L + 8)), 18, 20)
    mk(M, 'int_svetlo', d - 9, d + 9, y - 19, y - 12, c - L + 8, c + L - 8); return M.f(260, y - 30, c)
def tablet():
    """iPad mini na šířku 195,4 x 134,8 mm v rovině stěny, kolem něj tenký mosazný rámeček"""
    M = Mist(0, 2316., 1); u, y = 4818., 9755.; R = lambda s, v, r: sg.box(u - s / 2 + r, y - v / 2 + r, u + s / 2 - r, y + v / 2 - r).buffer(r, 8); D.OUT['int_mosaz'].append(vytah(M, R(209, 148.4, 17).difference(R(196, 135.4, 12)), 0, 5)); D.OUT['int_sklo_c'].append(vytah(M, R(196, 135.4, 12), 0, 2.5))
    s, v = 178.6 / 2, 119. / 2; P = [(-s, -v, 0, 1), (s, -v, 1, 1), (s, v, 1, 0), (-s, v, 0, 0)]; f = lambda p: M.f(2.9, y + p[1], u - p[0]); I = ((0, 1, 2), (0, 2, 3)); D.UVO.append(('int_tablet', np.array([[f(P[j]) for j in t] for t in I]), np.array([[P[j][2:] for j in t] for t in I], float)))
def vse(): hlavni(); zrcadlo(); tablet()
def vyrez(B, rez):
    """otvory ve zdi pro zapuštěné skříně; vyříznutý kus zůstane jako 'zz~' jen pro výpočet světla, aby dírou nesvítilo do dutiny"""
    for x, a, b, y0, y1 in OTVORY:
        n = 0
        for k in [k for k in B if k.replace('dup_', '') in ('int_omitka', 'int_stena_b', 'int_stena_s', 'int_sklep_z')]:
            o = []
            for T in B[k]:
                if len(T):
                    m = (np.abs(T[:, :, 0] - x) < 14).all(1) & (T[:, :, 2].max(1) > a) & (T[:, :, 2].min(1) < b) & (T[:, :, 1].max(1) > y0) & (T[:, :, 1].min(1) < y1)
                    if m.any():
                        q = T[m]
                        for os, h in ((2, a), (2, b), (1, y0), (1, y1)): q = rez(q, os, h)
                        c = q.mean(1); i = (c[:, 2] > a) & (c[:, 2] < b) & (c[:, 1] > y0) & (c[:, 1] < y1); n += i.sum(); T = np.concatenate([T[~m], q[~i]])
                        if 'dup_' not in k and i.any(): B.setdefault('zz~' + k, []).append(q[i])
                o.append(T)
            B[k] = o
        print('výřez ve zdi', x, n)
