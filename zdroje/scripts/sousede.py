"""Sousední domy č. 111, 113 a 117: průčelí do ulice podle fotek a Street View (jen jako předloha, žádný snímek se nepoužívá).

Rozměry jsou odečtené z fotek, kamery fotek jsou dopočítané podle průčelí domu č. 115 (pasport); přesnost asi ± 10 cm.
s = x scény (m), y = výška (m, podlaha sklepa č. 115 = 0), d = vzdálenost od líce stěny do ulice (záporná dovnitř).
Volá build_v4.py: otvory() vyřízne okna a dveře ze stěny, prucelí() doplní detaily. Omítka jde do stejného materiálu jako stěna."""
import numpy as np, shapely
from shapely.geometry import Polygon, box
L = lambda r, g, b: tuple(np.where((c := np.array([r, g, b]) / 255) <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4).round(4))          # sRGB -> lineární
O = lambda r, g, b: tuple(round((v / 255) ** 1.45, 4) for v in (r, g, b))                                                                      # omítka: textura stěn v aplikaci barvu ještě ztmaví
KREM, CIHL, SEDA, HNEDA = O(232, 211, 163), O(190, 122, 90), O(160, 155, 137), O(150, 136, 117)
BARVA = {"113": KREM, "117": SEDA, "111": HNEDA}
SKLEP = .95
# okna a dveře: (s0, s1, y0, y1)
D113 = dict(dvere=(9.8, 10.8, 2.02, 4.0), vysoke=(9.9, 10.6, 5.25, 7.5), horni=(11.2, 11.54, 7.0, 7.52), dolni=(11.3, 11.63, 3.5, 4.0), loznice=(13.4, 15.35, 6.16, 7.72), garaz=(13.95, 16.1, -.14, 1.75), sklep=(11.75, 12.3, 1.0, 1.42))
D117 = dict(dvere=(-1.55, -.3, 2.05, 4.4), horni=(-1.95, -.8, 7.05, 7.72), velke2=(-5.7, -3.15, 6.32, 7.72), velke1=(-5.7, -3.15, 3.08, 4.45)); PURUZ = (-2.14, 4.12, .17)
V111 = [(a, b, c, d) for a, b in ((17.55, 19.3), (22.7, 24.5)) for c, d in ((2.6, 4.3), (5.84, 7.54))]; M111 = (20.5, 21.2, 3.58, 4.33); S111 = [(17.9, 19.0, .98, 1.4), (22.9, 24.0, .98, 1.4)]
V111P = (26.62, 28.6, 1.86, 4.35)                                                  # kryté závětří se vchodem pod terasou

