"""Toaletní stolek do L v rohu ložnice ve 3. NP: styl i rozložení podle dvou předloh majitele.
Mahagon s rámečky a mosaznými knoflíky, mramorová deska, trojdílné zrcadlo s vlnitým vrškem, vlevo skříňka se třemi zásuvkami u zahradní stěny,
vpravo vysoký otevřený regál, uprostřed puf. Spodní zásuvka má držák na fén a vestavěné elektrické zásuvky, fén v ní zůstává zapojený.
Rozměry v mm v souřadnicích modelu (z = z scény + 300). Kdo sedí, kouká k -x, zahradní stěnu má po levé ruce. Svítidla dává lampy.py."""
import numpy as np, trimesh
from shapely.geometry import Polygon
import detaily as D, dekorace as E, kuchyn as K, dvere as DV
N3 = 8600.; W, ZG = 2320., 9750.                                       # podlaha 3. NP, líc stěny ke koupelně a zahradní stěny
ZR0, ZR1 = 8000., 8315.; ZL = 9330.; XD, XL = 2760., 3175.             # regál, čela skříňky, přední hrana desky u zrcadla a konec ramene L
YT = N3 + 760; YS = YT - 22; ZC = (ZR1 + ZL) / 2                       # výška desky, spodek mramoru, osa zrcadla a pufu
XP, MAH, KOV, MR = 3025., 'int_mahagon', 'int_mosaz', 'int_mramor_k'
LAMPA = (2480., N3 + 1400)                                             # svítidla: x a výška (lampy.py)
bx = K.bx
def vytah(m, pol, x0, x1):
    """obrys v rovině (z, y) vytažený od x0 do x1"""
    for g in getattr(pol, 'geoms', [pol]): q = trimesh.creation.extrude_polygon(g, x1 - x0).triangles; D.add(m, np.stack([q[..., 2] + x0, q[..., 1], q[..., 0]], -1)[:, ::-1])
# ---------------------------------------------------------------- nábytek
def celo(osa, h, a0, a1, y0, y1, knofliky):
    """čelo s rámečkem; osa 0 = kouká k +x, osa 2 = kouká k -z; h = líc čela"""
    def b(m, u0, u1, v0, v1, d0, d1): bx(m, h + d0, h + d1, v0, v1, u0, u1) if osa == 0 else bx(m, u0, u1, v0, v1, h - d1, h - d0)
    b(MAH, a0, a1, y0, y1, -18, 0); f = 15
    for i, (r, d) in enumerate(((7, 7), (5, 4))):                      # dvojitá obvodová lišta
        e = f + i * 7; [b(MAH, *q, 0, d) for q in ((a0 + e, a1 - e, y0 + e, y0 + e + r), (a0 + e, a1 - e, y1 - e - r, y1 - e), (a0 + e, a0 + e + r, y0 + e + r, y1 - e - r), (a1 - e - r, a1 - e, y0 + e + r, y1 - e - r))]
    for u in knofliky:
        p = lambda d: [h + d, (y0 + y1) / 2, u] if osa == 0 else [u, (y0 + y1) / 2, h - d]
        D.tyc(KOV, p(0), p(3), 11, 16); D.tyc(KOV, p(3), p(16), 4.5, 10); E.koule(KOV, *p(21), 11, d=2)
def noha(x, z, v=150):
    """soustružená nožka"""
    D.soust(MAH, x, z, [(0, 0), (11, 0), (13, 6), (12, 12), (17, v - 62), (19, v - 52), (16, v - 46), (22, v - 38), (22, v - 30), (17, v - 24), (24, v - 14), (24, v), (0, v)], 20, N3)
def krabice(x0, x1, z0, z1, y, v):
    """korpus zásuvky: dno s látkou a čtyři boky"""
    for z in (z0, z1 - 10): bx('int_dub_m', x0, x1, y, y + v, z, z + 10)
    for x in (x0, x1 - 10): bx('int_dub_m', x, x + 10, y, y + v, z0 + 10, z1 - 10)
    bx('int_textil_k', x0 + 10, x1 - 10, y, y + 5, z0 + 10, z1 - 10)
