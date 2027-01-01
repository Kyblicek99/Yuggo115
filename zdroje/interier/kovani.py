"""Kování všech dveří se zámkem (#357, #359): klika na kulaté rozetě, rozeta zámku, štítek zadlabacího zámku v hraně křídla, protiplech v zárubni a viditelné panty.
Rozměry podle běžného kování v ČR: rozeta 52 mm, klika 125 mm, rozteč 72 mm u klíče a WC, 90 mm u vložky, bezpečnostní štít 250 x 50 x 14 mm, posuvné dveře mají mušle 40 x 160 mm a hákový zámek.
Kreslí se na zavřeném křídle v místních souřadnicích: u = od hrany se závěsy, y = výška, h = od líce s panty ven (strana, kam se dveře otevírají, je +)."""
import numpy as np, trimesh
WC = {1, 2, 7}                                 # index v dvere.MODEL: WC, koupelna ve 3. NP a koupelna ve 4. NP mají zevnitř otočný zámek
BOX = lambda *q: trimesh.creation.box(bounds=[[min(q[0], q[1]), min(q[2], q[3]), min(q[4], q[5])], [max(q[0], q[1]), max(q[2], q[3]), max(q[4], q[5])]]).triangles
def rot(P, n=20, c=(0, 0), h0=0., s=1):
    """rotační díl s osou kolmou na křídlo: P = [(poloměr, výška nad lícem)]"""
    a = np.linspace(0, 2 * np.pi, n + 1); Q = np.array([[[c[0] + r * np.cos(t), c[1] + r * np.sin(t), h0 + s * v] for t in a] for r, v in P]); A, B, C, D = Q[:-1, :-1], Q[:-1, 1:], Q[1:, 1:], Q[1:, :-1]
    T = np.concatenate([np.stack([A, B, C], 2).reshape(-1, 3, 3), np.stack([A, C, D], 2).reshape(-1, 3, 3)]); return T if s > 0 else T[:, ::-1]