class Dum:
    def __init__(s, jm, o, t, n, g):
        s.jm, s.o, s.t, s.n, s.g, s.om = jm, o, t, n, g, []                         # om: omítnuté plochy (trojúhelníky, barva)
    def bod(s, a, y, d): return s.o + s.t * a + s.n * d + np.array([0, y, 0.])
    def b(s, m, a, b, y0, y1, d0, d1): s.g["dadd"](m, s.g["obox"](s.o, s.t, s.n, a, b, y0, y1, d0, d1))
    def barva(s, c): return s.g["col_mat"](c)
    def tyc(s, m, A, B, r=.02, k=8): s.g["dadd"](m, s.g["cyl"](s.bod(*A), s.bod(*B), r, k))
    def ctv(s, c, *R):                                                            # čtyřúhelník z bodů (s, y, d), oboustranný
        P = np.array([s.bod(*p) for p in R]); T = P[[[0, 1, 2], [0, 2, 3]]]; s.om.append((T, c)); s.om.append((T[:, ::-1], c))
    def deska(s, c, poly, d):                                                     # svislá omítnutá deska v rovině d
        T = np.array([[s.bod(x, y, d) for x, y in tr.exterior.coords[:3]] for tr in trojuhelniky(poly)]); s.om.append((T, c)); s.om.append((T[:, ::-1], c))
    def osteni(s, c, a, b, y0, y1, d0, hl):
        for p, q in (((a, y0), (a, y1)), ((b, y0), (b, y1)), ((a, y0), (b, y0)), ((a, y1), (b, y1))): s.ctv(c, (*p, d0), (*q, d0), (*q, d0 - hl), (*p, d0 - hl))
    def okno(s, o4, c, dily, d=0, hl=.14, ram=None, pric=0, parapet=None, zavoj=None, vypln=None, sparka=.05):
        """okno zapuštěné o hl za líc d; dily = poměrné šířky křídel, pric = výška nadsvětlíku, vypln = indexy žaluziových dílů"""
        a, b, y0, y1 = o4; ram = ram or "okno_ram"; B = s.b; D = d - hl; F = .05
        s.osteni(c, a, b, y0, y1, d, hl + .14)
        B("okno_interier", a, b, y0, y1, D - .14, D - .13)
        for x0, x1, v0, v1 in ((a, a + F, y0, y1), (b - F, b, y0, y1), (a, b, y0, y0 + F), (a, b, y1 - F, y1)): B(ram, x0, x1, v0, v1, D - .07, D)
        k = np.r_[0, np.cumsum(dily)] / sum(dily) * (b - a - 2 * F) + a + F; z = np.random.default_rng(int(abs(a) * 100 + y0 * 10))
        rada = [(y0 + F, y1 - F)] if not pric else [(y0 + F, y1 - F - pric - sparka / 2), (y1 - F - pric + sparka / 2, y1 - F)]
        if pric: B(ram, a + F, b - F, rada[0][1], rada[1][0], D - .07, D)
        for i in range(len(dily)):
            p, q = k[i], k[i + 1]
            if i: B(ram, p - sparka / 2, p + sparka / 2, y0 + F, y1 - F, D - .07, D)
            p += sparka / 2 * (i > 0); q -= sparka / 2 * (i < len(dily) - 1)
            if vypln and i in vypln:
                B("ram_zeleny", p, q, y0 + F, y1 - F, D - .06, D - .03)
                for v in np.arange(y0 + F + .03, y1 - F - .03, .055): B("ram_zeleny", p + .01, q - .01, v, v + .03, D - .03, D - .008)
                continue
            for v0, v1 in rada:
                for x0, x1, w0, w1 in ((p, p + .04, v0, v1), (q - .04, q, v0, v1), (p, q, v0, v0 + .04), (p, q, v1 - .04, v1)): B(ram, x0, x1, w0, w1, D - .055, D + .008)
                B("okno_sklo", p + .03, q - .03, v0 + .03, v1 - .03, D - .03, D - .026)
            B("okno_klika", p + .012, p + .028, (y0 + y1) / 2 - .05, (y0 + y1) / 2 + .03, D + .008, D + .03)
            if (zavoj if zavoj is not None else z.random() < .6):
                for m, x in enumerate(np.arange(p + .03, q - .05, .06)): B("okno_zaclona", x, x + .06, y0 + F, y1 - F, D - .1 - .008 * (m % 2), D - .097 - .008 * (m % 2))
        if parapet: B(parapet, a - .04, b + .04, y0 - .03, y0 + .002, D, d + .05); B(parapet, a - .04, b + .04, y0 - .05, y0 - .03, d + .035, d + .05)
    def cislo(s, txt, a, y, h, m, d=.012):                                        # číslo domu, a = levý okraj při pohledu z ulice (větší s)
        w = h * .5; e = h * .13; SEG = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abcdg", "4": "fgbc", "5": "afgcd", "6": "acdefg", "7": "abc", "8": "abcdefg", "9": "abcdfg"}
        for z in txt:
            for q in SEG[z]:
                x0, x1, v0, v1 = dict(a=(0, w, h - e, h), b=(w - e, w, h / 2, h), c=(w - e, w, 0, h / 2), d=(0, w, 0, e), e=(0, e, 0, h / 2), f=(0, e, h / 2, h), g=(0, w, h / 2 - e / 2, h / 2 + e / 2))[q]
                s.b(m, a - x1, a - x0, y + v0, y + v1, .0, d)
            a -= w * (1.35 if z != "1" else 1.3)
    def kamen(s, a, b, y0, y1, diry, k, d=.07):                                   # lomový kámen kolem otvorů
        for i, (x0, x1, v0, v1) in enumerate(obdelniky(a, b, y0, y1, diry)): s.g["stone_wall"](s.o, s.t, s.n, x0, x1, v0, v1, d, k + i)

