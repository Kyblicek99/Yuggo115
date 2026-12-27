"""Drobné stavby a mobiliář v okolí: okna a římsy domů, haly, kůlny, lavičky, koše, kontejnery, hřiště, tramvajová trať, zaparkovaná auta.
Polohy jsou z otevřených dat Brna a z výškového modelu; tvary jsou obecné (odhad). Používá ho build_v4.py."""
import json, pickle, numpy as np, shapely
from scipy import ndimage as nd
MAT = {  # název: (barva, kovovost, drsnost)
    "okna_ram": ((.90, .89, .86), 0, .55), "okna_ram2": ((.42, .29, .19), 0, .6), "okna_sklo": ((.05, .065, .08), .55, .06), "lo_okna": ((.05, .065, .08), .55, .06), "okna_zaclona": ((.74, .73, .70), 0, .95), "okna_parapet": ((.60, .60, .59), .4, .5),
    "okna_rimsa": ((.80, .77, .71), 0, .9), "okna_sokl": ((.45, .43, .40), 0, .95), "okna_zlab": ((.36, .37, .38), .7, .45), "hala_stena": ((.70, .71, .72), .1, .8), "hala_pas": ((.25, .32, .38), .5, .2), "hala_strecha": ((.52, .53, .54), .1, .85),
    "kulna_stena": ((.40, .29, .20), 0, .9), "kulna_strecha": ((.30, .30, .31), 0, .95), "drevo_lavice": ((.52, .34, .19), 0, .8), "kov_tmavy": ((.12, .13, .14), .6, .5), "kos": ((.20, .32, .24), .2, .6),
    "kont_modry": ((.05, .20, .55), 0, .55), "kont_zluty": ((.85, .62, .04), 0, .55), "kont_zeleny": ((.05, .33, .14), 0, .55), "kont_hnedy": ((.33, .20, .10), 0, .55), "kont_bily": ((.80, .80, .78), 0, .55), "kont_viko": ((.10, .10, .11), 0, .6),
    "hriste_cervena": ((.70, .10, .07), .1, .5), "hriste_zluta": ((.90, .65, .05), .1, .5), "hriste_modra": ((.06, .25, .60), .1, .5), "kolej": ((.42, .40, .38), .8, .35)}
_F = np.array([[0, 1, 3], [0, 3, 2], [4, 6, 7], [4, 7, 5], [0, 4, 5], [0, 5, 1], [2, 3, 7], [2, 7, 6], [0, 2, 6], [0, 6, 4], [1, 5, 7], [1, 7, 3]])
class Veci:
    def __init__(s): s.T = {}; s.C = {}; s.obj = []; s._n = None; s.rs = np.random.default_rng(77); s.zdroj = "otevřená data Brna, tvar je obecný"
    def add(s, m, T):
        T = np.asarray(T, np.float32).reshape(-1, 3, 3); s.T.setdefault(m, []).append(T)
        if s._n: s._p.append(T.reshape(-1, 3)); s._m.add("veci_" + m)
    def predmet(s, n=None, x=0, y=0, z=0):     # začátek dalšího předmětu, který jde v prohlížeči posunout (None = konec)
        if s._n:
            P = np.concatenate(s._p); s.obj.append([s._n[0], *[round(float(q), 2) for q in s._n[1:]], [round(float(q), 2) for q in P.min(0)], [round(float(q), 2) for q in P.max(0)], sorted(s._m), s.zdroj])
        s._n = (n, x, y, z) if n else None; s._p = []; s._m = set()
    def boxes(s, m, O, A, B, C, back=True):
        """hranoly: O (n,3) roh, A B C (n,3) hrany; back=False vynechá stěnu u zdi (C=0)"""
        O, A, B, C = (np.atleast_2d(np.asarray(q, float)) for q in (O, A, B, C)); P = np.stack([O + A * i + B * j + C * k for i in (0, 1) for j in (0, 1) for k in (0, 1)], 1)
        F = _F if back else np.array([f for f in _F if not all(i % 2 == 0 for i in f)]); s.add(m, P[:, F].reshape(-1, 3, 3))
    def box(s, m, c, ang, l, w, y0, y1):       # střed (x, z), úhel, délka, šířka
        a = np.array([np.cos(ang), 0, np.sin(ang)]); b = np.array([-a[2], 0, a[0]]); s.boxes(m, np.array([c[0], y0, c[1]]) - a * l / 2 - b * w / 2, a * l, b * w, [0, y1 - y0, 0])
    def cyl(s, m, c, r, y0, y1, n=10, ax=None, L=0):
        t = np.arange(n + 1) / n * 2 * np.pi; ca, sa = np.cos(t) * r, np.sin(t) * r
        if ax is None: A = np.stack([c[0] + ca, np.full(n + 1, y0), c[1] + sa], 1); B = A + [0, y1 - y0, 0]; top = np.array([c[0], y1, c[1]])
        else: d = np.array([np.cos(ax), 0, np.sin(ax)]); e = np.array([-d[2], 0, d[0]]); p = np.array([c[0], y0, c[1]]) - d * L / 2; A = p + e * ca[:, None] + np.array([0, 1, 0]) * sa[:, None]; B = A + d * L; top = p + d * L
        s.add(m, np.concatenate([np.stack([A[:-1], B[:-1], B[1:]], 1), np.stack([A[:-1], B[1:], A[1:]], 1), np.stack([B[:-1], np.repeat(top[None], n, 0), B[1:]], 1)]))
