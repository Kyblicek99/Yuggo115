"""Skříňky, které se dají otevřít a něco v nich je: noční stolky (#358), skříň v chodbě (#370), skříňka pod televizí (#371), koupelna ve 4. NP s kočičím záchodem a robotem (#368)
a předezdívka WC srovnaná do jedné roviny se skříňkou nad ní (#367). Korpusy jsou kreslené znovu po deskách, bloky z modelu byly plné. Rozměry v mm v souřadnicích modelu."""
import numpy as np, trimesh, shapely.geometry as sg
import detaily as D, dvere as DV, kuchyn as K, koupelna as KO
from vybaveni import Mist, slozene
N3, N4 = 8600., 11400.; W = 'int_drevo'; T18 = 18.
B = lambda *q: trimesh.creation.box(bounds=[[min(q[0], q[1]), q[2], min(q[4], q[5])], [max(q[0], q[1]), q[3], max(q[4], q[5])]]).triangles
def kus(M, d0, d1, y0, y1, u0, u1): p, q = M.f(d0, y0, u0), M.f(d1, y1, u1); a, b = np.minimum(p, q), np.maximum(p, q); return B(a[0], b[0], a[1], b[1], a[2], b[2])
def desky(M, *L):
    """desky korpusu, každá s kresbou dřeva po své délce"""
    for q in L: D.UVO.extend((W, t, u) for t, u in D.podel(kus(M, *q)))
def vytah(M, pol, d0, d1):
    """deska podle obrysu v rovině čela (u, y), od hloubky d0 do d1"""
    q = trimesh.creation.extrude_polygon(pol, d1 - d0).triangles; T = M.f(q[..., 2] + d0, q[..., 1], q[..., 0]); m = trimesh.Trimesh(T.reshape(-1, 3), np.arange(len(T) * 3).reshape(-1, 3), process=False); return T if m.volume > 0 else T[:, ::-1]
def kridlo(n, M, T, g, y0, y1, u0, u1, pant, obsah=None, uhel=1.62, **k):
    """dvířka na svislém pantu; pant = hrana u (u0 nebo u1), g = hloubka líce"""
    c = 1 if pant == u0 else -1; p = M.f(g, 0, pant); cc = (0, c) if M.o == 0 else (c, 0); s, r = np.sin(uhel - np.pi / 2), np.cos(uhel - np.pi / 2); o = (M.s * r, -c * s) if M.o == 0 else (-c * s, M.s * r)
    d = DV.pridej(n, (float(p[0]), float(p[2])), cc, o, 0, T if isinstance(T, dict) else {W: T}); d.update(maly=1, kresba=1, **k)
    if obsah: d['pevne'] = obsah; d['jen'] = 1
    return len(DV.D) - 1
def par(i, j): DV.D[i]['par'], DV.D[j]['par'] = j, i
def dvojice(n, M, g, y0, y1, u0, u1, obsah, sp=3., t=T18, **k):
    """dvoje dvířka proti sobě, otevírají se spolu"""
    m = (u0 + u1) / 2; i = kridlo(n, M, kus(M, g - t, g, y0, y1, u0, m - sp / 2), g, y0, y1, u0, m, u0, obsah, **k); j = kridlo(n, M, kus(M, g - t, g, y0, y1, m + sp / 2, u1), g, y0, y1, m, u1, u1, None, **k); par(i, j); return [i, j]