def stul():
    E.hrana(MR, W + 2, XD, YS, YT, ZR1 + 1, ZG - 2, 3); E.hrana(MR, XD + .5, XL, YS, YT, ZL - 14, ZG - 2, 3); R = np.random.default_rng(3)
    for k in range(16):                                                # žilky mramoru
        u = R.random(); p = np.array([R.uniform(W + 30, XD - 120), R.uniform(ZR1 + 60, ZG - 260)]) if k < 11 else np.array([R.uniform(XD + 30, XL - 190), R.uniform(ZL + 20, ZG - 200)]); s = R.uniform(.5, 1.0); w = R.uniform(.25, .8); P = [p]; h = 0.
        for _ in range(34): h = .8 * h + R.normal() * .07; s += h; P.append(P[-1] + 7 * np.array([np.cos(s), np.sin(s)]))
        P = np.array(P); ok = (P[:, 1] < ZG - 8) & (P[:, 1] > ZR1 + 8) & (P[:, 0] < (XD - 6 if k < 11 else XL - 6)) & (P[:, 0] > W + 8)
        for a, b, i in zip(P, P[1:], range(34)):
            if ok[i] and ok[i + 1]: n = np.array([-(b - a)[1], (b - a)[0]]) / 7 * w * np.sin(np.pi * (i + .7) / 35); D.add('int_mramor_z', [[[q[0], YT + .5, q[1]] for q in t] for t in ((a + n, b + n, b - n), (a + n, b - n, a - n))])
    # skříňka u zahradní stěny: tři zásuvky rostoucí dolů, čela koukají k sedícímu
    y0, y1 = N3 + 150, YS; x0, x1 = XD + 10, XL - 12; zb = ZG - 14
    bx(MAH, x1 - 18, x1, y0, y1, ZL, zb); bx(MAH, x0, x0 + 18, y0, y1, ZL, zb); bx(MAH, x0, x1, y0, y0 + 16, ZL, zb); bx(MAH, x0, x1, y1 - 16, y1, ZL, zb); bx(MAH, x0, x1, y0, y1, zb - 10, zb)
    bx(MAH, W + 12, x0, y0, y1, ZL, ZL + 18); [bx(MAH, *q, ZL - 5, ZL) for q in ((W + 40, W + 47, y0 + 40, y1 - 130), (x0 - 47, x0 - 40, y0 + 40, y1 - 130), (W + 40, x0 - 40, y0 + 40, y0 + 47), (W + 40, x0 - 40, y1 - 137, y1 - 130))]      # slepý roh s výplní
    bx(MAH, x0 - 4, x1 + 4, y0 - 12, y0, ZL - 4, zb); [bx(MAH, x1, x1 + 5, *q) for q in ((y0 + 40, y0 + 48, ZL + 50, zb - 40), (y1 - 48, y1 - 40, ZL + 50, zb - 40), (y0 + 48, y1 - 48, ZL + 50, ZL + 58), (y0 + 48, y1 - 48, zb - 48, zb - 40))]
    for x, z in ((x0 + 22, ZL + 24), (x1 - 24, ZL + 24), (x1 - 24, zb - 26), (W + 40, ZL + 24)): noha(x, z, 138)
    a, c = x0 + 20, x1 - 20; y = y0 + 18; BOK = []
    for i, (v, co) in enumerate(((250, fenova), (160, kartace), (120, latky))):
        with K.sber() as m: celo(2, ZL, a, c, y + 1, y + v - 1, [(a + c) / 2])
        with K.sber() as o: krabice(a + 12, c - 12, ZL + 19, zb - 24, y + 8, (100, 90, 70)[i]); co(a + 24, c - 24, ZL + 31, zb - 36, y + 13)
        BOK.append(K.dil('Zásuvka na fén' if not i else 'Zásuvka stolku', m, o, sl=['Vysunout', 'Zasunout'], posun=[0, 0, -.30])); y += v + 10
        if i < 2: bx(MAH, x0 + 18, x1 - 18, y - 10, y, ZL + 1, ZL + 30)
    # široká zásuvka nad koleny
    ya, xc = YS - 108, XD - 12; z0, z1 = ZR1 + 4, ZL - 2
    bx(MAH, W + 12, xc, ya, YS, z0, z0 + 18); bx(MAH, W + 12, xc, ya, ya + 8, z0, z1); bx(MAH, W + 12, W + 26, ya, YS, z0, z1); bx(MAH, xc - 18, xc, YS - 8, YS, z0, z1); bx(MAH, W + 12, xc, ya, YS, z1 - 16, z1); noha(xc - 24, z0 + 26, ya - N3)
    with K.sber() as m: celo(0, xc, z0 + 21, z1 - 19, ya + 10, YS - 10, [z0 + 230, z1 - 228])
    with K.sber() as o: krabice(W + 40, xc - 19, z0 + 34, z1 - 32, ya + 12, 62); zp = (z0 + z1) / 2; bx('int_dub_m', W + 50, xc - 29, ya + 17, ya + 66, zp - 4, zp + 4); paletky(W + 56, xc - 34, ya + 17, zp + 12, z1 - 48); sperky(W + 56, xc - 34, ya + 17, z0 + 50, zp - 12)
    j = K.dil('Zásuvka stolku', m, o, sl=['Vysunout', 'Zasunout'], posun=[.30, 0, 0], nebo=BOK)
    for i in BOK: DV.D[i]['nebo'] = [j]                                 # v rohu by se křížily, otevřít jde jen jedna strana