def obdelniky(a, b, y0, y1, diry):
    R = [(a, b, y0, y1)]
    for p, q, v0, v1 in diry:
        N = []
        for r in R:
            if p >= r[1] or q <= r[0] or v0 >= r[3] or v1 <= r[2]: N.append(r); continue
            N += [(r[0], p, r[2], r[3]), (q, r[1], r[2], r[3]), (max(p, r[0]), min(q, r[1]), r[2], v0), (max(p, r[0]), min(q, r[1]), v1, r[3])]
        R = [r for r in N if r[1] - r[0] > .04 and r[3] - r[2] > .04]
    return R
def trojuhelniky(g): return [t for h in getattr(g, "geoms", [g]) if h.area > 1e-6 for t in shapely.constrained_delaunay_triangles(h).geoms]
def _diry(jm):
    O = lambda *q: [box(a, c, b, d) for a, b, c, d in q]
    if jm == "113": return O(*D113.values())
    if jm == "117": return O(*D117.values()) + [Polygon([(PURUZ[0] + PURUZ[2] * np.cos(f), PURUZ[1] + PURUZ[2] * np.sin(f)) for f in np.linspace(0, 2 * np.pi, 28, False)])]
    return O(*V111, M111, *S111) if jm == "111" else O(V111P)
def otvory(jm, T, o, t, n, diry=None):
    """stěna (k,3,3) bez otvorů -> trojúhelníky s otvory; o leží v rovině stěny"""
    P = [Polygon(np.c_[q @ t, q[:, 1]]) for q in T]; g = shapely.union_all([p.buffer(1e-4, join_style=2) for p in P if p.area > 1e-5])
    X = lambda x: (x - o[0]) / t[0]
    for q in (_diry(jm) if diry is None else [box(min(X(a), X(b)), c, max(X(a), X(b)), d) for a, b, c, d in diry]): g = g.difference(q)
    R = np.array([[o + t * x + np.array([0, y, 0]) for x, y in tr.exterior.coords[:3]] for tr in trojuhelniky(g)])
    z = np.cross(R[:, 1] - R[:, 0], R[:, 2] - R[:, 0]) @ n < 0; R[z] = R[z][:, ::-1]; return R

# ---------------------------------------------------------------- č. 113
def okap(D, m, a, b, eave, de, pod, x, r=.045):                                     # podhled přesahu, žlab na hraně střechy, svod
    D.ctv(pod, (a, eave - .06, 0), (b, eave - .06, 0), (b, eave - .03, de), (a, eave - .03, de)); D.b(m, a, b, eave - .1, eave + .02, de - .03, de + .1)
    D.tyc(m, (x, eave - .06, de + .03), (x, eave - .5, .08), r); D.tyc(m, (x, eave - .5, .08), (x, G0[0], .08), r)