def tah(P, R, n=10):
    """tyč proměnného oválného průřezu podél lomené čáry P: R = [(půlšířka svisle, půltloušťka)]"""
    P = np.array(P, float); t = np.gradient(P, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; v = np.array([0, 1., 0]); a = np.linspace(0, 2 * np.pi, n, endpoint=False); K = []
    for p, d, (rv, rt) in zip(P, t, R): w = np.cross(d, v); w /= np.linalg.norm(w); K.append(p + np.outer(np.cos(a) * rv, v) + np.outer(np.sin(a) * rt, w))
    K = np.array(K); A, B = K[:-1], K[1:]; C, D = np.roll(B, -1, 1), np.roll(A, -1, 1); T = [np.stack([A, D, C], 2).reshape(-1, 3, 3), np.stack([A, C, B], 2).reshape(-1, 3, 3)]
    for q, e in ((K[0], 1), (K[-1], -1)): c = np.repeat(q.mean(0)[None], n, 0); T.append(np.stack([c, q, np.roll(q, -1, 0)][::e], 1) if e > 0 else np.stack([c, np.roll(q, -1, 0), q], 1))
    T = np.concatenate(T); m = trimesh.Trimesh(T.reshape(-1, 3), np.arange(len(T) * 3).reshape(-1, 3), process=False); return T if m.volume > 0 else T[:, ::-1]
def klika(u, y, h, s, sm, rozeta=True):
    """klika na straně s (+1/-1) u líce h; sm = směr ramene podél křídla"""
    L = [rot([(0, 9), (17, 9), (23, 7.5), (26, 4), (26, 0)], 24, (u, y), h, s)] if rozeta else []
    z = h + s * np.array([6, 22, 38, 47, 51, 52, 51, 49, 46.]); x = u + sm * np.array([0, 0, 1, 7, 20, 48, 80, 108, 125.]); v = y + np.array([0, 0, 0, 0, 1, 2, 1, -2, -6.])
    R = [(10, 10), (8.5, 8.5), (8.5, 8.5), (9.5, 8), (10, 6.5), (9, 5.8), (9.5, 5.8), (11, 5.6), (9, 4.5)]; return L + [tah(np.stack([x, v, z], 1), R)]
def rozeta(u, y, h, s): return [rot([(0, 7), (20, 7), (24.5, 5.5), (26, 2.5), (26, 0)], 24, (u, y), h, s)]
def dirka(u, y, h, s): return [rot([(0, 7.35), (4.6, 7.35)], 12, (u, y + 5), h, s), BOX(u - 2, u + 2, y - 10, y + 4, h + s * 7, h + s * 7.35)]      # otvor pro klíč
def klic(u, y, h, s): return [rot([(0, 34), (3.2, 34), (3.2, 7), (0, 7)], 8, (u, y + 5), h, s), *[BOX(u - a, u + a, y + 5 + b - 2, y + 5 + b + 2, h + s * 33, h + s * 37) for a, b in ((7, 9), (7, -9))], *[BOX(u + a - 2, u + a + 2, y - 4, y + 14, h + s * 33, h + s * 37) for a in (-7, 7)]]
def olivka(u, y, h, s): return [rot([(0, 16), (8, 16), (8, 7), (0, 7)], 12, (u, y), h, s), BOX(u - 3.5, u + 3.5, y - 16, y + 16, h + s * 15, h + s * 29)]      # otočný zámek zevnitř
def vlozka(u, y, h, s, v=3): return [rot([(0, v), (8.5, v), (8.5, 0)], 16, (u, y), h, s), BOX(u - 4.2, u + 4.2, y - 23, y - 5, h, h + s * v)], [BOX(u - .8, u + .8, y - 5, y + 5, h + s * v, h + s * (v + .3))]
def stit(u, y, h, s, v=250, w=50, t=13):
    """štít se zaoblenými hranami; y = střed"""
    K = [(w / 2, v / 2, 0), (w / 2, v / 2, t - 4), (w / 2 - 3.5, v / 2 - 3.5, t)]; Q = []
    for a, b, d in K:
        r = 8.; p = []
        for i, (ca, cb) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))): f = np.pi / 2 * i + np.linspace(0, np.pi / 2, 5); p += [(u + ca * (a - r) + r * np.cos(q), y + cb * (b - r) + r * np.sin(q), h + s * d) for q in f]
        Q.append(p)
    Q = np.array(Q); A, B = Q[:-1], Q[1:]; C, D = np.roll(B, -1, 1), np.roll(A, -1, 1); T = [np.stack([A, D, C], 2).reshape(-1, 3, 3), np.stack([A, C, B], 2).reshape(-1, 3, 3)]; q = Q[-1]; c = np.repeat(q.mean(0)[None], len(q), 0); T.append(np.stack([c, q, np.roll(q, -1, 0)], 1)); T = np.concatenate(T); return [T if s > 0 else T[:, ::-1]]
def pant(y, v=92): return [trimesh.creation.cylinder(radius=7, segment=[[-4, y - v / 2, 7], [-4, y + v / 2, 7]], sections=14).triangles, *[trimesh.creation.icosphere(1, 6.4).triangles * [1, .8, 1] + [-4, y + e * (v / 2 + 2), 7] for e in (-1, 1)], BOX(-5, -3, y - .6, y + .6, -1, 15)]
def musle(u, y, h, s, w=40, v=160):
    """zapuštěná mušle posuvných dveří: oválný rámeček a prohlubeň"""
    a = np.linspace(0, 2 * np.pi, 41); e = v / 2 - w / 2; P = lambda r, d: np.stack([u + r * np.cos(a), y + np.where(np.sin(a) >= 0, e, -e) + r * np.sin(a), np.full(41, h + s * d)], 1); L = []
    for (r0, d0), (r1, d1) in zip(((w / 2, 0), (w / 2, 2), (w / 2 - 2, 3), (w / 2 - 5, 2.4)), ((w / 2, 2), (w / 2 - 2, 3), (w / 2 - 5, 2.4), (w / 2 - 6, .7))): A, B = P(r0, d0), P(r1, d1); L += [np.stack([A[:-1], A[1:], B[1:]], 1), np.stack([A[:-1], B[1:], B[:-1]], 1)]
    q = P(w / 2 - 6, .7); c = np.repeat([[u, y, h + s * .7]], 40, 0); dno = np.stack([c, q[:-1], q[1:]], 1); o = (lambda T: T if s > 0 else T[:, ::-1]); return [o(np.concatenate(L))], [o(dno)]
