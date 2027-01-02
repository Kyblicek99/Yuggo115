"""Obložení spodní části zdí na společném schodišti (#392): deska s rámečky a římsou podél všech ramen a podest, omyvatelný matný nátěr.
Kreslí se na rozvinuté zdi: u běží po obvodu šachty po směru výstupu (schody.obvod), y je výška scény. Horní hrana je kolem metru nad stupni.
Rozvržení: každá boční zeď má nad rameny jediný sklon římsy a pod ní stejně velké stojaté obdélníky, které stoupají se schody (#404). Všechny rámečky mají jen vodorovné a svislé hrany, kolem okna jsou souměrné.
Materiál int_oblozeni přebarvuje v aplikaci schodiste.js. Deska je silná 14 mm, aby zakryla i plochy veřejného modelu, které stojí 5 mm před omítkou."""
import numpy as np
from shapely.geometry import Polygon, box
import schody as S
MAT = 'int_oblozeni'; H, TL = 1000., 14.; LAT, DOLE, NAHORE = 42., 148., 112.      # výška, síla desky; půl lišty mezi rámečky, rámeček nad hranami stupňů a pod horní hranou
VYS = 540.                                                            # výška obdélníků nad šikmými rameny
A, B = S.ZD - S.ZU, S.XR - S.XL
ROHY = (0., A, A + B, 2 * A + B, 2 * A + 2 * B)
RAM = [(0, 0), (9, 2), (13, 9), (9, 15), (11, 21), (4, 29), (0, 30)]               # profil rámečku: výška nad deskou, vzdálenost od kraje dovnitř
RIM = [(0, -46), (12, -44), (15, -30), (25, -20), (30, -6), (30, 8), (22, 14), (0, 14)]      # profil římsy: výška nad deskou, svisle od horní hrany
OKNA = [(A + S.XR - 1842, A + S.XR - 537, y0, y1) for y0, y1 in ((1000., 3152.), (4474., 6400.), (7494., 9600.))]
def bod(i, u, y, h, posun=0.):
    """bod na zdi i (jih, ulice, sever, dvůr), h = vzdálenost od zdi do šachty"""
    return [[S.XR - h, y, S.ZD - u], [S.XR - (u - A), y, S.ZU + posun + h], [S.XL + h, y, u - A - B + S.ZU], [S.XL + u - 2 * A - B, y, S.ZD - h]][i]
class Zed:
    def __init__(s): s.T = []
    def quad(s, a, b, c, d, n):
        q = np.array([a, b, c, d], float); m = np.cross(q[1] - q[0], q[2] - q[0])
        if np.abs(m).max() < 1e-6: m = np.cross(q[2] - q[0], q[3] - q[0])
        if m @ n < 0: q = q[::-1]
        s.T += [[q[0], q[1], q[2]], [q[0], q[2], q[3]]]
def odsad(P, d):
    """konvexní mnohoúhelník (proti směru hodin) posunutý dovnitř o d, rohy na pokos"""
    P = np.asarray(P, float); n = len(P); e = np.roll(P, -1, 0) - P; e /= np.linalg.norm(e, axis=1)[:, None]; N = np.stack([-e[:, 1], e[:, 0]], 1); R = []
    for i in range(n):
        a, b = N[i - 1], N[i]; k = 1 + a @ b; R.append(P[i] + (a + b) * d / k)
    return np.array(R)
def ccw(P):
    P = np.array(P, float); x, y = P.T; return P if (x * np.roll(y, -1) - y * np.roll(x, -1)).sum() > 0 else P[::-1]