def tabule(V, P, k, w_, h_, t, hneda, dal=None):
    """sklo okna jako jeden obdélník; barva vrcholu nese polohu v okně (r, g), náhodné číslo (b) a hnědý rám (a), kreslí to noc.js"""
    s = 1 if (t[0] if abs(t[0]) > .2 else t[2]) >= 0 else 0; h = V.rs.integers(3, 252, k); C = np.zeros((k, 6, 4), np.uint8)
    for j, (x, y) in enumerate(((0, 0), (1, 0), (1, 1), (0, 0), (1, 1), (0, 1))): C[:, j] = np.stack([np.full(k, 255 * (x if s else 1 - x)), np.full(k, 255 * y), h, np.full(k, 90 if hneda else 255)], 1)
    for m, e in (("okna_sklo", .012), ("lo_okna", .10)):
        a, b = P(0, 0, e), P(1, 1, e); c, d = P(1, 0, e), P(0, 1, e); V.add(m, np.stack([a, c, b, a, b, d], 1)); V.C.setdefault(m, []).append(C.reshape(-1, 4))
def rozvrh(D, T, n0, t, o, smin, L, y0, y1):
    """okna fasády: ze záznamu, jinak odhad podle šířky; vrací (a, b, c, d) nebo None"""
    S = None; P, yb = (D["P"], D["y"]) if D else (3.1, None)
    if D:
        q = [s for s in D["steny"] if abs(s[0] * n0[0] + s[1] * n0[2]) > .97 and abs((s[2] - o[0]) * n0[0] + (s[3] - o[2]) * n0[2]) < .5 and smin - .5 < s[2] * t[0] + s[3] * t[2] < smin + L + .5]
        if q:
            w = [x for s in q for x in s[4] or []]
            if w: w = np.array(w); c = w[:, 0] * t[0] + w[:, 2] * t[2]; return c - w[:, 3] / 2, c + w[:, 3] / 2, w[:, 1] - w[:, 4] / 2, w[:, 1] + w[:, 4] / 2, True
            if any(s[4] is not None for s in q) and y1 - y0 > 4.5: return None
    if L < 2.4: return None
    k = max(1, round(L / 3.1)); w = 1.45 if L / k > 2.6 else 1.15; f = 1.65 if yb is None else (y1 - yb) % P; f += P * (f < 1.2); y = y1 - f - P * np.arange(12); y = y[y > y0 + 1.2]; nizka = y1 - y0 < 3.3; y = np.array([y0 + 1.55]) if nizka else y; v = .5 if nizka else .775; I, J = np.meshgrid(smin + (np.arange(k) + .5) * L / k, y); I, J = I.ravel(), J.ravel(); return I - w / 2, I + w / 2, J - v, J + v, False