def regal():
    """vysoký otevřený regál po pravé ruce"""
    x0, x1 = W + 2, W + 322; s = 18; H = [330, 250, 300, 260, 300, 380]; y = N3 + 90; yh = y + sum(H) + s * 7
    bx(MAH, x0, x1 - 12, N3, N3 + 90, ZR0 + 8, ZR1 - 8); bx(MAH, x0, x1, N3, N3 + 14, ZR0, ZR1)
    for z in (ZR0, ZR1 - s): bx(MAH, x0, x1, N3 + 90, yh, z, z + s)
    bx(MAH, x0, x0 + 34, y, yh, ZR0, ZR1); bx(MAH, x0, x1 + 8, yh, yh + 12, ZR0 - 8, ZR1 + 8); bx(MAH, x0, x1 + 18, yh + 12, yh + 30, ZR0 - 18, ZR1 + 18); bx(MAH, x0, x1 + 26, yh + 30, yh + 42, ZR0 - 26, ZR1 + 26); Y = []
    for z in (ZR0, ZR1 - s): bx(MAH, x1, x1 + 5, N3 + 90, yh, z - 2, z + s + 2)
    for h in H + [0]: bx(MAH, x0, x1 - 1, y, y + s, ZR0 + s, ZR1 - s); Y.append(y + s); y += h + s
    xc, zc = (x0 + x1) / 2 + 20, (ZR0 + ZR1) / 2
    for yy, h, n in ((Y[0], 250, 9), (Y[1], 150, 6)):                  # koše s úchyty
        E.kos(xc, zc, yy, 250, 240, h); [D.box('int_dub_m', xc - 126, xc + 126, yy + h * k / n, yy + h * k / n + 2, zc - 121.5, zc + 121.5) for k in range(1, n)]; D.box('int_kniha3', xc + 124, xc + 126.6, yy + h - 52, yy + h - 26, zc - 34, zc + 34)
    kabelka(xc, zc, Y[2]); K.krabice(xc, zc, Y[3], 200, 215, 92, 'int_ruzova'); D.tyc(KOV, [xc + 103, Y[3] + 46, zc], [xc + 108, Y[3] + 46, zc], 9, 14); E.svicka(xc, zc, Y[3] + 92, 34, 74, KOV)
    E.ramecek(xc + 20, zc, Y[4], 165, 215, 180, 1, KOV); E.bylinka(xc, zc, Y[5], 74, 120, 190, 'int_ruzova', 34)
