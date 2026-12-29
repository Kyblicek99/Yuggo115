"""Vybavení, které v modelu ze SolidWorks chybí nebo je jen naznačené: skříně PAX s oblečením, spotřebiče v kuchyni, skládací žehlicí prkno, výsuvný sušák a voda v koupelnách.
Rozměry v mm v souřadnicích modelu (z = z scény + 300)."""
import numpy as np, trimesh
import detaily as D, dvere as DV
R = np.random.default_rng(29)
N3, N4 = 8600., 11400.
PAXY = []                                                                                    # (min, max) skříní z modelu, plní detaily.deleni
LATKY = ['int_textil_b', 'int_textil_m', 'int_textil_d', 'int_textil_g', 'int_kniha3', 'int_oliva', 'int_textil_c', 'int_textil_v', 'int_textil_n', 'int_ruzova', 'int_textil_t', 'int_textil_b']
class Mist:
    """místní souřadnice skříně: d = hloubka od zad, u = podél čela, y = výška; f převádí do modelu"""
    def __init__(s, osa, zada, smer): s.o, s.z, s.s = osa, zada, smer; s.obrat = (smer > 0) != (osa == 0)
    def f(s, d, y, u): a = s.z + s.s * np.asarray(d, float); y, u = np.asarray(y, float), np.asarray(u, float); return np.stack(np.broadcast_arrays(a, y, u) if s.o == 0 else np.broadcast_arrays(u, y, a), -1)
    def box(s, m, d0, d1, y0, y1, u0, u1): p, q = s.f(d0, y0, u0), s.f(d1, y1, u1); a, b = np.minimum(p, q), np.maximum(p, q); D.box(m, a[0], b[0], a[1], b[1], a[2], b[2])
    def tri(s, m, T): D.add(m, T[:, ::-1] if s.obrat else T)
def plast(P, viko=(False, False)):
    """plášť z řad bodů P[řada, bod, 3]"""
    A, B, C, E = P[:-1], P[1:], np.roll(P[1:], -1, 1), np.roll(P[:-1], -1, 1); T = [np.stack([A, B, C], 2).reshape(-1, 3, 3), np.stack([A, C, E], 2).reshape(-1, 3, 3)]
    for i, v in zip((0, -1), viko):
        if v: q = P[i]; c = np.repeat(q.mean(0)[None], len(q), 0); T.append(np.stack([c, q, np.roll(q, -1, 0)] if i == 0 else [c, np.roll(q, -1, 0), q], 1))
    return np.concatenate(T)
def odev(M, u, y, delka, mat, sirka=215, rukav=560, d0=290, hm=17):
    """kus na ramínku: ramena, tělo se záhyby, rukávy; y = výška tyče"""
    f0 = R.random(2) * 6.28; a = np.linspace(0, 2 * np.pi, 14, endpoint=False); y -= 62; H = [0, 22, 60, 115, .3 * delka, .55 * delka, .78 * delka, delka]; W = [48, 78, sirka * .72, sirka, sirka * .97, sirka * .96, sirka * 1.0, sirka * (1.02 if delka < 900 else 1.12)]; L = [13, 17, 19, hm, hm, hm * 1.1, hm * 1.25, hm * 1.35]
    P = [M.f(d0 + w * np.cos(a), y - h, u + t * np.sin(a) * (1 + .33 * min(1, h / 500) * np.sin(5 * a + f0[0] + h * .002)) + 4 * np.sin(h * .004 + f0[1])) for h, w, t in zip(H, W, L)]; M.tri(mat, plast(np.array(P), (False, True)))
    if rukav:
        b = np.linspace(0, 2 * np.pi, 8, endpoint=False)
        for e in (-1, 1): Q = [M.f(d0 + e * (sirka - 34 + o) + w * np.cos(b), y - h, u + e * 6 + t * np.sin(b)) for h, o, w, t in ((95, -8, 40, 15), (rukav * .45, 12, 44, 19), (rukav * .8, 6, 38, 17), (rukav, 2, 30, 13))]; M.tri(mat, plast(np.array(Q), (False, True)))
    p = lambda d, yy: M.f(d, yy, u); m = 'int_drevo' if R.random() < .7 else 'int_cerna'                                # ramínko
    D.tyc('int_kov', p(d0, y + 20), p(d0, y + 58), 2, 5); D.tyc('int_kov', p(d0, y + 58), p(d0 + 14, y + 72), 2, 5); D.tyc(m, p(d0, y + 18), p(d0 - sirka * .86, y - 44), 6, 5); D.tyc(m, p(d0, y + 18), p(d0 + sirka * .86, y - 44), 6, 5)