def okna(V, stena, T, n0, t, smin, L, ybase, rng, skryto, D=None, jen_ctene=False):
    """3D okna, hlavní římsa, žlab a sokl. D = údaje domu z okna_domu.py, jen_ctene = bez záznamu nechá stěnu plnou"""
    o = T.reshape(-1, 3)[0]; o = o - t * (o @ t); o = np.array([o[0], 0, o[2]]); S = T @ t; Y = T[:, :, 1]; up = np.array([0, 1., 0])
    poly = shapely.union_all(shapely.polygons(np.stack([S, Y], -1)[(np.abs(np.linalg.det(np.stack([np.stack([S, Y], -1)[:, 1] - np.stack([S, Y], -1)[:, 0], np.stack([S, Y], -1)[:, 2] - np.stack([S, Y], -1)[:, 0]], 1))) > 1e-4)])).buffer(.02)
    if poly.is_empty: return 0
    y1 = Y.max(); R = rozvrh(D, T, n0, t, o, smin, L, Y.min(), y1); shapely.prepare(poly); R = None if R and jen_ctene and not R[4] else R; a, b, c, d = R[:4] if R else np.zeros((4, 0))
    ok = shapely.contains(poly, shapely.box(a - .05, c - .1, b + .05, d + .08)); mid = o + t * ((a + b) / 2)[:, None] + n0 * 1.6; ok &= ~skryto(mid[:, 0], mid[:, 2], (c + d) / 2); a, b, c, d = a[ok], b[ok], c[ok], d[ok]; k = len(a)
    P = lambda s, y, q: o + t * np.asarray(s)[:, None] + up * np.asarray(y)[:, None] + n0 * q
    if k:
        w, h = b - a, d - c; siroke = w > 1.85; ram = "okna_ram" if rng.random() < .8 else "okna_ram2"; f = .075; A = lambda v: t * np.asarray(v)[:, None]; H = lambda v: up * np.asarray(v)[:, None]; D = np.tile(n0 * .055, (k, 1)); F_ = lambda v: np.full(k, v)
        for O_, a_, b_ in ((P(a, c, 0), A(F_(f)), H(h)), (P(b - f, c, 0), A(F_(f)), H(h)), (P(a + f, c, 0), A(w - 2 * f), H(F_(f))), (P(a + f, d - f, 0), A(w - 2 * f), H(F_(f))), (P(np.where(siroke, a + w * .34, (a + b) / 2) - .03, c + f, 0), A(F_(.06)), H(h - 2 * f)), (P(np.where(siroke, a + w * .66, (a + b) / 2) - .03, c + f, 0), A(F_(.06)), H(h - 2 * f)), (P(a + f, c + h * .30, 0), A(w - 2 * f), H(F_(.05)))): V.boxes(ram, O_, a_, b_, D, back=False)
        q = lambda s0, s1, y0, y1_, e: np.concatenate([np.stack([P(s0, y0, e), P(s1, y0, e), P(s1, y1_, e)], 1), np.stack([P(s0, y0, e), P(s1, y1_, e), P(s0, y1_, e)], 1)])
        tabule(V, lambda i, j, e: P(b if i else a, d if j else c, e), k, w, h, t, ram == "okna_ram2"); r = rng.random(k); z = r < .42
        if z.any():
            m = rng.random(k) < .5; s0 = np.where(r < .18, a + f, np.where(m, a + f, (a + b) / 2)); s1 = np.where(r < .18, b - f, np.where(m, (a + b) / 2, b - f)); y0 = np.where(r < .18, c + h * rng.uniform(.3, .8, k), c + f); V.add("okna_zaclona", q(s0[z], s1[z], y0[z], (d - f)[z], .018))
        V.boxes("okna_parapet", P(a - .06, c - .05, 0), A(w + .12), H(F_(.045)), np.tile(n0 * .15, (k, 1)), back=False)
    if stena and L > 3 and abs(n0[1]) < .2:                                      # římsa pod vodorovným okapem, sokl
        top = [(S[i][j], S[i][(j + 1) % 3]) for i in range(len(S)) for j in range(3) if Y[i][j] > y1 - .06 and Y[i][(j + 1) % 3] > y1 - .06 and abs(S[i][j] - S[i][(j + 1) % 3]) > 1.2]
        if top and not skryto(*(o + t * (smin + L / 2) + n0 * 1.6)[[0, 2]].reshape(2, 1), np.array([y1 - .3]))[0]:
            s0 = min(min(e) for e in top); s1 = max(max(e) for e in top); one = lambda v: np.array([v])
            for dy, dh, dd, m in ((-.34, .14, .10, "okna_rimsa"), (-.20, .18, .22, "okna_rimsa"), (-.03, .11, .34, "okna_zlab")): V.boxes(m, P(one(s0), one(y1 + dy), 0), t * (s1 - s0), up * dh, n0 * dd, back=False)
        if Y.min() < ybase + .3 and not skryto(*(o + t * (smin + L / 2) + n0 * 1.6)[[0, 2]].reshape(2, 1), np.array([ybase + 1]))[0]: V.boxes("okna_sokl", P(np.array([smin]), np.array([ybase - .3]), 0), t * L, up * .95, n0 * .05, back=False)
    return k