def kabelka(x, z, y):
    D.polstar('int_ruzova', x, y + 78, z, 112, 156, 218, e=.38); bx('int_ruzova', x + 48, x + 58, y + 78, y + 140, z - 86, z + 86); D.tyc(KOV, [x + 58, y + 92, z], [x + 64, y + 92, z], 11, 14)
    for s in (-26, 26):
        a = np.linspace(0, np.pi, 13); P = [[x + s, y + 146 + 74 * np.sin(t), z + 62 * np.cos(t)] for t in a]; [D.tyc('int_ruzova', p, q, 5, 8) for p, q in zip(P, P[1:])]; [D.tyc(KOV, [x + s, y + 138, z + w], [x + s, y + 152, z + w], 7, 10) for w in (-62, 62)]
# ---------------------------------------------------------------- zrcadlo
def krivka(a, b, n=9, k=2.):
    """esovitý přechod z bodu a do bodu b (vodorovný na obou koncích)"""
    t = np.linspace(0, 1, n); return np.c_[a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * (t ** k / (t ** k + (1 - t) ** k))]
def zrcadlo():
    y = YT + 3; A, V = 262., 208.; x0, x1 = W + 1, W + 42
    p = np.r_[[[A, 0], [A, 792], [A - 30, 796], [A - 36, 818]], krivka((A - 40, 824), (A * .42, 905), 10), [[A * .42 * np.cos(t), 905 + 27 * np.sin(t)] for t in np.linspace(.15, np.pi / 2, 7)]]; stred = np.r_[p, (p * [-1, 1])[::-1][1:]] + [ZC, y]
    q = np.r_[[[0, 0], [0, 770]], krivka((14, 768), (V - 34, 640), 11, 1.6), [[V - 28, 618], [V, 612], [V, 0]]]
    for o in (stred, q + [ZC + A + 4, y], q * [-1, 1] + [ZC - A - 4, y]):
        g = Polygon(o).buffer(0); v = g.buffer(-15, join_style=2); vytah(MAH, g.difference(v), x0, x1); vytah(MAH, g.buffer(-4, join_style=2).difference(g.buffer(-10, join_style=2)), x1 - 1, x1 + 4); vytah('int_zrcadlo', g.buffer(-13, join_style=2), x0 + 28, x0 + 34)          # před lištami obložení stěny
    for s in (-1, 1):
        for h in (130, 620): bx(KOV, x1 - 2, x1 + 5, y + h, y + h + 46, ZC + s * (A + 2) - 7, ZC + s * (A + 2) + 7)      # panty bočních křídel
