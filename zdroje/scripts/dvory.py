"""Dvory a střechy okolních domů podle odhadu ze záznamu okolí (odhad_okoli.py): barvy, střešní okna, komíny, vikýře, požární zídky,
bazény, kůlny, trampolíny, pískoviště, záhony, auta na dvorech a štěrkové plochy. Všechno je odhad z rozmazaného obrazu, ne zaměření."""
import numpy as np, shapely
from skimage import color
import veci
# x k jihu, z do zahrad (metry, soustava modelu), úhel ve stupních
STERK = [[(-58, 20), (-52, 15.3), (-36, 15.3), (-30, 19), (-29.6, 35.5), (-16.5, 35.5), (-15.7, 45), (-24, 47.5), (-25, 43), (-31, 41), (-40, 42), (-49, 42.5), (-52.5, 42), (-49.8, 40), (-53.5, 31.5), (-57.5, 29)],
         [(-57, -33.2), (-49, -35.4), (-33.5, -36.8), (-33.5, -40), (-25, -40.4), (-9.5, -40.4), (-9.5, -47.5), (-5, -49.6), (5, -52), (15, -53), (20, -58), (15, -57.5), (6, -62.5), (2, -62), (-4, -57.5), (-6, -52), (-14, -49), (-22, -50.5), (-24.5, -48.5), (-28, -44.8), (-38, -43.3), (-41, -41.4), (-50, -36.4)]]
KULNY = [(19.4, 18.6, 1.9, 2.4, 0, "zelena"), (51.5, 14.6, 3.4, 3.0, 0, "seda"), (47.2, 38.4, 2.4, 2.5, 0, "seda"), (25, 50.7, 3.2, 2.2, -8, "modra"), (76, 34.2, 3.0, 2.2, -18, "seda"), (80.1, 33.3, 4.4, 2.3, -14, "hneda"), (84.2, 31.7, 3.0, 2.0, -20, "hneda"),
         (88.1, 30.4, 4.7, 3.0, -22, "cervena"), (46.8, 65, 3.0, 2.5, -20, "seda"), (51.3, -72.8, 1.3, 2.8, 0, "bila"), (8.2, -78, 2.6, 3.0, 25, "seda"), (57.8, -83.4, 3.0, 2.0, 35, "cervena")]
BAZENY = [(21.2, 32.3, 3.4, 4.1, 0, 0), (84.2, -77.8, 6.0, 3.3, -49, 0), (57.1, -50.8, 4.0, 2.7, 0, 0), (56.7, 29.5, 1.1, 0, 0, .45), (94.6, -63.1, 1.6, 0, 0, 1.1), (127.5, 99.5, 1.5, 0, 0, 1.1), (95, 114.5, 2.0, 0, 0, 1.2), (101.5, 109, .9, 0, 0, .9)]   # poslední číslo = výška nadzemního kruhového bazénu
TRAMP = [(66.3, 18.9, 1.85), (81.6, 38, 1.4)]
PISEK = [(73.7, 39.2, 2.1), (103.5, 46, 2.0)]
ZAHONY = [(x, z, w, .75) for x, w, z0, z1 in ((18, 2.9, -54.2, -42), (22, 2.9, -54.2, -42), (26, 2.2, -54.2, -49.5)) for z in np.arange(z0, z1, 1.35)]
FOLIE = [(48, 20.8, 1.9, 6.6)]
# poslední číslo = barva: 0 bílá, 1 stříbrná, 2 tmavá, 3 a 5 světlá, 4 modrá
AUTA = [(-57, 22, -25, 1, 0), (-57.6, 24.6, -25, 0, 2), (-56, 28.6, -20, 1, 3), (-42.3, 18.9, 40, 0, 0), (-40.5, 26, 80, 0, 4), (-39.6, 30.9, -22, 1, 5), (-44.6, 30.9, -22, 0, 0), (-44.8, 33, -20, 1, 1), (-44, 35.2, -20, 0, 2), (-42.2, 37.4, -20, 1, 0), (-37.4, 34.2, -20, 0, 2), (-32.4, 23.7, 0, 1, 1), (-32.2, 26.2, 0, 0, 1), (-31.4, 30, 88, 1, 4),
        (-23.9, -42, 70, 0, 2), (-21.6, -42, 70, 1, 0), (-19, -42, 75, 0, 4), (-16.8, -42, 80, 1, 4), (-14.4, -42, 82, 0, 1), (-11.9, -42.4, 85, 1, 0), (-7.7, -58.5, 42, 0, 0), (-16.7, -54.6, -52, 1, 1), (-41.7, -38.4, 88, 1, 2), (38.8, 57.4, 70, 1, 0), (33.2, 68.4, 62, 0, 1)]