def zasuvka(n, M, g, y0, y1, u0, u1, hl, fn, vyjezd, knop=None, celo=None, **k):
    """zásuvka s dřevěným korpusem; fn(d od zad dopředu, y dna, u0, u1, výška)"""
    m = {W: kus(M, g - T18, g, y0, y1, u0, u1) if celo is None else celo}; a, b, e = u0 + 14, u1 - 14, y0 + 12; z = g - T18 - hl; v = min(y1 - y0 - 34, 150)
    if knop:
        with K.sber() as q: p = lambda d: M.f(g + d, (y0 + y1) / 2, (u0 + u1) / 2); D.tyc(knop, p(0), p(4), 12, 18); D.tyc(knop, p(4), p(16), 5, 10); import dekorace as E; E.koule(knop, *p(22), 11.5, d=2)
        m.update(q)
    with K.sber() as o:
        for s in ((z, g - T18, a, a + 11), (z, g - T18, b - 11, b), (z, z + 11, a + 11, b - 11)): D.add('int_dub_m', kus(M, s[0], s[1], e, e + v, s[2], s[3]))
        D.add('int_dub_m', kus(M, z, g - T18, e, e + 9, a + 11, b - 11)); fn(z + 16, g - T18 - 8, e + 9, a + 16, b - 16, v)
    i = K.dil(n, m, o, posun=((M.f(vyjezd, 0, 0) - M.f(0, 0, 0)) / 1000).round(4).tolist(), sl=['Vysunout', 'Zasunout'], **k); DV.D[i]['kresba'] = 1; return i
def bod(M, d, u): p = M.f(d, 0, u); return float(p[0]), float(p[2])
def mk(M, m, d0, d1, y0, y1, u0, u1): D.add(m, kus(M, d0, d1, y0, y1, u0, u1))
# ---------------------------------------------------------------- ložnice: noční stolky
def stolky():
    R = np.random.default_rng(5)
    for k, x0 in enumerate((3575., 6075.)):
        x1 = x0 + 436; M = Mist(2, 6579., 1); g = 394.; y0 = N3; yt = N3 + 590; a, b = x0 + 20, x1 - 20
        D.UVO.extend((W, t, u) for t, u in D.podel(kus(M, 0, 403, yt - 26, yt, x0, x1)))
        desky(M, (4, g, y0 + 120, yt - 26, a, a + 18), (4, g, y0 + 120, yt - 26, b - 18, b), (4, g, y0 + 120, y0 + 138, a + 18, b - 18), (4, g, y0 + 424, y0 + 442, a + 18, b - 18), (4, 14, y0 + 138, yt - 26, a + 18, b - 18))
        for u in (a + 22, b - 22):                                      # kuželové nožky
            for d in (34, 360): x, z = bod(M, d, u); D.soust('int_dub_m', x, z, [(0, 0), (11, 0), (17, 120), (0, 120)], 16, y0)
        def horni(d0, d1, y, u0, u1, v, k=k):
            m = (u0 + u1) / 2; x, z = bod(M, (d0 + d1) / 2, m)
            K.krabice(x + 90, z + 10, y, 120, 220, 70, 'int_textil_n' if k else 'int_kniha4'); D.box('int_cerna', x - 130, x + 10, y, y + 34, z - 40, z + 30); [D.tyc('int_kov', [x - 120 + 10 * i, y + 8, z + 60 + 12 * i], [x - 20, y + 8, z + 70 + 10 * i], 3, 6) for i in range(3)]
        def dolni(d0, d1, y, u0, u1, v, k=k):
            m = (u0 + u1) / 2; x, z = bod(M, (d0 + d1) / 2, m); h = y
            for i, t in enumerate((34, 26, 40)): D.box('int_kniha%d' % ((1, 4, 2), (5, 0, 3))[k][i], x - 150 + 6 * i, x + 20, h, h + t, z - 120 + 8 * i, z + 110); h += t + 1
            D.polstar('int_textil_g' if k else 'int_ruzova', x + 95, y + 35, z, 130, 62, 230, e=.35)
        for i, (p, q, fn) in enumerate(((y0 + 140, y0 + 279, dolni), (y0 + 282, y0 + 422, horni))):
            f = kus(M, g - 14, g, p, q, a + 20, b - 20); L = [f] + [kus(M, g, g + 4, *s) for s in ((p, p + 22, a + 20, b - 20), (q - 22, q, a + 20, b - 20), (p + 22, q - 22, a + 20, a + 42), (p + 22, q - 22, b - 42, b - 20))]
            zasuvka('Zásuvka nočního stolku', M, g, p, q, a + 20, b - 20, 335, fn, 270, 'int_bronz', np.concatenate(L))