def dvere(d, index=None):
    """vymění zjednodušenou kliku za kování se zámkem; d = záznam z dvere.D v mm, ještě před přepočtem výšek"""
    import collections; m = d['m']; n = d['n']
    LE = next((k for k in ('int_drevo', 'int_dub_s', 'int_okno') if k in m), None)
    if 'c' not in d and not d.get('posun'): return False
    if LE is None or n not in ('Dveře', 'Vchodové dveře', 'Dveře na zahradu', 'Balkonové dveře', 'Okno v koupelně'): return False
    stare = [k for k in m if k in ('int_bronz', 'int_cerna', 'int_kov')]; o = collections.defaultdict(list); pev = collections.defaultdict(list)
    def pridej(k, L, kam=None): (o if kam is None else kam)[k].extend(L)
    if d['posun']:                                                      # posuvné dveře: mušle z obou stran, hákový zámek, prstová mušle v hraně
        P = m[LE].reshape(-1, 3); a, b = P.min(0), P.max(0); kov = 'int_bronz'; y0 = a[1]; w = b[2] - a[2]; u = w - 62      # u roste k +z, tam se dveře přivírají
        for s, h in ((1, 0.), (-1, -(b[0] - a[0]))):
            r, t = musle(u, y0 + 1050, h, s); pridej(kov, r + rozeta(u, y0 + 925, h, s)); pridej('int_bronz_s', t); pridej(*(('int_bronz', olivka(u, y0 + 925, h, s)) if s > 0 else ('int_cerna', dirka(u, y0 + 925, h, s))))
        t = (a[0] - b[0]) / 2; pridej(kov, [BOX(w - .5, w + 1, y0 + 870, y0 + 1030, t - 10, t + 10)]); pridej('int_cerna', [BOX(w + .8, w + 1.3, y0 + 905, y0 + 945, t - 5, t + 5)])
        f = lambda T: np.stack([b[0] + T[..., 2], T[..., 1], a[2] + T[..., 0]], -1)[:, ::-1]
    else:
        c, oo = np.array(d['c']), np.array(d['o']); p = np.array(d['p']); ot = bool(d['t0'])
        P = m[LE].reshape(-1, 3)
        a_ = d['a'] if ot else 0.; x, z = P[:, 0] - p[0], P[:, 2] - p[1]; Q = np.stack([x * np.cos(a_) - z * np.sin(a_), x * np.sin(a_) + z * np.cos(a_)], 1)      # zpět do zavřené polohy
        u_, h_ = Q @ c, Q @ oo; w, h0, h1, y0 = u_.max(), h_.min(), h_.max(), P[:, 1].min(); us = u_.min()
        pantu = h1 if abs(h1) < abs(h0) else h0                          # líc, ve kterém leží osa závěsů
        V = np.concatenate([m[k] for k in stare]) if stare else None; yk = float(np.median(V[..., 1])) if V is not None else y0 + 1050
        sklo = LE == 'int_okno'; u = w - (43 if sklo else 62); kov = stare[0] if stare else 'int_bronz'; kov = 'int_cerna' if n == 'Vchodové dveře' else 'int_bronz' if kov == 'int_kov' else kov; vchod = kov == 'int_cerna' and not sklo
        for s, h in ((1, h1), (-1, h0)):                                # + = strana, kam se křídlo otevírá; u vchodů a dveří ven je to vnitřek
            if sklo and n in ('Balkonové dveře', 'Okno v koupelně'):
                if s > 0: pridej(kov, stit(u, yk - 20, h, s, 150, 30, 9) + klika(u, yk, h + 6, s, -1, False))
                elif n == 'Balkonové dveře': r, t = musle(u, yk, h, s, 30, 110); pridej(kov, r); pridej('int_bronz_s', t)
            elif sklo:                                                  # vchod a dveře na zahradu: úzký štít s vložkou
                k, zar = vlozka(u, yk - 92, h + s * 11, s); pridej(kov, stit(u, yk - 46, h, s, 245, 34, 11) + klika(u, yk, h + s * 8, s, -1, False)); pridej('int_kov', k); pridej('int_cerna' if kov != 'int_cerna' else 'int_antracit', zar)
            elif vchod:                                                 # vchod do bytu: bezpečnostní štít 90 mm s překrytím vložky a kukátko
                k, zar = vlozka(u, yk - 90, h + s * 13, s, 4); pridej(kov, stit(u, yk - 45, h, s) + klika(u, yk, h + s * 10, s, -1, False)); pridej('int_kov', k); pridej('int_antracit', zar); um = (us + w) / 2; pridej(kov, [rot([(7, 1), (8, 4), (13, 4), (15, 2), (15, 0)], 20, (um, y0 + 1520), h, s)]); pridej('int_sklo_c', [rot([(0, 2.4), (8, 2.2)], 16, (um, y0 + 1520), h, s)])
            else:
                pridej(kov, klika(u, yk, h, s, -1) + rozeta(u, yk - 72, h, s))
                if index in WC: pridej(kov, olivka(u, yk - 72, h, s)) if s > 0 else (pridej('int_kov', [rot([(0, 7.6), (7, 7.6), (7, 7)], 14, (u, yk - 72), h, s)]), pridej('int_cerna', [BOX(u - 5, u + 5, yk - 73, yk - 71, h + s * 7.6, h + s * 7.9)]))      # zvenku nouzové otevření mincí
                else: pridej('int_cerna', dirka(u, yk - 72, h, s)); s > 0 and pridej('int_kov' if kov == 'int_cerna' else kov, klic(u, yk - 72, h, s))
        t = (h0 + h1) / 2; pridej(kov, [BOX(w - .5, w + .9, yk - 175, yk + 60, t - 10, t + 10)]); pridej('int_kov', [BOX(w, w + 1.7, yk - 11, yk + 13, t - 6, t + 6), BOX(w, w + 1.5, yk - 108, yk - 78, t - 5, t + 5)])
        for v in ((230, 1060, 1740) if vchod or n == 'Vchodové dveře' else (230, 1740)): pridej(kov, [q * [1, 1, 1 if pantu == h1 else -1] + [us, y0, pantu] if pantu == h1 else (q * [1, 1, -1] + [us, y0, pantu])[:, ::-1] for q in pant(v)])
        if not sklo: pridej(kov, [BOX(w + 1.6, w + 6, yk - 165, yk + 50, t - 12, t + 12)], pev); pridej('int_cerna', [BOX(w + 1.4, w + 5, yk - 14, yk + 16, t - 7, t + 7), BOX(w + 1.4, w + 5, yk - 112, yk - 74, t - 7, t + 7)], pev)
        ruka = np.linalg.det(np.array([[c[0], 0, c[1]], [0, 1, 0], [oo[0], 0, oo[1]]])) < 0
        def sv(T, otevrene):
            q = T[..., 0:1] * c + T[..., 2:3] * oo; a = d['a'] if otevrene else 0.; x, z = q[..., 0], q[..., 1]; R = np.stack([p[0] + x * np.cos(a) + z * np.sin(a), T[..., 1], p[1] - x * np.sin(a) + z * np.cos(a)], -1); return R[:, ::-1] if ruka else R
        f = lambda T: sv(T, ot)
        for k, L in pev.items(): q = sv(np.concatenate(L), False); d['pevne'][k] = np.concatenate([d['pevne'][k], q]) if k in d['pevne'] else q
    for k in stare: del m[k]
    for k, L in o.items(): m[k] = f(np.concatenate(L))
    return True