def kresli(f, n, kraje, L, schody, okna=(), dno=S.SH, rimsa=True, pole=None):
    """f = převod na zeď, n = normála do šachty, kraje = zlomy u po zdi, L(u) = spojnice hran stupňů, schody = [(u0, u1, výška podlahy)], okna = otvory (u0, u1, y0, y1), pole = hotové pravoúhlé rámečky (u0, u1, y0, y1) místo dělení podle zlomů"""
    lo, hi = min(map(L, kraje)), max(map(L, kraje)) + H; okna = [o for o in okna if o[3] > lo and o[2] < hi]; Z = Zed(); u0, u1 = kraje[0], kraje[-1]; n = np.array(n, float); t3 = lambda p, h: f(p[0], p[1], h)
    U = sorted({*kraje, *[v for s in schody for v in s[:2] if u0 < v < u1], *[v for o in okna for v in o[:2] if u0 < v < u1], *[s[1] - dno for s in schody if u0 < s[1] - dno < u1]})
    def spodek(u): return max((y for a, b, y in schody if a - .5 <= u + dno and u - .5 <= b and (a - dno - .5 <= u <= b + .5)), default=None)
    def strop(u): y = L(u) + H; o = [q for q in okna if q[0] < u < q[1] and q[2] < y]; return min([y] + [q[2] for q in o])
    # deska po svislých pruzích: líc, horní hrana a svislé konce
    for a, b in zip(U[:-1], U[1:]):
        if b - a < .5: continue
        m = (a + b) / 2; d = spodek(m); k = strop(m) < L(m) + H - 1
        if d is None: continue
        d += dno; ta, tb = (strop(m), strop(m)) if k else (L(a) + H, L(b) + H)
        if min(ta, tb) <= d + 5: continue
        Z.quad(f(a, d, TL), f(b, d, TL), f(b, tb, TL), f(a, ta, TL), n); Z.quad(f(a, ta, 0), f(b, tb, 0), f(b, tb, TL), f(a, ta, TL), np.array([0, 1., 0]))
        for u, s_, t_ in ((a, -1, ta), (b, 1, tb)):
            if u in (u0, u1) or abs(L(u + s_) - L(u)) > 50 or any(abs(u - v) < .1 for o in okna for v in o[:2] if o[2] < L(u) + H): e = np.array(f(u + s_ * .01, 0, 0)) - np.array(f(u, 0, 0)); Z.quad(f(u, d, 0), f(u, d, TL), f(u, t_, TL), f(u, t_, 0), e / np.linalg.norm(e))
        if rimsa and not k:
            for (h0, v0), (h1, v1) in zip(RIM[:-1], RIM[1:]): Z.quad(f(a, ta + v0, TL + h0), f(b, tb + v0, TL + h0), f(b, tb + v1, TL + h1), f(a, ta + v1, TL + h1), n + [0, .6 if v0 > -10 else -.6, 0])
            for u, s_, t_ in ((a, -1, ta), (b, 1, tb)):
                if u in (u0, u1) or abs(L(u + s_) - L(u)) > 50 or any(abs(u - v) < .1 for o in okna for v in o[:2] if o[2] < L(u) + H):
                    e = np.array(f(u + s_ * .01, 0, 0)) - np.array(f(u, 0, 0)); e /= np.linalg.norm(e); c = f(u, t_ - 10, TL); q = [f(u, t_ + v, TL + h) for h, v in RIM]
                    for p, r in zip(q[:-1], q[1:]): w = np.array([c, p, r], float); Z.T.append(w if np.cross(w[1] - w[0], w[2] - w[0]) @ e > 0 else w[::-1])
    # rámečky: mezi zlomy stejně široké, jen s vodorovnými a svislými hranami a všude nad stupni
    Q = [[(p, c), (q, c), (q, d), (p, d)] for p, q, c, d in pole or ()]
    for a, b in zip(kraje[:-1], kraje[1:]) if pole is None else ():
        if b - a < 2 * LAT + 110: continue
        sikmo = abs(L(b) - L(a)) > 1; k = max(1, round((b - a) / (420 if sikmo else 500))); kr = [(a + (b - a) * i / k + LAT, a + (b - a) * (i + 1) / k - LAT) for i in range(k)]
        if sikmo:                                                     # šikmé rameno (#404): stojaté obdélníky jedné velikosti, stoupají spolu se schody; šikmá je jen římsa
            s_ = lambda p, q: (p + q) / 2; top = min(min(L(p), L(q)) - L(s_(p, q)) for p, q in kr) + H - NAHORE
            nad = max([y - L(s_(p, q)) for p, q in kr for c, d, y in schody if c - dno < q and d > p] + [-1e3]) + 90.; v = min(top - nad, VYS)
            Q += [[(p, L(s_(p, q)) + top - v), (q, L(s_(p, q)) + top - v), (q, L(s_(p, q)) + top), (p, L(s_(p, q)) + top)] for p, q in kr]
        else:
            nad = max([y - L(p) for p, q in kr for c, d, y in schody if c - dno < q and d > p] + [0.]); z = max(DOLE, nad + 90.); v = H - NAHORE - z
            Q += [[(p, L(p) + z), (q, L(p) + z), (q, L(p) + z + v), (p, L(p) + z + v)] for p, q in kr]
        print('obložení: pole', k, 'x', round((b - a) / k - 2 * LAT), 'výška', round(v), 'sklon', round(float(np.degrees(np.arctan2(L(b) - L(a), b - a))), 1))
    for P in Q:
        C = ccw(P); O = [odsad(C, d) for _, d in RAM]
        for (h0, _), (h1, _), c0, c1 in zip(RAM[:-1], RAM[1:], O[:-1], O[1:]):
            for j in range(len(C)): j1 = (j + 1) % len(C); Z.quad(t3(c0[j], TL + h0), t3(c0[j1], TL + h0), t3(c1[j1], TL + h1), t3(c1[j], TL + h1), n)
    return np.array(Z.T)