G0 = [0.]
def d113(D, G, xa, xb, eave, mesh, de):
    G0[0] = G + .5
    b, K, C = D.b, KREM, CIHL; GR = G - SKLEP; q = D113; tm = D.barva(L(58, 52, 47)); nerez = "lampa"
    D.kamen(10.78, xb - .01, G - .3, 1.9, [(q["garaz"][0] - .08, q["garaz"][1] + .08, GR - 1, q["garaz"][3] + .08), q["sklep"]], 113); D.kamen(13.3, xb - .01, GR, G - .3, [(q["garaz"][0] - .08, q["garaz"][1] + .08, GR - 1, 9)], 160); D.kamen(xa + .02, 9.2, G - .3, 1.9, [], 180)
    # garáž: dřevěná sekční vrata zapuštěná v betonovém rámu
    a, c, y0, y1 = q["garaz"]; dr = D.barva(L(112, 62, 38)); D.osteni(L(150, 146, 138), a, c, y0, y1, 0, .3); b("sokl", a - .08, a, y0, y1 + .08, 0, .08); b("sokl", c, c + .08, y0, y1 + .08, 0, .08); b("sokl", a, c, y1, y1 + .08, 0, .08)
    b(dr, a, c, y0, y1, -.3, -.27); h = (y1 - y0) / 4
    for k in range(4): b(dr, a + .02, c - .02, y0 + h * k + .012, y0 + h * (k + 1) - .006, -.27, -.255)
    for k in range(4):
        for m in range(1, 3): b(D.barva(L(90, 48, 30)), a + .02, c - .02, y0 + h * (k + m / 3), y0 + h * (k + m / 3) + .008, -.256, -.252)
    # okénko do sklepa s mříží a římsou
    a, c, y0, y1 = q["sklep"]; D.osteni(L(120, 112, 100), a, c, y0, y1, .05, .25); b("okno_interier", a, c, y0, y1, -.2, -.19)
    for x in np.arange(a + .07, c - .03, .1): D.tyc(tm, (x, y0, -.05), (x, y1, -.05), .009, 6)
    b("tvarnice", a - .12, c + .12, y0 - .07, y0, 0, .13)
    # cihlový arkýř s trojdílným oknem, plech nahoře a nízké hnědé zábradlí
    A0, A1, V0, V1, H = 12.45, 16.5, 1.95, 6.1, .32; w = (13.1, 15.85, 3.08, 4.44)
    D.deska(C, box(A0, V0, A1, V1).difference(box(w[0], w[2], w[1], w[3])), H); D.okno(w, C, (1, 1, 1), d=H, hl=.1, parapet=tm, sparka=.11, zavoj=True)
    for x in (A0, A1): D.ctv(C, (x, V0, 0), (x, V1, 0), (x, V1, H), (x, V0, H))
    D.ctv(C, (A0, V0, 0), (A1, V0, 0), (A1, V0, H), (A0, V0, H)); b(tm, A0 - .03, A1 + .03, V1, V1 + .025, 0, H + .04); b(tm, A0 - .03, A1 + .03, V1 - .04, V1, H + .025, H + .04)
    for x0, x1, d0, d1 in ((12.55, 16.15, H - .05, H - .05), (12.55, 12.55, 0, H - .05), (16.15, 16.15, 0, H - .05)): D.tyc(tm, (x0, V1 + .2, d0), (x1, V1 + .2, d1), .016)
    for x in (12.55, 13.75, 14.95, 16.15): D.tyc(tm, (x, V1, H - .05), (x, V1 + .2, H - .05), .01, 6)
    D.okno(q["loznice"], K, (1.45, 1), hl=.12, sparka=.1, zavoj=False)
    D.okno(q["vysoke"], K, (1,), hl=.14, pric=1.08, parapet=tm, sparka=.07, zavoj=False)
    for k in ("horni", "dolni"): D.okno(q[k], K, (1,), hl=.14, parapet=tm, zavoj=False)
    # vchod: dubové dveře s obloukem skel, stříška se svítidlem, číslo domu
    a, c, y0, y1 = q["dvere"]; du, du2 = D.barva(L(150, 84, 38)), D.barva(L(112, 58, 26)); D.osteni(K, a, c, y0, y1, 0, .28); b("okno_interier", a, c, y0, y1, -.3, -.28); b(du2, a, c, y0, y1, -.28, -.22)
    for p, r, v0, v1 in ((a, a + .05, y0, y1), (c - .05, c, y0, y1), (a, c, y1 - .05, y1)): b(du, p, r, v0, v1, -.26, -.18)
    for k in range(5):
        v0 = y0 + .1 + k * .355; f = .13 * np.cos((k - 2) / 2 * 1.25); x = c - .28 - f
        b(du, a + .09, x - .12, v0, v0 + .33, -.22, -.205); b(du, x + .1, c - .08, v0, v0 + .33, -.22, -.205)
        if k: b("lampa", x - .1, x + .08, v0 - .02, v0 + .2, -.22, -.208); b("okno_sklo", x - .085, x + .065, v0 - .005, v0 + .185, -.208, -.2)
    b("okno_klika", a + .1, a + .13, y0 + .92, y0 + 1.16, -.205, -.17); b("okno_klika", a + .1, a + .22, y0 + 1.06, y0 + 1.08, -.17, -.155); b("schody", a, c, y0 - .03, y0, -.22, .02)
    P = [(8.72, 4.2), (11.95, 4.2), (11.95, 4.4), (8.72, 4.4)]
    for i in range(4): D.ctv(K, (*P[i], 0), (*P[(i + 1) % 4], 0), (*P[(i + 1) % 4], .62), (*P[i], .62))
    D.ctv(K, *[(*p, .62) for p in P]); b(tm, 8.7, 11.97, 4.4, 4.425, 0, .66); b(tm, 8.7, 11.97, 4.37, 4.4, .64, .66)
    b(tm, 10.0, 10.3, 4.1, 4.2, .2, .32); b("okno_zaclona", 10.02, 10.28, 4.085, 4.1, .21, .31); D.cislo("113", 11.18, 3.68, .15, tm)
    b(D.barva(L(70, 42, 30)), 9.68, 9.72, 3.2, 3.3, 0, .02)                       # zvonek
    # tmavé kamenné schody s nerezovým zábradlím
    YD = G + .55; ka, sv = D.barva(L(92, 88, 82)), D.barva(L(176, 172, 162)); n = 4; r = (2.02 - YD) / n
    for k in range(n):
        d1 = .42 + .3 * k; y = 2.02 - r * k; b(ka, 9.2, 10.72, YD - .1, y - .035, 0, d1 - .03); b(D.barva(L(112, 108, 101)), 9.18, 10.74, y - .035, y - .001, 0, d1)
        b(sv, 10.74, 10.78, y - r, y + .03, 0 if not k else d1 - .3, d1 + .02)
    for x in (9.24, 10.69):
        for h in (.95, .62, .3): D.tyc(nerez, (x, 2.02 + h, .3), (x, YD + h, 1.5), .021 if h > .9 else .012)
        D.tyc(nerez, (x, 2.97, .02), (x, 2.97, .3), .021)
        for d, y in ((.05, 2.02), (.3, 2.02), (1.5, YD)): D.tyc(nerez, (x, y - .05, d), (x, y + .95, d), .018)
    # okap, svod, vikýř
    okap(D, "zlab_tmavy", xa, xb, eave, de, K, xa + .13)
    roof = D.g["roof_at"]; x0, x1, df = xa + .05, 13.2, de - .48; zz = lambda d: float(D.bod((x0 + x1) / 2, 0, d)[2])
    rf = roof(mesh, (x0 + x1) / 2, zz(df)); yb = min(rf[0] if rf else eave + .3, eave + .6) - .08; yt, yk = 10.6, 11.0; W = [(8.95, 10.72, 9.45, 10.07), (11.2, 12.95, 9.45, 10.07)]
    dk = next((d for d in -np.arange(.5, 6, .1) if (roof(mesh, (x0 + x1) / 2, zz(d)) or [99])[0] > yk), -6)
    f = box(x0, yb, x1, yt)
    for w in W: f = f.difference(box(w[0], w[2], w[1], w[3]))
    D.deska(C, f, df)
    for w in W: D.okno(w, C, (1.95, 1), d=df, hl=.1, parapet=tm, sparka=.1, zavoj=False)
    for x in (x0, x1): D.ctv(C, (x, yb, df), (x, yt, df), (x, yk, dk), (x, yb, dk))
    D.ctv(C, (x0 - .1, yt, df), (x1 + .1, yt, df), (x1 + .1, yt + .05, df + .32), (x0 - .1, yt + .05, df + .32))                   # omítnutý podhled přesahu
    Z = np.array([D.bod(x, y + e, d) for e in (0, .1) for x, y, d in ((x0 - .12, yt + .05, df + .36), (x1 + .12, yt + .05, df + .36), (x1 + .12, yk + .05, dk), (x0 - .12, yk + .05, dk))])
    D.g["dadd"]("zlab_tmavy", (Z, np.array([[0, 1, 2], [0, 2, 3], [4, 6, 5], [4, 7, 6], [0, 4, 5], [0, 5, 1], [1, 5, 6], [1, 6, 2], [2, 6, 7], [2, 7, 3], [3, 7, 4], [3, 4, 0]])))
    b("zlab_tmavy", x0 - .12, x1 + .12, yt + .02, yt + .15, df + .36, df + .46)
    D.tyc("zlab_tmavy", (x0 + .12, yt + .03, df + .4), (x0 + .1, yt - .35, df + .06), .04); D.tyc("zlab_tmavy", (x0 + .1, yt - .35, df + .06), (x0 + .1, yb, df + .06), .04)