MAT = {"dvur_voda": ((.04, .25, .37), .1, .06), "dvur_lem": ((.50, .47, .42), 0, .85), "dvur_folie": ((.70, .78, .82), 0, .35), "dvur_bazen": ((.12, .34, .55), 0, .5), "dvur_tramp": ((.03, .03, .035), 0, .9), "dvur_tramp_lem": ((.10, .30, .55), 0, .7), "dvur_pisek": ((.74, .62, .45), 0, 1),
       "dvur_hlina": ((.17, .12, .08), 0, 1), "dvur_prkno": ((.44, .32, .21), 0, .9), "dvur_zelena": ((.07, .36, .28), 0, .7), "dvur_seda": ((.42, .42, .43), 0, .9), "dvur_modra": ((.25, .33, .50), 0, .7), "dvur_hneda": ((.36, .24, .20), 0, .9), "dvur_cervena": ((.50, .19, .15), 0, .85), "dvur_bila": ((.80, .80, .78), 0, .7),
       "okna_komin": ((.44, .25, .19), 0, .95), "okna_komin_hlava": ((.56, .55, .53), 0, .9), "okna_vikyr": ((.80, .76, .68), 0, .9), "okna_plech": ((.40, .41, .42), .5, .5), "okna_zed": ((.62, .59, .54), 0, .95)}
lin = lambda c: np.where(np.asarray(c, float) / 255 <= .04045, np.asarray(c, float) / 255 / 12.92, ((np.asarray(c, float) / 255 + .055) / 1.055) ** 2.4)
LW = np.array([.2126, .7152, .0722])
def bajt(rgb, tex, sytost, k):      # odhadnutá barva -> barva vrcholu (lineární) nad texturou se střední hodnotou tex
    a = lin(rgb); y = (a * LW).sum(-1, keepdims=True); return np.clip(255 * k * np.clip(y + (a - y) * sytost, 0, 1) / lin(tex), 6, 255)