NORM = ([-1, 0, 0], [0, 0, 1], [1, 0, 0], [0, 0, -1])
def okenni(a, b, L, sch):
    """pravoúhlá pole na uliční stěně: po stranách okna stejné úzké rámečky, pod oknem dva pod křídly"""
    yo = [o for o in OKNA if o[2] < L(a) + H + 400 and o[3] > L(a) + H][0]; dno = lambda p, q: max(y for c, d, y in sch if c - S.SH < q and d > p); w = 240.; R = []; kus = [(c + d) / 2 for c, d in ((a, yo[0]), (yo[1], b)) if d - c > w + 40 and c >= a - 1]
    if yo[2] > L(a) + H and yo[0] > a: m = (yo[0] + yo[1]) / 2; kr = [(kus[0] - w / 2, kus[0] + w / 2), (yo[0] + LAT, m - LAT), (m + LAT, yo[1] - LAT), (kus[1] - w / 2, kus[1] + w / 2)]; d = max(dno(*k) for k in kr[:3]) + 110; v = L(a) + H - NAHORE - d; return [(*k, L(k[0]) + H - NAHORE - v, L(k[0]) + H - NAHORE) for k in kr]      # podesta: všechna čtyři pole stejně velká
    return [(c - w / 2, c + w / 2, dno(c - w / 2, c + w / 2) + DOLE, L(c) + H - NAHORE) for c in kus]
def trasa(nosy, zac, kon, y0, y1, body, posun=0., roh3=True):
    """jedno rameno: nosy = [(u, y)] hrany stupňů, zac a kon = začátek a konec i s podestami, y0 a y1 = výšky podest, body = [(u, y)] lomená čára, metr nad ní je horní hrana"""
    N = np.array(nosy); K, V = np.array(body, float).T; L = lambda u: float(np.interp(u, K, V)); sch = [(zac, N[0, 0], y0)] + [(a, b, y) for (a, y), (b, _) in zip(N[:-1], N[1:])] + [(N[-1, 0], kon, y1)]; T = []; rohy = ROHY if roh3 else (*ROHY[:3], kon)
    od = [round(float(L(u) + H - y)) for u, y in N]; print('obložení: výška nad hranami stupňů', min(od), max(od))
    for i in range(len(rohy) - 1):
        a, b = max(zac, rohy[i]), min(kon, rohy[i + 1])
        if b - a < 30: continue
        s = posun if i == 1 else 0.; ss = [s_ for s_ in sch if s_[1] > a - .5 and s_[0] < b + .5]; T.append(kresli(lambda u, y, h, i=i, s=s: bod(i, u, y, h, s), NORM[i], [a, *[k for k in K if a < k < b], b], L, ss, OKNA if i == 1 else (), pole=okenni(a, b, L, ss) if i == 1 else None))
    return np.concatenate(T)