# ---------------------------------------------------------------- chodba ve 3. NP: skříň s botníkem
def chodba():
    M = Mist(2, 4595., -1); g = 200.; c = 182.; a, b, s, e = 166., 1166., 646., 686.; y = N3
    desky(M, (0, c, y, y + 2500, a, a + 30), (0, c, y, y + 2500, b - 30, b), (0, c, y + 2380, y + 2398, a + 30, b - 30), (0, c, y + 2482, y + 2500, a + 30, b - 30), (c - 18, c, y + 2398, y + 2482, a + 30, b - 30), *[(0, c, p, p + 30, a + 30, b - 30) for p in (y + 200, y + 740, y + 970, y + 1350)], (0, 8, y, y + 2380, a + 30, b - 30), (0, c, y + 230, y + 740, s + 11, e - 11), (0, c, y + 1380, y + 2380, s + 11, e - 11))
    mk(M, 'int_cerna', c - 40, c - 34, y + 770, y + 970, a + 30, b - 30)      # větrací lamely botníku
    for i in range(24): u = a + 30 + (i + .5) * (b - a - 60) / 24; D.UVO.extend((W, t, q) for t, q in D.podel(kus(M, c - 34, c, y + 770, y + 970, u - 11, u + 11)))
    import dekorace as E, doplnky3 as D3; x, z = bod(M, 95, 420); E.tacek('int_dub_m', x, z, y + 1000, 220, 130, 18); [D.tyc('int_mosaz', [x - 50 + 18 * i, y + 1011, z - 20 + 9 * i], [x - 14 + 18 * i, y + 1011, z + 16], 3, 6) for i in range(3)]; D.vaza(bod(M, 90, 930)[0], y + 1000, bod(M, 90, 930)[1], 130, 44, 170, 5)
    I = []
    def nahore():
        for v in (y + 1720, y + 2050): [mk(M, 'int_dub_m', 8, c - 24, v - 16, v, p, q) for p, q in ((a + 30, s + 11), (e - 11, b - 30))]
        for i, m in enumerate(('int_textil_n', 'int_sklo_z', 'int_bila', 'int_zluta')): x, z = bod(M, 90, a + 80 + 95 * i); KO.rozprasovac(x, z, y + 1380, m, 240 - 12 * i, 30)
        for i in range(3): x, z = bod(M, 90, e + 60 + 130 * i); K.krabice(x, z, y + 1380, 105, 120, 190 + 30 * (i % 2), ('int_kniha1', 'int_kniha4', 'int_oliva')[i])
        for i, m in enumerate(('int_textil_g', 'int_vafle', 'int_oliva_h', 'int_textil_m')): x, z = bod(M, 90, a + 130 + 220 * (i // 2)); D.polstar(m, x, y + 1720 + 32 + 60 * (i % 2), z, 190, 60, 130, e=.4)
        for i in range(2): x, z = bod(M, 92, e + 110 + 200 * i); K.box(x, z, y + 1720, 180, 140, 170, 'int_kniha1', ('int_textil_c', 'int_textil_d')[i])
        for i, m in enumerate(('int_kniha0', 'int_kniha4', 'int_kniha0', 'int_textil_t')): x, z = bod(M, 92, (a + 130 + 215 * i) if i < 2 else (e + 105 + 215 * (i - 2))); mk(M, m, 20, 160, y + 2050, y + 2250, x - 95, x + 95); mk(M, 'int_kov', 160, 163, y + 2140, y + 2160, x - 24, x + 24)
    with K.sber() as o: nahore()
    I += dvojice('Skříň v chodbě', M, g, y + 1382, y + 2378, a + 32, b - 32, o)
    # botník: výklopné přihrádky, ve kterých boty stojí špičkou dolů, hloubka skříně je jen 20 cm
    for u0, u1, L in ((a + 32, s + 9, (('int_cerna', 'int_bila'), ('int_bila', 'int_papir'))), (e - 9, b - 32, (('int_textil_c', 'int_kniha5'), ('int_textil_v', 'int_bila')))):
        with K.sber() as q:
            for i in range(2):
                for j in (0, 1): D3.bota(u0 + 70 + 205 * i + 98 * j, 0., 0., L[i][0], 0, L[i][1], 250.)
        w = np.radians(72); cw, sw = np.cos(w), np.sin(w); z0, yy = float(M.f(36, 0, 0)[2]), y + 500.
        R = lambda T: np.stack([T[..., 0], yy + T[..., 1] * cw + T[..., 2] * sw, z0 - T[..., 1] * sw + T[..., 2] * cw], -1)      # špička dolů, podrážka ke stěně
        q = {k: R(T) for k, T in q.items()}
        with K.sber() as kos: [mk(M, 'int_antracit', *s) for s in ((20, 24, y + 246, y + 560, u0 + 12, u1 - 12), (20, c - 2, y + 240, y + 246, u0 + 12, u1 - 12), (20, c - 20, y + 246, y + 420, u0 + 12, u0 + 15), (20, c - 20, y + 246, y + 420, u1 - 15, u1 - 12))]
        for k_, v in kos.items(): q[k_] = np.concatenate([q[k_], v]) if k_ in q else v
        zz = float(M.f(g - 6, 0, 0)[2]); i = K.dil('Botník', {W: kus(M, c, g, y + 232, y + 738, u0, u1)}, q, preklop=[zz / 1000 - .3, (y + 236) / 1000, -.72, 0, 1, 'x']); DV.D[i]['kresba'] = 1; I.append(i)
    vchod = next((i for i, d in enumerate(DV.D) if d.get('mi') == 0), None)      # dveře bytu se otevírají ke skříni, otevřené může být jen jedno
    if vchod is not None:
        for i in I: DV.D[i]['nebo'] = [vchod]
        DV.D[vchod]['nebo'] = I
# ---------------------------------------------------------------- obývák: skříňka pod televizí
TVM = ((4892., 5549.), (5629., 6287.), (6367., 7024.), (7104., 7762.))
def bez_cel_tv(T):
    """z bloku knihovny odstraní plnou čelní stěnu skříňky pod televizí"""
    for h in (4880., 7800.): T = D.rez(T, 0, h)
    c = T.mean(1); return T[~((c[:, 0] > 4880) & (c[:, 0] < 7800) & (c[:, 2] > 5860) & (c[:, 2] < 5906) & (c[:, 1] > 8761) & (c[:, 1] < 9069))]
def televize():
    M = Mist(2, 6299., -1); g = 420.; y0, y1 = 8760., 9070.; z = 66.
    desky(M, (g - 20, g, y0 + 1, 8801, 4880, 7800), (g - 20, g, 9038, y1 - .5, 4880, 7800), *[(g - 20, g, 8801, 9038, a, b) for a, b in ((4880, 4888), (5553, 5625), (6291, 6363), (7028, 7100), (7766, 7800))])
    for a, b in TVM: desky(M, (z, g - 20, y0 + 2, y0 + 20, a - 20, b + 20), (z, g - 20, y1 - 14, y1 - 1, a - 20, b + 20), (z, z + 8, y0 + 20, y1 - 14, a - 20, b + 20), (z, g - 20, y0 + 20, y1 - 14, a - 20, a - 4), (z, g - 20, y0 + 20, y1 - 14, b + 4, b + 20))
    y = y0 + 20
    def hry(a, b):
        u = a + 12
        for i, (m, t) in enumerate((('int_textil_v', 62), ('int_zluta', 55), ('int_kniha1', 70), ('int_textil_d', 58), ('int_kniha2', 64))): mk(M, m, 110, 370, y, y + 225 - 8 * (i % 3), u, u + t); u += t + 3
        x, zz = bod(M, 240, b - 150); [K.krabice(x, zz, y + h, 220, 250, v, m) for h, v, m in ((0, 60, 'int_oliva'), (61, 52, 'int_kniha4'), (114, 70, 'int_textil_n'))]
    def sit(a, b):
        mk(M, 'int_bila', 120, 330, y, y + 42, a + 30, a + 250); [D.tyc('int_bila', M.f(130, y + 42, a + 50 + 60 * i), M.f(124, y + 175, a + 50 + 60 * i), 5, 8) for i in range(4)]; mk(M, 'int_displej', 330, 331.5, y + 18, y + 22, a + 60, a + 130)
        mk(M, 'int_cerna', 130, 320, y, y + 48, a + 300, a + 460); mk(M, 'int_cerna', 100, 160, y, y + 44, a + 490, b - 20); [D.tyc('int_cerna', M.f(140, y + 30, a + 510 + 22 * i), M.f(90, y + 120 + 10 * i, a + 420 - 70 * i), 3.5, 6) for i in range(4)]
    def ovladace(a, b):
        for i, m in enumerate(('int_kniha0', 'int_textil_t')): mk(M, m, 90, 350, y, y + 150, a + 20 + 230 * i, a + 235 + 230 * i); mk(M, 'int_kov', 350, 353, y + 70, y + 90, a + 100 + 230 * i, a + 155 + 230 * i)
        for i in range(8): mk(M, ('int_textil_v', 'int_textil_d', 'int_bila')[i % 3], 160, 330, y, y + 168, b - 150 + 15 * i, b - 137 + 15 * i)
    def deky(a, b):
        for i, m in enumerate(('int_prehoz_o', 'int_vafle', 'int_textil_s')): x, zz = bod(M, 235, a + 180); D.polstar(m, x, y + 36 + 66 * i, zz, 310, 66, 270, e=.32)
        for i in range(6): mk(M, 'int_kniha%d' % (0, 4, 2, 3, 5, 0)[i], 150, 360, y, y + 200 - 9 * (i % 3), b - 250 + 38 * i, b - 216 + 38 * i)
    for (a, b), fn in zip(TVM, (hry, sit, ovladace, deky)):
        with K.sber() as o: fn(a, b)
        dvojice('Skříňka pod televizí', M, g, 8805., 9034., a, b, o)
# ---------------------------------------------------------------- koupelna ve 4. NP: skříně proti umyvadlu
def oblouk(u0, u1, y0, y1, r):
    """otvor se zaoblenými horními rohy"""
    t = np.linspace(0, np.pi / 2, 7); return sg.Polygon([(u0, y0), (u1, y0), *[(u1 - r + r * np.cos(q), y1 - r + r * np.sin(q)) for q in t], *[(u0 + r - r * np.sin(q), y1 - r + r * np.cos(q)) for q in t]])
def koupelna4():
    M = Mist(0, 4516., -1); g, c = 448., 430.; y = N4; yt = y + 955; a, b, e = 950., 2285., 3097.; yk, yd = y + 608, y + 611
    svis = ((a, a + 11), (1519., 1523.5), (1775.5, 1779.))
    desky(M, (0, g, y, yt, a, a + 9), (0, c, y + 10, y + 28, a + 9, 1781), (0, c, yk - 14, yk + 3, a + 9, 2295), (0, c, yt - 32, yt - 20, a + 9, 2295), (0, g, yt - 18, yt, a, 2296), (0, 8, y + 28, yt - 20, a + 9, 2295), (c - 18, c - 2, y, y + 10, a + 9, 1781), (0, c, y, yt - 32, 1769, 1785), (0, c, yk + 3, yt - 32, 1360, 1376), (0, c, yk + 3, yt - 32, 2028, 2044))
    # přepážka mezi vstupem pro kočku a záchodem s obloukovým průchodem
    P = sg.box(8, y + 28, c, yk - 14).difference(oblouk(150, 370, y + 28, y + 330, 110)); q = trimesh.creation.extrude_polygon(P, 16).triangles; T = np.stack([4516. - q[..., 0], q[..., 1], 1511. + q[..., 2]], -1); m = trimesh.Trimesh(T.reshape(-1, 3), np.arange(len(T) * 3).reshape(-1, 3), process=False); D.OUT[W].append(T if m.volume > 0 else T[:, ::-1])
    desky(M, (c, g, y + 10, y + 28, 1519, 1779))                            # práh vstupu v líci dvířek
    # kočičí záchod: vana s pískem, vyšší vzadu, lopatka a pytel steliva; je vidět i průchodem
    u0, u1, d0, d1 = 985., 1475., 50., 400.; v = y + 28
    for s in ((d0, d1, v, v + 6, u0, u1), (d0, d0 + 7, v, v + 190, u0, u1), (d1 - 7, d1, v, v + 130, u0, u1), (d0, d1, v, v + 170, u0, u0 + 7), (d0, d1, v, v + 95, u1 - 7, u1)): mk(M, 'int_antracit', *s)
    mk(M, 'int_kov_b', d0 + 7, d1 - 7, v + 6, v + 62, u0 + 7, u1 - 7); R = np.random.default_rng(9)
    for _ in range(60): x, z = bod(M, R.uniform(d0 + 20, d1 - 20), R.uniform(u0 + 20, u1 - 20)); K.koule('int_bila' if R.random() < .6 else 'int_kov_b', x, v + 62, z, R.uniform(4, 8), .6)
    mk(M, 'int_textil_n', d1 - 20, d1 - 4, v + 132, v + 136, 1180, 1290); D.tyc('int_textil_n', M.f(d1 - 12, v + 134, 1180), M.f(d1 - 12, v + 150, 1070), 7, 10)
    with K.sber() as o: mk(M, 'int_textil_n', 60, 200, yk - 110, yk - 14, 975, 1250); mk(M, 'int_papir', 60, 200, yk - 90, yk - 14, 1262, 1480)
    yb, yh = y + 30, yk - 1; I = dvojice('Kočičí záchod', M, g, yb, yh, 961., 1517., None)
    # robot: dvoje dvířka se společným obloukem dole, za nimi dokovací stanice
    o_ = oblouk(1812, 2260, y - 5, y + 118, 65); zr = []
    for p, q_, pant in ((1781., 2034.5, 1781.), (2037.5, 2293., 2293.)): zr.append(kridlo('Robotický vysavač', M, vytah(M, sg.box(p, yb, q_, yh).difference(o_), c, g), g, yb, yh, p, q_, pant))
    par(*zr); I += zr
    # zásuvky nahoře
    def rucniky(d0, d1, v, u0, u1, h): [slozene(M, d0 + 6, d1 - 6, p + 4, p + (u1 - u0) / 2 - 6, v + 1 + 34 * i, 34, ('int_vafle', 'int_textil_w', 'int_vafle')[i]) for i in range(3) for p in (u0, (u0 + u1) / 2)]
    def kosmetika(d0, d1, v, u0, u1, h):
        for i, m in enumerate(('int_sklo_h', 'int_bila', 'int_ruzova', 'int_keramika_p', 'int_sklo_z', 'int_bila')): x, z = bod(M, d0 + 60 + 120 * (i // 3), u0 + 40 + 48 * (i % 3)); KO.flakon(x, z, v, m, 20, 105)
        x, z = bod(M, d0 + 190, u1 - 90); K.krabice(x, z, v, 220, 130, 60, 'int_kniha4'); [D.tyc('int_bila', M.f(d0 + 290, v + 12 + 18 * (i % 2), u0 + 30 + 60 * i), M.f(d0 + 290, v + 12, u0 + 80 + 60 * i), 9, 10) for i in range(5)]
    def kocky(d0, d1, v, u0, u1, h): x, z = bod(M, d0 + 110, (u0 + u1) / 2); K.krabice(x, z, v, 190, 150, 105, 'int_zluta'); x, z = bod(M, d0 + 290, (u0 + u1) / 2 - 30); D.polstar('int_ruzova', x, v + 20, z, 60, 34, 120, e=.5); [D.tyc('int_kov', [x + 14 * i, v + 30, z - 50], [x + 14 * i, v + 30, z + 40], 2, 5) for i in (-1, 0, 1)]
    def lekarna(d0, d1, v, u0, u1, h): [K.krabice(*bod(M, d0 + 50 + 95 * (i // 2), u0 + 50 + 95 * (i % 2)), v, 80, 84, 60 + 14 * (i % 3), ('int_bila', 'int_textil_n', 'int_papir', 'int_oliva', 'int_bila', 'int_ruzova')[i]) for i in range(6)]
    for p, q_, fn, n in ((961., 1366.5, rucniky, 'Zásuvka s ručníky'), (1369.5, 1775.5, kosmetika, 'Zásuvka s kosmetikou'), (1778.5, 2034.5, kocky, 'Zásuvka pro kočky'), (2037.5, 2293., lekarna, 'Lékárnička')): I.append(zasuvka(n, M, g, yd, yt - 21, p, q_, 385, fn, 330))
    # vysoká skříň: dole koše na prádlo, nahoře ručníky, lůžkoviny a zásoby
    yv = y + 2500; desky(M, (0, g, yt, yv, b, b + 11), (0, c, y, yt, b, b + 11), (0, g, y, yv, e - 40, e), (0, g, yv - 24, yv, b + 11, e - 40), (0, 8, y + 28, yv - 24, b + 11, e - 40), (0, c, y + 10, y + 28, b + 11, e - 40), (0, c, yt - 10, yt + 8, b + 11, e - 40), (c - 18, c - 2, y, y + 10, b + 11, e - 40))
    u0, u1 = b + 14., e - 43.; us = (u0 + u1) / 2
    with K.sber() as o:
        for i, m in enumerate(('int_kos', 'int_textil_s')): p = u0 + 14 + i * (u1 - u0) / 2; mk(M, m, 40, 400, y + 28, y + 560, p, p + (u1 - u0) / 2 - 24); [D.polstar(k_, *(lambda w: (w[0], y + 565 + 14 * j, w[1]))(bod(M, 130 + 90 * j, p + 110 + 50 * j)), 190, 60, 190, e=.6) for j, k_ in enumerate((('int_textil_w', 'int_textil_d', 'int_ruzova') if i else ('int_textil_g', 'int_oliva', 'int_textil_w')))]
        mk(M, 'int_dub_m', 8, 410, y + 700, y + 716, u0, u1); [KO.kanystr(*bod(M, 260, u0 + 90 + 150 * i), y + 716, m, 'int_bila', 200, 90, 130) for i, m in enumerate(('int_textil_n', 'int_ruzova', 'int_oliva', 'int_papir'))]
    V = dvojice('Koše na prádlo', M, g, yb, yt - 8, u0, u1, o)
    with K.sber() as o:
        H = (yt + 8, yt + 330, yt + 640, yt + 950, yt + 1250)
        for h in H[1:]: mk(M, 'int_dub_m', 8, 410, h - 16, h, u0, u1)
        for i in range(4):
            for j in range(3): slozene(M, 60, 395, u0 + 12 + i * 184, u0 + 184 + i * 184, H[0] + 56 * j, 56, ('int_vafle', 'int_textil_w', 'int_vafle', 'int_textil_g')[(i + j) % 4])
        for j in range(4): [slozene(M, 50, 395, p, p + 345, H[1] + 52 * j, 52, m) for p, m in ((u0 + 12, ('int_textil_b', 'int_ruzova', 'int_textil_n', 'int_textil_b')[j]), (u0 + 385, ('int_oliva', 'int_textil_b', 'int_textil_g', 'int_textil_w')[j]))]
        for i in range(8): x, z = bod(M, 110 + 180 * (i // 4), u0 + 70 + 118 * (i % 4)); [K.S('int_papir', x, z, [(20, 0), (54, 0), (54, 98), (20, 98), (20, 0)], 20, H[2] + 100 * j) for j in range(2)]
        x, z = bod(M, 220, u1 - 110); K.krabice(x, z, H[2], 260, 190, 170, 'int_textil_n')
        for i in range(2): mk(M, ('int_kniha0', 'int_textil_t')[i], 50, 390, H[3], H[3] + 210, u0 + 14 + 372 * i, u0 + 355 + 372 * i); mk(M, 'int_kov', 390, 393, H[3] + 100, H[3] + 124, u0 + 150 + 372 * i, u0 + 220 + 372 * i)
        D.polstar('int_textil_b', *(lambda w: (w[0], H[4] + 80, w[1]))(bod(M, 220, us)), 340, 150, 660, e=.35)
    V += dvojice('Ručníky a lůžkoviny', M, g, yt - 5, yv - 27, u0, u1, o); I += V
    j = next((i for i, d in enumerate(DV.D) if d.get('mi') == 7), None)      # dveře koupelny se otevírají ke skříni
    if j is not None:
        for i in V + zr: DV.D[i]['nebo'] = [j]
        DV.D[j]['nebo'] = V + zr
# ---------------------------------------------------------------- předezdívka WC ve 4. NP
LIC = 2566.                                                            # společná rovina obkladu, rámu i dvířek
def wc4():
    M = Mist(0, 2416., 1); g = LIC - 2416.; y = N4; a, b = 950., 1550.; yo = y + 1000.; D.box('int_obklad_v', 2416, LIC, y, yo, a, b)
    s = np.sqrt(2) * T18; zk = lambda u: 13356. + (u - a)                 # spodek šikmého stropu
    ven = sg.Polygon([(a, yo), (b, yo), (b, 13900), (a + 544, 13900), (a, 13356)]); dn = sg.Polygon([(a + T18, yo + T18), (b - T18, yo + T18), (b - T18, 13900 - T18), (a + 544 + T18 - (s - T18), 13900 - T18), (a + T18, 13356 + T18 - s)])
    D.OUT[W].append(vytah(M, ven.difference(dn), 0, g)); D.OUT[W].append(vytah(M, dn, 0, 9)); ym, yd = y + 1425., y + 1940.
    desky(M, (9, g, ym, ym + T18, a + T18, b - T18), (9, g - T18, yd - 9, yd + 9, a + T18, b - T18)); sp = 3.; u0, u1 = a + T18 + sp, b - T18 - sp; p0 = ym + T18 + sp
    import dekorace as E
    with K.sber() as o:
        mk(M, 'int_dub_m', 9, g - 26, ym + 240, ym + 252, a + T18, b - T18)
        for i in range(4): x, z = bod(M, 66, u0 + 62 + 116 * i); K.S('int_papir', x, z, [(20, 0), (54, 0), (54, 98), (20, 98), (20, 0)], 20, ym + T18); K.S('int_papir', x, z, [(20, 0), (54, 0), (54, 98), (20, 98), (20, 0)], 20, ym + T18 + 99)
        for i, m in enumerate(('int_sklo_z', 'int_textil_n', 'int_bila', 'int_ruzova', 'int_zluta')): x, z = bod(M, 66, u0 + 55 + 100 * i); (KO.rozprasovac(x, z, ym + 252, m, 215, 30) if i < 3 else KO.davk(x, z, ym + 252, m, 190, 30))
    dvojice('Skříňka nad WC', M, g, p0, yd - sp / 2, u0, u1, o)
    with K.sber() as o: [D.polstar(m, *(lambda w: (w[0], yd + 9 + 30 + 58 * i, w[1]))(bod(M, 70, b - 150)), 110, 58, 220, e=.35) for i, m in enumerate(('int_vafle', 'int_textil_w', 'int_vafle', 'int_textil_g'))]
    f = dn.buffer(-sp, join_style=2).intersection(sg.box(0, yd + sp / 2, 9999, 99999)); kridlo('Skříňka nad WC', M, vytah(M, f, g - T18, g), g, yd, 13880., u0, u1, u1, o)
def vse(): stolky(); chodba(); televize(); koupelna4(); wc4()