def okoli(V, D, haly, kulny, to_scene, hy, inside, R=299):
    """to_scene(E, N) -> x, z;  hy(E, N) -> výška terénu ve scéně"""
    def rect(g):
        c = np.array(g.minimum_rotated_rectangle.exterior.coords)[:4]; x, z = to_scene(c[:, 0], c[:, 1]); p = np.stack([x, z], 1); e, f = p[1] - p[0], p[2] - p[1]
        if np.linalg.norm(f) > np.linalg.norm(e): e, f = f, e
        return p.mean(0), np.arctan2(e[1], e[0]), np.linalg.norm(e), np.linalg.norm(f)
    y0_ = 239.83
    for g, top, base in haly:
        c, a, l, w = rect(g); b, t = base - y0_, top - y0_; V.box("hala_stena", c, a, l - 1, w - 1, b - .5, t); V.box("hala_strecha", c, a, l - .6, w - .6, t, t + .35); h = t - b; V.box("hala_pas", c, a, l - .92, w - .92, b + h * .62, b + h * .82)
        for k in np.arange(-l / 2 + 5, l / 2 - 3, 9): V.box("hala_strecha", c + np.array([np.cos(a), np.sin(a)]) * k, a, 2.4, w * .55, t + .35, t + .9)
    for g, h, base in kulny:
        c, a, l, w = rect(g); b = base - y0_; V.box("kulna_stena", c, a, l - .5, w - .5, b - .3, b + h - .12); V.box("kulna_strecha", c, a, l, w, b + h - .14, b + h)
    def pts(k):
        for f in D[k]:
            e, n = f["pt"][:2]; x, z = to_scene([e], [n]); x, z = float(x[0]), float(z[0])
            if np.hypot(x - 4, z) < R: yield f, x, z, float(hy(e, n))
    lines = np.array([c for f in D["chodniky"] for p in f["paths"] for c in shapely.segmentize(shapely.LineString([q[:2] for q in p]), 2.0).coords]); lx, lz = to_scene(lines[:, 0], lines[:, 1])
    def smer(x, z):                              # natočení podle nejbližšího chodníku
        i = np.argsort((lx - x) ** 2 + (lz - z) ** 2)[:6]; q = np.stack([lx[i], lz[i]], 1); q = q - q.mean(0); w = np.linalg.svd(q)[2][0]; return np.arctan2(w[1], w[0])
    for f, x, z, y in pts("mobiliar_nabytek_a_vybaveni"):
        if "Lavi" not in f["typ_tid"]: continue
        V.predmet("Lavička", x, y, z)
        a = smer(x, z); d = np.array([np.cos(a), np.sin(a)]); n = np.array([-d[1], d[0]]); c = np.array([x, z])
        for k in range(4): V.box("drevo_lavice", c + n * (k * .11 - .16), a, 1.8, .09, y + .43, y + .47)
        for k in range(3): V.box("drevo_lavice", c + n * (.24 + k * .03), a, 1.8, .035, y + .56 + k * .13, y + .66 + k * .13)
        for q in (-.7, .7): V.box("kov_tmavy", c + d * q, a, .06, .44, y - .05, y + .43); V.box("kov_tmavy", c + d * q + n * .24, a, .05, .05, y + .4, y + .92)
    for f, x, z, y in pts("odpadkove_kose"):
        V.predmet("Odpadkový koš", x, y, z)
        if f["konstrukce_odpadkove_kose"] == "sloupek": V.cyl("kov_tmavy", (x, z), .03, y, y + 1.15, 6); V.cyl("kos", (x + .2, z), .17, y + .5, y + 1.0, 12)
        else: V.cyl("kos", (x, z), .24, y, y + .85, 14); V.cyl("kov_tmavy", (x, z), .26, y + .85, y + .93, 14)
    used = []
    for f, x, z, y in pts("kontejnery_separovany"):
        k = f["komodita_odpad_separovany"] or ""; m = "kont_modry" if "Pap" in k else "kont_zluty" if "Plast" in k else "kont_bily" if "bíl" in k else "kont_zeleny" if "Sklo" in k else "kont_hnedy"; a = smer(x, z); d = np.array([np.cos(a), np.sin(a)]); v = f.get("objem") or 240
        l, w, h = (1.35, 1.05, 1.3) if v in (1100, 1125) else (.58, .72, 1.05) if v <= 240 else (1.6, 1.4, 1.65); c = np.array([x, z])
        for _ in range(12):
            if all(np.hypot(*(c - u[0])) > (l + u[1]) / 2 + .08 for u in used): break
            c = c + d * .35
        V.predmet("Kontejner na tříděný odpad", c[0], y, c[1]); used.append((c, l)); V.box(m, c, a, l, w, y + .12, y + h); V.box("kont_viko" if v > 240 and "Plast" not in k else m, c, a, l + .06, w + .06, y + h, y + h + .1); V.box("kov_tmavy", c, a, l * .8, w * .7, y, y + .14)
    for f, x, z, y in pts("mobiliar_hriste"):
        V.predmet("Houpačky" if "Houpa" in f["popis"] else "Herní sestava", x, y, z)
        a = smer(x, z); d = np.array([np.cos(a), np.sin(a)]); n = np.array([-d[1], d[0]]); c = np.array([x, z])
        if "Houpa" in f["popis"]:
            for s in (-1.6, 1.6):
                for q in (-.7, .7): V.cyl("hriste_cervena", c + d * s + n * q, .04, y, y + 2.2, 8)
                V.box("hriste_cervena", c + d * s, a, .07, 1.5, y + 2.12, y + 2.2)
            V.box("hriste_cervena", c, a, 3.3, .08, y + 2.14, y + 2.22)
            for s in (-.75, .75): V.box("kov_tmavy", c + d * s, a, .45, .18, y + .45, y + .49); [V.cyl("kov_tmavy", c + d * (s + e), .008, y + .47, y + 2.15, 4) for e in (-.2, .2)]
        else:
            for s in (-1, 1):
                for q in (-1, 1): V.cyl("hriste_modra", c + d * s + n * q, .05, y, y + 2.4, 8)
            V.box("drevo_lavice", c, a, 2.1, 2.1, y + 1.15, y + 1.22)
            for k in range(6): V.box("hriste_zluta", c - d * 1.02, a, .05, 2, y + .2 + k * .18, y + .25 + k * .18); V.box("hriste_zluta", c + n * 1.0, a, 2, .05, y + 1.4 + k * .12, y + 1.43 + k * .12) if k < 5 else None
            o_ = np.array([c[0] + d[0] * 1.05, y + 1.2, c[1] + d[1] * 1.05]); n3 = np.array([n[0], 0, n[1]]) * .5; V.boxes("hriste_cervena", o_ - n3 / 2, n3, np.array([d[0] * 2.0, -1.0, d[1] * 2.0]), [0, .05, 0])
    V.predmet()
    # tramvaj: dvě kolejnice zapuštěné ve vozovce
    for f in D["z_tram"]:
        for p in f["paths"]:
            c = np.array(shapely.segmentize(shapely.LineString([q[:2] for q in p]), 3.0).coords); x, z = to_scene(c[:, 0], c[:, 1]); y = hy(c[:, 0], c[:, 1]) - .10; q = np.stack([x, y, z], 1); t = np.gradient(q, axis=0); t[:, 1] = 0; t /= np.linalg.norm(t, axis=1)[:, None] + 1e-9; n = np.stack([-t[:, 2], 0 * x, t[:, 0]], 1); ok = (np.hypot(x - 4, z) < R)[:-1] & (np.hypot(x - 4, z) < R)[1:]
            for s in (-.7175, .7175):
                A = q + n * (s - .035) + [0, .012, 0]; B = q + n * (s + .035) + [0, .012, 0]; V.add("kolej", np.concatenate([np.stack([A[:-1], B[:-1], B[1:]], 1)[ok], np.stack([A[:-1], B[1:], A[1:]], 1)[ok]]))