# ---------------------------------------------------------------- obsah zásuvek
def fenova(x0, x1, z0, z1, y):
    """fén hlavou dolů v kovovém držáku, vedle kulma, po straně blok se dvěma zásuvkami 230 V a dvěma USB-C"""
    xf, zf = x0 + 62, z0 + 62; cer, ner = 'int_cerna', 'int_nerez'
    for x, r, h in ((xf, 42, 96), (x0 + 156, 27, 120)): D.soust(ner, x, zf, [(0, 0), (r, 0), (r, h), (r + 4, h + 3), (r + 4, h + 6), (r - 3, h + 4), (r - 3, 3), (0, 3)], 30, y)
    bx(ner, xf - 46, x0 + 186, y, y + 3, zf - 46, zf + 46)
    D.soust('int_antracit', xf, zf, [(0, 24), (24, 24), (31, 70), (35, 96), (36, 190), (32, 204), (0, 206)], 30, y); D.soust(KOV, xf, zf, [(35.6, 104), (37, 104), (37, 110), (35.6, 110)], 30, y); [D.tyc(cer, [xf - 22 + i * 11, y + 206, zf - 16], [xf - 22 + i * 11, y + 206, zf + 16], 1.6, 6) for i in range(5)]
    A, B = np.array([xf, y + 158, zf + 26]), np.array([xf + 14, y + 146, zf + 168]); D.tyc('int_antracit', A, B, 17, 18); D.tyc(KOV, B, B + (B - A) * .03, 17.5, 18); bx(cer, xf + 2, xf + 16, y + 168, y + 176, zf + 80, zf + 108)
    D.tyc(cer, [x0 + 156, y + 30, zf], [x0 + 156, y + 126, zf], 15, 16); D.tyc(KOV, [x0 + 156, y + 126, zf], [x0 + 156, y + 190, zf], 12, 16); D.tyc(cer, [x0 + 156, y + 188, zf], [x0 + 156, y + 198, zf], 13, 16)
    xa = x1 - 66; bx(cer, xa, x1, y, y + 78, z0 + 4, z0 + 250); bx('int_antracit', xa + 2, x1 - 2, y + 78, y + 80, z0 + 6, z0 + 248); xs = (xa + x1) / 2; zz = [z0 + 44, z0 + 108]
    for z in zz: D.soust(cer, xs, z, [(20, 0), (20, .6), (26, 3), (27, 3), (27, 0)], 30, y + 80); D.soust('int_kuchyn_m', xs, z, [(0, .5), (20, .5)], 24, y + 80); [D.tyc(KOV, [xs + d, y + 80, z], [xs + d, y + 81, z], 2.6, 8) for d in (-9.5, 9.5)]; D.tyc(ner, [xs, y + 80, z + 12], [xs, y + 90, z + 12], 2.4, 8)
    for z in (z0 + 164, z0 + 184): bx('int_kuchyn_m', xs - 5, xs + 5, y + 80, y + 80.8, z, z + 4)
    D.tyc('int_svetlo', [xs, y + 80, z0 + 222], [xs, y + 81, z0 + 222], 2.5, 8)          # kontrolka
    for z, p in ((zz[1], B + (B - A) * .03), (zz[0], np.array([x0 + 156, y + 198, zf]))):                                   # vidlice a šňůra
        D.tyc(cer, [xs, y + 82, z], [xs, y + 108, z], 18, 18); q = np.array([xs, y + 112, z]); m = (p + q) / 2 + [0, 34 if z == zz[0] else -40, 46 if z == zz[1] else 0]; t = np.linspace(0, 1, 15)[:, None]; P = (1 - t) ** 2 * p + 2 * t * (1 - t) * m + t ** 2 * q; [D.tyc(cer, a, b, 3.2, 7) for a, b in zip(P, P[1:])]
def kartace(x0, x1, z0, z1, y):
    """kartáče na vlasy, hřeben a toaletní taštička"""
    for i, x in enumerate((x0 + 42, x0 + 112)):
        D.tyc('int_dub_m', [x, y + 16, z0 + 20], [x, y + 16, z0 + 130], 9, 12)
        if i: D.tyc(KOV, [x, y + 24, z0 + 130], [x, y + 24, z0 + 240], 20, 18); [D.tyc('int_cerna', [x + 20 * np.cos(a), y + 24 + 20 * np.sin(a), z0 + 142 + 16 * j], [x + 29 * np.cos(a), y + 24 + 29 * np.sin(a), z0 + 142 + 16 * j], 1.1, 4) for j in range(6) for a in np.arange(0, 6.2, .7)]
        else: D.polstar('int_dub_m', x, y + 16, z0 + 190, 64, 20, 130, e=.7); [D.tyc('int_cerna', [x - 20 + 10 * k, y + 24, z0 + 146 + 15 * j], [x - 20 + 10 * k, y + 40, z0 + 146 + 15 * j], 1.1, 4) for k in range(5) for j in range(7)]
    D.polstar('int_pruh_m', x1 - 62, y + 36, z0 + 130, 104, 70, 190, e=.5); D.tyc(KOV, [x1 - 62, y + 71, z0 + 60], [x1 - 62, y + 71, z0 + 200], 2.5, 6)
def latky(x0, x1, z0, z1, y):
    for i, m in enumerate(('int_ruzova', 'int_textil_w', 'int_pruh_m')): [D.polstar(m, x0 + 50 + i * 102, y + 12 + j * 20, (z0 + z1) / 2 - 30, 92, 22, 210, e=.3) for j in range(2)]