# ---------------------------------------------------------------- č. 117
def d117(D, G, xa, xb, eave, dfront, de):
    G0[0] = G - .6
    b, K, Z = D.b, SEDA, "ram_zeleny"; q = D117; be, hn = D.barva(L(128, 126, 118)), D.barva(L(104, 70, 46)); sed = D.barva(L(112, 102, 90))
    for k in ("velke1", "velke2"): D.okno(q[k], K, (1, 1, .42, 1, 1), hl=.15, parapet=Z, vypln=(2,), zavoj=True); a, c, y0, y1 = q[k]; b(Z, a, c, y1 - .03, y1, -.13, -.02)
    a, c, y0, y1 = q["horni"]; D.okno(q["horni"], K, (1, 1), hl=.15, parapet=Z, zavoj=True); b(Z, a, c, y1 - .03, y1, -.13, -.02)
    # hluboký vchod: hnědé dveře se svislým sklem, zelená zárubeň
    a, c, y0, y1 = q["dvere"]; D.osteni(L(126, 116, 102), a, c, y0, y1, 0, .36); b("okno_interier", a, c, y0, y1, -.36, -.35); b(hn, a + .13, c - .04, y0, y1 - .06, -.35, -.29)
    b(Z, a, a + .07, y0, y1, -.35, -.2); b(Z, a + .07, a + .13, y0, y1 - .06, -.35, -.25); b(Z, c - .04, c, y0, y1, -.35, -.27); b(Z, a, c, y1 - .06, y1, -.35, -.25)
    x = (a + c) / 2 + .1; b(D.barva(L(196, 190, 168)), x - .05, x + .05, y0 + 1.0, y0 + 1.95, -.29, -.282)
    for v in np.arange(y0 + 1.02, y0 + 1.93, .05): b("okno_sklo", x - .04, x + .04, v, v + .035, -.282, -.276)
    b("okno_klika", a + .2, a + .23, y0 + 1.0, y0 + 1.2, -.29, -.27); b("okno_klika", a + .2, a + .31, y0 + 1.1, y0 + 1.12, -.26, -.25); b(D.barva(L(70, 110, 130)), c - .12, c - .05, y0 + .95, y0 + 1.25, -.29, -.24); b("schody", a, c, y0 - .03, y0, -.3, .02)
    # stříška: tenká šikmá deska s měděným okrajem
    s0, s1 = -2.58, xb - .04; V = np.array([D.bod(*p) for p in [(x, y, d) for x in (s0, s1) for y, d in ((4.5, 0), (4.72, 0), (4.66, .78), (4.6, .78))]]); D.g["dadd"](sed, (V, np.array([[0, 1, 2], [0, 2, 3], [4, 6, 5], [4, 7, 6], [0, 4, 5], [0, 5, 1], [1, 5, 6], [1, 6, 2], [2, 6, 7], [2, 7, 3], [3, 7, 4], [3, 4, 0]])))
    V = np.array([D.bod(*p) for p in ((s0 - .02, 4.735, 0), (s1, 4.735, 0), (s1, 4.675, .81), (s0 - .02, 4.675, .81))]); D.g["dadd"]("med", (V, np.array([[0, 1, 2], [0, 2, 3], [0, 2, 1], [0, 3, 2]]))); b("med", s0 - .02, s1, 4.645, 4.675, .795, .81); D.tyc("med", (s0, 4.73, 0), (s0, 4.67, .8), .014)
    # kulaté okénko, čísla, elektroměr
    x, y, r = PURUZ; f = np.linspace(0, 2 * np.pi, 29)
    for i in range(28): p, w = [(x + r * np.cos(h), y + r * np.sin(h)) for h in f[i:i + 2]]; D.ctv(K, (*p, 0), (*w, 0), (*w, -.2), (*p, -.2)); D.tyc(Z, (*p, -.08), (*w, -.08), .016, 6)
    D.g["dadd"]("okno_interier", D.g["cyl"](D.bod(x, y, -.2), D.bod(x, y, -.19), r, 28)); D.g["dadd"]("okno_sklo", D.g["cyl"](D.bod(x, y, -.1), D.bod(x, y, -.096), r - .01, 28))
    bi, ce = D.barva(L(226, 222, 206)), D.barva(L(40, 38, 36))
    b(bi, -1.9, -1.7, 4.3, 4.44, 0, .01); D.cislo("117", -1.725, 4.335, .075, ce, .014); b(ce, -2.45, -2.24, 4.3, 4.44, 0, .01); D.cislo("673", -2.262, 4.335, .075, bi, .014)
    b(D.barva(L(96, 118, 128)), -2.43, -2.03, 2.28, 2.87, 0, .04); b(D.barva(L(84, 106, 116)), -2.41, -2.05, 2.3, 2.85, .04, .05); b(be, xa, xb, G - .3, G + .3, 0, .03)
    # betonové schody rovně k brance, zelenomodré zábradlí na jedné straně
    n = 6; r = (q["dvere"][2] - G) / n; X0, X1 = -1.72, xb - .06
    for k in range(n): y = q["dvere"][2] - r * k; b(be, X0, X1, G - .1, y - .04, 0, .5 + .29 * k); b(D.barva(L(146, 143, 134)), X0 - .01, X1, y - .04, y - (.001 if k else .002), 0, .52 + .29 * k)
    tz = D.barva(L(92, 146, 142)); A, B_ = (X0 - .04, 2.05, .5), (X0 - .04, G + .02, .5 + .29 * 6)
    for h in (.92, .18): D.tyc(tz, (A[0], A[1] + h, 0), (A[0], A[1] + h, A[2]), .018); D.tyc(tz, (A[0], A[1] + h, A[2]), (B_[0], B_[1] + h, B_[2]), .018)
    for p in (A, B_): D.tyc(tz, (p[0], p[1] - .1, p[2]), (p[0], p[1] + .92, p[2]), .018)
    okap(D, "med", xa, xb, eave, de, L(140, 134, 120), xa + .15)
    # nízká betonová zeď, pletivo a branka (dole plná)
    F0, F1 = dfront - .3, dfront - .1; g0, g1 = -1.45, -.28
    for p, w in ((-4.75, g0 - .06), (g1 + .06, xb + .1)):
        b(be, p, w, G - .2, G + .5, F0, F1); b("plot_pletivo", p, w, G + .5, G + 1.35, F1 - .12, F1 - .1); b(Z, p, w, G + 1.33, G + 1.36, F1 - .125, F1 - .095)
        for x in np.r_[np.arange(p + .03, w - .3, 1.9), w - .03]: b(Z, x - .025, x + .025, G + .4, G + 1.38, F1 - .135, F1 - .085)
    for x in (g0 - .05, g1 + .05): b(Z, x - .04, x + .04, G, G + 1.45, F1 - .15, F1 - .07)
    ze = D.barva(L(132, 160, 132)); b(ze, g0, g1, G + .05, G + .48, F1 - .125, F1 - .1); b("plot_pletivo", g0, g1, G + .48, G + 1.33, F1 - .115, F1 - .105)
    for x0, x1, v0, v1 in ((g0, g1, G + 1.3, G + 1.35), (g0, g1, G + .46, G + .5), (g0, g0 + .04, G + .05, G + 1.35), (g1 - .04, g1, G + .05, G + 1.35)): b(Z, x0, x1, v0, v1, F1 - .13, F1 - .09)
    b(ze, g0 + .03, g0 + .17, G + .78, G + 1.05, F1 - .1, F1 - .06); b("lampa", g0 + .05, g0 + .17, G + .95, G + .97, F1 - .06, F1 - .03)