def auta(H, DMT, cesta, dvory, X0, Y1, PS, to_scene, R=230):
    """zaparkovaná auta: předměty velikosti auta ve výškovém modelu na vozovkách a parkovištích"""
    m = nd.binary_opening((H > .85) & (H < 2.3) & (cesta | dvory), iterations=2); lb, n = nd.label(m); out = []; rng = np.random.default_rng(8)
    for k, sl in enumerate(nd.find_objects(lb), 1):
        q = lb[sl] == k; a = q.sum() * PS * PS
        if not 4.5 < a < 60: continue
        rr, cc = np.nonzero(q); P = np.column_stack([X0 + (cc + sl[1].start + .5) * PS, Y1 - (rr + sl[0].start + .5) * PS]); g = shapely.MultiPoint(P).minimum_rotated_rectangle.buffer(PS / 2, join_style=2); c = np.array(g.exterior.coords)[:4]; e, f = c[1] - c[0], c[2] - c[1]
        if np.linalg.norm(f) > np.linalg.norm(e): e, f = f, e
        l, w = np.linalg.norm(e), np.linalg.norm(f); hh = np.percentile(H[sl][q], 90)
        if a / g.area < .6 or hh < 1.15: continue
        if w < 2.7 and l > 3.2: k_ = max(1, round(l / 5.2)); d, ax, st = e / l, e / l, l / k_              # řada za sebou
        elif 3.8 < w < 6.2 and l > w: k_ = max(1, round(l / 2.6)); d, ax, st = e / l, f / w, l / k_        # řada vedle sebe
        else: continue
        if l > 5.8 and k_ == 1: continue
        for i in range(k_):
            p = g.centroid.coords[0] + d * (i - (k_ - 1) / 2) * st; x, z = to_scene([p[0]], [p[1]]); x2, z2 = to_scene([p[0] + ax[0]], [p[1] + ax[1]]); x, z = float(x[0]), float(z[0])
            if np.hypot(x - 4, z) > R: continue
            out.append((p, x, z, float(np.arctan2(z2[0] - z, x2[0] - x)) + (np.pi if rng.random() < .35 else 0), int(rng.choice([0, 1, 2, 3], p=[.35, .25, .25, .15])), int(rng.integers(0, 8))))
    return out