def paletky(x0, x1, y, z0, z1):
    """líčení: paletka stínů, pudřenky, rtěnky a štětce"""
    zp = z0 + (z1 - z0) * .52; bx('int_dub_m', x0, x1, y, y + 42, zp - 3, zp + 3); bx('int_kniha4', x0 + 20, x0 + 110, y, y + 9, z0 + 6, zp - 16)
    for i in range(2):
        for j in range(5): bx(('int_ruzova', 'int_textil_t', 'int_hneda', 'int_prehoz_r', 'int_vosk')[(i * 2 + j) % 5], x0 + 28 + i * 40, x0 + 60 + i * 40, y + 9, y + 10.5, z0 + 14 + j * 35, z0 + 42 + j * 35)
    for k, (dx, dz) in enumerate(((170, 45), (170, 125), (255, 50), (255, 130))): D.soust(('int_cerna', KOV, 'int_kniha4', 'int_ruzova')[k], x0 + dx, z0 + dz, [(0, 0), (32, 0), (34, 4), (34, 15), (30, 18), (0, 18)], 24, y)
    for k in range(8): z = zp + 22 + k * 21; D.tyc('int_cerna' if k % 3 else KOV, [x0 + 24, y + 10, z], [x0 + 96, y + 10, z], 9, 14)
    for k in range(6): z = zp + 24 + k * 27; D.tyc('int_dub_m', [x0 + 130, y + 7, z], [x0 + 265, y + 7, z], 4, 8); D.tyc(KOV, [x0 + 265, y + 7, z], [x0 + 290, y + 7, z], 6, 10); D.polstar('int_plys_h', x0 + 308, y + 10, z, 42, 15, 18, e=.8)
def sperky(x0, x1, y, z0, z1):
    """šperky: sametové válečky na prsteny, misky a náhrdelník"""
    zp = z0 + (z1 - z0) * .5; bx('int_dub_m', x0, x1, y, y + 42, zp - 3, zp + 3)
    for k in range(7): x = x0 + 30 + k * 26; D.tyc('int_textil_w', [x, y + 11, z0 + 6], [x, y + 11, zp - 10], 11, 14); [D.soust(KOV, x, z0 + 30 + j * 38 + 9 * (k % 2), [(9, 11), (11, 11), (11, 14), (9, 14)], 12, y + 9) for j in range(4)]
    for k in range(3): E.miska(('int_keramika_b', 'int_ruzova', 'int_keramika_b')[k], x0 + 60 + 105 * k, zp + 60, y, 42, 22); [D.soust(KOV, x0 + 50 + 105 * k + 10 * i, zp + 56 + 8 * i, [(5, 0), (7, 0), (7, 2), (5, 2)], 10, y + 8) for i in range(3)]
    a = np.linspace(0, 2 * np.pi, 26); [E.koule('int_papir', x0 + 170 + 120 * np.cos(t), y + 6, zp + 160 + 34 * np.sin(t), 5, d=1) for t in a]
# ---------------------------------------------------------------- na desce
def pivonka(c, n, r, m, rg):
    """květ z překrytých prohnutých plátků; c = střed, n = směr"""
    n = n / np.linalg.norm(n); u = np.cross(n, [.3, .2, 1]); u /= np.linalg.norm(u); w = np.cross(n, u); T = []; E.koule(m, *(c + n * r * .25), r * .42, d=1)
    for k, (q, h, pr) in enumerate(((5, .55, .55), (7, .8, .9), (8, .95, 1.25))):
        for i in range(q):
            a = 2 * np.pi * (i + .5 * k) / q + rg.normal() * .12; o = u * np.cos(a) + w * np.sin(a); s = np.cross(n, o); L = r * h * rg.uniform(.9, 1.1); B = r * (.34 + .1 * k)
            P = np.array([[c + o * r * pr * (.25 + .75 * np.sin(v * 1.45)) * (1 - .12 * abs(e)) + n * (L * (v - (.35 * v * v if k == 2 else .1 * v * v)) - r * .15) + s * e * B * np.sin(np.pi * (.18 + .7 * v)) for e in (-1, 0, 1)] for v in np.linspace(0, 1, 5)])
            A, C, G, F = P[:-1, :-1], P[1:, :-1], P[1:, 1:], P[:-1, 1:]; t = np.concatenate([np.stack([A, C, G], 2).reshape(-1, 3, 3), np.stack([A, G, F], 2).reshape(-1, 3, 3)]); T += [t, t[:, ::-1] + n * .4]
    D.add(m, np.concatenate(T))