class Barvy:
    """barvy střech a fasád: odhad pro tu plochu, jinak pro ten dům, jinak barva jiného domu z okolí"""
    def __init__(s, O):
        s.O = O; R = np.array([r for t in O["plochy"].values() for v in t.values() for r in v]); s.T = R[(R[:, 9] == 1), 6:9]; s.P = R[(R[:, 9] == 0) & (R[:, 4] > .97), 6:9]; s.W = np.array([w for t in O["fasady"].values() for w in t.values()], float)
    def strecha(s, tag, bi, T, n):       # T (k,3,3), n normály -> barvy, plochá/plechová?
        g = np.random.default_rng(7000 + bi); R = np.array(s.O["plochy"][tag].get(str(bi), np.zeros((0, 10)))); k = len(T); C = np.zeros((k, 3)); plech = n[:, 1] > .97
        tas = R[R[:, 9] == 1] if len(R) else R; zt = tas[:, 6:9].mean(0) if len(tas) else s.T[g.integers(len(s.T))]; zp = s.P[g.integers(len(s.P))]; m = T.mean(1)
        if len(R) and (~(R[:, 9] == 1) & (R[:, 4] > .97)).any(): q = R[(R[:, 9] == 0) & (R[:, 4] > .97)]; zp = np.median(q[:, 6:9], 0)
        for i in range(k):
            r = None
            if len(R):
                ok = (R[:, 3:6] @ n[i] > .985) & (np.abs(((m[i] - R[:, :3]) * R[:, 3:6]).sum(1)) < .35)
                if ok.any(): c = np.where(ok)[0]; r = R[c[np.argmin(np.linalg.norm(R[c, :3] - m[i], axis=1))]]
            if r is not None and not plech[i] and r[9] == 0 and len(tas) and n[i, 1] < .93: r = None        # valba ve stínu na taškové střeše
            if r is not None and not plech[i] and r[9] == 0: plech[i] = True; C[i] = r[6:9]
            elif r is not None: C[i] = .6 * r[6:9] + .4 * zt if not plech[i] else r[6:9]
            else: C[i] = zp if plech[i] else zt
        return np.where(plech[:, None], bajt(C, 204, .4, .95), bajt(C, 173, .72, .64)), plech
    def fasada(s, tag, bi):
        g = np.random.default_rng(9000 + bi); w = s.O["fasady"][tag].get(str(bi)); c = np.array(w, float) if w else s.W[g.integers(len(s.W))]
        L, a, b = color.rgb2lab(c / 255); return bajt(color.lab2rgb([L, np.clip(a, -2, 9), np.clip(b * 1.5 + 5, 5, 30)]) * 255, 236, 1, 1.12)      # omítky jsou teplé, modrý nádech je stín oblohy
def strechy(V, O, preskoc, R=299):
    """střešní okna, komíny, vikýře a požární zídky; preskoc(x, z) = tady už stojí podrobný model"""
    up = np.array([0, 1., 0]); n_ = dict(okna=0, kominy=0, vikyre=0, zidky=0)
    for x, y, z, a, b, c, w, h in O["okna"]:
        if preskoc(x, z, 0): continue
        n = np.array([a, b, c]); n /= np.linalg.norm(n); t = np.array([-c, 0, a]); t /= np.linalg.norm(t); s = np.cross(n, t); s *= np.sign(s[1]); o = np.array([x, y, z]) - t * w / 2 - s * h / 2; f = .09
        V.boxes("okna_plech", np.array([o, o + s * (h - f), o + s * f, o + s * f + t * (w - f)]), np.array([t * w, t * w, t * f, t * f]), np.array([s * f, s * f, s * (h - 2 * f), s * (h - 2 * f)]), np.tile(n * .10, (4, 1))); veci.tabule(V, lambda i, j, e: (o + t * w * i + s * h * j + n * (.055 + e))[None], 1, w, h, t, True); n_["okna"] += 1
    for x, z, a, l, b, top, h in O["kominy"]:
        if preskoc(x, z, 1) or np.hypot(x - 4, z) > R or min(l, b) > 1.35 or h > 2.4: continue          # větší a vyšší hmoty jsou spíš koruny stromů nad střechou
        l, b = (float(np.clip(q - .2, .42, 2.2)) for q in (l, b)); r = np.radians(a); V.box("okna_komin", (x, z), r, l, b, top - h - .7, top); V.box("okna_komin_hlava", (x, z), r, l + .12, b + .12, top, top + .09); n_["kominy"] += 1
    for x, z, a, l, b, top, h in O["vikyre"]:
        if preskoc(x, z, 2) or np.hypot(x - 4, z) > R: continue
        r = np.radians(a); V.box("okna_vikyr", (x, z), r, l - .2, b - .2, top - h - .8, top - .1); V.box("okna_plech", (x, z), r, l, b, top - .1, top + .04); n_["vikyre"] += 1
    for p, q, H, h in O["zdi"]:
        p, q = np.array(p), np.array(q); m = (p + q) / 2
        if 8 < m[0] < 18 and abs(m[1]) < 2: continue      # hrana vikýře domu 113 čtená jako zídka (#144)
        if 33 < m[0] < 78 and -4 < m[1] < 13: continue    # č. 109a–103: střechy na fotkách navazují bez zídek
        if preskoc(m[0], m[1], 3) or np.hypot(m[0] - 4, m[1]) > R: continue
        k = len(H); X = p + (q - p) * np.linspace(0, 1, k)[:, None]; e = (q - p) / np.linalg.norm(q - p); f = np.array([-e[1], e[0]]) * .16; T = []
        ok = np.array([v is not None for v in H]); y = np.interp(np.arange(k), np.where(ok)[0], np.array([v for v in H if v is not None])); keep = [0]          # jen body, kde se sklon mění
        for i in range(1, k - 1):
            if abs(np.interp(i, [keep[-1], i + 1], [y[keep[-1]], y[i + 1]]) - y[i]) > .05: keep.append(i)
        keep.append(k - 1)
        for i, j in zip(keep[:-1], keep[1:]):
            if not ok[i] and not ok[j]: continue
            A = [np.array([X[s][0] + g * f[0], yy, X[s][1] + g * f[1]]) for s in (i, j) for g in (-1, 1) for yy in (y[s] - .25, y[s] + h)]; a0, a1, b0, b1, c0, c1, d0, d1 = A
            for u in ((a0, c0, c1, a1), (b0, b1, d1, d0), (a1, c1, d1, b1), (a0, a1, b1, b0), (c0, d0, d1, c1)): T += [[u[0], u[1], u[2]], [u[0], u[2], u[3]]]
        if T: V.add("okna_zed", T); n_["zidky"] += 1
    print("střechy", n_)