# ---------------------------------------------------------------- č. 111
def d111(D, G, xa, xb, eave, dfront, zem, de):
    G0[0] = G - .1
    b, K = D.b, HNEDA; br = D.barva(L(92, 88, 82)); zi = D.barva(L(158, 164, 168)); ce = D.barva(L(34, 33, 32)); P = 1.75
    for w in V111: D.okno(w, K, (1, 1, 1), hl=.16, pric=.48, parapet=br)
    D.okno(M111, K, (1, 1), hl=.16, pric=0, parapet=br)
    D.kamen(xa + .01, xb, G - .3, P, S111, 1110, .06); b(D.barva(L(120, 110, 96)), xa, xb + .03, P, P + .05, 0, .09)
    for w in S111:
        D.osteni(L(110, 102, 92), *w, .05, .22); b("okno_interier", *w, -.17, -.16); m = D.barva(L(60, 84, 66)) if w[0] < 19 else ce
        for x in np.arange(w[0] + .06, w[1] - .02, .09): D.tyc(m, (x, w[2], -.03), (x, w[3], -.03), .008, 6)
    b(D.barva(L(206, 206, 200)), 21.05, 21.45, 1.05, 1.68, .06, .1)                # elektroměr v soklu
    bi = D.barva(L(226, 222, 206)); b(ce, 25.35, 25.65, 3.24, 3.44, 0, .012); D.cislo("666", 25.615, 3.29, .1, bi, .016); b(bi, 25.35, 25.65, 3.0, 3.2, 0, .012); D.cislo("111", 25.59, 3.05, .1, ce, .016)
    okap(D, zi, xa, xb + .05, eave, de, L(120, 110, 96), xb - .12, .05)
    # plot: kamenná zídka, bílé šikmé tyče, dvojité sloupky; vlevo dvoukřídlá vrata s plným spodkem
    wh = D.barva(L(206, 208, 204)); d0 = dfront - .22
    def pole(s0, s1, y0, y1):
        for v in (y0 + .04, y1 - .04): b(wh, s0, s1, v - .018, v + .018, d0 - .015, d0 + .015)
        k = np.arange(s0 + .04, s1, .105)
        for i, x in enumerate(k[:-1]): D.tyc(wh, (x + (.035 if i % 2 else 0), y0 + .04, d0), (x + (0 if i % 2 else .035), y1 - .04, d0), .007, 5)
    E = np.linspace(xa + .15, 23.5, 4)
    for s0, s1 in zip(E[:-1], E[1:]):
        g = zem((s0 + s1) / 2); D.g["stone_wall"](D.o + D.n * (d0 + .12), D.t, D.n, s0 - .1, s1 + .1, g - .15, g + .32, .04, int(s0 * 9)); b("kamen_spara", s0 - .1, s1 + .1, g - .15, g + .32, d0 - .14, d0 + .13); b("sokl", s0 - .1, s1 + .1, g + .32, g + .38, d0 - .17, d0 + .18)
        pole(s0 + .1, s1 - .1, g + .42, g + 1.36)
        for x in (s0 + .06, s1 - .06): b(wh, x - .025, x + .025, g + .3, g + 1.44, d0 - .025, d0 + .025)
    for s0, s1 in ((23.62, 24.6), (24.72, 26.65), (26.7, 28.63)):
        g = zem((s0 + s1) / 2); b(wh, s0 + .03, s1 - .03, g + .06, g + .42, d0 - .01, d0 + .01); pole(s0 + .03, s1 - .03, g + .42, g + 1.36)
        for x in (s0, s1): b(wh, x - .03, x + .03, g, g + 1.44, d0 - .03, d0 + .03)