def slozene(M, d0, d1, u0, u1, y, h, mat):
    """složený kus oblečení: měkké hrany"""
    c = np.array([(d0 + d1) / 2, (u0 + u1) / 2]); a = np.linspace(0, 2 * np.pi, 16, endpoint=False) + np.pi / 16; q = np.stack([np.cos(a), np.sin(a)], 1); q = np.sign(q) * np.abs(q) ** .28; P = [M.f(c[0] + q[:, 0] * ((d1 - d0) / 2 - v), y + t * h, c[1] + q[:, 1] * ((u1 - u0) / 2 - v)) for t, v in ((0, 9), (.3, 0), (.72, 0), (1, 11))]; M.tri(mat, plast(np.array(P), (False, True)))
def tyc(M, u0, u1, y): D.tyc('int_kov', M.f(290, y, u0), M.f(290, y, u1), 12, 12)
def veseni(M, u0, u1, y, dlouhe, volno):
    u = u0 + 55
    while u < u1 - 50:
        t = R.random(); m = LATKY[R.integers(0, len(LATKY))]
        if dlouhe: l = R.uniform(1000, min(1330, volno)) if t < .75 else R.uniform(760, 900); odev(M, u, y, l, m, R.uniform(200, 225), 620 if t > .45 else 0, hm=22 if t > .45 else 17); u += R.uniform(78, 112)
        else: odev(M, u, y, min(volno, R.uniform(650, 790)), m, R.uniform(195, 225), 0 if t < .18 else 560 if t < .75 else 230, hm=R.uniform(14, 20)); u += R.uniform(56, 84)
        if R.random() < .1: u += 60