def kytice(x, z):
    """pivoňky v modrošedě malované váze"""
    y = YT; D.soust('int_keramika_b', x, z, [(0, 0), (36, 0), (40, 6), (36, 18), (52, 70), (58, 120), (54, 165), (38, 195), (34, 212), (41, 226), (37, 226), (30, 212), (30, 180)], 32, y); rg = np.random.default_rng(12); L = []
    for h, r in ((12, 39.2), (200, 37.6), (214, 35.2)): D.soust('int_pruh_m', x, z, [(r - 1, h - 2), (r, h - 2), (r, h + 2), (r - 1, h + 2)], 32, y)
    for k in range(8):                                                 # malovaný vzor: lístky v kosočtvercích
        for h, r, v in ((70, 52.6, 30), (120, 58.6, 34), (162, 55, 20)):
            a = 2 * np.pi * (k + (.5 if h == 120 else 0)) / 8; o = np.array([np.cos(a), 0, np.sin(a)]); s = np.array([-o[2], 0, o[0]]); c = np.array([x, y + h, z]) + o * (r + .8)
            for d in (0, 1): e = s * 11 if d else np.zeros(3); D.add('int_pruh_m', [[c + [0, v * .8, 0], c + s * 5, c - s * 5], [c - [0, v * .8, 0], c - s * 5, c + s * 5]] if not d else [[c + e, c + e + s * 7 + [0, 8, 0], c + e + s * 7 - [0, 8, 0]]])
    for k in range(17):
        a = k * 2.4; s = .12 + .62 * np.sqrt(k / 17); u = np.array([np.cos(a) * s, 1, np.sin(a) * s]); u /= np.linalg.norm(u); p = np.array([x, y + 205, z]); d = rg.uniform(165, 245) * (1.05 - .25 * s); q = p + u * d
        q[0] = max(q[0], W + 62); q[2] = min(q[2], ZG - 58); D.tyc('int_stonek', p, q, 2, 5); pivonka(q, u + [0, .25, 0], rg.uniform(30, 43), ('int_pivonka', 'int_pivonka_t', 'int_pivonka', 'int_papir')[k % 4], rg)
        for i in range(7): v = rg.normal(size=3); v[1] = v[1] * .4 - .1; E.list_(L, p + (q - p) * rg.uniform(.3, .9), v, u, rg.uniform(42, 66), rg.uniform(10, 15))
    for k in range(8): a = k * 1.9; q = np.array([x + 110 * np.cos(a), y + 205 + rg.uniform(150, 230), z + 90 * np.sin(a)]); q[0] = max(q[0], W + 30); q[2] = min(q[2], ZG - 30); D.tyc('int_stonek', [x, y + 205, z], q, 1.4, 4); E.koule('int_pivonka_t' if k % 2 else 'int_pivonka', *q, 9, sy=1.2, d=1)
    D.add('int_zelen', L)