def predmety(V, hy, vyska):
    """hy(x, z) = výška terénu v modelu, vyska(x, z, r) = výška předmětu nad terénem z DMP"""
    V.zdroj = "odhad podle záznamu okolí, tvar je obecný"; R = np.radians
    for x, z, a, b, u, c in KULNY:
        y = hy(x, z); h = float(np.clip(vyska(x, z, .8), 1.8, 2.9)); V.predmet("Kůlna", x, y, z); V.box("dvur_prkno", (x, z), R(u), a - .24, b - .24, y - .2, y + h - .1); V.box("dvur_" + c, (x, z), R(u), a, b, y + h - .12, y + h)
        d = np.array([np.cos(R(u)), np.sin(R(u))]); e = np.array([-d[1], d[0]]); s = -1 if z > 0 else 1; V.box("kulna_stena", (np.array([x, z]) + e * s * (b / 2 - .11)), R(u), .85, .06, y, y + min(1.95, h - .25))
    for x, z, a, b, u, h in BAZENY:
        y = hy(x, z); V.predmet("Bazén", x, y, z)
        if not h:
            V.box("dvur_voda", (x, z), R(u), a, b, y - .1, y + .10); d = np.array([np.cos(R(u)), np.sin(R(u))]); e = np.array([-d[1], d[0]]); p = np.array([x, z])
            for q, l, w in ((e * (b / 2 + .3), a + 1.2, .6), (-e * (b / 2 + .3), a + 1.2, .6), (d * (a / 2 + .3), .6, b), (-d * (a / 2 + .3), .6, b)): V.box("dvur_lem", p + q, R(u), l, w, y - .25, y + .16)
        else: V.cyl("dvur_bazen", (x, z), a, y - .1, y + h - .12, 20); V.cyl("dvur_voda", (x, z), a - .06, y + h - .2, y + h - .1, 20); _kruh(V, "dvur_bila", x, z, a - .06, a + .06, y + h - .14, y + h)
    for x, z, r in TRAMP:
        y = hy(x, z); V.predmet("Trampolína", x, y, z); V.cyl("dvur_tramp", (x, z), r - .3, y + .80, y + .82, 24); _kruh(V, "dvur_tramp_lem", x, z, r - .3, r, y + .79, y + .84)
        for t in np.arange(8) * np.pi / 4: p = (x + np.cos(t) * r, z + np.sin(t) * r); V.cyl("kov_tmavy", p, .025, y - .1, y + 2.4, 6)
    for x, z, r in PISEK: y = hy(x, z); V.predmet("Pískoviště", x, y, z); V.cyl("dvur_pisek", (x, z), r - .15, y - .1, y + .16, 24); _kruh(V, "dvur_prkno", x, z, r - .15, r, y - .1, y + .28)
    for x, z, a, b in FOLIE:
        y = hy(x, z); V.predmet("Pařeniště s fólií", x, y, z); t = np.linspace(0, np.pi, 9); X = x + np.cos(t) * a / 2; Y = y + np.sin(t) * .85; A = np.stack([X, Y, np.full(9, z - b / 2)], 1); B = A + [0, 0, b]
        V.add("dvur_folie", np.concatenate([np.stack([A[:-1], B[:-1], B[1:]], 1), np.stack([A[:-1], B[1:], A[1:]], 1), np.stack([np.tile(A[0], (8, 1)), A[:-1], A[1:]], 1), np.stack([np.tile(B[0], (8, 1)), B[1:], B[:-1]], 1)]))
    V.predmet()
    for x, z, a, b in ZAHONY: y = hy(x, z); V.box("dvur_prkno", (x, z), 0, a, b, y - .1, y + .24); V.box("dvur_hlina", (x, z), 0, a - .1, b - .1, y + .2, y + .26)