def d111p(D, G, xa, xb, yt):                                                       # přístavba: závětří se vchodem a terasa se zábradlím
    b, K = D.b, HNEDA; a, c, y0, y1 = V111P; ce = D.barva(L(34, 33, 32)); be = D.barva(L(132, 128, 118)); H = 1.5; tk = L(120, 110, 95)
    D.osteni(tk, a, c, y0, y1, 0, H); D.ctv(tk, (a, y0, -H), (c, y0, -H), (c, y1, -H), (a, y1, -H)); b(be, a, c, y0 - .05, y0 + .01, -H, .02)
    mo = D.barva(L(82, 122, 150)); b(mo, 27.55, 28.45, y0, y0 + 2.02, -H, -H + .05)
    for x in np.arange(27.6, 28.44, .09): b(D.barva(L(70, 108, 136)), x, x + .008, y0, y0 + 2.0, -H + .05, -H + .054)
    b("okno_klika", 27.62, 27.65, y0 + .95, y0 + 1.15, -H + .05, -H + .08); b(D.barva(L(92, 52, 34)), 26.72, 27.3, y0 + 1.25, y0 + 1.62, -H, -H + .03); b(D.barva(L(222, 218, 206)), 26.76, 27.26, y0 + 1.29, y0 + 1.58, -H + .03, -H + .034)
    n = 6; r = (y0 - G) / n
    for k in range(n): y = y0 - r * k; b(be, 27.3, 28.75, G - .2, y, 0, .3 + .3 * k)
    b(tk and D.barva(L(112, 104, 92)), a - .1, 27.25, G - .2, y0 - .02, 0, .5); D.tyc(ce, (28.8, y0 + .9, .1), (28.8, G + .95, 1.8), .02); [D.tyc(ce, (28.8, y, d), (28.8, y + .95, d), .016) for y, d in ((y0 - .05, .1), (G, 1.8))]
    b(D.barva(L(120, 112, 98)), xa - .02, xb + .08, yt - .02, yt + .08, -7, .1)
    for h in (.14, .98): D.tyc(ce, (xa + .04, yt + h, .03), (xb, yt + h, .03), .018 if h > .5 else .011); D.tyc(ce, (xb, yt + h, .03), (xb, yt + h, -6.9), .018 if h > .5 else .011)
    for x in np.arange(xa + .1, xb, .115): b(ce, x, x + .014, yt + .14, yt + .98, .023, .037)
    for d in np.arange(-6.8, 0, .115): b(ce, xb - .007, xb + .007, yt + .14, yt + .98, d, d + .014)