def vse():
    O = lambda R: [(S.obvod(o, S.ZD), y) for o, y in R]; F = S.RAMENA; T = []; o0, o1 = OKNA[0][:2]; R1, R2, R3, R4 = ROHY[1:]
    dv = S.ZD - 2192.                                                     # zárubně bytů končí u z = 2205
    # vchod a rameno do 1. NP, vlevo i vpravo od vchodových dveří
    N = O(F[0]); T.append(trasa(N, o1, R4, 1052.5, 2400., [(o1, 1052.5), (N[0][0] - 260., 1052.5), (R3, 2400.), (R4, 2400.)]))
    # do 2. NP: podesta u okna má římsu po celé stěně těsně pod parapetem
    n0, n1 = O(F[1]), O(F[2]); p = n0[-1][1]; v3 = max(y for v, y in n1 if v - S.SH < R2)      # za oknem jsou už kosé stupně, tam římsa začíná o dva stupně výš
    sk = (p - n0[0][1]) / (n0[-1][0] - n0[0][0]); T.append(trasa(n0 + n1, dv, R4, 2400., 5500., [(dv, p - sk * (n0[-1][0] - dv)), (n0[-1][0], p), (o1, p), (o1 + .2, v3), (R2, v3), (R3, 5500.), (R4, 5500.)]))
    # do 3. NP: kolem okna jsou kosé stupně, pole po jeho stranách jsou stejná a stojí o tři stupně výš
    N = O(F[3]); po = lambda u: max(y for v, y in N if v - S.SH < u); a, b = po(o0 - LAT), po(R2 - 90.); kon = A + B + 3176.; T.append(trasa(N, dv, kon, 5500., S.N3, [(dv, N[0][1]), (R1, a), (o0, a), (o1, b), (R2, b), (N[-1][0], S.N3), (kon, S.N3)], 35., False))
    # zeď vpravo od vchodu a podél schodů do sklepa, od ulice dolů; u tu běží opačně, od dveří do sklepa k ulici
    sk = [(S.ZD - (S.ZT + 248.5 * k), 1052.5 - 210 * k) for k in range(5)]; L = lambda u: float(np.interp(u, [S.ZD - 2150., S.ZD - S.ZT, A], [1052.5 - 210 * (2150. - S.ZT) / 248.5, 1052.5, 1052.5])); st = [(S.ZD - 2150., sk[4][0], 2.5)] + [(sk[k][0], sk[k - 1][0], 1052.5 - 210 * k) for k in (4, 3, 2, 1)] + [(sk[0][0], A, 1052.5)]
    T.append(kresli(lambda u, y, h: [S.XR - h, y, S.ZD - u], NORM[0], [S.ZD - 2150., S.ZD - S.ZT, A], L, st)); T.append(kresli(lambda u, y, h: [S.XR - (u - A), y, S.ZU + h], NORM[1], [A, A + S.XR - 1842.], L, [(A - 1, A + 400, 1052.5)], pole=[(A + (S.XR - 1842.) / 2 - 120., A + (S.XR - 1842.) / 2 + 120., 1052.5 + DOLE, 1052.5 + H - NAHORE)]))
    # zeď vpravo od posledních stupňů do 3. NP
    X = 1115.; V = [(S.Z3 - 330., S.N3 - 174. * 330 / 250), (S.Z3, S.N3), (3176., S.N3)]; L = lambda u: float(np.interp(u, *zip(*V)))
    T.append(kresli(lambda u, y, h: [X - h, y, u], [-1, 0, 0], [v[0] for v in V], L, [(S.Z3 - 330., S.Z3 - 250., S.N3 - 348.), (S.Z3 - 250., S.Z3, S.N3 - 174.), (S.Z3, 3176., S.N3)])); T = np.concatenate(T); print('obložení schodiště', len(T)); S.add(MAT, T); return T