def _kruh(V, m, x, z, r0, r1, y0, y1, n=24):
    t = np.arange(n + 1) / n * 2 * np.pi; P = lambda r, y: np.stack([x + np.cos(t) * r, np.full(n + 1, y), z + np.sin(t) * r], 1); T = []
    for A, B in ((P(r0, y1), P(r1, y1)), (P(r1, y1), P(r1, y0)), (P(r0, y0), P(r0, y1))): T += [np.stack([A[:-1], B[:-1], B[1:]], 1), np.stack([A[:-1], B[1:], A[1:]], 1)]
    V.add(m, np.concatenate(T))
def sterk(plochy, domy, world):          # štěrkové dvory místo asfaltu, hlíny a trávy
    P = shapely.union_all([shapely.make_valid(shapely.Polygon(np.column_stack(world(*np.array(p, float).T)))) for p in STERK]).difference(domy); tr = ("asfalt_dvur", "zemina", "trava", "dlazba_dvur"); g = shapely.union_all([plochy[k].intersection(P) for k in tr]).buffer(0)
    for k in tr: plochy[k] = plochy[k].difference(g).buffer(0)
    plochy["sterk"] = g; print("štěrk", round(g.area), "m2")
def auta(cars, world):
    XZ = np.array([[c[1], c[2]] for c in cars]).reshape(-1, 2); out = list(cars)
    for x, z, u, m, c in AUTA:
        if len(XZ) and np.hypot(*(XZ - [x, z]).T).min() < 2.3: continue
        e, n = world(np.array([x]), np.array([z])); out.append(((float(e[0]), float(n[0])), x, z, float(np.radians(u)), m, (1, 2, 5, 6, 3, 6)[c]))
    return out
def obsazeno(x, z):                     # kde nesmí stát keř: štěrkové dvory, kůlny, bazény, auta
    m = shapely.contains_xy(shapely.union_all([shapely.make_valid(shapely.Polygon(p)) for p in STERK]), x, z)
    for q, r in [(k[:2], max(k[2], k[3]) / 2 + .5) for k in KULNY + BAZENY + FOLIE] + [(k[:2], k[2] + .5) for k in TRAMP + PISEK] + [(k[:2], 2) for k in AUTA] + [(k[:2], 1.6) for k in ZAHONY]: m |= np.hypot(x - q[0], z - q[1]) < r
    return m