def police(M, u0, u1, y, h, d1=540, druh=None):
    """obsah police: komínky složeného oblečení nebo krabice"""
    if (druh or ('krabice' if R.random() < .3 else 'pradlo')) == 'krabice':
        n = max(1, int((u1 - u0) // 330)); s = (u1 - u0) / n
        for i in range(n): v = min(h - 45, R.uniform(150, 230)); m = ('int_box', 'int_kniha0', 'int_textil_t')[R.integers(0, 3)]; M.box(m, 110, d1 - 40, y, y + v, u0 + i * s + 14, u0 + (i + 1) * s - 14); M.box(m, 105, d1 - 35, y + v - 34, y + v + 3, u0 + i * s + 10, u0 + (i + 1) * s - 10); M.box('int_kov', d1 - 36, d1 - 32, y + v * .5, y + v * .5 + 26, u0 + (i + .5) * s - 24, u0 + (i + .5) * s + 24)
        return
    n = max(1, int((u1 - u0) // 300)); s = (u1 - u0) / n
    for i in range(n):
        yy = y
        for _ in range(int(R.integers(3, 7))):
            t = R.uniform(28, 48); g = R.uniform(-8, 8, 3)
            if yy + t > y + h - 40: break
            slozene(M, 190 + g[0], d1 - 30 + g[1], u0 + i * s + 20 + g[2], u0 + (i + 1) * s - 22 + g[2], yy, t, LATKY[R.integers(0, len(LATKY))]); yy += t - 1
def kridla(M, c, u0, u1, y0, y1, sl, n):
    """dvířka: rám s vloženou výplní, úchytka; n = počet křídel, u dvou se otevírají obě naráz"""
    X = lambda v: (0, v) if M.o == 0 else (v, 0); O = (M.s, 0) if M.o == 0 else (0, M.s); s = (u1 - u0) / n; I = []
    for i in range(n):
        a, b = u0 + i * s + 1.5, u0 + (i + 1) * s - 1.5; levy = i == 0 if n > 1 else sl > 0; h = a if levy else b; kus = len(D.OUT['int_kasmir']); M.box('int_kasmir', c + 1, c + 15, y0, y1, a, b); r = 62
        for q in ((y0, y1, a, a + r), (y0, y1, b - r, b), (y0, y0 + r, a + r, b - r), (y1 - r, y1, a + r, b - r)): M.box('int_kasmir', c + 14, c + 20, *q)
        dv = np.concatenate(D.OUT['int_kasmir'][kus:]); del D.OUT['int_kasmir'][kus:]; k = len(D.OUT['int_med']); uu = b - 32 if levy else a + 32
        D.tyc('int_med', M.f(c + 18, y0 + 960, uu), M.f(c + 42, y0 + 960, uu), 5, 8); D.tyc('int_med', M.f(c + 42, y0 + 860, uu), M.f(c + 42, y0 + 1060, uu), 6, 8)
        kl = np.concatenate(D.OUT['int_med'][k:]); del D.OUT['int_med'][k:]; p = M.f(c + 20, 0, h); d = DV.pridej('Dvířka skříně', (float(p[0]), float(p[2])), X(1 if levy else -1), O, 0, {'int_kasmir': dv, 'int_med': kl}); d['maly'] = 1; I.append(len(DV.D) - 1)
    if len(I) == 2: DV.D[I[0]]['par'], DV.D[I[1]]['par'] = I[1], I[0]
def pax(osa, zada, smer, u0, u1, y0, y1, druh, sl=1):
    M = Mist(osa, zada, smer); g = 562.; m = 'int_kasmir'; t = 18
    M.box(m, 0, g, y0, y1, u0, u0 + t); M.box(m, 0, g, y0, y1, u1 - t, u1); M.box(m, 0, 8, y0, y1, u0 + t, u1 - t); M.box(m, 8, g, y1 - t, y1, u0 + t, u1 - t); M.box(m, 8, g, y0 + 60, y0 + 60 + t, u0 + t, u1 - t); M.box(m, g - 30, g - 18, y0, y0 + 60, u0 + t, u1 - t)
    a, b = u0 + t, u1 - t; P = lambda y, d=545: M.box(m, 8, d, y0 + y - t, y0 + y, a, b); dno = 78
    P(2130); police(M, a, b, y0 + 2130, y1 - t - y0 - 2130, druh='krabice')
    if druh == 'dlouhe': tyc(M, a, b, y0 + 2060); veseni(M, a, b, y0 + 2060, True, 1330); P(420); police(M, a, b, y0 + dno, 320, druh='krabice'); police(M, a, b, y0 + 420, 230)
    elif druh == 'dvoji': tyc(M, a, b, y0 + 2060); veseni(M, a, b, y0 + 2060, False, 800); P(1110); tyc(M, a, b, y0 + 1040); veseni(M, a, b, y0 + 1040, False, 790)
    else:
        for i in range(3): y = y0 + dno + 6 + i * 200; M.box(m, 520, 538, y, y + 190, a + 4, b - 4); M.box(m, 30, 520, y + 10, y + 22, a + 10, b - 10); M.box('int_med', 538, 552, y + 150, y + 158, (a + b) / 2 - 60, (a + b) / 2 + 60)
        V = [690, 1050, 1410, 1770, 2130]
        for v, w in zip(V[:-1], V[1:]): P(v); police(M, a, b, y0 + v, w - v - t, druh='pradlo' if v != 1410 else None)
    if y0 > 10000: kridla(M, g, u0, u1, y0 + 62, y1 - 3, sl, 2 if u1 - u0 > 700 else 1)      # v šatně 3. NP jsou skříně bez dvířek (#240)
def roh(x0, x1, z0, z1, y0, y1):
    """rohová skříň: záda na x1 a z0, otevřená do vnitřního rohu"""
    m = 'int_kasmir'; g = 562.; bx = lambda a, b, c, d, e, f: D.box(m, a, b, c, d, e, f); bx(x0, x0 + 18, y0, y1, z0, z0 + g); bx(x1 - g, x1, y0, y1, z1 - 18, z1); bx(x0, x1, y0, y1, z0, z0 + 8); bx(x1 - 8, x1, y0, y1, z0, z1)
    for y, d in ((60, g), (460, 500), (860, 500), (1260, 500), (1700, 500), (2130, 545), (y1 - y0 - 18, g)): bx(x0 + 18, x1 - 8, y0 + y, y0 + y + 18, z0 + 8, z0 + d); bx(x1 - d, x1 - 8, y0 + y, y0 + y + 18, z0 + d, z1 - 18)
    A, B = Mist(2, z0, 1), Mist(0, x1, -1)
    for y, h in ((78, 380), (478, 380), (878, 380), (1278, 420), (1718, 400)): police(A, x0 + 18, x1 - 560, y0 + y, h, 500); police(B, z0 + 560, z1 - 18, y0 + y, h, 500)
    police(A, x0 + 18, x1 - 560, y0 + 2148, 330, druh='krabice'); police(B, z0 + 560, z1 - 18, y0 + 2148, 330, druh='krabice'); D.box('int_kasmir', x1 - g - 18, x1 - g, y0, y1, z0 + g, z0 + g + 18)
    if y0 > 10000: kridla(A, g, x0, x1 - g - 18, y0 + 62, y1 - 3, 1, 1); kridla(B, g, z0 + g + 18, z1, y0 + 62, y1 - 3, -1, 1)
def skrine():
    poradi = ['dvoji', 'dlouhe', 'police', 'dvoji', 'police', 'dlouhe']; i = 0
    for a, b in sorted(PAXY, key=lambda q: (q[0][1], q[0][0], q[0][2])):
        x0, y0, z0 = a; x1, y1, z1 = b
        if x1 - x0 > 900 and z1 - z0 > 900: roh(x0, x1, z0, z1, y0, y1)
        elif y0 < 10000 and x1 - x0 < 510: pax(2, z0, 1, x0, x1, y0, y1, 'police', 1)
        elif y0 < 10000 or x0 < 4000: pax(0, x1, -1, z0, z1, y0, y1, 'police' if z1 - z0 < 700 else poradi[i % 6], -1); i += 1
        else: pax(0, x0, 1, z0, z1, y0, y1, 'police' if z1 - z0 < 700 else poradi[(i + 2) % 6], -1); i += 1
    print('PAX', len(PAXY))
def kuchyn():
    c = 2942.; b = lambda m, d0, d1, y0, y1, z0, z1: D.box(m, c + d0, c + d1, y0, y1, z0, z1)              # čelo vysoké skříně
    # vestavěná trouba 60 cm
    b('int_cerna', -24, 0, 9298, 10279, 2052, 2648); b('int_sklo_c', 0, 14, 9306, 9770, 2055, 2645); b('int_sklo_c', 0, 12, 9776, 9884, 2055, 2645); b('int_sklo_t', 14, 14.8, 9375, 9660, 2130, 2570)
    b('int_kov', 14, 40, 9716, 9726, 2125, 2137); b('int_kov', 14, 40, 9716, 9726, 2563, 2575); D.tyc('int_kov', [c + 44, 9721, 2100], [c + 44, 9721, 2600], 8, 14); b('int_displej', 12, 12.8, 9812, 9846, 2305, 2395)
    for z in (2150, 2550): D.tyc('int_kov', [c + 12, 9830, z], [c + 34, 9830, z], 21, 24); D.tyc('int_cerna', [c + 34, 9832, z], [c + 35, 9846, z], 2, 5)
    # mikrovlnná trouba nad ní
    b('int_sklo_c', 0, 14, 9894, 10274, 2055, 2500); b('int_sklo_c', 0, 13, 9894, 10274, 2504, 2645); b('int_sklo_t', 14, 14.8, 9950, 10215, 2100, 2440); b('int_displej', 13, 13.8, 10190, 10222, 2535, 2615); b('int_kov', 14, 34, 9925, 10243, 2468, 2478)
    for i in range(4):
        for j in range(3): b('int_kov', 13, 13.6, 9960 + i * 46, 9982 + i * 46, 2532 + j * 32, 2554 + j * 32)
    # indukční deska v ostrůvku s digestoří uprostřed: pára se odsává dolů mřížkou mezi zónami (#256)
    x0, x1, z0, z1, y = 4070., 4590., 1035., 1865., 9517.; D.box('int_sklo_c', x0, x1, y - 2, y + 5, z0, z1)
    def kruh(x, z, r): a = np.linspace(0, 2 * np.pi, 41); q = lambda r_: np.stack([x + r_ * np.cos(a), np.full(41, y + 5.4), z + r_ * np.sin(a)], 1); A, B = q(r), q(r - 2.2); D.add('int_popis', np.concatenate([np.stack([A[:-1], B[:-1], B[1:]], 1), np.stack([A[:-1], B[1:], A[1:]], 1)]))
    for x, z, r in ((4225, 1195, 90), (4455, 1195, 105), (4225, 1705, 105), (4455, 1705, 90)): kruh(x, z, r); kruh(x, z, 14)
    mx0, mx1, mz0, mz1 = 4175., 4525., 1390., 1510.; D.box('int_kuchyn_m', mx0 + 2, mx1 - 2, y + 5, y + 5.6, mz0 + 2, mz1 - 2)      # tmavý otvor sání
    for a, b, c, d in ((mx0, mx1, mz0, mz0 + 7), (mx0, mx1, mz1 - 7, mz1), (mx0, mx0 + 7, mz0 + 7, mz1 - 7), (mx1 - 7, mx1, mz0 + 7, mz1 - 7)): D.box('int_kuchyn_g', a, b, y + 5, y + 13, c, d)
    for i in range(15): x = mx0 + 7 + (i + .5) * (mx1 - mx0 - 14) / 15; D.box('int_kuchyn_g', x - 4, x + 4, y + 9, y + 13, mz0 + 7, mz1 - 7)
    D.box('int_kuchyn_g', mx0 + 7, mx1 - 7, y + 7, y + 11, 1446, 1454)
    for i in range(9): D.box('int_popis', 4092, 4102, y + 5, y + 5.4, 1330 + i * 28, 1348 + i * 28)
    D.box('int_displej', 4094, 4100, y + 5, y + 5.5, 1290, 1312)
    # baterie nad dřezem
    x, z, y = 2372., 959., 9520.; D.soust('int_kuchyn_b', x, z, [(0, 0), (27, 0), (27, 8), (20, 12), (18, 60), (0, 60)], 24, y); a = np.linspace(np.pi, 0, 13); L = [[x, y + 50, z], [x, y + 300, z]] + [[x + 105 + 105 * np.cos(t), y + 300 + 105 * np.sin(t), z] for t in a[1:]] + [[x + 210, y + 215, z]]
    for p, q in zip(L[:-1], L[1:]): D.tyc('int_kuchyn_b', p, q, 12, 14)
    D.tyc('int_kuchyn_b', [x + 210, y + 250, z], [x + 210, y + 205, z], 15, 16); D.tyc('int_kuchyn_b', [x, y + 40, z + 15], [x, y + 40, z + 42], 9, 10); D.tyc('int_kuchyn_b', [x, y + 40, z + 38], [x + 20, y + 112, z + 52], 5, 8)
CELA = {}                                                              # čela dvou nízkých přihrádek vyříznutá ze skříně v koupelně: prkno, susak
def celo_skrine(T):
    """skříň v koupelně 3. NP: čela přihrádek pro prkno a sušák se oddělí, protože se otevírají"""
    from komp import komp
    o = []
    for k in komp(T):
        a, b = k.reshape(-1, 3).min(0), k.reshape(-1, 3).max(0); n = 'prkno' if abs(a[1] - 9411) < 4 and abs(b[1] - 9629) < 4 else 'susak' if abs(a[1] - 9491) < 4 and abs(b[1] - 9629) < 4 else None
        if n: CELA[n] = k
        else: o.append(k)
    return np.concatenate(o)
def prkno():
    """skládací žehlicí prkno 80 x 29,5 cm v přihrádce skříně v koupelně 3. NP: čelo se sklopí dolů, složené prkno vyjede a přední půlka se překlopí dopředu.
    Vedle je v nízké přihrádce výsuvný sušák. Díly jsou nakreslené zavřené; preklop = osa otáčení (x, y) a úhel, faze = část pohybu, ve které se díl posouvá a překlápí."""
    bx = lambda x0, x1, y0, y1, z0, z1: trimesh.creation.box(bounds=[[x0, y0, z0], [x1, y1, z1]]).triangles
    m, r, L, xz, yk = 7025., 147.5, 400., 636., 9495.; hr = 9471.           # osa prkna, půl šířky, půl délky, závěs mezi půlkami, spodek zadní půlky
    def deska(o, y0, h):                                                 # plechový rošt a polstrovaný potah se zaobleným okrajem
        k = lambda y, v: np.stack([o[:, 0].mean() + (o[:, 0] - o[:, 0].mean()) * (1 - v), np.full(len(o), y), m + (o[:, 1] - m) * (1 - v)], 1)
        return {'int_textil_g': plast(np.array([k(y0 + 6, .015), k(y0 + 9, 0), k(y0 + h - 5, 0), k(y0 + h - 1, .012), k(y0 + h, .03)]), (True, True)), 'int_kov': plast(np.array([k(y0, .05), k(y0 + 6, .05)]), (True, True))}
    a = np.linspace(-np.pi / 2, np.pi / 2, 15); q = np.linspace(np.pi / 2, np.pi, 6); s = 2.
    zad = np.array([[xz - s, m - r], [xz - s, m + r]] + [[xz - L + 40 - 40 * np.sin(t - np.pi / 2), m + r - 40 + 40 * np.cos(t - np.pi / 2)] for t in q] + [[xz - L + 40 - 40 * np.cos(t - np.pi / 2), m - r + 40 - 40 * np.sin(t - np.pi / 2)] for t in q])
    pred = np.array([[xz + s, m - r]] + [[xz + L - 230 + 230 * np.cos(t), m + r * np.sin(t)] for t in a] + [[xz + s, m + r]])
    A = deska(zad, hr, 23); A['int_kov'] = np.concatenate([A['int_kov'], bx(xz - L + 4, xz - 6, 9431, 9439, m - 130, m + 130), trimesh.creation.cylinder(radius=62, segment=[[xz - 200, 9439, m], [xz - 200, hr, m]], sections=28).triangles] + [bx(xz - L - 8, xz - 12, 9431, 9451, z, z + 12) for z in (m - 158, m + 146)])
    P = deska(pred, hr, 23); P['int_kov'] = np.concatenate([P['int_kov']] + [trimesh.creation.cylinder(radius=5, segment=[[xz, yk - 4, z - 22], [xz, yk - 4, z + 22]], sections=12).triangles for z in (m - 95, m + 95)])
    P = {k: (np.stack([2 * xz - t[..., 0], 2 * yk - t[..., 1], t[..., 2]], -1)) for k, t in P.items()}      # složená poloha: půl otáčky kolem závěsu
    D.add('int_kov', np.concatenate([bx(190, 660, 9421, 9451, z, z + 10) for z in (m - 172, m + 162)]))  # pevné kolejnice
    v = [.46, 0, 0]; i = len(DV.D); L_ = ['Rozložit', 'Složit']; n = 'Žehlicí prkno'
    for c, u, k in (({'int_drevo': CELA['prkno']}, [0, 0, 0], dict(preklop=[.681, 9.411, -np.pi / 2, 0, .24])), (A, v, {}), (P, v, dict(preklop=[xz / 1000, yk / 1000, -np.pi, .55, 1]))):
        d = DV.pridej(n, None, None, None, 0, c, posun=u); d.update(sl=L_, maly=1, cas=2.6, faze=[.18, .58], par=[j for j in range(i, i + 3) if j != len(DV.D) - 1], **k)
    z0, z1 = 7284., 7916.; ty = lambda p, q, r: trimesh.creation.cylinder(radius=r, segment=[p, q], sections=10).triangles
    S = {'int_drevo': CELA['susak'], 'int_kov': np.concatenate([bx(186, 660, 9524, 9552, z, z + 12) for z in (z0, z1 - 12)] + [bx(648, 660, 9524, 9552, z0, z1)] + [ty([x, 9546, z0 + 6], [x, 9546, z1 - 6], 4.5) for x in np.arange(196, 640, 40.)])}
    D.add('int_kov', np.concatenate([bx(180, 650, 9512, 9522, z, z + 14) for z in (z0 - 6, z1 - 8)]))
    d = DV.pridej('Sušák', None, None, None, 0, S, posun=[.44, 0, 0]); d.update(sl=['Vysunout', 'Zasunout'], maly=1)
# ---------------------------------------------------------------- voda
def vrstvy(T, x, z, Y, n=64):
    """obrys nádoby v několika výškách: vzdálenost stěny od osy (x, z) v n směrech"""
    m = trimesh.Trimesh(T.reshape(-1, 3), np.arange(len(T) * 3).reshape(-1, 3), process=False); o = []; A = np.arange(n) * 2 * np.pi / n
    for y in Y:
        s = np.asarray(trimesh.intersections.mesh_plane(m, [0, 1, 0], [0, y, 0]))[:, :, [0, 2]] - [x, z]; r = []
        for a in A:
            d, k = np.array([np.cos(a), np.sin(a)]), np.array([-np.sin(a), np.cos(a)]); p, q = s[:, 0] @ k, s[:, 1] @ k; w = p * q <= 0; p, q = p[w], q[w]; t = p / np.where(np.abs(p - q) < 1e-9, 1e-9, p - q); h = s[w, 0] @ d * (1 - t) + s[w, 1] @ d * t; h = h[h > 20]; r.append(float(h.min()) if len(h) else np.nan)
        r = np.array(r); r = np.where(np.isfinite(r), r, np.nanmedian(r)); o.append(r)
    return o
def voda(P, norm):
    """místa s vodou pro prohlížeč (metry scény): nádoby s obrysy hladin a výtoky"""
    d = lambda k: next(T.astype(float) for p, T in P if k in '/'.join(map(str, p[-2:])) and True); S = lambda x, y, z: [round(x / 1000, 3), round(y / 1000, 3), round(z / 1000 - .3, 3)]
    N = []
    for jm, k, x, z, Y, cas in (('vana', 'NAUO186/', 1080, 9250, (8772, 8830, 8900, 8980, 9060, 9110), 38), ('umyvadlo', 'NAUO184/', 1850, 7850, (9450, 9460, 9472, 9482), 12), ('umyvadlo', 'NAUO201/', 1420, 5170, (9449, 9460, 9472, 9482), 7), ('umyvadlo', 'NAUO270/', 2730, 1870, (12247, 12258, 12270, 12282), 9)):
        N.append(dict(n=jm, o=S(x, 0, z), y=[round(v / 1000, 3) for v in Y], r=[[round(float(v) / 1000, 3) for v in q] for q in vrstvy(d(k), x, z, Y)], cas=cas))
    A = np.arange(64) * np.pi / 32; h = lambda a: min((230 - 6) / max(abs(np.cos(a)), 1e-6), (300 - 6) / max(abs(np.sin(a)), 1e-6)); q = [round(h(a) / 1000, 3) for a in A]; N.append(dict(n='dřez', o=S(2656, 0, 959), y=[9.344, 9.44], r=[q, q], cas=14))
    V = [dict(n='vanu', druh='kohoutek', p=S(1950, 9300, 9232), do=0, dno=9.06), dict(n='vodu', druh='kohoutek', p=S(1962, 9642, 7568), do=1, dno=9.445), dict(n='vodu', druh='kohoutek', p=S(1962, 9642, 8138), do=1, dno=9.445),
         dict(n='vodu', druh='kohoutek', p=S(1489, 9612, 5170), do=2, dno=9.442), dict(n='vodu', druh='kohoutek', p=S(2620, 12442, 1839), do=3, dno=12.243), dict(n='sprchu', druh='sprcha', p=S(2801, 13138, 2726), r=.10, do=-1, dno=11.418), dict(n='vodu', druh='kohoutek', p=S(2582, 9723, 959), do=4, dno=9.341)]
    return dict(nadoby=N, vytoky=V)
def vse(): skrine(); kuchyn(); prkno()