def nadeska():
    y = YT; kytice(W + 150, ZG - 190); x, z = W + 150, ZL - 60        # v rohu kytice, před ní tácek s parfémy
    E.valec(KOV, x, y, z, 96, 5, 40); D.soust(KOV, x, z, [(94, 5), (96, 14), (92, 14), (91, 5)], 40, y)
    for dx, dz, w, h, m in ((-28, -36, 46, 74, 'int_sklo_h'), (36, 6, 40, 58, 'int_sklo_n'), (-32, 38, 34, 92, 'int_sklo_t2')): E.hrana(m, x + dx - w / 2, x + dx + w / 2, y + 5, y + 5 + h, z + dz - w * .4, z + dz + w * .4, 5); E.valec(KOV, x + dx, y + 5 + h, z + dz, 7, 8, 14); E.valec('int_cerna' if w > 40 else KOV, x + dx, y + 13 + h, z + dz, 12, 20, 18)
    x, z = W + 250, ZL - 190; D.soust('int_ruzova', x, z, [(0, 0), (38, 0), (36, 6), (12, 12), (8, 30), (12, 44), (7, 62), (7, 96), (15, 108), (20, 112), (16, 118), (0, 118)], 24, y); D.soust('int_ruzova', x, z, [(0, 0), (10, 0), (7.5, 190), (0, 192)], 14, y + 116); D.tyc('int_cerna', [x, y + 307, z], [x, y + 318, z], 1.2, 5)      # růžový svícen
    E.ramecek(W + 120, ZR1 + 120, y, 130, 170, 165, 3, KOV); E.svicka(W + 215, ZR1 + 205, y, 32, 72, 'int_ruzova')
    x, z = XL - 150, ZG - 130; E.valec('int_keramika_p', x, y, z, 38, 96, 24, 41); R = np.random.default_rng(9)            # štětce a miska na šperky na rameni L
    for k in range(7): t = k * .9; p = np.array([x + 17 * np.cos(t), y + 60, z + 17 * np.sin(t)]); q = p + [22 * np.cos(t), R.uniform(95, 135), 22 * np.sin(t)]; D.tyc('int_dub_m' if k % 2 else 'int_cerna', p, q, 3.2, 7); D.tyc(KOV, q, q + (q - p) * .16, 5, 8); D.polstar('int_plys_h', *(q + (q - p) * .28), 16, 34, 16, e=.9)
    E.miska('int_keramika_b', x - 60, z - 150, y, 52, 24); [D.tyc(KOV, [x - 60 + 14 * i, y + 9, z - 164 + 16 * i], [x - 60 + 14 * i, y + 11, z - 164 + 16 * i], 11, 18) for i in range(-1, 2)]
def puf(x=XP, z=ZC, r=196.):
    """kulatý puf: pruhovaná látka, nahoře polštář s paspulí, dole nařasená sukýnka"""
    X = np.sort(np.r_[-r, r, [s * (33 + 66 * k) + d for k in range(3) for s in (-1, 1) for d in (-7, 7)]]); X = X[np.abs(X) <= r]; vys = lambda q: 462 - 30 * (q / r) ** 4 - 6 * (q / r) ** 2
    for a, b in zip(X, X[1:]):
        m = 'int_pruh_m' if b - a < 15 else 'int_textil_w'; U = np.linspace(a, b, 2 if b - a < 15 else 5); P = np.array([[[x + np.clip(u, -r + .01, r - .01), N3 + vys(np.hypot(u, v * np.sqrt(max(r * r - u * u, 0)))), z + v * np.sqrt(max(r * r - u * u, 0))] for v in np.linspace(-1, 1, 19)] for u in U]); E.plocha(m, P)
    D.soust('int_textil_w', x, z, [(r - 4, 340), (r + 5, 352), (r + 8, 385), (r + 5, 415), (r, 426)], 60, N3); n = 288; a = np.linspace(0, 2 * np.pi, n + 1)
    for h in (340, 424): D.soust('int_pruh_m', x, z, [(r + 2, h - 4), (r + 8, h), (r + 2, h + 4), (r - 3, h), (r + 2, h - 4)], 60, N3)
    def rada(h, k): q = r + 2 + k * (5 * np.cos(a * 36) + 2.5 * np.cos(a * 17 + 1)) + 10 * (1 - h / 336); return np.stack([x + q * np.cos(a), np.full(n + 1, N3 + h), z + q * np.sin(a)], 1)
    P = np.array([rada(336, .15), rada(300, .6), rada(170, 1.), rada(12, 1.5)]); pruh = (np.arange(n) % 24) < 4
    for m, k in (('int_pruh_m', pruh), ('int_textil_w', ~pruh)): A, B, C, F = P[:-1, :-1][:, k], P[1:, :-1][:, k], P[1:, 1:][:, k], P[:-1, 1:][:, k]; D.add(m, np.concatenate([np.stack([A, C, B], 2).reshape(-1, 3, 3), np.stack([A, F, C], 2).reshape(-1, 3, 3)]))
def vse(): stul(); regal(); zrcadlo(); nadeska(); puf()
